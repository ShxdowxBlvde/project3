from typing import Any
import time
import requests
from src.base_api import BaseAPI
from src.aeroplane import Aeroplane


class NominatimAPI(BaseAPI):
    """Класс для работы с Nominatim"""

    def __init__(self) -> None:

        base_url = "https://nominatim.openstreetmap.org/search"
        headers = {"User-Agent": "test-app/1.0"}

        super().__init__(base_url, headers)

    def get_data(self, params: dict) -> list[dict[str, Any]]:
        """Получает данные о географическом положении"""
        for attempt in range(3):
            try:
                response = requests.get(
                    self.base_url, params=params, headers=self.headers, timeout=(5, 30)
                )
                self.validate_response(response)
                return response.json()
            except (requests.Timeout, requests.ConnectionError):
                if attempt == 2:
                    raise
                time.sleep(2 ** (attempt + 1))
        return []

    def validate_response(self, response: requests.Response) -> bool:
        """Проверяет корректномть HTTP запроса"""
        response.raise_for_status()
        return True


class OpenSkyAPI(BaseAPI):
    """Класс для работы с OpenSky"""

    def __init__(self) -> None:
        base_url = "https://opensky-network.org/api/states/all"
        headers = {"User-Agent": "test-app/1.0"}
        super().__init__(base_url, headers)

    def get_data(self, params: dict[str, Any]) -> dict[str, Any]:
        for attempt in range(3):
            try:
                response = requests.get(
                    self.base_url, params=params, headers=self.headers, timeout=(5, 30)
                )
                self.validate_response(response)
                return response.json()
            except (requests.Timeout, requests.ConnectionError):
                if attempt == 2:
                    raise
                time.sleep(2 ** (attempt + 1))
        return {}

    def validate_response(self, response: requests.Response) -> bool:
        response.raise_for_status()
        return True


class AeroplanesAPI:
    """Класс для работы с уже полученными данными из nominatim и opensky"""

    def __init__(self) -> None:
        self.nominatim = NominatimAPI()
        self.opensky = OpenSkyAPI()

    """Получение координатов страны"""

    def get_country_coordinates(self, country: str) -> dict[str, Any]:
        if not isinstance(country, str):
            raise TypeError("Invalid country type")

        if not country.strip():
            raise ValueError("Invalid country string")

        params = {
            "country": country.strip(),
            "format": "json",
            "limit": 1,
        }
        geo_data = self.nominatim.get_data(params)

        if not geo_data or not isinstance(geo_data[0], dict):
            raise ValueError(f"No data found for {country}")

        bounding_box = geo_data[0].get("boundingbox")

        if not isinstance(bounding_box, list) or len(bounding_box) != 4:
            raise ValueError(
                f"Для страны {country} отсутствует корректный bounding box"
            )
        try:
            coordinates = {
                "lamin": float(bounding_box[0]),
                "lamax": float(bounding_box[1]),
                "lomin": float(bounding_box[2]),
                "lomax": float(bounding_box[3]),
            }
        except (TypeError, ValueError) as error:
            raise ValueError(f"Invalid bounding box format for {country}") from error

        if (
            coordinates["lamin"] > coordinates["lamax"]
            or coordinates["lomin"] > coordinates["lomax"]
        ):
            raise ValueError(f"Invalid bounding box format for {country}")

        return coordinates

    """Получение самолетов по координатам"""

    def get_aeroplanes_by_coordinates(
        self,
        coordinates: dict[str, float],
    ) -> list[Aeroplane]:
        required_keys = {"lamin", "lamax", "lomin", "lomax"}

        if not isinstance(coordinates, dict):
            raise TypeError("Invalid coordinates format")

        if not required_keys.issubset(coordinates):
            raise ValueError("Invalid coordinates format")

        opensky_data = self.opensky.get_data(coordinates)

        if not isinstance(opensky_data, dict):
            raise ValueError("Invalid opensky data format")

        return Aeroplane.cast_to_object_list(opensky_data)

    """Получение самолетов"""

    def get_aeroplanes(self, country: str) -> list[Aeroplane]:

        coordinates = self.get_country_coordinates(country)

        return self.get_aeroplanes_by_coordinates(coordinates)
