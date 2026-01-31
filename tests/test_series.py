from http import HTTPStatus

import pytest
import requests
from jsonschema import validate
from config.api_config import BASE_URL
from helpers.file_helpers import load_yaml


class TestSeries:
    def test_series_get(self, load_series_data):
        """Запрос на получение списка сериалов"""
        response = requests.get(
            BASE_URL + "/series?sort=id_asc&page=1")
        assert response.status_code == HTTPStatus.OK

        body = response.json()
        schema = load_yaml("series_get.yml")
        validate(body, schema)