from typing import Any
import allure
from playwright.sync_api import expect
import pytest

from pages.topup_page import TopupPage

@allure.feature("Wallet")
@allure.story("Topup Page & Client Validation")
@pytest.mark.wallet
class TestWalletTopup:
    def test_switch_payment_method_toggles_card_fields(
        self, topup_page: TopupPage, registered_user: dict[str, Any]
    ) -> None:
        topup_page.set_auth_token(registered_user["token"])
        topup_page.open_topup()

        expect(topup_page.by_test_id("card-fields")).to_be_visible()
        expect(topup_page.by_test_id("sbp-info")).to_be_hidden()

        topup_page.select_payment_method("sbp")
        expect(topup_page.by_test_id("card-fields")).to_be_hidden()
        expect(topup_page.by_test_id("sbp-info")).to_be_visible()

        topup_page.select_payment_method("card")
        expect(topup_page.by_test_id("card-fields")).to_be_visible()

    @pytest.mark.parametrize("preset_value", [500, 1000, 3000])
    def test_preset_buttons_fill_amount_ddt(
        self, topup_page: TopupPage, registered_user: dict[str, Any], preset_value: int
    ) -> None:
        topup_page.set_auth_token(registered_user["token"])
        topup_page.open_topup()

        topup_page.select_preset(preset_value)
        expect(topup_page.by_test_id("topup-amount-input")).to_have_value(str(preset_value))

    @pytest.mark.smoke
    def test_topup_via_sbp_success(
        self, topup_page: TopupPage, registered_user: dict[str, Any]
    ) -> None:
        topup_page.set_auth_token(registered_user["token"])
        topup_page.open_topup()

        topup_page.select_payment_method("sbp")
        topup_page.fill_amount("1500")
        topup_page.submit_payment()

        topup_page.expect_alert("Оплата прошла успешно! Баланс пополнен на 1500 ₽")
        expect(topup_page.by_test_id("balance-display")).to_have_text("1500")

    def test_topup_via_card_success(
        self, topup_page: TopupPage, registered_user: dict[str, Any]
    ) -> None:
        topup_page.set_auth_token(registered_user["token"])
        topup_page.open_topup()

        topup_page.select_payment_method("card")
        topup_page.fill_amount("2000")
        topup_page.fill_card_details("4276123456789012", "12/28", "123")
        topup_page.submit_payment()

        topup_page.expect_alert("Оплата прошла успешно! Баланс пополнен на 2000 ₽")
        expect(topup_page.by_test_id("balance-display")).to_have_text("2000")

    @pytest.mark.parametrize(
        "bad_amount",
        [
            pytest.param("0", id="zero"),
            pytest.param("-100", id="negative"),
            pytest.param("50001", id="above_limit"),
            pytest.param("", id="empty"),
        ],
    )
    def test_client_validation_invalid_amount_ddt(
        self, topup_page: TopupPage, registered_user: dict[str, Any], bad_amount: str
    ) -> None:
        topup_page.set_auth_token(registered_user["token"])
        topup_page.open_topup()

        topup_page.select_payment_method("sbp")
        topup_page.fill_amount(bad_amount)
        topup_page.submit_payment()

        topup_page.expect_alert("Введите корректную сумму от 1 до 50000 ₽", is_error=True)
        expect(topup_page.by_test_id("balance-display")).to_have_text("0")

    @pytest.mark.parametrize(
        ("card_num", "expiry", "cvv", "expected_error"),
        [
            pytest.param("12345", "12/28", "123", "Номер карты должен содержать 16 цифр", id="short_card"),
            pytest.param(
                "1234abcd5678efgh", "12/28", "123", "Номер карты должен содержать 16 цифр", id="letters_in_card"
            ),
            pytest.param(
                "4276123456789012", "12", "123", "Заполните срок действия и CVV-код карты", id="short_expiry"
            ),
            pytest.param(
                "4276123456789012", "12/28", "12", "Заполните срок действия и CVV-код карты", id="short_cvv"
            ),
        ],
    )
    def test_client_validation_card_fields_ddt(
        self,
        topup_page: TopupPage,
        registered_user: dict[str, Any],
        card_num: str,
        expiry: str,
        cvv: str,
        expected_error: str,
    ) -> None:
        topup_page.set_auth_token(registered_user["token"])
        topup_page.open_topup()

        topup_page.select_payment_method("card")
        topup_page.fill_amount("1000")
        topup_page.fill_card_details(card_num, expiry, cvv)
        topup_page.submit_payment()

        topup_page.expect_alert(expected_error, is_error=True)
        expect(topup_page.by_test_id("balance-display")).to_have_text("0")
