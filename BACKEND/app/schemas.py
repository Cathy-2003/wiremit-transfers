from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class TransferCreate(BaseModel):
    # Reject unknown fields instead of silently ignoring them
    model_config = ConfigDict(extra="forbid")

    customerId: int = Field(gt=0)
    recipientId: int = Field(gt=0)
    # Decimal, never float. The 10-1000 range is checked in the endpoint
    # so the error message can be clear.
    amount: Decimal


class TransferOut(BaseModel):
    id: int
    customerId: int
    recipientId: int
    amount: Decimal
    fee: Decimal
    total: Decimal
    status: str
    createdAt: datetime


from typing import Optional


class CustomerOut(BaseModel):
    id: int
    fullName: str


class RecipientOut(BaseModel):
    id: int
    fullName: str
    phone: Optional[str] = None


class SummaryOut(BaseModel):
    totalTransferred: Decimal
    totalFees: Decimal
    transferCount: int    