class AppError(Exception):
	"""Base class for application-specific exceptions."""

	def __init__(self, message: str = "") -> None:
		self.message = message


class CategoryAlreadyExistsException(AppError):
	"""Raised when attempting to create a category that already exists."""
