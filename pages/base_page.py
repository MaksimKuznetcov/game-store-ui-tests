import allure
from playwright.sync_api import Locator, Page, expect
from config import settings

class BasePage:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.base_url = settings.base_url

    @allure.step("Открыть страницу {path}")
    def open(self, path: str = "/") -> None:
        url = f"{self.base_url}/{path.lstrip('/')}"
        self.page.goto(url, wait_until="networkidle")

    def by_test_id(self, test_id: str) -> Locator:
        return self.page.get_by_test_id(test_id)

    @allure.step("Авторизовать сессию через localStorage")
    def set_auth_token(self, token: str) -> None:
        self.page.goto(f"{self.base_url}/", wait_until="domcontentloaded")
        self.page.evaluate(f"localStorage.setItem('token', '{token}')")

    @allure.step("Нажать кнопку выхода из аккаунта")
    def logout(self) -> None:
        self.by_test_id("logout-btn").click()

    def get_balance_text(self) -> str:
        return self.by_test_id("balance-display").inner_text()

    def expect_alert(self, expected_text: str, is_error: bool = False) -> None:
        alert = self.by_test_id("alert-box")
        expect(alert).to_be_visible()
        expect(alert).to_contain_text(expected_text)
        expected_class = "error" if is_error else "ok"
        expect(alert).to_have_class(f"alert {expected_class}")
