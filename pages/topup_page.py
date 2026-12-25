import allure
from pages.base_page import BasePage


class TopupPage(BasePage):
    def open_topup(self) -> None:
        self.open("/topup")

    @allure.step("Выбрать пресет суммы {amount} ₽")
    def select_preset(self, amount: int) -> None:
        self.by_test_id(f"preset-{amount}-btn").click()

    @allure.step("Ввести сумму пополнения: {amount}")
    def fill_amount(self, amount: str) -> None:
        self.by_test_id("topup-amount-input").fill(amount)

    @allure.step("Выбрать способ оплаты: {method}")
    def select_payment_method(self, method: str) -> None:
        self.by_test_id("payment-method-select").select_option(method)

    @allure.step("Заполнить реквизиты карты")
    def fill_card_details(self, number: str, expiry: str, cvv: str) -> None:
        self.by_test_id("card-number-input").fill(number)
        self.by_test_id("card-expiry-input").fill(expiry)
        self.by_test_id("card-cvv-input").fill(cvv)

    @allure.step("Отправить платеж")
    def submit_payment(self) -> None:
        self.by_test_id("submit-topup-btn").click()
