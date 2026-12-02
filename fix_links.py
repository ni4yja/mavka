import sys
import httpx
from urllib.parse import urljoin
from notion_client import HEADERS, NOTION_DATABASE_ID

BASE_URL = "https://revisionsjournal.com/"
APPLY = "--apply" in sys.argv

def broken_pages():
    payload = {"filter": {"property": "Link", "url": {"does_not_contain": "://"}}}
    while True:
        r = httpx.post(
            f"https://api.notion.com/v1/databases/{NOTION_DATABASE_ID}/query",
            headers=HEADERS, json=payload, timeout=30.0,
        )
        r.raise_for_status()
        data = r.json()
        yield from data["results"]
        if not data.get("has_more"):
            break
        payload["start_cursor"] = data["next_cursor"]

for page in broken_pages():
    old = page["properties"]["Link"]["url"]
    if not old:
        continue
    new = urljoin(BASE_URL, old)
    print(f"{old}  →  {new}")
    if APPLY:
        r = httpx.patch(
            f"https://api.notion.com/v1/pages/{page['id']}",
            headers=HEADERS,
            json={"properties": {"Link": {"url": new}}},
            timeout=30.0,
        )
        print("   ✅" if r.status_code == 200 else f"   ❌ {r.status_code} {r.text}")