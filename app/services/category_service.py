from app.exceptions import CategoryAlreadyExistsException
from app.repositories.category_repository import load_categories, save_categories
from app.schemas.category import CategoryCreate, CategoryResponse


def add_category(category: CategoryCreate) -> CategoryResponse:
    try:
        categories = load_categories()
    except FileNotFoundError:
        categories = []

    if any(item.get("name").lower() == category.name.lower() for item in categories):
        raise CategoryAlreadyExistsException(
            f"Category '{category.name}' already exists."
        )

    category_data = category.model_dump()
    category_data["id"] = max((item.get("id", 0) for item in categories), default=0) + 1

    categories.append(category_data)
    save_categories(categories)
    return CategoryResponse(**category_data)


def fetch_categories() -> list[CategoryResponse]:
    try:
        categories = load_categories()
    except FileNotFoundError:
        return []

    return [CategoryResponse(**category) for category in categories]
