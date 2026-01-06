from weather_app.app import create_app


def test_index_ok():
    app = create_app()
    client = app.test_client()
    r = client.get("/")
    assert r.status_code == 200


def test_weather_route_with_stub(monkeypatch):
    app = create_app()
    client = app.test_client()

    from weather_app.services import weather_client

    def fake_fetch_current(self, city, units="metric", lang="en"):
        return {
            "city": "Paris, FR",
            "description": "clear sky",
            "icon": "https://openweathermap.org/img/wn/01d@2x.png",
            "temperature": 20,
            "feels_like": 19,
            "humidity": 40,
            "wind_speed": 3,
            "units": units,
            "provider": "openweathermap",
        }

    monkeypatch.setattr(weather_client.WeatherClient, "fetch_current", fake_fetch_current)

    r = client.get("/weather?city=Paris&units=metric")
    assert r.status_code == 200
    data = r.get_json()
    assert data["ok"] is True
    assert data["data"]["city"].startswith("Paris")
