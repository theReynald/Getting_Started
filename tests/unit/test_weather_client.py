import pytest
from weather_app.services.weather_client import WeatherClient, CityNotFoundError
from weather_app.config import Config


def test_blank_city_raises():
    client = WeatherClient(Config)
    with pytest.raises(CityNotFoundError):
        client.fetch_current("")
