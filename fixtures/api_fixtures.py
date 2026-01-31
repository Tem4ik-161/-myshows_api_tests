import pytest
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
import pathlib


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
def load_series_data(db_connection):
    """Фикстура для загрузки тестовых данных сериалов"""

    current_dir = pathlib.Path(__file__).parent.parent
    sql_file_path = current_dir / "tests" / "data" / "series_202601311552.sql"

    with open(sql_file_path, 'r', encoding='utf-8') as f:
        sql_content = f.read()

    with db_connection.cursor() as cursor:
        cursor.execute(sql_content)
    yield

    with db_connection.cursor() as cursor:
        cursor.execute("DELETE FROM public.series;")