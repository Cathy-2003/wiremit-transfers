-- Wiremit transfers service: database schema (PostgreSQL)

CREATE TABLE customers (
    id          SERIAL PRIMARY KEY,
    full_name   VARCHAR(100) NOT NULL,
    email       VARCHAR(255) NOT NULL UNIQUE,
    created_at  TIMESTAMPTZ  NOT NULL DEFAULT now()
);

CREATE TABLE recipients (
    id          SERIAL PRIMARY KEY,
    customer_id INTEGER      NOT NULL REFERENCES customers(id),
    full_name   VARCHAR(100) NOT NULL,
    phone       VARCHAR(20),
    created_at  TIMESTAMPTZ  NOT NULL DEFAULT now(),
    -- Lets transfers reference (recipient, customer) together (see below)
    UNIQUE (id, customer_id)
);

CREATE TABLE transfers (
    id           SERIAL PRIMARY KEY,
    customer_id  INTEGER       NOT NULL REFERENCES customers(id),
    recipient_id INTEGER       NOT NULL,
    amount       NUMERIC(12,2) NOT NULL,
    fee          NUMERIC(12,2) NOT NULL,
    total        NUMERIC(12,2) NOT NULL,
    status       VARCHAR(10)   NOT NULL DEFAULT 'PENDING',
    created_at   TIMESTAMPTZ   NOT NULL DEFAULT now(),

    -- The recipient must belong to the SAME customer who sends the transfer
    FOREIGN KEY (recipient_id, customer_id)
        REFERENCES recipients (id, customer_id),

    CONSTRAINT chk_status CHECK (status IN ('PENDING', 'PAID', 'FAILED', 'CANCELLED')),
    CONSTRAINT chk_amount_range CHECK (amount BETWEEN 10.00 AND 1000.00),
    CONSTRAINT chk_fee_minimum CHECK (fee >= 2.00),
    CONSTRAINT chk_total CHECK (total = amount + fee)
);

CREATE INDEX idx_recipients_customer ON recipients (customer_id);
CREATE INDEX idx_transfers_customer_created ON transfers (customer_id, created_at DESC);
CREATE INDEX idx_transfers_pending ON transfers (created_at) WHERE status = 'PENDING';