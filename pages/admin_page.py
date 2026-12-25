import allure
from pages.base_page import BasePage


class AdminPage(BasePage):
    def open_admin(self) -> None:
        self.open("/admin")

    @allure.step("Создать игру через админ-панель: '{title}'")
    def create_game(
        self,
        title: str,
        genre: str = "RPG",
        platform: str = "PC",
        price: str = "1990",
        stock: str = "10",
    ) -> None:
        self.by_test_id("admin-title-input").fill(title)
        self.by_test_id("admin-genre-select").select_option(genre)
        self.by_test_id("admin-platform-select").select_option(platform)
        self.by_test_id("admin-price-input").fill(price)
        self.by_test_id("admin-stock-input").fill(stock)
        self.by_test_id("admin-create-btn").click()
