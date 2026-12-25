from typing import Any
import allure
from faker import Faker
from playwright.sync_api import BrowserContext, Page
import pytest

from pages.admin_page import AdminPage
from pages.catalog_page import CatalogPage
from pages.profile_page import ProfilePage
from pages.topup_page import TopupPage
from utils.api_helper import ApiHelper

fake = Faker()


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args: dict[str, Any]) -> dict[str, Any]:
    return {
        **browser_context_args,
        "viewport": {"width": 1920, "height": 1080},
        "permissions": ["clipboard-read", "clipboard-write"],
    }


@pytest.fixture(scope="session")
def api() -> ApiHelper:
    return ApiHelper()


@pytest.fixture(scope="session")
def admin_token(api: ApiHelper) -> str:
    return api.get_admin_token()


@pytest.fixture
def catalog_page(page: Page) -> CatalogPage:
    return CatalogPage(page)


@pytest.fixture
def topup_page(page: Page) -> TopupPage:
    return TopupPage(page)


@pytest.fixture
def profile_page(page: Page) -> ProfilePage:
    return ProfilePage(page)


@pytest.fixture
def admin_page(page: Page) -> AdminPage:
    return AdminPage(page)


@pytest.fixture
def registered_user(api: ApiHelper) -> dict[str, Any]:
    username = f"ui_{fake.user_name()}_{fake.random_int(1000, 9999)}"[:40]
    password = "UiTestPassword123!"
    data = api.register_and_login(username, password)
    return {
        "id": data["user"]["id"],
        "username": username,
        "password": password,
        "token": data["token"],
    }


@pytest.fixture
def game_factory(api: ApiHelper, admin_token: str) -> Any:
    def _create_game(
        title: str | None = None,
        genre: str = "RPG",
        platform: str = "PC",
        price: float = 1500.0,
        stock: int = 5,
    ) -> dict[str, Any]:
        game_title = title or f"UI Game {fake.word().capitalize()} {fake.random_int(1000, 99999)}"
        return api.create_game(
            admin_token=admin_token,
            title=game_title,
            genre=genre,
            platform=platform,
            price=price,
            stock=stock,
        )

    return _create_game


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo[Any]) -> Any:
    outcome = yield
    rep = outcome.get_result()
    if rep.when == "call" and rep.failed:
        page: Page | None = item.funcargs.get("page")
        if page is not None:
            allure.attach(
                page.screenshot(full_page=True),
                name="failure_screenshot",
                attachment_type=allure.attachment_type.PNG,
            )
