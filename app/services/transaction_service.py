from datetime import UTC, date, datetime
from decimal import Decimal

from app.exceptions import (
    InvalidCategoryError,
    InvalidDateRangeError,
    TransactionNotFoundError,
)
from app.repositories.category_repository import load_categories
from app.repositories.transaction_repository import (
    load_transactions,
    save_transactions,
)
from app.schemas.enums import TransactionType
from app.schemas.transaction import (
    BalanceResponse,
    TransactionCreate,
    TransactionResponse,
    TransactionUpdate,
)

# --- helpers: each rule is written once -------------------------------------


def _active(records: list[dict]) -> list[dict]:
    """The only place that hides soft-deleted records."""
    return [record for record in records if record.get("deleted_at") is None]


def _active_models() -> list[TransactionResponse]:
    return [TransactionResponse.model_validate(r) for r in _active(load_transactions())]


def _find_active(records: list[dict], transaction_id: int) -> dict:
    """Return the active record with this id.

    Missing and soft-deleted look the same to the client: not found.
    The dict returned is the same object as in `records`, so changing it
    and saving `records` saves the change.
    """
    for record in _active(records):
        if record["id"] == transaction_id:
            return record
    raise TransactionNotFoundError(f"Transaction {transaction_id} not found.")


def _ensure_category_exists(category_id: int) -> None:
    if not any(category["id"] == category_id for category in load_categories()):
        raise InvalidCategoryError(f"Category {category_id} does not exist.")


# --- use cases ---------------------------------------------------------------


def create_transaction(data: TransactionCreate) -> TransactionResponse:
    _ensure_category_exists(data.category_id)
    records = load_transactions()

    # mode="json" turns Decimal and date into strings that json.dumps can save.
    record = data.model_dump(mode="json")
    # Max of ALL ids, deleted ones included, so an id is never reused.
    record["id"] = max((r["id"] for r in records), default=0) + 1
    record["deleted_at"] = None

    records.append(record)
    save_transactions(records)  # the FULL list, so soft-deleted records survive
    return TransactionResponse.model_validate(record)


def list_transactions(
    transaction_type: TransactionType | None = None,
    category_id: int | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    min_amount: Decimal | None = None,
    limit: int = 100,
) -> list[TransactionResponse]:
    if date_from and date_to and date_from > date_to:
        raise InvalidDateRangeError()

    transactions = _active_models()
    if transaction_type is not None:
        transactions = [t for t in transactions if t.type == transaction_type]
    if category_id is not None:
        transactions = [t for t in transactions if t.category_id == category_id]
    if date_from is not None:
        transactions = [t for t in transactions if t.transaction_date >= date_from]
    if date_to is not None:
        transactions = [t for t in transactions if t.transaction_date <= date_to]
    if min_amount is not None:
        transactions = [t for t in transactions if t.amount >= min_amount]

    # Newest first; id breaks ties between transactions on the same day.
    transactions.sort(key=lambda t: (t.transaction_date, t.id), reverse=True)
    return transactions[:limit]


def get_transaction(transaction_id: int) -> TransactionResponse:
    record = _find_active(load_transactions(), transaction_id)
    return TransactionResponse.model_validate(record)


def update_transaction(
    transaction_id: int, changes: TransactionUpdate
) -> TransactionResponse:
    records = load_transactions()
    record = _find_active(records, transaction_id)

    # exclude_unset: only the fields the client actually sent.
    # Fields left out keep their current value.
    updates = changes.model_dump(mode="json", exclude_unset=True)
    if "category_id" in updates:
        _ensure_category_exists(updates["category_id"])

    record.update(updates)
    save_transactions(records)
    return TransactionResponse.model_validate(record)


def delete_transaction(transaction_id: int) -> None:
    """Soft delete: the record stays in the file, marked with deleted_at."""
    records = load_transactions()
    record = _find_active(records, transaction_id)
    record["deleted_at"] = datetime.now(UTC).isoformat()
    save_transactions(records)


def get_balance() -> BalanceResponse:
    """Computed on every request, so it can never drift out of sync."""
    transactions = _active_models()
    total_income = sum(
        (t.amount for t in transactions if t.type == TransactionType.INCOME),
        Decimal(0),
    )
    total_expense = sum(
        (t.amount for t in transactions if t.type == TransactionType.EXPENSE),
        Decimal(0),
    )
    return BalanceResponse(
        total_income=total_income,
        total_expense=total_expense,
        balance=total_income - total_expense,
    )
