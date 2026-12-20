import pytest

from asserts.booking_asserts import *
from data.booking_data import (
    HTTP_403_FORBIDDEN,
    HTTP_404_NOT_FOUND,
    HTTP_500_SERVER_ERROR,
    fake,
)

pytestmark = pytest.mark.api


@allure.feature("GET Токен")
class TestAuth:
    @allure.title("Токен выдаётся при верных учётных данных")
    def test_create_token_valid(self, booking_service, credentials):
        token = booking_service.get_valid_token(credentials["username"], credentials["password"])
        assert_token_received(token)

    @allure.title("Токен не выдаётся: {username!r} / {password!r}")
    @pytest.mark.parametrize("username,password", [
        ("admin", "wrong_password"),
        ("wrong_user", "password123"),
        ("", ""),
    ])
    def test_create_token_invalid(self, booking_service, username, password):
        response = booking_service.create_token(username, password)
        assert_token_error(response)


@allure.feature("GET Получить список брони")
class TestGetBookingIds:
    @allure.title("Получить весь список бронирования")
    def test_get_all_ids(self, booking_service, created_booking):
        assert_bookings_list_not_empty(booking_service.get_list_bookings())

    @allure.title("Получить список брони по firstname")
    def test_filter_by_firstname(self, booking_service, created_booking):
        bookings = booking_service.get_list_bookings(
            {"firstname": created_booking.booking.firstname})
        assert_booking_id_in_list(bookings, created_booking.bookingid)

    @allure.title("Получить список брони по lastname")
    def test_filter_by_lastname(self, booking_service, created_booking):
        bookings = booking_service.get_list_bookings(
            {"lastname": created_booking.booking.lastname})
        assert_booking_id_in_list(bookings, created_booking.bookingid)

    @allure.title("Пустой список при несуществующем имени")
    def test_filter_nonexistent_name(self, booking_service):
        bookings = booking_service.get_list_bookings({"firstname": fake.name()})
        assert_bookings_list_empty(bookings)


@allure.feature("GET Получить бронь")
class TestGetBooking:
    @allure.title("Получение брони по ID: структура и значения")
    def test_get_booking(self, booking_service, created_booking):
        booking = booking_service.get_single_booking(created_booking.bookingid)
        assert_booking_equals(booking, created_booking.booking)

    @allure.title("Ошибка 404 при несуществующем ID")
    def test_get_nonexistent_booking(self, booking_service):
        response = booking_service.get_single_booking(
            99999999, expected_code=HTTP_404_NOT_FOUND)
        assert_booking_not_found(response)

    @allure.title("Ошибка 404 при некорректном ID {booking_id!r}")
    @pytest.mark.parametrize("booking_id", ["abc", 0])
    def test_get_invalid_id(self, booking_service, booking_id):
        response = booking_service.get_single_booking(
            booking_id, expected_code=HTTP_404_NOT_FOUND)
        assert_booking_not_found(response)


@allure.feature("POST Создать бронь")
class TestCreateBooking:
    @allure.title("Создание брони с валидными данными")
    def test_create_valid(self, booking_service, booking_data, auth_headers):
        created = booking_service.post_create_booking(booking_data)
        assert_booking_created(created, booking_data)
        booking_service.delete_booking(created.bookingid, headers=auth_headers)

    @allure.title("Бронирование с разными данными: {field}={value!r}")
    @pytest.mark.parametrize("field,value", [
        ("totalprice", 0),
        ("totalprice", 99999),
        ("depositpaid", False),
        ("additionalneeds", "Late checkout"),
    ])
    def test_create_with_variants(self, booking_service, booking_data, auth_headers, field, value):
        booking_data[field] = value
        created = booking_service.post_create_booking(booking_data)
        assert_booking_field(created.booking, field, value)
        booking_service.delete_booking(created.bookingid, headers=auth_headers)


    @allure.title("Ошибка при создании брони без обязательного поля {field}")
    @pytest.mark.parametrize("field", ["firstname", "lastname", "bookingdates"])
    def test_create_missing_required_field(self, booking_service, booking_data, field):
        booking_data.pop(field)
        response = booking_service.post_create_booking(booking_data, expected_code=HTTP_500_SERVER_ERROR)
        assert_response_not_empty(response)


@allure.feature("PUT Обновление брони")
class TestUpdateBooking:
    @allure.title("Обновление бронирования")
    def test_put_with_token(self, booking_service, created_booking, booking_data, auth_headers):
        new_firstname = fake.first_name()
        booking_data["firstname"] = new_firstname
        updated = booking_service.put_update_booking(
            created_booking.bookingid, booking_data, headers=auth_headers)
        assert_booking_field(updated, "firstname", new_firstname)
        stored = booking_service.get_single_booking(created_booking.bookingid)
        assert_booking_field(stored, "firstname", new_firstname)

    @allure.title("Ошибка 403 при обновлении брони без авторизации")
    def test_put_without_auth(self, booking_service, created_booking, booking_data):
        response = booking_service.put_update_booking(
            created_booking.bookingid, booking_data, expected_code=HTTP_403_FORBIDDEN)
        assert_forbidden(response)
        stored = booking_service.get_single_booking(created_booking.bookingid)
        assert_booking_unchanged(stored, created_booking.booking)

    @allure.title("Ошибка 403 при обновлении брони с невалидным токеном")
    def test_put_with_invalid_token(self, booking_service, created_booking, booking_data):
        response = booking_service.put_update_booking(
            created_booking.bookingid, booking_data,
            headers=booking_service.token_header("invalid_token"),
            expected_code=HTTP_403_FORBIDDEN)
        assert_forbidden(response)
        stored = booking_service.get_single_booking(created_booking.bookingid)
        assert_booking_unchanged(stored, created_booking.booking)


@allure.feature("PATCH Частичное обновление брони")
class TestPartialUpdate:
    @allure.title("PATCH обновляет только переданные поля")
    def test_patch_with_token(self, booking_service, created_booking, auth_headers):
        changes = {"firstname": fake.first_name(), "lastname": fake.last_name()}
        updated = booking_service.patch_update_booking(
            created_booking.bookingid, changes, headers=auth_headers)
        assert_partial_update(updated, created_booking.booking, changes)

    @allure.title("PATCH без авторизации возвращает 403")
    def test_patch_without_auth(self, booking_service, created_booking):
        new_firstname = fake.first_name()
        booking_service.patch_update_booking(
            created_booking.bookingid, {"firstname": new_firstname},
            expected_code=HTTP_403_FORBIDDEN)
        stored = booking_service.get_single_booking(created_booking.bookingid)
        assert_booking_unchanged(stored, created_booking.booking)


@allure.feature("DELETE Удаление брони")
class TestDeleteBooking:
    @allure.title("Удаление брони")
    def test_delete_with_token(self, booking_service, booking_data, auth_headers):
        created = booking_service.post_create_booking(booking_data)
        delete_response = booking_service.delete_booking(
            created.bookingid, headers=auth_headers)
        assert_booking_deleted(delete_response)
        not_found = booking_service.get_single_booking(
            created.bookingid, expected_code=HTTP_404_NOT_FOUND)
        assert_booking_not_found(not_found)

    @allure.title("Удаление без авторизации возвращает 403")
    def test_delete_without_auth(self, booking_service, created_booking):
        forbidden = booking_service.delete_booking(
            created_booking.bookingid, expected_code=HTTP_403_FORBIDDEN)
        assert_forbidden(forbidden)
        stored = booking_service.get_single_booking(created_booking.bookingid)
        assert_booking_still_exists(stored)
        assert_booking_unchanged(stored, created_booking.booking)