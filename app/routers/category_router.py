from fastapi import APIRouter

from app.schemas.category import CategoryCreate, CategoryResponse
from app.services.category_service import add_category as create_category
from app.services.category_service import fetch_categories

router = APIRouter(prefix="/categories", tags=["categories"])


@router.get("", response_model=list[CategoryResponse])
def read_categories():
    return fetch_categories()


@router.post("", status_code=201, response_model=CategoryResponse)
def add_category(category: CategoryCreate):
    return create_category(category)
