import allure

from models.booking_models import Booking, BookingId, CreatedBooking


@allure.step("Проверить, что токен получен")
def assert_token_received(token: str) -> None:
    assert token, "Токен не получен"


@allure.step("Проверить, что выдалась ошибка 'Bad credentials'")
def assert_token_error(response: dict) -> None:
    assert "token" not in response, f"Token must not be issued, actual response: {response}"
    assert response.get("reason") == "Bad credentials", (
        f"Ошибка должна быть 'Bad credentials', полученная: {response}"
    )


@allure.step("Проверить, что список брони не пуст")
def assert_bookings_list_not_empty(bookings: list[BookingId]) -> None:
    assert bookings, "Список брони не должен быть пуст"


@allure.step("Проверить, что список брони пуст")
def assert_bookings_list_empty(bookings: list[BookingId]) -> None:
    assert bookings == [], f"Список брони пуст, полученный: {bookings}"


@allure.step("Проверить, что бронь с id {booking_id} есть в списке")
def assert_booking_id_in_list(bookings: list[BookingId], booking_id: int) -> None:
    ids = [b.bookingid for b in bookings]
    assert booking_id in ids, f"Бронь с id {booking_id} не найдена в списке {ids}"


@allure.step("Проверить, что данные брони совпадают с ожидаемыми")
def assert_booking_equals(actual: Booking, expected: Booking) -> None:
    assert actual == expected, f"Данные не совпадают.\nОжидается: {expected}\nПолучен: {actual}"


@allure.step("Проверить, что бронь не изменилась после запрещённого запроса")
def assert_booking_unchanged(actual: Booking, expected: Booking) -> None:
    assert actual == expected, (
        f"Бронь изменилась после запрещённого запроса.\n"
        f"Ожидается: {expected}\nПолучен: {actual}"
    )


@allure.step("Проверить, что созданная бронь совпадает с отправленными данными")
def assert_booking_created(created: CreatedBooking, sent_data: dict) -> None:
    assert created.booking == Booking(**sent_data), (
        f"Созданная бронь не совпадает с отправленными данными.\n"
        f"Отправленные: {sent_data}\nПолученные: {created.booking}"
    )


@allure.step("Проверить, что поле брони '{field}' равно {expected!r}")
def assert_booking_field(booking: Booking, field: str, expected) -> None:
    actual = getattr(booking, field)
    assert actual == expected, f"Поле '{field}' должно быть {expected!r}, получено {actual!r}"


@allure.step("Проверить, что обновились только переданные поля, остальные не изменились")
def assert_partial_update(updated: Booking, original: Booking, changed: dict) -> None:
    for field, value in changed.items():
        assert getattr(updated, field) == value, (
            f"Поле '{field}' должно быть {value!r}, получено {getattr(updated, field)!r}"
        )
    unchanged = original.model_dump(exclude=set(changed))
    assert updated.model_dump(exclude=set(changed)) == unchanged, "Другие поля не должны изменяться"


@allure.step("Проверить, что тело ответа не пустое")
def assert_response_not_empty(response) -> None:
    assert response is not None, "Тело ответа не должно быть пустым"


@allure.step("Проверить, что запрос запрещён (403)")
def assert_forbidden(response) -> None:
    assert response is not None, "Тело ответа не должно быть пустым"
    assert "Forbidden" in str(response), f"Запрос должен быть запрещён, получен: {response!r}"


@allure.step("Проверить, что бронь удалена")
def assert_booking_deleted(response) -> None:
    assert response is not None, "Тело ответа не должно быть пустым"
    assert "Created" in str(response), f"Удаление должно быть подтверждено, получен ответ: {response!r}"


@allure.step("Проверить, что бронь не найдена (404)")
def assert_booking_not_found(response) -> None:
    assert response is not None, "Тело ответа не должно быть пустым"
    assert "Not Found" in str(response), f"Бронь найдена, получено: {response!r}"


@allure.step("Проверить, что бронь всё ещё существует после запрещённого удаления")
def assert_booking_still_exists(booking: Booking) -> None:
    assert booking is not None, "Бронь не должна быть удалена"
