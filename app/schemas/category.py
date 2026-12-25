from pydantic import BaseModel, ConfigDict, Field

from .enums import TransactionType


class CategoryBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    name: str = Field(
        ..., min_length=1, max_length=100, description="Name of the category."
    )
    type: TransactionType = Field(
        ..., description="Type of the category, either 'income' or 'expense'."
    )


class CategoryCreate(CategoryBase):
    pass


class CategoryResponse(CategoryBase):
    id: int
