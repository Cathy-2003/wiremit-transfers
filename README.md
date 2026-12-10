# Wiremit Transfers Service

My take-home practical for the Graduate Trainee (Engineering) role. It's a small service for sending USD to saved recipients. The fee is 3% of the amount with a minimum of 2.00, the customer pays amount plus fee, and amounts have to be between 10 and 1,000.

It has a PostgreSQL database, a FastAPI backend, and a simple web page (installable as a PWA) where you can create, view and cancel transfers.

## Where I focused

Backend and data. That's where most of the marks are, so I spent my time on the schema, the API validation and tests that run against a real PostgreSQL database. The web page is a thin layer on top of the API.

## How to run it

You need Docker Desktop. Run everything from the project root.

Step 1. Copy the example settings file:

    cp .env.example .env

On PowerShell use `Copy-Item .env.example .env`. Then open `.env` and set `POSTGRES_PASSWORD=test`. The app works with any password, but the tests expect `test` unless you set `TEST_DATABASE_URL`.

Step 2. Start the database and the API:

    docker compose up --build

The database loads `DATABASE/schema.sql` and `DATABASE/seed.sql` on first start. The API runs on http://localhost:8000 and the docs are at http://localhost:8000/docs.

Step 3. Check it works. `curl http://localhost:8000/health` should return `{"status":"ok"}`. On PowerShell use `Invoke-RestMethod http://localhost:8000/health`.

Step 4. Start the web page (needs Node 20.19 or newer). In a second terminal:

    cd FRONTEND
    npm install
    npm run dev

Open http://localhost:5173, pick a demo customer from the dropdown, and you can see the monthly summary, create a transfer and cancel pending ones.

To go back to the sample data, run `docker compose down -v` and then `docker compose up --build` again.

## Running the tests

The API tests use their own database called `wiremit_test`. Before every test it gets rebuilt from `schema.sql` and `seed.sql`, so the tests don't affect each other or the main data.

With `docker compose up` running, create the test database once. `down -v` deletes it, so you'll need to do this again after a reset:

    docker compose exec db psql -U postgres -c "CREATE DATABASE wiremit_test;"

Then:

    cd BACKEND
    python -m venv .venv
    .\.venv\Scripts\Activate.ps1
    pip install -r requirements-dev.txt
    pytest -v

On macOS or Linux, activate with `source .venv/bin/activate`. The tests connect to `postgresql://postgres:test@localhost:5433/wiremit_test` by default. The test setup refuses to run on a database without "test" in its name, because it drops all the tables.

GitHub Actions runs the same tests on every push.

## SQL queries

The three queries for Task 1 are in `queries.sql`. To run them in PowerShell:

    Get-Content queries.sql | docker compose exec -T db psql -U postgres -d wiremit

On macOS or Linux: `docker compose exec -T db psql -U postgres -d wiremit < queries.sql`

## API

- `GET /health` returns `{"status": "ok"}`, or 503 if the database can't be reached.
- `POST /transfers` takes `customerId`, `recipientId` and `amount`. It returns 201 with the saved PENDING transfer, or 400 with a message if the input is invalid.
- `GET /transfers/{id}` returns one transfer, or 404.
- `PATCH /transfers/{id}/cancel` cancels a PENDING transfer. It returns 409 if the transfer isn't PENDING and 404 if it doesn't exist.
- `GET /customers/{id}/transfers` lists a customer's transfers, newest first, with an optional `?status=` filter. An invalid status gives 400 and an unknown customer gives 404.

I also added three small endpoints for the web page: `GET /customers`, `GET /customers/{id}/recipients` and `GET /customers/{id}/summary`.

Money values come back as strings like "103.00" so clients don't get float rounding problems.

## The fee function

The original function had these problems:

- `0.3` is 30%, not 3%.
- `fee == 2` compares instead of assigning, so the minimum fee never applied.
- `round(fee)` rounds to whole dollars.
- Floats aren't exact enough for money.
- There was no input validation.

I rewrote it with `Decimal`, a 0.03 rate, `max(fee, 2.00)` for the minimum, and half-up rounding to the cent. It rejects text, zero, negatives and NaN. The five cases from the brief are unit tests, plus a few edge cases around 66.67 and rounding. The API uses this same function.

## Assumptions

- 10 and 1,000 are both allowed.
- The recipient gets the full amount, and the customer pays amount plus fee.
- Amounts can have at most 2 decimal places. PostgreSQL would quietly round anything more, so the API rejects it.
- The monthly summary and query (b) only count PAID and PENDING transfers, because FAILED and CANCELLED ones never moved money.
- The database checks the amount range, the minimum fee, total = amount + fee and that the recipient belongs to the customer. The 3% formula is checked in the application and by the unit tests.
- Invalid request bodies return 400. FastAPI's default is 422, but the brief asks for 400.
- An unknown customer or recipient inside a POST /transfers body is a 400. An unknown customer in a URL is a 404.
- IDs can have gaps because a failed insert still uses up a number.
- The database runs in UTC, so "this month" means the UTC month.
- There's no login. The dropdown on the web page just picks whose data to show.
- The summary is "total transferred this month", not an account balance. A real balance would need a wallet and ledger, which the brief doesn't include.

## Decisions I'm happy with

- A composite foreign key on transfers (recipient_id, customer_id), so a customer can't send money to someone else's recipient even if the API has a bug.
- Cancel is a single UPDATE with `WHERE status = 'PENDING'`, so two cancel requests at the same time can't both succeed.
- All SQL uses parameters, never string building.
- The tests use a real PostgreSQL database, because the constraints and the cancel behaviour are database features that a mock wouldn't test.
- The PWA only caches the app files. API calls are never cached, so you can't create a transfer offline.

## What isn't finished

- The web page isn't in Docker Compose yet, so it runs with `npm run dev`.
- The web page has no automated tests.
- `wiremit_test` has to be created by hand after a `down -v`.

## What I'd do next

- Put the frontend in Docker Compose and create `wiremit_test` automatically.
- Add authentication so customers only see their own transfers.
- Add idempotency keys to POST /transfers so a retry can't create a duplicate.
- Pagination on the transfer list.
- Database migrations instead of one schema file.
- Set the database time zone to Africa/Harare.
- UUIDs instead of serial IDs.
- Frontend tests.