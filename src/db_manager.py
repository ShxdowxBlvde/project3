
from typing import Any

from psycopg2.extras import RealDictCursor

from src.database import get_connection


class DBManager:
    """Класс для получения и анализа данных из PostgreSQL"""

    def __init__(self, connection: Any | None = None) -> None:
        self.connection = connection if connection is not None else get_connection()

    def get_countries_and_aeroplanes_count(self) -> list[dict]:
        """Возвращает страны и количество обнаруженных над ними самолётов"""

        query = """
            SELECT
                c.name AS country,
                COUNT(a.id) AS aeroplanes_count
            FROM countries AS c
            LEFT JOIN aeroplanes AS a
                ON c.id = a.country_id
            GROUP BY c.id, c.name
            ORDER BY c.name;
        """

        with self.connection.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(query)
            return [dict(row) for row in cursor.fetchall()]

    def get_all_aeroplanes(self) -> list[dict]:
        """Возвращает все самолёты с указанием страны наблюдения"""

        query = """
            SELECT
                a.icao24,
                a.callsign,
                a.origin_country,
                a.baro_altitude,
                a.velocity,
                a.vertical_rate,
                c.name AS observed_over
            FROM aeroplanes AS a
            JOIN countries AS c
                ON a.country_id = c.id
            ORDER BY a.icao24;
        """

        with self.connection.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(query)
            return [dict(row) for row in cursor.fetchall()]

    def get_avg_speed(self) -> float | None:
        """Возвращает среднюю скорость всех самолётов"""

        query = """
            SELECT AVG(velocity) AS avg_speed
            FROM aeroplanes
            WHERE velocity IS NOT NULL;
        """

        with self.connection.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(query)
            result = cursor.fetchone()

        if result is None or result["avg_speed"] is None:
            return None

        return float(result["avg_speed"])

    def get_aeroplanes_with_higher_speed(self) -> list[dict]:
        """Возвращает самолёты со скоростью выше средней"""

        query = """
            SELECT
                icao24,
                callsign,
                origin_country,
                baro_altitude,
                velocity,
                vertical_rate
            FROM aeroplanes
            WHERE velocity > (
                SELECT AVG(velocity)
                FROM aeroplanes
                WHERE velocity IS NOT NULL
            )
            ORDER BY velocity DESC;
        """

        with self.connection.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(query)
            return [dict(row) for row in cursor.fetchall()]

    def get_aeroplanes_with_keyword(self, keyword: str) -> list[dict]:
        """Возвращает самолёты, позывной которых содержит заданную строку"""

        if not isinstance(keyword, str) or not keyword.strip():
            raise ValueError("Ключевое слово должно быть непустой строкой")

        query = """
            SELECT
                icao24,
                callsign,
                origin_country,
                baro_altitude,
                velocity,
                vertical_rate
            FROM aeroplanes
            WHERE callsign ILIKE %s
            ORDER BY callsign;
        """

        with self.connection.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(query, (f"%{keyword.strip()}%",))
            return [dict(row) for row in cursor.fetchall()]

    def close(self) -> None:
        """Закрывает соединение с базой данных"""

        self.connection.close()
