import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    # Provider selection (default: Open‑Meteo for no‑key usage)
    WEATHER_PROVIDER = os.getenv("WEATHER_PROVIDER", "open-meteo")

    # OpenWeatherMap settings
    OWM_API_KEY = os.getenv("OWM_API_KEY", "")
    OWM_GEOCODE_URL = os.getenv("OWM_GEOCODE_URL", "https://api.openweathermap.org/geo/1.0/direct")
    OWM_WEATHER_URL = os.getenv("OWM_WEATHER_URL", "https://api.openweathermap.org/data/2.5/weather")

    # Open‑Meteo (no API key required)
    OM_GEOCODE_URL = os.getenv("OM_GEOCODE_URL", "https://geocoding-api.open-meteo.com/v1/search")
    OM_FORECAST_URL = os.getenv("OM_FORECAST_URL", "https://api.open-meteo.com/v1/forecast")

    # Caching & rate limiting
    CACHE_TYPE = os.getenv("CACHE_TYPE", "SimpleCache")
    CACHE_DEFAULT_TIMEOUT = int(os.getenv("CACHE_DEFAULT_TIMEOUT", "300"))  # seconds
    RATELIMIT_DEFAULT = os.getenv("RATELIMIT_DEFAULT", "60 per minute")

    # Request reliability
    REQUEST_TIMEOUT = float(os.getenv("REQUEST_TIMEOUT", "5.0"))
    REQUEST_RETRIES = int(os.getenv("REQUEST_RETRIES", "2"))
