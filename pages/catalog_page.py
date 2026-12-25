import allure
from playwright.sync_api import Locator
from pages.base_page import BasePage


class CatalogPage(BasePage):
    def open_catalog(self) -> None:
        self.open("/")

    # --- Auth Modal ---

    @allure.step("Открыть модалку входа")
    def open_login_modal(self) -> None:
        self.by_test_id("open-login-btn").click()

    @allure.step("Открыть модалку регистрации")
    def open_register_modal(self) -> None:
        self.by_test_id("open-register-btn").click()

    @allure.step("Заполнить форму авторизации пользователем '{username}'")
    def submit_auth_form(self, username: str, password: str) -> None:
        self.by_test_id("auth-username-input").fill(username)
        self.by_test_id("auth-password-input").fill(password)
        self.by_test_id("auth-submit-btn").click()

    @allure.step("Зарегистрироваться через UI: '{username}'")
    def register_via_ui(self, username: str, password: str) -> None:
        self.open_register_modal()
        self.submit_auth_form(username, password)

    @allure.step("Войти через UI: '{username}'")
    def login_via_ui(self, username: str, password: str) -> None:
        self.open_login_modal()
        self.submit_auth_form(username, password)

    def cancel_auth_modal(self) -> None:
        self.by_test_id("auth-cancel-btn").click()

    # --- Filters & Cards ---

    @allure.step("Применить фильтры каталога (search={search}, genre={genre}, platform={platform})")
    def filter_games(
        self,
        search: str | None = None,
        genre: str | None = None,
        platform: str | None = None,
    ) -> None:
        if search is not None:
            self.by_test_id("search-input").fill(search)
        if genre is not None:
            self.by_test_id("genre-select").select_option(genre)
        if platform is not None:
            self.by_test_id("platform-select").select_option(platform)
        with self.page.expect_response(lambda r: "/api/games" in r.url and r.status == 200):
            self.by_test_id("apply-filters-btn").click()

    def get_game_cards(self) -> Locator:
        return self.page.locator("[data-testid^='game-card-']")

    def get_card_by_id(self, game_id: int) -> Locator:
        return self.by_test_id(f"game-card-{game_id}")

    def get_buy_button(self, game_id: int) -> Locator:
        return self.by_test_id(f"buy-btn-{game_id}")

    # --- Buy Modal ---

    @allure.step("Нажать 'Купить ключ' для игры ID={game_id}")
    def click_buy_game(self, game_id: int) -> None:
        self.get_buy_button(game_id).click()

    @allure.step("Подтвердить покупку (promo={promo_code})")
    def confirm_purchase(self, promo_code: str | None = None) -> None:
        if promo_code is not None:
            self.by_test_id("promo-input").fill(promo_code)
        self.by_test_id("confirm-buy-btn").click()
