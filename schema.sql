-- PostgreSQL schema for the Wiremit transfer service.
-- Run this file before seed.sql (for example, with psql -f schema.sql).

CREATE TABLE customers (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    full_name TEXT NOT NULL CHECK (length(trim(full_name)) > 0),
    email TEXT NOT NULL UNIQUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE recipients (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id BIGINT NOT NULL REFERENCES customers(id) ON DELETE RESTRICT,
    full_name TEXT NOT NULL CHECK (length(trim(full_name)) > 0),
    account_reference TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    -- Required as the target of transfers' composite foreign key below.
    CONSTRAINT recipients_id_customer_id_unique UNIQUE (id, customer_id)
);

CREATE TABLE transfers (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id BIGINT NOT NULL REFERENCES customers(id) ON DELETE RESTRICT,
    recipient_id BIGINT NOT NULL,
    amount NUMERIC(12, 2) NOT NULL CHECK (amount BETWEEN 10.00 AND 1000.00),
    fee NUMERIC(12, 2) NOT NULL CHECK (fee >= 2.00),
    total NUMERIC(12, 2) NOT NULL CHECK (total = amount + fee),
    status TEXT NOT NULL DEFAULT 'PENDING'
        CHECK (status IN ('PENDING', 'PAID', 'FAILED', 'CANCELLED')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    -- Prevents a transfer from naming another customer's recipient.
    CONSTRAINT transfers_recipient_belongs_to_customer_fk
        FOREIGN KEY (recipient_id, customer_id)
        REFERENCES recipients (id, customer_id)
        ON DELETE RESTRICT
);

CREATE INDEX transfers_status_created_at_idx ON transfers (status, created_at);
CREATE INDEX transfers_customer_created_at_idx ON transfers (customer_id, created_at DESC);
