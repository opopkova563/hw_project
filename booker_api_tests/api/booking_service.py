from pydantic import TypeAdapter

from api.booking_client import BookingClient
from data.booking_data import HTTP_200_OK, HTTP_201_CREATED
from models.booking_models import AuthToken, Booking, BookingId, CreatedBooking


class BookingService:
    def __init__(self, http_client: BookingClient):
        self.http_client = http_client

    @staticmethod
    def token_header(token: str) -> dict:
        return {"Cookie": f"token={token}"}

    def ping(self, expected_code: int = HTTP_201_CREATED):
        return self.http_client.get("ping", code=expected_code)

    def create_token(self, username: str, password: str, expected_code: int = HTTP_200_OK):
        return self.http_client.post(
            "auth", body={"username": username, "password": password}, code=expected_code
        )

    def get_valid_token(self, username: str, password: str) -> str:
        response = self.create_token(username, password)
        return AuthToken.model_validate(response).token

    def get_list_bookings(self, params: dict | None = None) -> list[BookingId]:
        response = self.http_client.get("booking", params=params)
        return TypeAdapter(list[BookingId]).validate_python(response)

    def get_single_booking(self, booking_id, expected_code: int = HTTP_200_OK) -> Booking:
        response = self.http_client.get(f"booking/{booking_id}", code=expected_code)
        if expected_code == HTTP_200_OK:
            return Booking.model_validate(response)
        return response

    def post_create_booking(self, new_booking, expected_code: int = HTTP_200_OK) -> CreatedBooking:
        response = self.http_client.post("booking", body=new_booking, code=expected_code)
        if expected_code == HTTP_200_OK:
            return CreatedBooking.model_validate(response)
        return response

    def put_update_booking(self, booking_id, update_data, headers: dict | None = None,
                           expected_code: int = HTTP_200_OK) -> Booking:
        response = self.http_client.put(f"booking/{booking_id}", body=update_data,
                                        headers=headers, code=expected_code)
        if expected_code == HTTP_200_OK:
            return Booking.model_validate(response)
        return response

    def patch_update_booking(self, booking_id, update_data, headers: dict | None = None,
                             expected_code: int = HTTP_200_OK) -> Booking:
        response = self.http_client.patch(f"booking/{booking_id}", body=update_data,
                                          headers=headers, code=expected_code)
        if expected_code == HTTP_200_OK:
            return Booking.model_validate(response)
        return response

    def delete_booking(self, booking_id, headers: dict | None = None,
                       expected_code: int = HTTP_201_CREATED):
        return self.http_client.delete(f"booking/{booking_id}", headers=headers,
                                       code=expected_code)