# booker_api_tests

API-тесты для [restful-booker](https://restful-booker.herokuapp.com) на pytest + requests + pydantic.
Отчётность — Allure.

## Локальный запуск

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r booker_api_tests/requirements.txt
pytest
```

Секреты берутся из `booker_api_tests/.env`:

```
BOOKING_BASE_URL=https://restful-booker.herokuapp.com
BOOKING_USERNAME=admin
BOOKING_PASSWORD=password123
```

Просмотр отчёта локально:

```bash
allure serve allure-results
```

## Запуск в Jenkins

Сборка описана в `Jenkinsfile` (Declarative Pipeline).

### Что происходит в пайплайне

1. **Checkout** — забирает код из SCM.
2. **Install dependencies** — ставит зависимости из `booker_api_tests/requirements.txt`
   внутри Docker-агента (`python:3.13-slim`).
3. **Prepare .env** — генерирует `booker_api_tests/.env` из Jenkins Credentials
   (секреты не хранятся в репозитории).
4. **Run tests** — `python -m pytest --clean-alluredir`; результаты пишутся в `allure-results`.
5. **post / always** — публикует Allure-отчёт через Allure Jenkins Plugin
   и архивирует `allure-results/**`.

### Разовая настройка в Jenkins

1. **Плагин Allure** — установить *Allure Jenkins Plugin*
   (Manage Jenkins → Plugins). В разделе *Manage Jenkins → Tools*
   добавить **Allure Commandline** (имя, например, `allure`) и указать версию —
   она нужна для генерации отчёта из `allure-results`.
2. **Credentials** — создать *Username with password* credential:
   - Manage Jenkins → Credentials → (global) → Add Credentials
   - Kind: **Username with password**
   - ID: `booker-api-credentials` (или другое, тогда передать его в параметре `CREDENTIALS_ID`)
   - Username: `admin`, Password: `password123`
3. **Job** — создать Pipeline job:
   - Pipeline → Definition: **Pipeline script from SCM**
   - SCM: Git, указать репозиторий
   - Script Path: `Jenkinsfile`

### Параметры сборки

| Параметр | По умолчанию | Назначение |
|---|---|---|
| `BOOKING_BASE_URL` | `https://restful-booker.herokuapp.com` | Базовый URL API |
| `CREDENTIALS_ID` | `booker-api-credentials` | ID credentials в Jenkins |

### Где смотреть отчёт

После сборки в боковом меню job появляется ссылка **Allure Report**.
Также сохранены сырые результаты в `allure-results/**` (артефакты сборки).
