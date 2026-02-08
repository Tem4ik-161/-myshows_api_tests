import json
import time
from http import HTTPStatus

import allure
from requests import Session


class ApiSession:
    def __init__(self, session: Session):
        self.session = session

    def _send(self, method: str, url: str, **kwargs):
        timestamp = time.time() + 5
        response = None

        while time.time() < timestamp:
            response = self.session.request(method=method, url=url, **kwargs)


            if response.request.body:
                try:
                    if isinstance(response.request.body, bytes):
                        body_str = response.request.body.decode('utf-8')
                    else:
                        body_str = str(response.request.body)

                    parsed_body = json.loads(body_str)
                    request_body = json.dumps(parsed_body, indent=4, ensure_ascii=False)
                except (json.JSONDecodeError, UnicodeDecodeError):
                    if isinstance(response.request.body, bytes):
                        request_body = response.request.body.decode('utf-8', errors='ignore')
                    else:
                        request_body = str(response.request.body)
            else:
                request_body = "None"


            if response.text:
                try:
                    parsed_response = response.json()
                    response_body = json.dumps(parsed_response, indent=4, ensure_ascii=False)
                except (json.JSONDecodeError, ValueError):
                    response_body = response.text
            else:
                response_body = "Empty"

            allure.attach(
                body=f"Request:\n"
                     f"URL: {response.request.url}\n"
                     f"Method: {response.request.method}\n"
                     f"Headers: {json.dumps(dict(response.request.headers), indent=4, ensure_ascii=False)}\n"
                     f"Body:\n{request_body}\n\n"
                     f"Response: \n"
                     f"Status code: {response.status_code}\n"
                     f"Headers: {json.dumps(dict(response.headers), indent=4, ensure_ascii=False)}\n"
                     f"Body:\n{response_body}\n",
                name="Детальная информация о запросе и ответе",
                attachment_type=allure.attachment_type.TEXT,
            )

            break

        return response

    @allure.step("GET-запрос к адресу {url}")
    def get(self, url: str, params: dict | None = None):
        return self._send("GET", url=url, params=params)

    @allure.step("POST-запрос к адресу {url}")
    def post(self, url: str, params: dict | None = None, json: dict | None = None):
        return self._send("POST", url=url, params=params, json=json)

    @allure.step("PATCH-запрос к адресу {url}")
    def patch(self, url: str, params: dict | None = None, json: dict | None = None):
        return self._send("PATCH", url=url, params=params, json=json)

    @allure.step("PUT-запрос к адресу {url}")
    def put(self, url: str, params: dict | None = None, json: dict | None = None):
        return self._send("PUT", url=url, params=params, json=json)