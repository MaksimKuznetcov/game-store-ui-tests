import allure
from playwright.sync_api import Locator
from pages.base_page import BasePage


class ProfilePage(BasePage):
    def open_profile(self) -> None:
        self.open("/profile")

    def get_order_item(self, order_id: int) -> Locator:
        return self.by_test_id(f"order-item-{order_id}")

    def get_order_key_element(self, order_id: int) -> Locator:
        return self.by_test_id(f"order-key-{order_id}")

    @allure.step("Переключить видимость ключа заказа #{order_id}")
    def toggle_key_visibility(self, order_id: int) -> None:
        self.by_test_id(f"toggle-key-btn-{order_id}").click()

    @allure.step("Скопировать ключ заказа #{order_id} в буфер обмена")
    def copy_key(self, order_id: int) -> None:
        self.by_test_id(f"copy-key-btn-{order_id}").click()
