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


def write_daily_md():

    url = (
        f"https://api.cloudflare.com/client/v4/accounts/"
        f"{CLOUDFLARE_ACCOUNT_ID}/d1/database/{CLOUDFLARE_DATABASE_ID}/query"
    )

    headers = {
        "Authorization": f"Bearer {CLOUDFLARE_API_TOKEN}",
        "Content-Type": "application/json",
    }

    today = datetime.now().strftime("%Y-%m-%d")

    # sql query update to previous days where md_written = 0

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
        FROM days
        WHERE md_written = 0
            and date < '{today}'
        ORDER by date ASC;
    """

    resp = requests.post(url, headers=headers, json={"sql": sql})
    resp.raise_for_status()
    payload = resp.json()

    if not payload.get("success"):
        raise RuntimeError(f"Cloudflare API error: {payload}")

    days_data = payload["result"][0]["results"]

    if not days_data:
        print(f"No data found for {today}")
        return

    for day in days_data:
        day.get("date")

        # build markdown for each day

        md_lines = []
   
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

        md_lines.append("---")
        md_lines.append(f"### **Date:** {date}")
        md_lines.append(f"### **Highlight:** {highlight}")
        md_lines.append("")
        md_lines.append(f"### **Type:** {day_type}")
        md_lines.append(f"### **Theme:** {theme}")
        md_lines.append("")
        md_lines.append(f"### **Wins:** {wins}")
        md_lines.append("")
        md_lines.append(f"### **Thanks:** {thanks}")
        md_lines.append("")
        md_lines.append(f"### **Contacts:** {contact}")
        md_lines.append("")
        md_lines.append(f"### **Energy Level:** {energy_level}")
        md_lines.append(f"### **Steps:** {step_count}")
        md_lines.append("")
        md_lines.append(f"### **Lat:** {lat}")
        md_lines.append(f"### **Lon:** {lon}")
        md_lines.append(f"### **Temp F:** {temp_f}")
        md_lines.append("")

        new_content = "\n".join(md_lines)
        output_path = VAULT_DIR / f"{date}.md"
        marker = f"### **Date:** {date}"

        wrote = False

        if output_path.exists():
            existing = output_path.read_text(encoding="utf-8")
            # Edge case: file was written on a previous run but the
            # UPDATE md_written = 1 failed (network error, crash, etc.).
            # The row is still marked pending, so check the file content
            # to avoid prepending a duplicate block.
            if marker in existing:
                print(f"{date}: already present in file — will just mark written.")
                wrote = True
            else:
                combined = new_content + "\n\n" + existing.rstrip("\n") + "\n"
                output_path.write_text(combined, encoding="utf-8")
                print(f"{date}: prepended to existing file.")
                wrote = True
        else:
            # File doesn't exist yet - write the md content
            output_path.write_text(new_content + "\n", encoding="utf-8")
            print(f"{date}: created new file.")
            wrote = True

        # Only mark written if we successfully handled the file
        if wrote:
            sql_update = f"UPDATE days SET md_written = 1 WHERE date = '{date}';"
            print(f"Running: {sql_update}")          # debug
            upd = requests.post(url, headers=headers, json={"sql": sql_update})
            
            print("Status:", upd.status_code)
            # print("Response:", upd.text)            
            
            upd.raise_for_status()
            upd_payload = upd.json()
            if not upd_payload.get("success"):
                print(f"WARNING: wrote {date} but failed to mark md_written: {upd_payload}")
            else:
                print(f"{date}: marked md_written = 1")

    output_path.write_text(combined, encoding="utf-8")
    print(f"Wrote {len(days_data)} day(s) to {output_path}")


if __name__ == "__main__":
    write_daily_md()