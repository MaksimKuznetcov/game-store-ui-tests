from typing import Any
import allure
from faker import Faker
from playwright.sync_api import expect
import pytest

from config import settings
from pages.catalog_page import CatalogPage

fake = Faker()


@allure.feature("Auth & Navigation")
@allure.story("UI Registration & Login")
@pytest.mark.auth
class TestUiAuth:
    @pytest.mark.smoke
    def test_register_via_ui_success(self, catalog_page: CatalogPage) -> None:
        username = f"ui_reg_{fake.random_int(10000, 99999)}"
        password = "StrongUiPassword123!"

        catalog_page.open_catalog()
        catalog_page.register_via_ui(username, password)

        expect(catalog_page.by_test_id("auth-modal")).not_to_have_class("modal open")
        expect(catalog_page.by_test_id("guest-panel")).to_be_hidden()
        expect(catalog_page.by_test_id("user-panel")).to_be_visible()
        expect(catalog_page.by_test_id("balance-display")).to_have_text("0")

        token = catalog_page.page.evaluate("localStorage.getItem('token')")
        assert token is not None and len(token) > 20

    def test_register_existing_username_shows_error(self, catalog_page: CatalogPage) -> None:
        catalog_page.open_catalog()
        catalog_page.register_via_ui(settings.admin_username, "SomePass123!")

        catalog_page.expect_alert("Пользователь с таким именем уже существует", is_error=True)

    @pytest.mark.smoke
    def test_login_and_logout_via_ui(
        self, catalog_page: CatalogPage, registered_user: dict[str, Any]
    ) -> None:
        catalog_page.open_catalog()
        catalog_page.login_via_ui(registered_user["username"], registered_user["password"])

        expect(catalog_page.by_test_id("user-panel")).to_be_visible()
        expect(catalog_page.by_test_id("admin-nav-link")).to_be_hidden()

        catalog_page.logout()
        expect(catalog_page.by_test_id("guest-panel")).to_be_visible()
        assert catalog_page.page.evaluate("localStorage.getItem('token')") is None

    @pytest.mark.parametrize(
        ("username", "password"),
        [
            pytest.param(settings.admin_username, "WrongPassword999!", id="wrong_password"),
            pytest.param("nonexistent_user_99999", "AnyPassword123!", id="nonexistent_user"),
        ],
    )
    def test_login_invalid_credentials_ddt(
        self, catalog_page: CatalogPage, username: str, password: str
    ) -> None:
        catalog_page.open_catalog()
        catalog_page.login_via_ui(username, password)

        catalog_page.expect_alert("Неверный логин или пароль", is_error=True)
        expect(catalog_page.by_test_id("guest-panel")).to_be_visible()

    def test_close_auth_modal_by_cancel_button(self, catalog_page: CatalogPage) -> None:
        catalog_page.open_catalog()
        catalog_page.open_login_modal()
        expect(catalog_page.by_test_id("auth-modal")).to_have_class("modal open")

        catalog_page.cancel_auth_modal()
        expect(catalog_page.by_test_id("auth-modal")).not_to_have_class("modal open")

    @pytest.mark.parametrize("protected_path", ["/profile", "/topup", "/admin"])
    def test_guest_redirected_from_protected_pages_ddt(
        self, catalog_page: CatalogPage, protected_path: str
    ) -> None:
        catalog_page.open(protected_path)
        expect(catalog_page.page).to_have_url(f"{settings.base_url}/")
