import pytest
import psycopg2
import requests
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
import pathlib

from helpers.api_helpers import ApiSession


@pytest.fixture(scope="session")
def db_connection(psycopg=None):
    """Фикстура для подключения к БД"""
    conn = psycopg2.connect(
        host="127.0.0.1",
        port="5432",
        database="my-shows-rating",
        user="postgres",
        password="123456"
    )
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    yield conn
    conn.close()


@pytest.fixture(scope="function")
def load_series_data(db_connection, request):
    """Фикстура для загрузки тестовых данных сериалов"""

    current_dir = pathlib.Path(__file__).parent.parent

    if hasattr(request, "param"):
        param = request.param
    else:
        param = "series_one_entry.sql"

    sql_file_path = current_dir / "tests" / "data" / param

    inserted_rows = 0

    with db_connection.cursor() as cursor:
        cursor.execute("DELETE FROM public.series;")

    if "zero_entries" not in param:
        with open(sql_file_path, 'r', encoding='utf-8') as f:
            sql_content = f.read()

        with db_connection.cursor() as cursor:
            cursor.execute(sql_content)
            inserted_rows = cursor.rowcount

    db_connection.commit()

    yield inserted_rows

    with db_connection.cursor() as cursor:
        cursor.execute("DELETE FROM public.series;")

    db_connection.commit()

@pytest.fixture(scope="class")
def id_series(db_connection):
    """Фикстура для загрузки тестовых данных сериала и возврата ID одной записи."""

    current_dir = pathlib.Path(__file__).parent.parent
    sql_file_path = current_dir / "tests" / "data" / "series_one_entry.sql"

    with open(sql_file_path, 'r', encoding='utf-8') as f:
        sql_content = f.read()

    with db_connection.cursor() as cursor:
        cursor.execute("SELECT MAX(id) as max_id FROM public.series;")
        max_id_before = cursor.fetchone()[0] or 0

    with db_connection.cursor() as cursor:
        cursor.execute(sql_content)

    with db_connection.cursor() as cursor:
        cursor.execute("SELECT MAX(id) as max_id FROM public.series;")
        max_id_after = cursor.fetchone()[0] or 0

    created_id = max_id_after if max_id_after > max_id_before else None

    yield created_id

    if created_id:
        with db_connection.cursor() as cursor:
            cursor.execute("DELETE FROM public.series WHERE id = %s;", (created_id,))
        db_connection.commit()

@pytest.fixture(scope="session")
def api_session():
    session = requests.Session()
    return ApiSession(session)