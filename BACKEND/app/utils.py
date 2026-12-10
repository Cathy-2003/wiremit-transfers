def to_transfer(row):
    """Convert a database row (snake_case) to the API shape (camelCase)."""
    return {
        "id": row["id"],
        "customerId": row["customer_id"],
        "recipientId": row["recipient_id"],
        "amount": row["amount"],
        "fee": row["fee"],
        "total": row["total"],
        "status": row["status"],
        "createdAt": row["created_at"],
    }