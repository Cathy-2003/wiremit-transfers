from typing import Optional

from fastapi import APIRouter, Depends, HTTPException

from app.db import get_connection
from app.schemas import CustomerOut, RecipientOut, SummaryOut, TransferOut
from app.utils import to_transfer

VALID_STATUSES = {"PENDING", "PAID", "FAILED", "CANCELLED"}

router = APIRouter(prefix="/customers", tags=["Customers"])


def require_customer(conn, customer_id: int):
    row = conn.execute(
        "SELECT 1 FROM customers WHERE id = %s", (customer_id,)
    ).fetchone()
    if row is None:
        raise HTTPException(404, f"customer {customer_id} not found")


@router.get("", response_model=list[CustomerOut])
def list_customers(conn=Depends(get_connection)):
    rows = conn.execute(
        "SELECT id, full_name FROM customers ORDER BY id"
    ).fetchall()
    return [{"id": r["id"], "fullName": r["full_name"]} for r in rows]


@router.get("/{customer_id}/recipients", response_model=list[RecipientOut])
def list_recipients(customer_id: int, conn=Depends(get_connection)):
    require_customer(conn, customer_id)
    rows = conn.execute(
        "SELECT id, full_name, phone FROM recipients "
        "WHERE customer_id = %s ORDER BY full_name",
        (customer_id,),
    ).fetchall()
    return [
        {"id": r["id"], "fullName": r["full_name"], "phone": r["phone"]}
        for r in rows
    ]


@router.get("/{customer_id}/summary", response_model=SummaryOut)
def monthly_summary(customer_id: int, conn=Depends(get_connection)):
    """Totals for the current month. Same rule as SQL query (b):
    only PAID and PENDING transfers count."""
    require_customer(conn, customer_id)
    row = conn.execute(
        """
        SELECT COALESCE(SUM(amount), 0) AS total_amount,
               COALESCE(SUM(fee), 0)    AS total_fees,
               COUNT(*)                 AS n
        FROM transfers
        WHERE customer_id = %s
          AND status IN ('PAID', 'PENDING')
          AND created_at >= date_trunc('month', now())
          AND created_at <  date_trunc('month', now()) + interval '1 month'
        """,
        (customer_id,),
    ).fetchone()
    return {
        "totalTransferred": row["total_amount"],
        "totalFees": row["total_fees"],
        "transferCount": row["n"],
    }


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

    require_customer(conn, customer_id)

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