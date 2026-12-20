import os

import pytest
from dotenv import find_dotenv, load_dotenv

from api.booking_client import BookingClient
from api.booking_service import BookingService
from data.booking_data import generate_booking

load_dotenv(find_dotenv(".env"))


def get_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise pytest.UsageError(f"Переменная {name} не задана. Добавьте её в файл .env")
    return value


@pytest.fixture(scope="session")
def base_url() -> str:
    return get_env("BOOKING_BASE_URL")


@pytest.fixture(scope="session")
def credentials() -> dict:
    return {
        "username": get_env("BOOKING_USERNAME"),
        "password": get_env("BOOKING_PASSWORD"),
    }


@pytest.fixture(scope="session")
def booking_service(base_url) -> BookingService:
    return BookingService(BookingClient(base_url))


@pytest.fixture(scope="session")
def token(booking_service, credentials) -> str:
    return booking_service.get_valid_token(credentials["username"], credentials["password"])


@pytest.fixture
def auth_headers(booking_service, token) -> dict:
    return booking_service.token_header(token)


@pytest.fixture
def booking_data() -> dict:
    return generate_booking()


@pytest.fixture
def created_booking(booking_service, booking_data, auth_headers):
    created = booking_service.post_create_booking(booking_data)
    yield created
    try:
        booking_service.delete_booking(created.bookingid, headers=auth_headers)
    except AssertionError:
        pass  # тест мог удалить бронирование сам