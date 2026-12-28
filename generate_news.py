import json
import uuid
from datetime import datetime, timezone

NEWS_URL = (
    "https://newsonair.gov.in/wp-content/"
    "uploads/2026/12/Pune-13.mp3"
)

feed = [{
    "uid": str(uuid.uuid5(uuid.NAMESPACE_URL, NEWS_URL)),
    "updateDate": datetime.now(
        timezone.utc
    ).strftime("%Y-%m-%dT%H:%M:%S.0Z"),
    "titleText": "Akashvani Pune Marathi News",
    "mainText": "",
    "streamUrl": NEWS_URL,
    "redirectionUrl": "https://newsonair.gov.in/bulletins-city/pune/"
}]

with open("feed.json", "w", encoding="utf-8") as f:
    json.dump(feed, f, ensure_ascii=False, indent=2)

print("Akashvani Pune Marathi News feed generated.")
