from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.exceptions import (
    AppError,
    CategoryAlreadyExistsException,
    InvalidCategoryError,
    InvalidDateRangeError,
    TransactionNotFoundError,
)
from app.routers.category_router import router as category_router
from app.routers.transaction_router import router as transaction_router

app = FastAPI(
    title="spendly-api",
    description="This is a simple FastAPI application.",
    version="1.0.0",
)

app.include_router(category_router)
app.include_router(transaction_router)


# The services raise plain Python errors. This table is the one place
# that turns each of them into an HTTP status code.
ERROR_STATUS_CODES: dict[type[AppError], int] = {
    CategoryAlreadyExistsException: 409,
    InvalidCategoryError: 422,
    InvalidDateRangeError: 400,
    TransactionNotFoundError: 404,
}


# One handler for the whole AppError family: FastAPI also sends every
# subclass here. An AppError missing from the table falls back to 400.
@app.exception_handler(AppError)
async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
    status_code = ERROR_STATUS_CODES.get(type(exc), 400)
    return JSONResponse(status_code=status_code, content={"detail": exc.message})
