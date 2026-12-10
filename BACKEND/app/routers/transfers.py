from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException

from app.db import get_connection
from app.fees import calculate_fee
from app.schemas import TransferCreate, TransferOut
from app.utils import to_transfer

MIN_AMOUNT = Decimal("10.00")
MAX_AMOUNT = Decimal("1000.00")
CENT = Decimal("0.01")

router = APIRouter(prefix="/transfers", tags=["Transfers"])


@router.post("", response_model=TransferOut, status_code=201)
def create_transfer(body: TransferCreate, conn=Depends(get_connection)):
    amount = body.amount

    # Range first, then decimal places (quantize would fail on huge numbers)
    if not (MIN_AMOUNT <= amount <= MAX_AMOUNT):
        raise HTTPException(400, "amount must be between 10 and 1000")
    if amount != amount.quantize(CENT):
        raise HTTPException(400, "amount must have at most 2 decimal places")

    customer = conn.execute(
        "SELECT 1 FROM customers WHERE id = %s", (body.customerId,)
    ).fetchone()
    if customer is None:
        raise HTTPException(400, f"customer {body.customerId} does not exist")

    recipient = conn.execute(
        "SELECT 1 FROM recipients WHERE id = %s AND customer_id = %s",
        (body.recipientId, body.customerId),
    ).fetchone()
    if recipient is None:
        raise HTTPException(
            400,
            f"recipient {body.recipientId} does not exist "
            f"for customer {body.customerId}",
        )

    fee = calculate_fee(amount)
    total = amount + fee

    row = conn.execute(
        """
        INSERT INTO transfers (customer_id, recipient_id, amount, fee, total, status)
        VALUES (%s, %s, %s, %s, %s, 'PENDING')
        RETURNING *
        """,
        (body.customerId, body.recipientId, amount, fee, total),
    ).fetchone()
    conn.commit()
    return to_transfer(row)


@router.get("/{transfer_id}", response_model=TransferOut)
def get_transfer(transfer_id: int, conn=Depends(get_connection)):
    row = conn.execute(
        "SELECT * FROM transfers WHERE id = %s", (transfer_id,)
    ).fetchone()
    if row is None:
        raise HTTPException(404, f"transfer {transfer_id} not found")
    return to_transfer(row)


@router.patch("/{transfer_id}/cancel", response_model=TransferOut)
def cancel_transfer(transfer_id: int, conn=Depends(get_connection)):
    # The status check is inside the UPDATE, so two simultaneous cancel
    # requests cannot both succeed (no race between "check" and "update").
    row = conn.execute(
        """
        UPDATE transfers SET status = 'CANCELLED'
        WHERE id = %s AND status = 'PENDING'
        RETURNING *
        """,
        (transfer_id,),
    ).fetchone()
    conn.commit()
    if row is not None:
        return to_transfer(row)

    # Nothing updated: either it doesn't exist (404) or it isn't PENDING (409)
    existing = conn.execute(
        "SELECT status FROM transfers WHERE id = %s", (transfer_id,)
    ).fetchone()
    if existing is None:
        raise HTTPException(404, f"transfer {transfer_id} not found")
    raise HTTPException(
        409,
        f"transfer {transfer_id} is {existing['status']}; "
        "only PENDING transfers can be cancelled",
    )