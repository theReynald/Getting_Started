from flask import Blueprint, render_template, request, current_app, jsonify
from ..services.weather_client import WeatherClient, WeatherClientError, CityNotFoundError, QuotaExceededError
from ..app import cache, limiter

bp = Blueprint("main", __name__)


@bp.get("/")
def index():
    return render_template("index.html")


@bp.get("/weather")
@limiter.limit("30 per minute")
def weather():
    city = (request.args.get("city") or "").strip()
    units = request.args.get("units", "metric")
    lang = request.args.get("lang", "en")

    client = WeatherClient(current_app.config)

    try:
        cache_key = f"weather:{city}:{units}:{lang}"
        cached = cache.get(cache_key)
        if cached is None:
            result = client.fetch_current(city=city, units=units, lang=lang)
            cache.set(cache_key, result, timeout=current_app.config["CACHE_DEFAULT_TIMEOUT"])
        else:
            result = cached

        return jsonify({"ok": True, "data": result})
    except CityNotFoundError:
        return jsonify({"ok": False, "error": "City not found"}), 404
    except QuotaExceededError:
        return jsonify({"ok": False, "error": "Rate limited"}), 429
    except WeatherClientError as e:
        return jsonify({"ok": False, "error": str(e)}), 400
    except Exception:
        return jsonify({"ok": False, "error": "Unexpected error"}), 500
