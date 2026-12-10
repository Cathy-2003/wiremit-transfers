# Wiremit Transfers Service

Graduate Trainee (Engineering) take-home practical. A small service for sending USD to saved recipients, with a 3% fee (minimum USD 2.00) and amounts between USD 10 and USD 1,000.

## Where I focused

Backend and data, with a small web page on top if time allows. Most marks sit in the database and API, so I put my effort into a schema that protects itself, a validated API, and tests that run against a real PostgreSQL database.

## Stack

- PostgreSQL 16
- Python and FastAPI
- psycopg (PostgreSQL driver) with plain parameterised SQL
- pytest

## Project layout

```
BACKEND/
  app/
    main.py          app setup and error handlers
    config.py        reads DATABASE_URL from the environment
    db.py            database connection per request
    fees.py          calculate_fee (Task 2)
    schemas.py       request and response models
    utils.py         row-to-API conversion
    routers/         health.py, transfers.py, customers.py
  tests/             test_fees.py, test_api.py, conftest.py
DATABASE/
  schema.sql         tables, keys and constraints
  seed.sql           sample data
queries.sql          the three SQL queries
```

## Running it locally (current setup)

Docker Compose is coming in Task 4. For now:

1. Start PostgreSQL (host port 5433 avoids clashing with a local install on 5432):
   ```
   docker run --name wiremit-test -e POSTGRES_PASSWORD=test -e POSTGRES_DB=wiremit -p 5433:5432 -d postgres:16
   ```
2. Load the schema and sample data:
   ```
   Get-Content DATABASE/schema.sql | docker exec -i wiremit-test psql -U postgres -d wiremit -v ON_ERROR_STOP=1
   Get-Content DATABASE/seed.sql | docker exec -i wiremit-test psql -U postgres -d wiremit -v ON_ERROR_STOP=1
   ```
3. Run the three SQL queries:
   ```
   Get-Content queries.sql | docker exec -i wiremit-test psql -U postgres -d wiremit
   ```
4. Set up Python and start the API:
   ```
   cd BACKEND
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install pytest fastapi uvicorn "psycopg[binary]" httpx
   uvicorn app.main:app --reload
   ```
5. Open http://localhost:8000/docs to try the endpoints.

The commands above are PowerShell on Windows.

## Running the tests

Create the separate test database once:

```
docker exec -i wiremit-test psql -U postgres -c "CREATE DATABASE wiremit_test;"
```

Then, from `BACKEND` with the virtual environment active:

```
pytest -v
```

The tests use the `wiremit_test` database, never the main one. Before each test it is rebuilt from `schema.sql` and `seed.sql`, so tests cannot affect each other.

## API

| Endpoint | Behaviour |
|---|---|
| `GET /health` | `{"status": "ok"}`, or 503 if the database is unreachable |
| `POST /transfers` | Body: `customerId`, `recipientId`, `amount`. Returns 201 with the saved PENDING transfer, or 400 with a clear message |
| `GET /transfers/{id}` | One transfer, or 404 |
| `PATCH /transfers/{id}/cancel` | Cancels a PENDING transfer. 409 if not PENDING, 404 if missing |
| `GET /customers/{id}/transfers` | Newest first, optional `?status=` filter. 400 for an invalid status, 404 for an unknown customer |

Money values are returned as strings (for example `"103.00"`) to avoid float rounding on the client.

## Task 2: what was wrong with the fee function

| Problem | Fix |
|---|---|
| `amount * 0.3` charged 30% | Rate is `Decimal("0.03")` |
| `fee == 2` compared instead of assigning, so the minimum was never applied | `max(amount * rate, MIN_FEE)` |
| `round(fee)` rounded to whole dollars | Round to 2 decimal places, half-up |
| Floats are inexact for money | `Decimal` throughout |
| No input validation | Rejects text, zero, negatives, NaN and booleans |

All five expected results from the brief are unit tests, plus edge cases around the 66.67 threshold and half-up rounding.

## Assumptions

- Amount limits of 10.00 and 1,000.00 are inclusive.
- The fee is 3% of the amount, minimum 2.00, rounded half-up to the cent. The customer pays amount + fee.
- Amounts must have at most 2 decimal places. The API rejects anything else, because PostgreSQL would silently round it.
- Query (b) counts only PAID and PENDING transfers. FAILED and CANCELLED transfers never moved money.
- The database enforces integrity (amount range, minimum fee, total = amount + fee, recipient ownership). The application enforces the 3% formula, proven by unit tests.
- A recipient must belong to the customer sending the transfer. This is enforced by a composite foreign key and checked in the API first for a clear message.
- Invalid request bodies return 400 (FastAPI's default is 422).
- An unknown customer or recipient in `POST /transfers` is a 400 (bad input). An unknown customer in the list endpoint is a 404 (the resource in the URL does not exist).
- Serial IDs can have gaps, because failed inserts still use up a number.
- The database time zone is UTC by default.
- There is no authentication. The brief does not ask for it.

## Design decisions

- **Composite foreign key** `(recipient_id, customer_id)` on `transfers` stops a customer sending to another customer's recipient, even if the API had a bug.
- **Atomic cancel:** `UPDATE ... WHERE status = 'PENDING'` checks and changes in one statement, so two simultaneous cancels cannot both succeed.
- **Parameterised SQL** everywhere, so SQL injection is not possible.
- **Tests run on real PostgreSQL**, because constraints and the atomic cancel are database behaviour that a mock would not test.

## Status

- Task 1 (Database): done
- Task 2 (Fee calculation): done
- Task 3 (API and tests): done
- Task 4 (Dockerfile, Docker Compose, `.env.example`, CI): in progress
- Web page: not started

## What I would do next

- Authentication, so customers can only see their own transfers.
- Pagination on the transfer list.
- Database migrations instead of one schema file.
- Set the database time zone to Africa/Harare.
- UUIDs instead of serial IDs.
- Idempotency keys on `POST /transfers`, so a retried request cannot create a duplicate transfer.