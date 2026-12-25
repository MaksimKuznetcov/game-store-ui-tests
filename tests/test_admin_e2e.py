import re
from typing import Any
import allure
from faker import Faker
from playwright.sync_api import expect
import pytest

from config import settings
from pages.admin_page import AdminPage
from pages.catalog_page import CatalogPage
from pages.profile_page import ProfilePage
from pages.topup_page import TopupPage

fake = Faker()

@allure.feature("Admin Panel")
@allure.story("RBAC & Game Creation")
@pytest.mark.admin
class TestAdminPanel:
    def test_regular_user_redirected_from_admin_page(
        self, admin_page: AdminPage, registered_user: dict[str, Any]
    ) -> None:
        admin_page.set_auth_token(registered_user["token"])
        admin_page.open_admin()
        expect(admin_page.page).to_have_url(f"{settings.base_url}/")

    def test_admin_creates_new_game_visible_in_catalog(
        self,
        catalog_page: CatalogPage,
        admin_page: AdminPage,
        admin_token: str,
    ) -> None:
        title = f"Admin UI Game {fake.random_int(10000, 99999)}"
        admin_page.set_auth_token(admin_token)
        catalog_page.open_catalog()

        admin_link = admin_page.by_test_id("admin-nav-link")
        expect(admin_link).to_be_visible()
        admin_link.click()
        expect(admin_page.page).to_have_url(f"{settings.base_url}/admin")

        admin_page.create_game(
            title=title,
            genre="Indie",
            platform="PS5",
            price="1490",
            stock="7",
        )
        admin_page.expect_alert(f"Игра «{title}» успешно добавлена в каталог!")
        expect(admin_page.by_test_id("admin-title-input")).to_have_value("")

        catalog_page.open_catalog()
        catalog_page.filter_games(search=title)
        cards = catalog_page.get_game_cards()
        expect(cards).to_have_count(1)
        expect(cards.first.get_by_test_id("game-price")).to_have_text("1490 ₽")

@allure.feature("End-to-End")
@allure.story("Full Customer UI Journey")
@pytest.mark.e2e
def test_e2e_customer_registration_topup_purchase_and_key_copy(
    catalog_page: CatalogPage,
    topup_page: TopupPage,
    profile_page: ProfilePage,
    game_factory: Any,
) -> None:
    username = f"e2e_ui_{fake.random_int(10000, 99999)}"
    password = "E2eUiPassword123!"
    game = game_factory(price=1500.0, stock=3)

    # 1. Регистрация через UI
    catalog_page.open_catalog()
    catalog_page.register_via_ui(username, password)
    expect(catalog_page.by_test_id("balance-display")).to_have_text("0")

    # 2. Переход на пополнение и оплата через СБП
    catalog_page.by_test_id("topup-nav-link").click()
    topup_page.select_payment_method("sbp")
    topup_page.fill_amount("3000")
    topup_page.submit_payment()
    topup_page.expect_alert("Оплата прошла успешно! Баланс пополнен на 3000 ₽")

    # 3. Возврат в каталог и покупка с промокодом SALE20 (1500 * 0.8 = 1200)
    topup_page.by_test_id("back-to-catalog-link").click()
    catalog_page.click_buy_game(game["id"])
    catalog_page.confirm_purchase(promo_code="SALE20")
    catalog_page.expect_alert("Покупка успешна! Ключ доступен в разделе «Мои ключи»")
    expect(catalog_page.by_test_id("balance-display")).to_have_text("1800")

    # 4. Переход в личный кабинет, проверка и копирование ключа
    catalog_page.by_test_id("profile-nav-link").click()
    first_order = profile_page.page.locator("[data-testid^='order-item-']").first
    expect(first_order).to_contain_text("оплачено 1200 ₽")

    toggle_btn = first_order.locator("[data-testid^='toggle-key-btn-']")
    toggle_btn.click()
    key_text = first_order.locator("[data-testid^='order-key-']").inner_text()
    assert re.match(r"^[A-Z0-9]{4}-[A-Z0-9]{4}-[A-Z0-9]{4}$", key_text)

    first_order.locator("[data-testid^='copy-key-btn-']").click()
    assert profile_page.page.evaluate("navigator.clipboard.readText()") == key_text
