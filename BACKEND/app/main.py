import psycopg
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.routers import customers, health, transfers

app = FastAPI(title="Wiremit Transfers Service")


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request, exc):
    """FastAPI returns 422 by default. The brief asks for 400 with a clear message."""
    messages = []
    for err in exc.errors():
        field = ".".join(str(p) for p in err["loc"] if p != "body")
        messages.append(f"{field}: {err['msg']}" if field else err["msg"])
    return JSONResponse(status_code=400, content={"detail": "; ".join(messages)})


@app.exception_handler(psycopg.OperationalError)
async def database_down_handler(request, exc):
    """Database unreachable: return 503 instead of a crash."""
    return JSONResponse(status_code=503, content={"detail": "Database unavailable"})


app.include_router(health.router)
app.include_router(transfers.router)
app.include_router(customers.router)