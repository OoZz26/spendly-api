from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from .enums import TransactionType


def _not_in_future(value: date | None) -> date | None:
    if value is not None and value > date.today():
        raise ValueError("transaction_date cannot be in the future.")
    return value


class TransactionBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    type: TransactionType = Field(
        description="Income adds to the balance, expense subtracts from it."
    )
    title: str = Field(min_length=1, max_length=100, examples=["Groceries"])
    category_id: int = Field(gt=0, description="Id of an existing category.")
    # Decimal, not float: float can't store 0.10 exactly, so totals drift.
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2, examples=["25.50"])
    # default_factory runs on every request. A plain default=date.today()
    # would run once, when the server starts, and stay stuck on that day.
    transaction_date: date = Field(
        default_factory=date.today, description="Defaults to today."
    )
    note: str | None = Field(default=None, max_length=300)

    @field_validator("transaction_date")
    @classmethod
    def check_not_in_future(cls, value: date) -> date:
        return _not_in_future(value)


class TransactionCreate(TransactionBase):
    pass


class TransactionUpdate(BaseModel):
    """Every field is optional: only the fields the client sends are changed."""

    model_config = ConfigDict(str_strip_whitespace=True)

    type: TransactionType | None = None
    title: str | None = Field(default=None, min_length=1, max_length=100)
    category_id: int | None = Field(default=None, gt=0)
    amount: Decimal | None = Field(default=None, gt=0, max_digits=12, decimal_places=2)
    transaction_date: date | None = None
    note: str | None = Field(default=None, max_length=300)

    # Leaving a field out means "keep it". Sending null for a required field
    # would break the record, so it is rejected (422). note may be null.
    @field_validator("type", "title", "category_id", "amount", "transaction_date")
    @classmethod
    def reject_null(cls, value):
        if value is None:
            raise ValueError("Cannot be null. Leave the field out to keep it.")
        return value

    @field_validator("transaction_date")
    @classmethod
    def check_not_in_future(cls, value: date | None) -> date | None:
        return _not_in_future(value)


class TransactionResponse(TransactionBase):
    id: int


class BalanceResponse(BaseModel):
    total_income: Decimal
    total_expense: Decimal
    balance: Decimal
