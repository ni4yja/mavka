import httpx
from bs4 import BeautifulSoup
from urllib.parse import urljoin

BASE_URL = "https://revisionsjournal.com"
FEED_URL = f"{BASE_URL}/feed"

def fetch_articles():
    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; NotionFeeder/1.0)"
    }
    response = httpx.get(FEED_URL, headers=headers)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    records = soup.select(".storyCard")

    results = []
    for record in records:
        author = record.select_one(".storyCard__author")
        title = record.select_one(".storyCard__text")

        results.append({
            "author": author.get_text(strip=True),
            "title": title.get_text(strip=True),
            "url": urljoin(BASE_URL + "/", title["href"])
        })

    return results