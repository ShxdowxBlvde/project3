
from unittest.mock import MagicMock

import pytest

from src.db_manager import DBManager


@pytest.fixture
def mock_connection():
    return MagicMock()


@pytest.fixture
def db_manager(mock_connection):
    return DBManager(connection=mock_connection)


def test_get_countries_and_aeroplanes_count(db_manager, mock_connection):
    expected = [
        {"country": "France", "aeroplanes_count": 120},
        {"country": "Germany", "aeroplanes_count": 250},
    ]

    cursor = mock_connection.cursor.return_value.__enter__.return_value
    cursor.fetchall.return_value = expected

    result = db_manager.get_countries_and_aeroplanes_count()

    assert result == expected
    cursor.execute.assert_called_once()


def test_get_all_aeroplanes(db_manager, mock_connection):
    expected = [
        {
            "icao24": "abc123",
            "callsign": "ACA123",
            "origin_country": "Canada",
            "baro_altitude": 10000.0,
            "velocity": 230.0,
            "vertical_rate": 2.0,
            "observed_over": "Germany",
        }
    ]

    cursor = mock_connection.cursor.return_value.__enter__.return_value
    cursor.fetchall.return_value = expected

    result = db_manager.get_all_aeroplanes()

    assert result == expected
    cursor.execute.assert_called_once()


def test_get_avg_speed(db_manager, mock_connection):
    cursor = mock_connection.cursor.return_value.__enter__.return_value
    cursor.fetchone.return_value = {"avg_speed": 220.5}

    result = db_manager.get_avg_speed()

    assert result == 220.5


def test_get_avg_speed_without_data(db_manager, mock_connection):
    cursor = mock_connection.cursor.return_value.__enter__.return_value
    cursor.fetchone.return_value = {"avg_speed": None}

    result = db_manager.get_avg_speed()

    assert result is None


def test_get_aeroplanes_with_higher_speed(db_manager, mock_connection):
    expected = [
        {
            "icao24": "abc123",
            "callsign": "ACA123",
            "origin_country": "Canada",
            "baro_altitude": 10000.0,
            "velocity": 300.0,
            "vertical_rate": 1.0,
        }
    ]

    cursor = mock_connection.cursor.return_value.__enter__.return_value
    cursor.fetchall.return_value = expected

    result = db_manager.get_aeroplanes_with_higher_speed()

    assert result == expected
    cursor.execute.assert_called_once()


def test_get_aeroplanes_with_keyword(db_manager, mock_connection):
    expected = [
        {
            "icao24": "abc123",
            "callsign": "ACA123",
            "origin_country": "Canada",
            "baro_altitude": 10000.0,
            "velocity": 230.0,
            "vertical_rate": 2.0,
        }
    ]

    cursor = mock_connection.cursor.return_value.__enter__.return_value
    cursor.fetchall.return_value = expected

    result = db_manager.get_aeroplanes_with_keyword("ACA")

    assert result == expected
    cursor.execute.assert_called_once_with(
        cursor.execute.call_args.args[0],
        ("%ACA%",),
    )


@pytest.mark.parametrize("keyword", ["", " ", "\t", "\n"])
def test_get_aeroplanes_with_empty_keyword(db_manager, keyword):
    with pytest.raises(ValueError):
        db_manager.get_aeroplanes_with_keyword(keyword)


def test_close(db_manager, mock_connection):
    db_manager.close()

    mock_connection.close.assert_called_once()
