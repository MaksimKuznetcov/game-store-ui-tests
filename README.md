# GameStore UI Automated Tests

Набор автоматизированных UI тестов на Playwright для учебного веб-приложения [GameStore](https://github.com/MaksimKuznetcov/game-store-app).

## Стек

* Python 3.13, Pytest
* Playwright (Page Object Model, поиск по `data-testid`)
* Requests — подготовка тестовых данных через API
* Allure Report + GitHub Actions

## Что внутри

* `pages/` — Page Object классы страниц и модалок
* `utils/` — API-хелпер для создания юзеров и игр
* `tests/` — UI-тесты и E2E-сценарий
* `TEST_CASES.md` — список тест-кейсов

## Локальный запуск

1. Запустите приложение и PostgreSQL из репозитория `game-store-app`:
   ```bash
   docker compose up -d --build
   ```

2. Склонируйте этот репозиторий и установите зависимости:
   ```bash
   git clone https://github.com/MaksimKuznetcov/game-store-ui-tests.git
   cd game-store-ui-tests
   py -3.13 -m venv .venv
   source .venv/Scripts/activate
   pip install -r requirements.txt
   cp .env.example .env
   playwright install chromium
   ```

3. Запустите тесты:
   ```bash
   pytest
   ```

   Запуск по маркерам (`smoke`, `auth`, `games`, `wallet`, `orders`, `e2e`):
   ```bash
   pytest -m smoke
   ```

   Для просмотра в браузере:
   ```bash
   pytest --headed
   ```

   Для просмотра в браузере с замедлением 500 мс на каждое действие:
   ```bash
   pytest --headed --slowmo 500
   ```

## Отчетность (CI/CD)

Актуальный отчет: [Allure Report (GitHub Pages)](https://maksimkuznetcov.github.io/game-store-ui-tests/)

>Пайплайн в GitHub Actions запускается автоматически при каждом пуше в репозиторий приложения `game-store-app` (через `repository_dispatch`), а также при изменениях в самих тестах.
