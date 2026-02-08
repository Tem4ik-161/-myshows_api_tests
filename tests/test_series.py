from http import HTTPStatus

import allure
import pytest
import requests
from jsonschema import validate
from config.api_config import BASE_URL
from fixtures.api_fixtures import api_session
from helpers.file_helpers import load_yaml

@allure.suite("Тесты на эндпоинт /series")
class TestSeries:
    @pytest.mark.parametrize(
        "load_series_data",
         [
             "series_zero_entries.sql",
             "series_one_entry.sql",
             "series_three_entires.sql"
         ],
         indirect=True,
    )
    @allure.title("Запрос на получение списка сериалов")
    def test_series_get(self, load_series_data, api_session):

        expected_count = load_series_data
        print(f"Загрузили в базу строк = {expected_count}")
        with allure.step("Запрос списка сериалов"):
            response = api_session.get(
                BASE_URL + "/series?sort=id_asc&page=0")
        with allure.step("Проверка кода ответа"):
            assert response.status_code == HTTPStatus.OK

        """Проверка json схемы"""
        body = response.json()
        schema = load_yaml("series_get.yml")
        with allure.step("проверка схемы ответа"):
            validate(body, schema)

        print(f"{len(body)} - строк в GET ответе")
        with allure.step("Проверка количества строк ответа и БД"):
            assert len(body) == expected_count

    @pytest.mark.parametrize(
        "params, value",
        [
            ("name", "Во все тяжкие 2-й сезон"),
            ("photo", "https://example.com/new_photo.jpg"),
            ("rating", 10),
            ("status", "watched"),
            ("review", "Топ за свои деньги")
        ],
        ids=["name", "photo", "rating", "status", "review"]
    )
    @allure.title("Запрос на изменение поля в ручке PUT, с учетом обязательных полей")
    def test_series_put_changing_fields(self, id_series, params, value, api_session):

        sql_values = {
            "name": "Во все тяжкие",
            "photo": "https://avatars.mds.yandex.net/get-kinopoisk-image/1900788/fb35416f-3b0d-4b96-bc65-cf6923f9e329/300x450",
            "rating": 9,
            "status": "watched",
            "review": "Мне понравился"
        }

        payload = sql_values.copy()
        payload["id"] = id_series
        payload[params] = value
        with allure.step("Запрос на изменение"):
            response = api_session.put(
                BASE_URL + "/series/" + str(id_series),
                json=payload
            )
        with allure.step("Проверка кода ответа"):
            assert response.status_code == HTTPStatus.OK
        body = response.json()
        schema = load_yaml("series_put.yml")
        with allure.step("Проверка схемы ответа"):
            validate(body, schema)