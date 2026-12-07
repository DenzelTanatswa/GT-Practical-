"""HTTP endpoints for the Wiremit transfers service."""

from decimal import Decimal
from enum import Enum

from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from app import database
from app.fees import calculate_fee

app = FastAPI(title="Wiremit Transfers API")


class TransferStatus(str, Enum):
    PENDING = "PENDING"
    PAID = "PAID"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


class TransferRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    customer_id: int = Field(alias="customerId", gt=0)
    recipient_id: int = Field(alias="recipientId", gt=0)
    amount: Decimal = Field(ge=Decimal("10.00"), le=Decimal("1000.00"))


@app.exception_handler(RequestValidationError)
async def validation_error_as_bad_request(_, exc: RequestValidationError):
    messages = "; ".join(
        f"{'.'.join(str(part) for part in error['loc'])}: {error['msg']}"
        for error in exc.errors()
    )
    return JSONResponse(status_code=400, content={"detail": messages})


@app.get("/health")
def health() -> dict:
    try:
        database.ping()
    except Exception:
        raise HTTPException(status_code=503, detail="Database is unavailable") from None
    return {"status": "ok"}


@app.post("/transfers", status_code=201)
def create_transfer(request: TransferRequest) -> dict:
    fee = calculate_fee(request.amount)
    total = request.amount + fee
    try:
        return database.create_transfer(
            request.customer_id,
            request.recipient_id,
            request.amount,
            fee,
            total,
        )
    except database.CustomerNotFound:
        raise HTTPException(status_code=400, detail="Customer does not exist") from None
    except database.RecipientNotOwned:
        raise HTTPException(
            status_code=400,
            detail="Recipient does not belong to this customer",
        ) from None


@app.get("/transfers/{transfer_id}")
def read_transfer(transfer_id: int) -> dict:
    transfer = database.get_transfer(transfer_id)
    if transfer is None:
        raise HTTPException(status_code=404, detail="Transfer not found")
    return transfer


@app.patch("/transfers/{transfer_id}/cancel")
def cancel_transfer(transfer_id: int) -> dict:
    result, transfer = database.cancel_transfer(transfer_id)
    if result == "not_found":
        raise HTTPException(status_code=404, detail="Transfer not found")
    if result == "conflict":
        raise HTTPException(status_code=409, detail="Only PENDING transfers can be cancelled")
    return transfer


@app.get("/customers/{customer_id}/transfers")
def customer_transfers(
    customer_id: int,
    status: TransferStatus | None = None,
) -> list[dict]:
    transfers = database.list_customer_transfers(
        customer_id,
        status.value if status else None,
    )
    if transfers is None:
        raise HTTPException(status_code=404, detail="Customer not found")
    return transfers
