
import os
from pathlib import Path

import psycopg2
from dotenv import load_dotenv
from psycopg2.extensions import connection


BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")


def get_connection() -> connection:
    """Создаёт подключение к PostgreSQL."""

    db_name = os.getenv("DB_NAME")
    db_user = os.getenv("DB_USER")
    db_password = os.getenv("DB_PASSWORD")

    if not all((db_name, db_user, db_password)):
        raise RuntimeError(
            "Не заданы DB_NAME, DB_USER или DB_PASSWORD в .env"
        )

    return psycopg2.connect(
        dbname=db_name,
        user=db_user,
        password=db_password,
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
    )


def initialize_database() -> None:
    """Создаёт таблицы на основе schema.sql."""

    schema_path = BASE_DIR / "database" / "schema.sql"

    if not schema_path.exists():
        raise FileNotFoundError(
            f"Файл схемы базы данных не найден: {schema_path}"
        )

    schema = schema_path.read_text(encoding="utf-8")

    conn = get_connection()

    try:
        with conn:
            with conn.cursor() as cursor:
                cursor.execute(schema)
    finally:
        conn.close()
