from datetime import timedelta

from faker import Faker

HTTP_200_OK = 200
HTTP_201_CREATED = 201
HTTP_400_BAD_REQUEST = 400
HTTP_403_FORBIDDEN = 403
HTTP_404_NOT_FOUND = 404
HTTP_500_SERVER_ERROR = 500

fake = Faker()

ADDITIONAL_NEEDS = [
    "Breakfast",
    "Late checkout",
    "Extra pillows",
    "Airport transfer",
    "Sea view",
]


def _random_booking_dates() -> dict:
    checkin = fake.date_between(start_date="-1y", end_date="today")
    checkout = checkin + timedelta(days=fake.random_int(min=1, max=30))
    return {
        "checkin": checkin.isoformat(),
        "checkout": checkout.isoformat(),
    }


def generate_booking() -> dict:
    """Сгенерировать случайные валидные данные бронирования с помощью Faker."""
    return {
        "firstname": fake.first_name(),
        "lastname": fake.last_name(),
        "totalprice": fake.random_int(min=1, max=100000),
        "depositpaid": fake.boolean(),
        "bookingdates": _random_booking_dates(),
        "additionalneeds": fake.random_element(ADDITIONAL_NEEDS),
    }


BASIC_AUTH_HEADER = {"Authorization": "Basic YWRtaW46cGFzc3dvcmQxMjM="}
