from datetime import date
from decimal import Decimal
from typing import Annotated

from fastapi import APIRouter, Path, Query, status

from app.schemas.enums import TransactionType
from app.schemas.transaction import (
    BalanceResponse,
    TransactionCreate,
    TransactionResponse,
    TransactionUpdate,
)

# Importing the service module (not each function) avoids name clashes:
# a route here can be called create_transaction, like the service function.
from app.services import transaction_service

router = APIRouter(prefix="/transactions", tags=["transactions"])

# Defined once, reused by every route that takes an id in the URL.
TransactionId = Annotated[int, Path(gt=0, description="Id of the transaction.")]


@router.post(
    "", status_code=status.HTTP_201_CREATED, response_model=TransactionResponse
)
def create_transaction(transaction: TransactionCreate):
    return transaction_service.create_transaction(transaction)


@router.get("", response_model=list[TransactionResponse])
def list_transactions(
    # alias: the URL says ?type=..., but `type` is a Python built-in name.
    transaction_type: Annotated[TransactionType | None, Query(alias="type")] = None,
    category_id: Annotated[int | None, Query(gt=0)] = None,
    date_from: Annotated[date | None, Query(description="On or after.")] = None,
    date_to: Annotated[date | None, Query(description="On or before.")] = None,
    min_amount: Annotated[Decimal | None, Query(gt=0)] = None,
    limit: Annotated[int, Query(ge=1, le=500)] = 100,
):
    return transaction_service.list_transactions(
        transaction_type=transaction_type,
        category_id=category_id,
        date_from=date_from,
        date_to=date_to,
        min_amount=min_amount,
        limit=limit,
    )


# ⚠️ Must stay ABOVE "/{transaction_id}". Routes are matched top to bottom,
# so "/balance" would otherwise be read as an id and fail with 422.
@router.get("/balance", response_model=BalanceResponse)
def get_balance():
    return transaction_service.get_balance()


@router.get("/{transaction_id}", response_model=TransactionResponse)
def get_transaction(transaction_id: TransactionId):
    return transaction_service.get_transaction(transaction_id)


@router.put("/{transaction_id}", response_model=TransactionResponse)
def update_transaction(transaction_id: TransactionId, changes: TransactionUpdate):
    return transaction_service.update_transaction(transaction_id, changes)


@router.delete("/{transaction_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_transaction(transaction_id: TransactionId) -> None:
    transaction_service.delete_transaction(transaction_id)
