import sqlite3
from typing import Any

def create_table(cursor, table_name: str, **columns):
    if not columns:
        raise ValueError("At least one columns to create a table!!")

    if not table_name.isalnum():
        raise ValueError("table name should be alpha num !!")

    columns_joined = ", ".join(f"{col} {dtype}" for col, dtype in columns.items())

    cursor.execute(f"""
CREATE TABLE IF NOT EXISTS {table_name} ({columns_joined});
        """)


def insert(cursor, table_name, **params):
    pass


def fetch_data(cursor, table_name, **params):
    pass


def transaction(connection):
    pass

if __name__ == "__main__":
    pass
