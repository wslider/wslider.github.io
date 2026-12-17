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


def write_md():
    url = (
        f"https://api.cloudflare.com/client/v4/accounts/"
        f"{CLOUDFLARE_ACCOUNT_ID}/d1/database/{CLOUDFLARE_DATABASE_ID}/query"
    )
    headers = {
        "Authorization": f"Bearer {CLOUDFLARE_API_TOKEN}",
        "Content-Type": "application/json",
    }
    sql = """
        SELECT request, name, created_at, urgency, ongoing, answered, answered_on, answer_note
        FROM prayer_requests
        ORDER BY answered ASC, urgency DESC;
    """

    resp = requests.post(url, headers=headers, json={"sql": sql})
    resp.raise_for_status()
    payload = resp.json()

    if not payload.get("success"):
        raise RuntimeError(f"Cloudflare API error: {payload}")

    prayer_data = payload["result"][0]["results"]

    now = datetime.now()
    update_date = now.strftime("%Y-%m-%d")

    md_lines = [
    "---",
    "categories: plan, prayer",
    "tags:",
    "  - prayer",
    "  - prayer_list",
    "related:",
    '  - "[[System Hub]]"',
    f"created: {update_date}",
    "---",
    f"## Updated On: {update_date}",
    "",
    ]

    for prayer in prayer_data:
        request = prayer.get("request") or "Unspoken"
        name = prayer.get("name") or "Anonymous"
        created_at = prayer.get("created_at") or ""
        urgency = prayer.get("urgency") or ""
        if (prayer.get("ongoing") == 0):
            ongoing_text = "No"
        else:
            ongoing_text = "Yes"
        answered = prayer.get("answered") or 0
        answered_on = prayer.get("answered_on") or ""
        answer_note = prayer.get("answer_note") or ""

        md_lines.append("---")
        md_lines.append(f"### {request}")
        md_lines.append(f"- **Name:** {name}")
        md_lines.append(f"- **Date:** {created_at}")
        md_lines.append(f"- **Urgency:** {urgency}")
        md_lines.append(f"- **Ongoing:** {ongoing_text}")
        md_lines.append(f"- **Answered:** {answered}")
        if answered_on:
            md_lines.append(f"- **Answered On:** {answered_on}")
        if answer_note:
            md_lines.append(f"- **Note:** {answer_note}")
        md_lines.append("")

    md_lines.append("<iframe src='https://williamslider.com/prayer' style='width: 100%; height: 100vh;'></iframe>")

    output_path = VAULT_DIR / "Prayer List.md"
    output_path.write_text("\n".join(md_lines), encoding="utf-8")
    print(f"Wrote {len(prayer_data)} prayers to {output_path}")


if __name__ == "__main__":
    write_md()