"""
Enriches Cloudflare D1 days table with weather data.

- Finds rows where wx_api_data = 0 and date < today
- Fetches mean temperature (F) from Open-Meteo archive API
- Writes temp_f + sets wx_api_data = 1
"""

import os
from datetime import datetime
from dotenv import load_dotenv
import requests
import openmeteo_requests
import requests_cache
from retry_requests import retry
import pandas as pd

load_dotenv()

CLOUDFLARE_ACCOUNT_ID = os.environ["CLOUDFLARE_ACCOUNT_ID"]
CLOUDFLARE_DATABASE_ID = os.environ["CLOUDFLARE_DATABASE_ID"]
CLOUDFLARE_API_TOKEN = os.environ["CLOUDFLARE_API_TOKEN"]

# Open-Meteo client (cached forever — historical data doesn't change)
cache_session = requests_cache.CachedSession(".cache", expire_after=-1)
retry_session = retry(cache_session, retries=5, backoff_factor=0.2)
openmeteo = openmeteo_requests.Client(session=retry_session)


def get_weather(lat: float, lon: float, date: str) -> float | None:
    """Return mean temperature (F) for a single date, or None on failure."""
    url = "https://archive-api.open-meteo.com/v1/archive"
    params = {
        "latitude": lat,
        "longitude": lon,
        "start_date": date,
        "end_date": date,
        "daily": "temperature_2m_mean",
        "timezone": "auto",
        "temperature_unit": "fahrenheit",
    }

    try:
        responses = openmeteo.weather_api(url, params=params)
        response = responses[0]
        daily = response.Daily()
        temps = daily.Variables(0).ValuesAsNumpy()
        if temps is None or len(temps) == 0 or pd.isna(temps[0]):
            return None
        return round(float(temps[0]), 1)
    except Exception as e:
        print(f"Weather API error for {date}: {e}")
        return None


def update_db():
    url = (
        f"https://api.cloudflare.com/client/v4/accounts/"
        f"{CLOUDFLARE_ACCOUNT_ID}/d1/database/{CLOUDFLARE_DATABASE_ID}/query"
    )
    headers = {
        "Authorization": f"Bearer {CLOUDFLARE_API_TOKEN}",
        "Content-Type": "application/json",
    }

    today = datetime.now().strftime("%Y-%m-%d")

    sql_select = """
        SELECT date, lat, lon
        FROM days
        WHERE wx_api_data = 0
          AND date < ?
        ORDER BY date ASC;
    """

    resp = requests.post(url, headers=headers, json={"sql": sql_select, "params": [today]})
    resp.raise_for_status()
    payload = resp.json()

    if not payload.get("success"):
        raise RuntimeError(f"Cloudflare API error: {payload}")

    days_data = payload["result"][0]["results"]
    if not days_data:
        print("No days needing weather data.")
        return

    for day in days_data:
        date = day["date"]
        lat = day["lat"]
        lon = day["lon"]

        temp = get_weather(lat, lon, date)
        if temp is None:
            print(f"{date}: no temperature returned, skipping")
            continue

        sql_update = """
            UPDATE days
            SET temp_f = ?,
                wx_api_data = 1
            WHERE date = ?;
        """
        upd = requests.post(
            url,
            headers=headers,
            json={"sql": sql_update, "params": [temp, date]},
        )
        upd.raise_for_status()
        print(f"{date}: {temp:.1f}°F written")


def add_weather_data():
    """Public entry point (call this from daily_note_data_to_vault.py)."""
    update_db()


if __name__ == "__main__":
    add_weather_data()