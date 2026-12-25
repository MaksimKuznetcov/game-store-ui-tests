from typing import Any
import allure
from playwright.sync_api import expect
import pytest

from pages.catalog_page import CatalogPage


@allure.feature("Catalog")
@allure.story("Cards & Filtering")
@pytest.mark.catalog
class TestCatalog:
    @pytest.mark.smoke
    def test_catalog_loads_game_cards(self, catalog_page: CatalogPage) -> None:
        catalog_page.open_catalog()
        cards = catalog_page.get_game_cards()
        assert cards.count() >= 6

        first_card = cards.first
        expect(first_card.get_by_test_id("game-title")).to_be_visible()
        expect(first_card.get_by_test_id("game-stock")).to_contain_text("В наличии:")
        expect(first_card.get_by_test_id("game-price")).to_contain_text("₽")

    def test_search_game_by_title(self, catalog_page: CatalogPage) -> None:
        catalog_page.open_catalog()
        catalog_page.filter_games(search="Cyber")

        cards = catalog_page.get_game_cards()
        expect(cards).to_have_count(1)
        expect(cards.first.get_by_test_id("game-title")).to_have_text("Cyberpunk 2077")

    @pytest.mark.parametrize(
        ("genre", "platform"),
        [
            pytest.param("RPG", None, id="filter_by_genre_rpg"),
            pytest.param(None, "PS5", id="filter_by_platform_ps5"),
            pytest.param("Action", "PC", id="combined_genre_and_platform"),
        ],
    )
    def test_filter_games_by_genre_and_platform_ddt(
        self, catalog_page: CatalogPage, genre: str | None, platform: str | None
    ) -> None:
        catalog_page.open_catalog()
        catalog_page.filter_games(genre=genre, platform=platform)

        cards = catalog_page.get_game_cards()
        assert cards.count() >= 1
        for i in range(cards.count()):
            card = cards.nth(i)
            if genre:
                expect(card).to_contain_text(genre)
            if platform:
                expect(card).to_contain_text(platform)

    def test_search_nonexistent_game_shows_empty_grid(self, catalog_page: CatalogPage) -> None:
        catalog_page.open_catalog()
        catalog_page.filter_games(search="NonExistentGame99999")
        expect(catalog_page.get_game_cards()).to_have_count(0)

    def test_out_of_stock_game_card_has_disabled_button(
        self, catalog_page: CatalogPage, game_factory: Any
    ) -> None:
        game = game_factory(price=990.0, stock=0)
        catalog_page.open_catalog()

        card = catalog_page.get_card_by_id(game["id"])
        expect(card.get_by_test_id("game-stock")).to_have_text("В наличии: 0")

        buy_btn = catalog_page.get_buy_button(game["id"])
        expect(buy_btn).to_be_disabled()
        expect(buy_btn).to_have_text("Нет в наличии")
