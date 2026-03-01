"""
weather/views.py
─────────────────────────────────────────────────────────────────────────────
All weather logic lives here:
  • Server-side OpenWeather API calls via `requests`
  • Kelvin → Celsius conversion
  • Unix timestamp → human-readable sunrise/sunset
  • Granular HTTP error handling (404, 401, 429, 5xx)
  • Network exception handling (Timeout, ConnectionError)
  • Input sanitisation
"""

import logging
import requests

from datetime import datetime, timezone
from decouple import config
from django.shortcuts import render


logger = logging.getLogger(__name__)

OPENWEATHER_BASE_URL = "https://api.openweathermap.org/data/2.5/weather"
API_KEY = config("OPENWEATHER_API_KEY", default="")


# ─── Helper Functions ─────────────────────────────────────────────────────────

def kelvin_to_celsius(kelvin: float) -> float:
    """Convert a Kelvin temperature to Celsius, rounded to 1 decimal place."""
    return round(kelvin - 273.15, 1)


def kelvin_to_fahrenheit(kelvin: float) -> float:
    """Convert a Kelvin temperature to Fahrenheit, rounded to 1 decimal place."""
    return round((kelvin - 273.15) * 9 / 5 + 32, 1)


def format_unix_time(unix_ts: int, tz_offset_seconds: int) -> str:
    """
    Convert a UTC Unix timestamp to a local 12-hour clock string,
    applying the city's UTC offset from the API response.
    """
    local_epoch = unix_ts + tz_offset_seconds
    dt = datetime.fromtimestamp(local_epoch, tz=timezone.utc)
    return dt.strftime("%I:%M %p")


def get_wind_direction(degrees: float) -> str:
    """Convert wind bearing degrees to a compass direction label."""
    directions = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
    index = round(degrees / 45) % 8
    return directions[index]


def parse_weather_data(data: dict) -> dict:
    """
    Extract, rename, and transform the raw OpenWeather JSON payload into
    a clean context dictionary for the Django template.
    """
    main     = data["main"]
    wind     = data.get("wind", {})
    sys_info = data.get("sys", {})
    tz       = data.get("timezone", 0)      # UTC offset in seconds
    weather  = data["weather"][0]

    temp_k      = main["temp"]
    feels_k     = main["feels_like"]
    temp_min_k  = main["temp_min"]
    temp_max_k  = main["temp_max"]

    wind_deg   = wind.get("deg", 0)
    wind_speed = round(wind.get("speed", 0), 1)   # m/s from API

    return {
        # Location
        "city"         : data["name"],
        "country"      : sys_info.get("country", "--"),

        # Temperature
        "temp_c"       : kelvin_to_celsius(temp_k),
        "temp_f"       : kelvin_to_fahrenheit(temp_k),
        "feels_like_c" : kelvin_to_celsius(feels_k),
        "feels_like_f" : kelvin_to_fahrenheit(feels_k),
        "temp_min_c"   : kelvin_to_celsius(temp_min_k),
        "temp_max_c"   : kelvin_to_celsius(temp_max_k),

        # Sky conditions
        "description"  : weather["description"].title(),
        "icon_code"    : weather["icon"],             # e.g. "10d", "01n"

        # Atmosphere
        "humidity"     : main["humidity"],            # %
        "pressure"     : main["pressure"],            # hPa
        "visibility"   : data.get("visibility", 0) // 1000,  # metres → km

        # Wind
        "wind_speed"   : wind_speed,                 # m/s
        "wind_speed_kph": round(wind_speed * 3.6, 1),# km/h
        "wind_dir"     : get_wind_direction(wind_deg),

        # Sun times (local)
        "sunrise"      : format_unix_time(sys_info["sunrise"], tz),
        "sunset"       : format_unix_time(sys_info["sunset"], tz),

        # Cloud cover
        "cloudiness"   : data.get("clouds", {}).get("all", 0),  # %
    }


# ─── View ─────────────────────────────────────────────────────────────────────

def index(request):
    """
    Main (and only) view for the weather app.
    - GET  → renders the empty search page
    - POST → calls OpenWeather, parses the result, renders weather card
    """
    context = {
        "weather" : None,
        "error"   : None,
        "city_q"  : "",     # repopulate the search field after submission
    }

    if request.method != "POST":
        return render(request, "weather/index.html", context)

    # ── 1. Input sanitisation ────────────────────────────────────────────────
    city = request.POST.get("city", "").strip()
    context["city_q"] = city

    if not city:
        context["error"] = "Please enter a city name before searching."
        return render(request, "weather/index.html", context)

    if len(city) > 100:
        context["error"] = "City name is too long. Please enter a valid name."
        return render(request, "weather/index.html", context)

    # ── 2. API call ──────────────────────────────────────────────────────────
    params = {
        "q"     : city,
        "appid" : API_KEY,
    }

    try:
        response = requests.get(
            OPENWEATHER_BASE_URL,
            params=params,
            timeout=8,      # seconds — fail fast, never hang the user
        )

        # ── 3. HTTP status dispatch ──────────────────────────────────────────
        if response.status_code == 200:
            context["weather"] = parse_weather_data(response.json())

        elif response.status_code == 404:
            # The city literally does not exist in OWM's database
            context["error"] = (
                f"City <strong>'{city}'</strong> was not found. "
                "Check the spelling or try a nearby major city."
            )

        elif response.status_code == 401:
            # Bad API key — log internally, show generic message to user
            logger.error("OpenWeather 401: Invalid API key. Check OPENWEATHER_API_KEY in .env")
            context["error"] = (
                "Weather service configuration error. "
                "Please contact the site administrator."
            )

        elif response.status_code == 429:
            logger.warning("OpenWeather 429: Rate limit exceeded.")
            context["error"] = (
                "Too many requests to the weather service. "
                "Please wait a moment and try again."
            )

        else:
            # 500, 503, etc.
            logger.error("OpenWeather HTTP %s for city '%s'", response.status_code, city)
            context["error"] = (
                f"Weather service returned an error (HTTP {response.status_code}). "
                "Please try again shortly."
            )

    except requests.exceptions.Timeout:
        logger.warning("OpenWeather request timed out for city '%s'", city)
        context["error"] = (
            "⏱ The weather service is taking too long to respond. "
            "Please try again in a few seconds."
        )

    except requests.exceptions.ConnectionError:
        logger.error("OpenWeather connection error — no network?")
        context["error"] = (
            "🔌 Could not connect to the weather service. "
            "Check your internet connection and try again."
        )

    except (KeyError, ValueError, TypeError) as exc:
        # Unexpected JSON shape — should never happen but handle gracefully
        logger.exception("Failed to parse OpenWeather response: %s", exc)
        context["error"] = (
            "Received an unexpected response from the weather service. "
            "Please try again."
        )

    return render(request, "weather/index.html", context)
