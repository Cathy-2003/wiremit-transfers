from fastapi import APIRouter, Depends

from app.db import get_connection

router = APIRouter(tags=["Health"])


@router.get("/health")
def health(conn=Depends(get_connection)):
    conn.execute("SELECT 1")
    return {"status": "ok"}