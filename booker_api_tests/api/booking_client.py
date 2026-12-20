import os
from typing import Any

import allure
import requests
from dotenv import find_dotenv, load_dotenv

from data.booking_data import HTTP_200_OK, HTTP_201_CREATED

load_dotenv(find_dotenv(".env"))
BOOKING_BASE_URL = os.getenv("BOOKING_BASE_URL", "https://restful-booker.herokuapp.com")


class BookingClient:
    def __init__(self, url: str = BOOKING_BASE_URL) -> None:
        self.url = url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update(
            {"Accept": "application/json", "Content-Type": "application/json"}
        )

    def request(self, method: str, path: str, headers: dict | None = None,
                body: dict | None = None, code: int = HTTP_200_OK,
                params: dict | None = None) -> Any:
        with allure.step(f"{method} /{path}"):
            response = self.session.request(
                method=method, url=f"{self.url}/{path}", params=params,
                headers=headers, json=body)
            allure.attach(f"{method} {response.url}\nbody: {body}", name="request",
                          attachment_type=allure.attachment_type.TEXT)
            allure.attach(f"{response.status_code}\n{response.text}", name="response",
                          attachment_type=allure.attachment_type.TEXT)
            with allure.step(f"Проверить, что статус ответа {code}"):
                assert response.status_code == code, (
                    f"Статус ответа должен быть {code}, полученный {response.status_code}"
                )

        if not response.content:
            return None
        try:
            return response.json()
        except ValueError:
            return response.text

    def get(self, path: str, code: int = HTTP_200_OK, params: dict | None = None,
            headers: dict | None = None) -> Any:
        return self.request("GET", path, headers=headers, code=code, params=params)

    def post(self, path: str, headers: dict | None = None, body: dict | None = None,
             code: int = HTTP_200_OK) -> Any:
        return self.request("POST", path, headers=headers, body=body, code=code)

    def put(self, path: str, headers: dict | None = None, body: dict | None = None,
            code: int = HTTP_200_OK) -> Any:
        return self.request("PUT", path, headers=headers, body=body, code=code)

    def patch(self, path: str, headers: dict | None = None, body: dict | None = None,
              code: int = HTTP_200_OK) -> Any:
        return self.request("PATCH", path, headers=headers, body=body, code=code)

    def delete(self, path: str, headers: dict | None = None,
               code: int = HTTP_201_CREATED) -> Any:
        return self.request("DELETE", path, headers=headers, code=code)