"""
Enriches Cloudflare D1 days table with weather data :

- uses date lat lon
- wx_data col in days table (prevent wrtiting all rows each time)
    - find rows where wx_data = 0 
- api call to get weather data
- sqlite query to write to D1

- python/daily_note_data_to_vault.py - ensure that temp_f is written

"""


import os
import requests
import openmeteo_requests
import requests_cache

from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv
from retry_requests import retry

load_dotenv()

CLOUDFLARE_ACCOUNT_ID = os.environ["CLOUDFLARE_ACCOUNT_ID"]
CLOUDFLARE_DATABASE_ID = os.environ["CLOUDFLARE_DATABASE_ID"]
CLOUDFLARE_API_TOKEN = os.environ["CLOUDFLARE_API_TOKEN"]

WX_API_KEY = os.environ["WX_API_KEY"]