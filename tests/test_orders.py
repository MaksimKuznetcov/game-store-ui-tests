from typing import Any
import allure
from playwright.sync_api import expect
import pytest

from pages.catalog_page import CatalogPage
from utils.api_helper import ApiHelper

@allure.feature("Orders")
@allure.story("Purchase Modal & Promo Codes")
@pytest.mark.orders
class TestOrdersPurchase:
    def test_guest_cannot_open_buy_modal(
        self, catalog_page: CatalogPage, game_factory: Any
    ) -> None:
        game = game_factory(price=500.0, stock=3)
        catalog_page.open_catalog()
        catalog_page.click_buy_game(game["id"])

        expect(catalog_page.by_test_id("buy-modal")).not_to_have_class("modal open")
        catalog_page.expect_alert("Сначала войдите в аккаунт для покупки игры", is_error=True)

    @pytest.mark.smoke
    def test_buy_game_without_promo_updates_balance_and_stock(
        self,
        catalog_page: CatalogPage,
        registered_user: dict[str, Any],
        game_factory: Any,
        api: ApiHelper,
    ) -> None:
        api.topup_wallet(registered_user["token"], 2000.0)
        game = game_factory(price=1200.0, stock=4)

        catalog_page.set_auth_token(registered_user["token"])
        catalog_page.open_catalog()

        catalog_page.click_buy_game(game["id"])
        expect(catalog_page.by_test_id("buy-modal")).to_have_class("modal open")
        expect(catalog_page.by_test_id("buy-game-title")).to_have_text(game["title"])
        expect(catalog_page.by_test_id("buy-game-price")).to_have_text("1200")

        catalog_page.confirm_purchase()

        catalog_page.expect_alert("Покупка успешна! Ключ доступен в разделе «Мои ключи»")
        expect(catalog_page.by_test_id("balance-display")).to_have_text("800")

        card = catalog_page.get_card_by_id(game["id"])
        expect(card.get_by_test_id("game-stock")).to_have_text("В наличии: 3")

    def test_buy_game_with_sale20_promo(
        self,
        catalog_page: CatalogPage,
        registered_user: dict[str, Any],
        game_factory: Any,
        api: ApiHelper,
    ) -> None:
        api.topup_wallet(registered_user["token"], 2000.0)
        game = game_factory(price=1500.0, stock=2)

        catalog_page.set_auth_token(registered_user["token"])
        catalog_page.open_catalog()

        catalog_page.click_buy_game(game["id"])
        catalog_page.confirm_purchase(promo_code="SALE20")

        catalog_page.expect_alert("Покупка успешна! Ключ доступен в разделе «Мои ключи»")
        expect(catalog_page.by_test_id("balance-display")).to_have_text("800")

    @pytest.mark.parametrize(
        ("balance", "price", "promo", "expected_error"),
        [
            pytest.param(100.0, 500.0, None, "Недостаточно средств на балансе", id="insufficient_funds"),
            pytest.param(2000.0, 1500.0, "BADCODE", "Недействительный промокод", id="invalid_promo"),
            pytest.param(
                2000.0,
                800.0,
                "SALE20",
                "Промокод SALE20 действует только на игры от 1000 руб.",
                id="promo_below_1000",
            ),
        ],
    )
    def test_buy_game_negative_scenarios_ddt(
        self,
        catalog_page: CatalogPage,
        registered_user: dict[str, Any],
        game_factory: Any,
        api: ApiHelper,
        balance: float,
        price: float,
        promo: str | None,
        expected_error: str,
    ) -> None:
        api.topup_wallet(registered_user["token"], balance)
        game = game_factory(price=price, stock=5)

        catalog_page.set_auth_token(registered_user["token"])
        catalog_page.open_catalog()

        catalog_page.click_buy_game(game["id"])
        catalog_page.confirm_purchase(promo_code=promo)

        catalog_page.expect_alert(expected_error, is_error=True)
        expect(catalog_page.by_test_id("balance-display")).to_have_text(str(int(balance)))
