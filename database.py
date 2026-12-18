import sqlite3
from pathlib import Path

import pandas as pd

DB_PATH = Path(__file__).with_name("finance.db")
SCHEMA_PATH = Path(__file__).with_name("schema.sql")

def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    schema = SCHEMA_PATH.read_text(encoding="utf-8")
    with connect() as conn:
        conn.executescript(schema)


def get_categories(kind=None):
    query = "SELECT id, name, kind FROM categories"
    params = ()
    if kind:
        query += " WHERE kind = ?"
        params = (kind,)
    query += " ORDER BY name"
    with connect() as conn:
        return [dict(row) for row in conn.execute(query, params).fetchall()]


def add_category(name, kind):
    name = name.strip()
    if not name:
        raise ValueError("Category name cannot be empty.")
    with connect() as conn:
        conn.execute("INSERT INTO categories (name, kind) VALUES (?, ?)", (name, kind))


def add_transaction(date, amount, kind, categoryId, description=""):
    if amount <= 0:
        raise ValueError("Amount must be more than zero.")
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO transactions (date, amount, kind, category_id, description)
            VALUES (?, ?, ?, ?, ?)
            """,
            (str(date), float(amount), kind, categoryId, description.strip()),
        )


def delete_transaction(transactionId):
    with connect() as conn:
        conn.execute("DELETE FROM transactions WHERE id = ?", (transactionId,))


def get_transactions():
    with connect() as conn:
        df = pd.read_sql_query(
            """
            SELECT t.id, t.date, t.amount, t.kind, c.name AS category, t.description
            FROM transactions t
            JOIN categories c ON c.id = t.category_id
            ORDER BY t.date DESC, t.id DESC
            """,
            conn,
        )
    df["date"] = pd.to_datetime(df["date"])
    return df