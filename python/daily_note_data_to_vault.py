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

load_dotenv()

SCRIPT_DIR = Path(__file__).resolve().parent
VAULT_DIR = (SCRIPT_DIR / "../../../wslider").resolve()

CLOUDFLARE_ACCOUNT_ID = os.environ["CLOUDFLARE_ACCOUNT_ID"]
CLOUDFLARE_DATABASE_ID = os.environ["CLOUDFLARE_DATABASE_ID"]
CLOUDFLARE_API_TOKEN = os.environ["CLOUDFLARE_API_TOKEN"]

now = datetime.now()
today = now.strftime("%Y-%m-%d")


def write_daily_md():
    url = (
        f"https://api.cloudflare.com/client/v4/accounts/"
        f"{CLOUDFLARE_ACCOUNT_ID}/d1/database/{CLOUDFLARE_DATABASE_ID}/query"
    )
    headers = {
        "Authorization": f"Bearer {CLOUDFLARE_API_TOKEN}",
        "Content-Type": "application/json",
    }

    # Fixed: added quotes around date, removed trailing comma
    sql = f"""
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
        FROM day_requests
        WHERE date = '{today}';
    """

    resp = requests.post(url, headers=headers, json={"sql": sql})
    resp.raise_for_status()
    payload = resp.json()

    if not payload.get("success"):
        raise RuntimeError(f"Cloudflare API error: {payload}")

    day_data = payload["result"][0]["results"]

    if not day_data:
        print(f"No data found for {today}")
        return

    md_lines = []

    for day in day_data:
        date = day.get("date") or today          # Fixed: was day.get("")
        day_type = day.get("day_type") or ""
        theme = day.get("theme") or ""
        energy_level = day.get("energy_level") or ""
        step_count = day.get("step_count") or ""
        wins = day.get("wins") or ""
        highlight = day.get("highlight") or ""
        thanks = day.get("thanks") or ""
        contact = day.get("contact") or ""
        lat = day.get("lat") or ""
        lon = day.get("lon") or ""
        temp_f = day.get("temp_f") or ""

        md_lines.append("---")
        md_lines.append(f"### **Date:** {date}")
        md_lines.append(f"### **Type:** {day_type}")
        md_lines.append(f"### **Theme:** {theme}")
        md_lines.append("")
        md_lines.append(f"### **Energy Level:** {energy_level}")
        md_lines.append(f"### **Steps:** {step_count}")
        md_lines.append("")
        md_lines.append(f"### **Wins:** {wins}")
        md_lines.append("")
        md_lines.append(f"### **Highlight:** {highlight}")
        md_lines.append("")
        md_lines.append(f"### **Thanks:** {thanks}")
        md_lines.append("")
        md_lines.append(f"### **Contacts:** {contact}")
        md_lines.append("")
        md_lines.append(f"### **Lat:** {lat}")
        md_lines.append(f"### **Lon:** {lon}")
        md_lines.append(f"### **Temp F:** {temp_f}")
        md_lines.append("")

    # Only add the iframe once (when creating the file for the first time)
    iframe = "<iframe src='https://williamslider.com/daily' style='width: 100%; height: 100vh;'></iframe>"

    output_path = VAULT_DIR / f"{today}.md"
    new_content = "\n".join(md_lines)

    if output_path.exists():
        existing = output_path.read_text(encoding="utf-8")
        
        # Simple check: skip if this date's block already appears to be present
        if f"### **Date:** {today}" in existing:
            print(f"Data for {today} already exists in {output_path.name}. Skipping.")
            return

        # Prepend new content
        combined = new_content + "\n\n" + existing.rstrip("\n") + "\n"
    else:
        combined = new_content + "\n\n" + iframe + "\n"

    output_path.write_text(combined, encoding="utf-8")
    print(f"Wrote {len(day_data)} day(s) to {output_path}")


if __name__ == "__main__":
    write_daily_md()