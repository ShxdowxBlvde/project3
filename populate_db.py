import requests
import time
from typing import Any

from psycopg2.extensions import cursor

from src.api import AeroplanesAPI
from src.aeroplane import Aeroplane
from src.database import get_connection, initialize_database


COUNTRIES = [
    "Germany",
    "France",
    "Canada",
    "Russia",
    "Poland",
    "Spain",
    "Sweden",
    "USA",
    "UK",
    "Australia",
]


def save_country(
    db_cursor: cursor,
    country: str,
    coordinates: dict[str, float],
) -> int:
    """Сохраняет страну и возвращает её ID"""

    query = """
        INSERT INTO countries (name, lamin, lamax, lomin, lomax)
        VALUES (%s, %s, %s, %s, %s)
        ON CONFLICT (name)
        DO UPDATE SET
            lamin = EXCLUDED.lamin,
            lamax = EXCLUDED.lamax,
            lomin = EXCLUDED.lomin,
            lomax = EXCLUDED.lomax
        RETURNING id;
    """

    db_cursor.execute(
        query,
        (
            country,
            coordinates["lamin"],
            coordinates["lamax"],
            coordinates["lomin"],
            coordinates["lomax"],
        ),
    )

    result = db_cursor.fetchone()

    if result is None:
        raise RuntimeError(f"Не удалось сохранить страну {country}")

    return result[0]


def save_aeroplanes(
    db_cursor: cursor,
    aeroplanes: list[Aeroplane],
    country_id: int,
) -> int:
    """Сохраняет самолёты для указанной страны"""

    query = """
        INSERT INTO aeroplanes (
            icao24,
            callsign,
            origin_country,
            baro_altitude,
            velocity,
            vertical_rate,
            country_id
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (country_id, icao24)
        DO UPDATE SET
            callsign = EXCLUDED.callsign,
            origin_country = EXCLUDED.origin_country,
            baro_altitude = EXCLUDED.baro_altitude,
            velocity = EXCLUDED.velocity,
            vertical_rate = EXCLUDED.vertical_rate;
    """

    saved_count = 0

    for aeroplane in aeroplanes:
        db_cursor.execute(
            query,
            (
                aeroplane.icao24,
                aeroplane.callsign,
                aeroplane.origin_country,
                aeroplane.baro_altitude,
                aeroplane.velocity,
                aeroplane.vertical_rate,
                country_id,
            ),
        )

        saved_count += 1

    return saved_count


def populate_database() -> None:
    """Получает данные через API и сохраняет их в PostgreSQL."""

    api = AeroplanesAPI()

    initialize_database()
    connection = get_connection()

    try:
        for index, country in enumerate(COUNTRIES):

            # Соблюдаем интервал между запросами к Nominatim.
            if index > 0:
                time.sleep(1)

            print(f"\nПолучение данных: {country}")

            # Получаем данные через API.
            try:
                coordinates = api.get_country_coordinates(country)

                aeroplanes = api.get_aeroplanes_by_coordinates(
                    coordinates
                )

            except (requests.RequestException, ValueError) as error:
                print(f"Ошибка получения данных для {country}: {error}")
                print("Переходим к следующей стране.")
                continue

            print(f"Найдено самолётов: {len(aeroplanes)}")

            # Сохраняем данные текущей страны.
            with connection:
                with connection.cursor() as db_cursor:

                    country_id = save_country(
                        db_cursor,
                        country,
                        coordinates,
                    )

                    saved_count = save_aeroplanes(
                        db_cursor,
                        aeroplanes,
                        country_id,
                    )

            print(
                f"{country}: сохранено/обновлено "
                f"{saved_count} записей"
            )

        print("\nОбработка стран завершена!")

    finally:
        connection.close()


if __name__ == "__main__":
    populate_database()
