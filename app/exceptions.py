class AppError(Exception):
    """Base class for application-specific exceptions.

    These are plain Python errors: they know nothing about HTTP.
    main.py decides which status code each one becomes.
    """

    default_message: str = "Something went wrong."

    def __init__(self, message: str | None = None) -> None:
        self.message = message or self.default_message
        super().__init__(self.message)


class CategoryAlreadyExistsException(AppError):
    """Raised when attempting to create a category that already exists."""

    default_message = "A category with this name already exists."


class InvalidCategoryError(AppError):
    """Raised when a transaction points to a category that does not exist."""

    default_message = "Category does not exist."


class TransactionNotFoundError(AppError):
    """Raised when a transaction id does not exist or was soft-deleted."""

    default_message = "Transaction not found."


class InvalidDateRangeError(AppError):
    """Raised when date_from is after date_to."""

    default_message = "date_from must be on or before date_to."
