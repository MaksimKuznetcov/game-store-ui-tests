from typing import Any
import requests
from config import settings

class ApiHelper:
    def __init__(self, base_url: str = settings.base_url) -> None:
        self.base_url = base_url.rstrip("/")

    def register_and_login(self, username: str, password: str) -> dict[str, Any]:
        reg = requests.post(
            f"{self.base_url}/api/auth/register",
            json={"username": username, "password": password},
            timeout=10,
        )
        reg.raise_for_status()

        login = requests.post(
            f"{self.base_url}/api/auth/login",
            data={"username": username, "password": password},
            timeout=10,
        )
        login.raise_for_status()
        token = login.json()["access_token"]
        return {"user": reg.json(), "token": token}

    def get_admin_token(self) -> str:
        login = requests.post(
            f"{self.base_url}/api/auth/login",
            data={
                "username": settings.admin_username,
                "password": settings.admin_password,
            },
            timeout=10,
        )
        login.raise_for_status()
        return login.json()["access_token"]

    def topup_wallet(self, token: str, amount: float) -> dict[str, Any]:
        resp = requests.post(
            f"{self.base_url}/api/wallet/topup",
            headers={"Authorization": f"Bearer {token}"},
            json={"amount": amount},
            timeout=10,
        )
        resp.raise_for_status()
        return resp.json()

    def create_game(
        self,
        admin_token: str,
        title: str,
        genre: str = "RPG",
        platform: str = "PC",
        price: float = 1500.0,
        stock: int = 5,
    ) -> dict[str, Any]:
        resp = requests.post(
            f"{self.base_url}/api/games",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={
                "title": title,
                "genre": genre,
                "platform": platform,
                "price": price,
                "stock": stock,
            },
            timeout=10,
        )
        resp.raise_for_status()
        return resp.json()

    def buy_game(
        self, token: str, game_id: int, promo_code: str | None = None
    ) -> dict[str, Any]:
        resp = requests.post(
            f"{self.base_url}/api/orders/buy",
            headers={"Authorization": f"Bearer {token}"},
            json={"game_id": game_id, "promo_code": promo_code},
            timeout=10,
        )
        resp.raise_for_status()
        return resp.json()
