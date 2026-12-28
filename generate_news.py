
import json
import uuid
import requests
import time
from bs4 import BeautifulSoup
from datetime import datetime, timezone
from urllib.parse import urljoin, urlparse

PAGE_URL = "https://www.newsonair.gov.in/bulletins-city/pune/"
HEADERS = {"User-Agent": "Mozilla/5.0"}


response = None

for attempt in range(1, 6):
    try:
        print(f"Website connection attempt {attempt}/5")

        response = requests.get(
            PAGE_URL,
            headers=HEADERS,
            timeout=60
        )

        response.raise_for_status()
        print("Website connected successfully.")
        break

    except requests.exceptions.RequestException as e:
        response = None
        print(f"Connection failed: {e}")

        if attempt < 5:
            wait = attempt * 15
            print(f"Retrying in {wait} seconds...")
            time.sleep(wait)

if response is None:
    raise RuntimeError(
        "Akashvani website unavailable. "
        "Previous news feed preserved."
    )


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

# Validate audio before updating feed
verified = False

for attempt in range(1, 4):
    try:
        print(f"Audio verification attempt {attempt}")

        with requests.get(
            news_url,
            headers=HEADERS,
            timeout=(15, 60),
            stream=True
        ) as audio:

            audio.raise_for_status()

            content_type = audio.headers.get(
                "Content-Type", ""
            ).lower()

            if not content_type.startswith("audio/"):
                raise RuntimeError("Invalid audio type")

            expected = int(
                audio.headers.get("Content-Length", 0)
            )

            received = 0

            for chunk in audio.iter_content(65536):
                received += len(chunk)

            if received < 100000:
                raise RuntimeError("Audio file too small")

            if expected and received != expected:
                raise RuntimeError("Incomplete audio")

            print("Audio verified:", received, "bytes")
            verified = True
            break

    except Exception as error:
        print("Verification failed:", error)

        if attempt < 3:
            time.sleep(15)

if not verified:
    raise RuntimeError(
        "Audio unavailable. Previous feed preserved."
    )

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

print("Verified Pune news feed generated.")
