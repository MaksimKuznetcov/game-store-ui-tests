import re
from typing import Any
import allure
from playwright.sync_api import expect
import pytest

from pages.profile_page import ProfilePage
from utils.api_helper import ApiHelper

@allure.feature("Profile")
@allure.story("Orders & Activation Keys")
@pytest.mark.orders
class TestProfileOrders:
    def test_empty_orders_message_for_new_user(
        self, profile_page: ProfilePage, registered_user: dict[str, Any]
    ) -> None:
        profile_page.set_auth_token(registered_user["token"])
        profile_page.open_profile()

        expect(profile_page.by_test_id("profile-username")).to_have_text(registered_user["username"])
        expect(profile_page.by_test_id("orders-list")).to_contain_text("У вас пока нет купленных игр.")

    def test_key_masking_toggle_and_copy_to_clipboard(
        self,
        profile_page: ProfilePage,
        registered_user: dict[str, Any],
        game_factory: Any,
        api: ApiHelper,
    ) -> None:
        api.topup_wallet(registered_user["token"], 2000.0)
        game = game_factory(price=1000.0, stock=3)
        order = api.buy_game(registered_user["token"], game["id"])
        order_id = order["id"]
        real_key = order["activation_key"]

        profile_page.set_auth_token(registered_user["token"])
        profile_page.open_profile()

        order_item = profile_page.get_order_item(order_id)
        expect(order_item).to_be_visible()
        expect(order_item).to_contain_text(f"Заказ #{order_id} — Игра #{game['id']}")

        key_el = profile_page.get_order_key_element(order_id)
        expect(key_el).to_have_text("••••-••••-••••")
        expect(key_el).to_have_attribute("data-hidden", "true")

        # Показываем ключ
        profile_page.toggle_key_visibility(order_id)
        expect(key_el).to_have_text(real_key)
        assert re.match(r"^[A-Z0-9]{4}-[A-Z0-9]{4}-[A-Z0-9]{4}$", key_el.inner_text())
        expect(profile_page.by_test_id(f"toggle-key-btn-{order_id}")).to_have_text("Скрыть")

        # Снова скрываем ключ
        profile_page.toggle_key_visibility(order_id)
        expect(key_el).to_have_text("••••-••••-••••")

        # Копируем в буфер обмена
        profile_page.copy_key(order_id)
        profile_page.expect_alert("Ключ скопирован в буфер обмена")
        clipboard_text = profile_page.page.evaluate("navigator.clipboard.readText()")
        assert clipboard_text == real_key
