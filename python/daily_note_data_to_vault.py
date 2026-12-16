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

URL = (
    f"https://api.cloudflare.com/client/v4/accounts/"
    f"{CLOUDFLARE_ACCOUNT_ID}/d1/database/{CLOUDFLARE_DATABASE_ID}/query"
)

HEADERS = {
    "Authorization": f"Bearer {CLOUDFLARE_API_TOKEN}",
    "Content-Type": "application/json",
}


def fetch_contacts(date: str) -> list[dict]:
    sql = """
        SELECT c.name AS name, dc.method AS method, dc.notes AS notes
        FROM day_contacts dc
        INNER JOIN contacts c ON dc.contact_id = c.contact_id
        WHERE dc.date = ?
        ORDER BY name ASC
        LIMIT 50;
    """
    resp = requests.post(URL, headers=HEADERS, json={"sql": sql, "params": [date]})
    resp.raise_for_status()
    payload = resp.json()
    if not payload.get("success"):
        raise RuntimeError(f"Cloudflare API error: {payload}")
    return payload["result"][0]["results"] or []


def build_day_markdown(day: dict, contacts: list[dict]) -> str:
    date = day.get("date") or ""
    lines = [
        "---",
        f"### **Date:** {date}",
        f"### **Highlight:** {day.get('highlight') or ''}",
        "",
        f"### **Type:** {day.get('day_type') or ''}",
        f"### **Theme:** {day.get('theme') or ''}",
        "",
        f"### **Wins:** {day.get('wins') or ''}",
        "",
        f"### **Thanks:** {day.get('thanks') or ''}",
        "",
        f"### **Energy Level:** {day.get('energy_level') or ''}",
        f"### **Steps:** {day.get('step_count') or ''}",
        "",
        f"### **Lat:** {day.get('lat') or ''}",
        f"### **Lon:** {day.get('lon') or ''}",
        f"### **Temp F:** {day.get('temp_f') or ''}",
        "",
    ]

    if contacts:
        lines.append("### **Contacts**")
        lines.append("")
        for c in contacts:
            lines.extend([
                f"- #### **Name:** {c.get('name') or ''}",
                f"- #### **Method:** {c.get('method') or ''}",
                f"- #### **Notes:** {c.get('notes') or ''}",
                "",
            ])

    return "\n".join(lines).rstrip() + "\n"


def write_daily_md():
    # Ensure weather data is updated first
    add_weather_data()

    today = datetime.now().strftime("%Y-%m-%d")

    day_sql = """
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

    day_resp = requests.post(URL, headers=HEADERS, json={"sql": day_sql, "params": [today]})
    day_resp.raise_for_status()
    day_payload = day_resp.json()

    if not day_payload.get("success"):
        raise RuntimeError(f"Cloudflare API error: {day_payload}")

    days_data = day_payload["result"][0]["results"]

    if not days_data:
        print("No pending days found.")
        return

    for day in days_data:
        date = day.get("date")
        if not date:
            continue

        contacts = fetch_contacts(date)
        content = build_day_markdown(day, contacts)
        output_path = DAILY_DB_DIR / f"{date}-db.md"
        marker = f"### **Date:** {date}"

        wrote = False

        if output_path.exists():
            existing = output_path.read_text(encoding="utf-8")
            if marker in existing:
                print(f"{date}: already present — marking written.")
                wrote = True
            else:
                output_path.write_text(content, encoding="utf-8")
                print(f"{date}: updated file.")
                wrote = True
        else:
            output_path.write_text(content, encoding="utf-8")
            print(f"{date}: created new file.")
            wrote = True

        if wrote:
            sql_update = "UPDATE days SET md_written = 1 WHERE date = ?;"
            upd = requests.post(
                URL,
                headers=HEADERS,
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