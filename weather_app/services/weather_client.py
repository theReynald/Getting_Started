import requests
from requests import HTTPError
from typing import Optional
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


class WeatherClientError(Exception):
    pass


class CityNotFoundError(WeatherClientError):
    pass


class QuotaExceededError(WeatherClientError):
    pass


class WeatherClient:
    """Fetch current weather for a city using OpenWeatherMap with geocoding."""

    def __init__(self, config):
        """config can be a Config class or Flask app.config mapping."""
        cfg_get = getattr(config, "get", None)
        get = (lambda k, d=None: cfg_get(k, d)) if callable(cfg_get) else (lambda k, d=None: getattr(config, k, d))

        # General config
        self.provider = (get("WEATHER_PROVIDER", "open-meteo") or "").lower()
        # OWM config
        self.api_key = get("OWM_API_KEY", "")
        self.geocode_url = get("OWM_GEOCODE_URL", "https://api.openweathermap.org/geo/1.0/direct")
        self.weather_url = get("OWM_WEATHER_URL", "https://api.openweathermap.org/data/2.5/weather")
        # Open‑Meteo config
        self.om_geocode_url = get("OM_GEOCODE_URL", "https://geocoding-api.open-meteo.com/v1/search")
        self.om_forecast_url = get("OM_FORECAST_URL", "https://api.open-meteo.com/v1/forecast")
        self.timeout = float(get("REQUEST_TIMEOUT", 5.0))

        retry = Retry(
            total=int(get("REQUEST_RETRIES", 2)),
            backoff_factor=0.3,
            status_forcelist=(429, 500, 502, 503, 504),
            allowed_methods=frozenset(["GET"]),
        )
        adapter = HTTPAdapter(max_retries=retry)
        self.session = requests.Session()
        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)

    def fetch_current(self, city: str, units: str = "metric", lang: str = "en"):
        city = (city or "").strip()
        if len(city) < 2:
            raise CityNotFoundError("City name is required.")
        # Choose provider: explicit or fallback to Open‑Meteo if no OWM key
        provider = self.provider
        if provider not in ("openweathermap", "open-meteo"):
            provider = "open-meteo"
        if provider == "openweathermap" and not self.api_key:
            provider = "open-meteo"

        if provider == "open-meteo":
            return self._fetch_current_open_meteo(city, units, lang)

        # Otherwise use OpenWeatherMap
        if not self.api_key:
            raise WeatherClientError("OpenWeatherMap API key missing. Set OWM_API_KEY or switch WEATHER_PROVIDER to open-meteo.")

        # Geocode the city name to lat/lon
        g_params = {"q": city, "limit": 1, "appid": self.api_key}
        g_resp = self.session.get(self.geocode_url, params=g_params, timeout=self.timeout)
        if g_resp.status_code == 429:
            raise QuotaExceededError("Rate limit exceeded.")
        if g_resp.status_code in (401, 403):
            raise WeatherClientError("Invalid or unauthorized OpenWeatherMap API key.")
        try:
            g_resp.raise_for_status()
        except HTTPError as e:
            raise WeatherClientError(f"Geocoding failed: {e}") from e
        places = g_resp.json()
        if not places:
            raise CityNotFoundError("City not found.")
        place = places[0]
        lat = place.get("lat")
        lon = place.get("lon")
        name = place.get("name")
        state = place.get("state")
        country = place.get("country")
        display_name = ", ".join([p for p in [name, state, country] if p])

        # Fetch current weather by coordinates
        w_params = {"lat": lat, "lon": lon, "units": units, "lang": lang, "appid": self.api_key}
        w_resp = self.session.get(self.weather_url, params=w_params, timeout=self.timeout)
        if w_resp.status_code == 429:
            raise QuotaExceededError("Rate limit exceeded.")
        if w_resp.status_code in (401, 403):
            raise WeatherClientError("Invalid or unauthorized OpenWeatherMap API key.")
        try:
            w_resp.raise_for_status()
        except HTTPError as e:
            raise WeatherClientError(f"Weather request failed: {e}") from e
        w = w_resp.json()

        weather = (w.get("weather") or [{}])[0]
        main = w.get("main") or {}
        wind = w.get("wind") or {}
        icon_code = weather.get("icon")
        icon_url = f"https://openweathermap.org/img/wn/{icon_code}@2x.png" if icon_code else None

        return {
            "city": display_name,
            "lat": lat,
            "lon": lon,
            "description": weather.get("description"),
            "icon": icon_url,
            "temperature": main.get("temp"),
            "feels_like": main.get("feels_like"),
            "humidity": main.get("humidity"),
            "wind_speed": wind.get("speed"),
            "units": units,
            "provider": "openweathermap",
        }

    # ------------------------ Open‑Meteo (no API key) ------------------------
    def _fetch_current_open_meteo(self, city: str, units: str, lang: str):
        # Geocode city
        g_params = {"name": city, "count": 1, "language": lang, "format": "json"}
        g_resp = self.session.get(self.om_geocode_url, params=g_params, timeout=self.timeout)
        if g_resp.status_code == 429:
            raise QuotaExceededError("Rate limit exceeded.")
        try:
            g_resp.raise_for_status()
        except HTTPError as e:
            raise WeatherClientError(f"Geocoding failed: {e}") from e
        g = g_resp.json() or {}
        results = g.get("results") or []
        if not results:
            raise CityNotFoundError("City not found.")
        r = results[0]
        lat = r.get("latitude")
        lon = r.get("longitude")
        name = r.get("name")
        admin1 = r.get("admin1")
        country = r.get("country")
        display_name = ", ".join([p for p in [name, admin1, country] if p])

        # Fetch current weather
        temperature_unit = "fahrenheit" if units == "imperial" else "celsius"
        windspeed_unit = "mph" if units == "imperial" else "ms"
        params = {
            "latitude": lat,
            "longitude": lon,
            "current_weather": True,
            "temperature_unit": temperature_unit,
            "windspeed_unit": windspeed_unit,
            "timezone": "auto",
            # Get humidity hourly to match the current time (if available)
            "hourly": "relativehumidity_2m",
        }
        w_resp = self.session.get(self.om_forecast_url, params=params, timeout=self.timeout)
        if w_resp.status_code == 429:
            raise QuotaExceededError("Rate limit exceeded.")
        try:
            w_resp.raise_for_status()
        except HTTPError as e:
            raise WeatherClientError(f"Weather request failed: {e}") from e
        data = w_resp.json() or {}

        cw = data.get("current_weather") or {}
        temperature = cw.get("temperature")
        wind_speed = cw.get("windspeed")
        weather_code = cw.get("weathercode")
        is_day = cw.get("is_day", 1)
        description = self._om_code_to_text(weather_code)
        icon_rel = self._om_code_to_icon(weather_code, bool(is_day))

        # Attempt to find humidity for the current hour
        humidity = None
        hourly = data.get("hourly") or {}
        times = hourly.get("time") or []
        humidities = hourly.get("relativehumidity_2m") or []
        if times and humidities and cw.get("time") in times:
            try:
                idx = times.index(cw.get("time"))
                humidity = humidities[idx]
            except ValueError:
                pass

        return {
            "city": display_name,
            "lat": lat,
            "lon": lon,
            "description": description,
            "icon": icon_rel,
            "temperature": temperature,
            "feels_like": None,  # Not provided by current_weather; could be added via apparent_temperature
            "humidity": humidity,
            "wind_speed": wind_speed,
            "units": units,
            "provider": "open-meteo",
        }

    def _om_code_to_text(self, code: Optional[int]) -> str:
        mapping = {
            0: "Clear sky",
            1: "Mainly clear",
            2: "Partly cloudy",
            3: "Overcast",
            45: "Fog",
            48: "Depositing rime fog",
            51: "Light drizzle",
            53: "Moderate drizzle",
            55: "Dense drizzle",
            56: "Light freezing drizzle",
            57: "Dense freezing drizzle",
            61: "Slight rain",
            63: "Moderate rain",
            65: "Heavy rain",
            66: "Light freezing rain",
            67: "Heavy freezing rain",
            71: "Slight snow",
            73: "Moderate snow",
            75: "Heavy snow",
            77: "Snow grains",
            80: "Rain showers",
            81: "Moderate rain showers",
            82: "Violent rain showers",
            85: "Snow showers",
            86: "Heavy snow showers",
            95: "Thunderstorm",
            96: "Thunderstorm with slight hail",
            99: "Thunderstorm with heavy hail",
        }
        return mapping.get(int(code) if code is not None else None, "Unknown conditions")

    def _om_code_to_icon(self, code: Optional[int], is_day: bool) -> Optional[str]:
        # Map Open‑Meteo WMO codes to local SVG icons
        day = is_day
        if code is None:
            return None
        c = int(code)
        if c == 0:
            return "/static/icons/clear-day.svg" if day else "/static/icons/clear-night.svg"
        if c in (1, 2):
            return "/static/icons/partly-cloudy-day.svg" if day else "/static/icons/partly-cloudy-night.svg"
        if c in (3,):
            return "/static/icons/cloudy.svg"
        if c in (45, 48):
            return "/static/icons/fog.svg"
        if c in (51, 53, 55, 61, 63, 65, 80, 81, 82):
            return "/static/icons/rain.svg"
        if c in (66, 67):
            return "/static/icons/rain.svg"
        if c in (71, 73, 75, 77, 85, 86):
            return "/static/icons/snow.svg"
        if c in (95, 96, 99):
            return "/static/icons/thunderstorm.svg"
        return None
