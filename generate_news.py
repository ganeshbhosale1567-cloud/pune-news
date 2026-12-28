import json
import uuid
import requests
from bs4 import BeautifulSoup
from datetime import datetime, timezone
from urllib.parse import urljoin, urlparse

PAGE_URL = "https://www.newsonair.gov.in/bulletins-city/pune/"

response = requests.get(
    PAGE_URL,
    headers={"User-Agent": "Mozilla/5.0"},
    timeout=60
)
response.raise_for_status()

soup = BeautifulSoup(response.text, "html.parser")

news_url = None

for link in soup.find_all("a", href=True):
    url = urljoin(PAGE_URL, link["href"])
    path = urlparse(url).path.lower()

    if path.endswith(".mp3"):
        filename = path.split("/")[-1]

        if filename.startswith("pune"):
            news_url = url
            break

if not news_url:
    raise RuntimeError("Pune news audio not found")

print("Latest Pune news:", news_url)

try:
    with open("feed.json", encoding="utf-8") as f:
        old_feed = json.load(f)

    if old_feed[0]["streamUrl"] == news_url:
        print("No new bulletin available.")
        exit(0)

except (FileNotFoundError, ValueError, KeyError, IndexError):
    pass

feed = [{
    "uid": str(uuid.uuid5(uuid.NAMESPACE_URL, news_url)),
    "updateDate": datetime.now(timezone.utc).strftime(
        "%Y-%m-%dT%H:%M:%S.0Z"
    ),
    "titleText": "Akashvani Pune Marathi News",
    "mainText": "",
    "streamUrl": news_url,
    "redirectionUrl": PAGE_URL
}]

with open("feed.json", "w", encoding="utf-8") as f:
    json.dump(feed, f, ensure_ascii=False, indent=2)

print("Latest Akashvani Pune news feed generated.")
