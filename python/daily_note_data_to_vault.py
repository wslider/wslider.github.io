"""
V1. Append to Daily Note in Obsidian Vault
- create markdown
    - request from Cloudflare D1 days table
    - write markdown
- append to the correct markdown file in wslider vault
    - yyyy-mm-dd date needs to match
    - ignore dates already written before 
        - .bat will automatically run at the end of the day (or the next day on login to local laptop)
        - allow for manual run of .bat ?  
- .bat to run the python file on local
- sync is already set up via cloudflare r2
"""

import os
import requests
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

from weather_data import add_weather_data

load_dotenv()

SCRIPT_DIR = Path(__file__).resolve().parent
VAULT_DIR = (SCRIPT_DIR / "../../../wslider").resolve()
DAILY_DB_DIR = VAULT_DIR / "daily_db"

CLOUDFLARE_ACCOUNT_ID = os.environ["CLOUDFLARE_ACCOUNT_ID"]
CLOUDFLARE_DATABASE_ID = os.environ["CLOUDFLARE_DATABASE_ID"]
CLOUDFLARE_API_TOKEN = os.environ["CLOUDFLARE_API_TOKEN"]


def write_daily_md():
    # Ensure weather data is updated first
    add_weather_data()

    url = (
        f"https://api.cloudflare.com/client/v4/accounts/"
        f"{CLOUDFLARE_ACCOUNT_ID}/d1/database/{CLOUDFLARE_DATABASE_ID}/query"
    )

    headers = {
        "Authorization": f"Bearer {CLOUDFLARE_API_TOKEN}",
        "Content-Type": "application/json",
    }

    today = datetime.now().strftime("%Y-%m-%d")

    sql = """
        SELECT 
            date, 
            day_type, 
            theme, 
            energy_level, 
            step_count, 
            created_at, 
            wins, 
            highlight, 
            thanks, 
            contact, 
            lat, 
            lon, 
            temp_f
        FROM days
        WHERE md_written = 0
          AND date < ?
        ORDER BY date ASC;
    """

    resp = requests.post(url, headers=headers, json={"sql": sql, "params": [today]})
    resp.raise_for_status()
    payload = resp.json()

    if not payload.get("success"):
        raise RuntimeError(f"Cloudflare API error: {payload}")

    days_data = payload["result"][0]["results"]

    if not days_data:
        print("No pending days found.")
        return

    for day in days_data:
        date = day.get("date") or today
        highlight = day.get("highlight") or ""
        day_type = day.get("day_type") or ""
        theme = day.get("theme") or ""
        wins = day.get("wins") or ""
        thanks = day.get("thanks") or ""
        contact = day.get("contact") or ""
        energy_level = day.get("energy_level") or ""
        step_count = day.get("step_count") or ""
        lat = day.get("lat") or ""
        lon = day.get("lon") or ""
        temp_f = day.get("temp_f") or ""

        md_lines = [
            "---",
            f"### **Date:** {date}",
            f"### **Highlight:** {highlight}",
            "",
            f"### **Type:** {day_type}",
            f"### **Theme:** {theme}",
            "",
            f"### **Wins:** {wins}",
            "",
            f"### **Thanks:** {thanks}",
            "",
            f"### **Contacts:** {contact}",
            "",
            f"### **Energy Level:** {energy_level}",
            f"### **Steps:** {step_count}",
            "",
            f"### **Lat:** {lat}",
            f"### **Lon:** {lon}",
            f"### **Temp F:** {temp_f}",
            "",
        ]

        new_content = "\n".join(md_lines)
        output_path = DAILY_DB_DIR / f"{date}-db.md"
        marker = f"### **Date:** {date}"

        wrote = False

        if output_path.exists():
            existing = output_path.read_text(encoding="utf-8")
            # Avoid duplicate blocks if a previous run wrote the file
            # but failed to mark md_written = 1
            if marker in existing:
                print(f"{date}: already present in file — marking written.")
                wrote = True
            else:
                combined = new_content + "\n\n" + existing.rstrip("\n") + "\n"
                output_path.write_text(combined, encoding="utf-8")
                print(f"{date}: prepended to existing file.")
                wrote = True
        else:
            output_path.write_text(new_content + "\n", encoding="utf-8")
            print(f"{date}: created new file.")
            wrote = True

        # Only mark written if the file was successfully handled
        if wrote:
            sql_update = "UPDATE days SET md_written = 1 WHERE date = ?;"
            upd = requests.post(
                url,
                headers=headers,
                json={"sql": sql_update, "params": [date]},
            )
            upd.raise_for_status()
            upd_payload = upd.json()
            if not upd_payload.get("success"):
                print(f"WARNING: wrote {date} but failed to mark md_written: {upd_payload}")
            else:
                print(f"{date}: marked md_written = 1")

    print(f"Processed {len(days_data)} day(s).")


if __name__ == "__main__":
    write_daily_md()