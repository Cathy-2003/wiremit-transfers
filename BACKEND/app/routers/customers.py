from typing import Optional

from fastapi import APIRouter, Depends, HTTPException

from app.db import get_connection
from app.schemas import TransferOut
from app.utils import to_transfer

VALID_STATUSES = {"PENDING", "PAID", "FAILED", "CANCELLED"}

router = APIRouter(prefix="/customers", tags=["Customers"])


@router.get("/{customer_id}/transfers", response_model=list[TransferOut])
def list_customer_transfers(
    customer_id: int,
    status: Optional[str] = None,
    conn=Depends(get_connection),
):
    if status is not None:
        status = status.upper()
        if status not in VALID_STATUSES:
            raise HTTPException(
                400, "status must be one of PENDING, PAID, FAILED, CANCELLED"
            )

    customer = conn.execute(
        "SELECT 1 FROM customers WHERE id = %s", (customer_id,)
    ).fetchone()
    if customer is None:
        raise HTTPException(404, f"customer {customer_id} not found")

    if status is None:
        rows = conn.execute(
            "SELECT * FROM transfers WHERE customer_id = %s "
            "ORDER BY created_at DESC, id DESC",
            (customer_id,),
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM transfers WHERE customer_id = %s AND status = %s "
            "ORDER BY created_at DESC, id DESC",
            (customer_id, status),
        ).fetchall()
    return [to_transfer(r) for r in rows]