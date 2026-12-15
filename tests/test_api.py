
import requests
from unittest.mock import Mock, patch

import pytest

from src.api import NominatimAPI, OpenSkyAPI, AeroplanesAPI
from src.aeroplane import Aeroplane


# ============================================================
# NominatimAPI
# ============================================================


@patch("src.api.requests.get")
def test_nominatim_get_data(mock_get):
    expected_data = [
        {"boundingbox": ["50.0", "55.0", "5.0", "10.0"]}
    ]

    mock_response = Mock()
    mock_response.json.return_value = expected_data
    mock_get.return_value = mock_response

    api = NominatimAPI()
    result = api.get_data({"country": "Germany"})

    assert result == expected_data

    mock_get.assert_called_once_with(
        api.base_url,
        params={"country": "Germany"},
        headers=api.headers,
        timeout=(5, 30),
    )
    mock_response.raise_for_status.assert_called_once()


@patch("src.api.requests.get")
def test_nominatim_http_error(mock_get):
    mock_response = Mock()
    mock_response.raise_for_status.side_effect = requests.HTTPError(
        "HTTP error"
    )
    mock_get.return_value = mock_response

    api = NominatimAPI()

    with pytest.raises(requests.HTTPError):
        api.get_data({"country": "Germany"})


# ============================================================
# OpenSkyAPI
# ============================================================


@patch("src.api.requests.get")
def test_opensky_get_data(mock_get):
    expected_data = {"states": []}

    mock_response = Mock()
    mock_response.json.return_value = expected_data
    mock_get.return_value = mock_response

    api = OpenSkyAPI()
    result = api.get_data({"lamin": 50.0})

    assert result == expected_data

    mock_get.assert_called_once_with(
        api.base_url,
        params={"lamin": 50.0},
        headers=api.headers,
        timeout=(5, 30),
    )
    mock_response.raise_for_status.assert_called_once()


@patch("src.api.requests.get")
def test_opensky_http_error(mock_get):
    mock_response = Mock()
    mock_response.raise_for_status.side_effect = requests.HTTPError(
        "HTTP error"
    )
    mock_get.return_value = mock_response

    api = OpenSkyAPI()

    with pytest.raises(requests.HTTPError):
        api.get_data({"lamin": 50.0})


# ============================================================
# AeroplanesAPI: get_country_coordinates
# ============================================================


def test_get_country_coordinates():
    api = AeroplanesAPI()

    api.nominatim.get_data = Mock(
        return_value=[
            {
                "boundingbox": [
                    "47.2",
                    "55.1",
                    "5.8",
                    "15.0",
                ]
            }
        ]
    )

    result = api.get_country_coordinates("Germany")

    assert result == {
        "lamin": 47.2,
        "lamax": 55.1,
        "lomin": 5.8,
        "lomax": 15.0,
    }

    api.nominatim.get_data.assert_called_once_with(
        {
            "country": "Germany",
            "format": "json",
            "limit": 1,
        }
    )


def test_get_country_coordinates_strips_country_name():
    api = AeroplanesAPI()

    api.nominatim.get_data = Mock(
        return_value=[
            {"boundingbox": ["47.2", "55.1", "5.8", "15.0"]}
        ]
    )

    api.get_country_coordinates(" Germany ")

    api.nominatim.get_data.assert_called_once_with(
        {
            "country": "Germany",
            "format": "json",
            "limit": 1,
        }
    )


def test_get_country_coordinates_with_empty_response():
    api = AeroplanesAPI()
    api.nominatim.get_data = Mock(return_value=[])

    with pytest.raises(ValueError):
        api.get_country_coordinates("Unknown country")


def test_get_country_coordinates_without_boundingbox():
    api = AeroplanesAPI()

    api.nominatim.get_data = Mock(
        return_value=[{"display_name": "Germany"}]
    )

    with pytest.raises(ValueError):
        api.get_country_coordinates("Germany")


@pytest.mark.parametrize(
    "boundingbox",
    [
        ["47.2", "55.1", "5.8"],
        ["47.2", "55.1", "5.8", "15.0", "20.0"],
        ["invalid", "55.1", "5.8", "15.0"],
        ["55.1", "47.2", "5.8", "15.0"],
        ["47.2", "55.1", "15.0", "5.8"],
    ],
)
def test_get_country_coordinates_with_invalid_boundingbox(boundingbox):
    api = AeroplanesAPI()

    api.nominatim.get_data = Mock(
        return_value=[{"boundingbox": boundingbox}]
    )

    with pytest.raises(ValueError):
        api.get_country_coordinates("Germany")


def test_get_country_coordinates_with_non_string_country():
    api = AeroplanesAPI()

    with pytest.raises(TypeError):
        api.get_country_coordinates(123)


def test_get_country_coordinates_with_empty_country():
    api = AeroplanesAPI()

    with pytest.raises(ValueError):
        api.get_country_coordinates("   ")


# ============================================================
# AeroplanesAPI: get_aeroplanes_by_coordinates
# ============================================================


def test_get_aeroplanes_by_coordinates():
    api = AeroplanesAPI()

    coordinates = {
        "lamin": 50.0,
        "lamax": 55.0,
        "lomin": 5.0,
        "lomax": 10.0,
    }

    api.opensky.get_data = Mock(return_value={"states": []})

    result = api.get_aeroplanes_by_coordinates(coordinates)

    assert result == []

    api.opensky.get_data.assert_called_once_with(coordinates)


def test_get_aeroplanes_by_coordinates_returns_objects():
    api = AeroplanesAPI()

    coordinates = {
        "lamin": 50.0,
        "lamax": 55.0,
        "lomin": 5.0,
        "lomax": 10.0,
    }

    api.opensky.get_data = Mock(
        return_value={
            "states": [
                [
                    "3c675a",
                    "DLH123",
                    "Germany",
                    None,
                    None,
                    None,
                    None,
                    10000.0,
                    None,
                    250.0,
                    None,
                    0.0,
                ]
            ]
        }
    )

    result = api.get_aeroplanes_by_coordinates(coordinates)

    assert len(result) == 1
    assert isinstance(result[0], Aeroplane)
    assert result[0].icao24 == "3c675a"
    assert result[0].callsign == "DLH123"
    assert result[0].origin_country == "Germany"


def test_get_aeroplanes_by_coordinates_without_required_keys():
    api = AeroplanesAPI()

    coordinates = {
        "lamin": 50.0,
        "lamax": 55.0,
    }

    with pytest.raises(ValueError):
        api.get_aeroplanes_by_coordinates(coordinates)


def test_get_aeroplanes_by_coordinates_with_invalid_type():
    api = AeroplanesAPI()

    with pytest.raises(TypeError):
        api.get_aeroplanes_by_coordinates("Germany")


def test_get_aeroplanes_by_coordinates_with_invalid_opensky_response():
    api = AeroplanesAPI()

    api.opensky.get_data = Mock(return_value=[])

    coordinates = {
        "lamin": 50.0,
        "lamax": 55.0,
        "lomin": 5.0,
        "lomax": 10.0,
    }

    with pytest.raises(ValueError):
        api.get_aeroplanes_by_coordinates(coordinates)


# ============================================================
# AeroplanesAPI: get_aeroplanes
# ============================================================


def test_get_aeroplanes():
    api = AeroplanesAPI()

    coordinates = {
        "lamin": 50.0,
        "lamax": 55.0,
        "lomin": 5.0,
        "lomax": 10.0,
    }

    api.get_country_coordinates = Mock(return_value=coordinates)
    api.get_aeroplanes_by_coordinates = Mock(return_value=[])

    result = api.get_aeroplanes("Germany")

    assert result == []

    api.get_country_coordinates.assert_called_once_with("Germany")
    api.get_aeroplanes_by_coordinates.assert_called_once_with(coordinates)


def test_get_aeroplanes_returns_objects():
    api = AeroplanesAPI()

    coordinates = {
        "lamin": 50.0,
        "lamax": 55.0,
        "lomin": 5.0,
        "lomax": 10.0,
    }

    api.get_country_coordinates = Mock(return_value=coordinates)

    expected_plane = Aeroplane(
        icao24="3c675a",
        callsign="DLH123",
        origin_country="Germany",
        baro_altitude=10000.0,
        velocity=250.0,
        vertical_rate=0.0,
    )

    api.get_aeroplanes_by_coordinates = Mock(
        return_value=[expected_plane]
    )

    result = api.get_aeroplanes("Germany")

    assert result == [expected_plane]
    assert isinstance(result[0], Aeroplane)
