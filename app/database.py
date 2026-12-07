"""PostgreSQL queries used by the HTTP API."""

import os
from decimal import Decimal

import psycopg
from psycopg.rows import dict_row

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://wiremit:wiremit_dev_only@localhost:5432/wiremit",
)


class CustomerNotFound(Exception):
    pass


class RecipientNotOwned(Exception):
    pass


def _connect():
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)


def ping() -> None:
    with _connect() as connection, connection.cursor() as cursor:
        cursor.execute("SELECT 1")


def create_transfer(
    customer_id: int,
    recipient_id: int,
    amount: Decimal,
    fee: Decimal,
    total: Decimal,
) -> dict:
    with _connect() as connection, connection.cursor() as cursor:
        cursor.execute("SELECT 1 FROM customers WHERE id = %s", (customer_id,))
        if cursor.fetchone() is None:
            raise CustomerNotFound

        cursor.execute(
            "SELECT 1 FROM recipients WHERE id = %s AND customer_id = %s",
            (recipient_id, customer_id),
        )
        if cursor.fetchone() is None:
            raise RecipientNotOwned

        cursor.execute(
            """
            INSERT INTO transfers (customer_id, recipient_id, amount, fee, total, status)
            VALUES (%s, %s, %s, %s, %s, 'PENDING')
            RETURNING id, customer_id, recipient_id, amount, fee, total, status, created_at
            """,
            (customer_id, recipient_id, amount, fee, total),
        )
        return cursor.fetchone()


def get_transfer(transfer_id: int) -> dict | None:
    with _connect() as connection, connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT id, customer_id, recipient_id, amount, fee, total, status, created_at
            FROM transfers WHERE id = %s
            """,
            (transfer_id,),
        )
        return cursor.fetchone()


def cancel_transfer(transfer_id: int) -> tuple[str, dict | None]:
    with _connect() as connection, connection.cursor() as cursor:
        cursor.execute(
            """
            UPDATE transfers
            SET status = 'CANCELLED'
            WHERE id = %s AND status = 'PENDING'
            RETURNING id, customer_id, recipient_id, amount, fee, total, status, created_at
            """,
            (transfer_id,),
        )
        transfer = cursor.fetchone()
        if transfer is not None:
            return "cancelled", transfer

        cursor.execute(
            "SELECT id, status FROM transfers WHERE id = %s", (transfer_id,)
        )
        existing = cursor.fetchone()
        if existing is None:
            return "not_found", None
        return "conflict", existing


def list_customer_transfers(customer_id: int, status: str | None) -> list[dict] | None:
    with _connect() as connection, connection.cursor() as cursor:
        cursor.execute("SELECT 1 FROM customers WHERE id = %s", (customer_id,))
        if cursor.fetchone() is None:
            return None

        if status is None:
            cursor.execute(
                """
                SELECT id, customer_id, recipient_id, amount, fee, total, status, created_at
                FROM transfers WHERE customer_id = %s
                ORDER BY created_at DESC, id DESC
                """,
                (customer_id,),
            )
        else:
            cursor.execute(
                """
                SELECT id, customer_id, recipient_id, amount, fee, total, status, created_at
                FROM transfers WHERE customer_id = %s AND status = %s
                ORDER BY created_at DESC, id DESC
                """,
                (customer_id, status),
            )
        return cursor.fetchall()
