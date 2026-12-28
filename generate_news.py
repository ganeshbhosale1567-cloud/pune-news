import json
import asyncio
import uuid
import subprocess
from datetime import datetime, timezone
import edge_tts

BASE_URL = (
    "https://ganeshbhosale1567-cloud.github.io/pune-news"
)

VOICE = "mr-IN-ManoharNeural"

async def main():
    news = (
        "नमस्कार! पुणे मराठी बातम्यांमध्ये "
        "आपले स्वागत आहे. "
        "ही आपल्या नवीन बातमी सेवेची चाचणी आहे. "
        "धन्यवाद."
    )

    audio = edge_tts.Communicate(news, VOICE)
    await audio.save("temporary.mp3")

    subprocess.run([
        "ffmpeg", "-y",
        "-i", "temporary.mp3",
        "-ar", "44100",
        "-ac", "2",
        "-b:a", "256k",
        "news.mp3"
    ], check=True)

    feed = [{
        "uid": str(uuid.uuid4()),
        "updateDate": datetime.now(
            timezone.utc
        ).strftime("%Y-%m-%dT%H:%M:%S.0Z"),
        "titleText": "Pune Marathi News",
        "mainText": "",
        "streamUrl": BASE_URL + "/news.mp3",
        "redirectionUrl": BASE_URL + "/"
    }]

    with open("feed.json", "w", encoding="utf-8") as f:
        json.dump(feed, f, ensure_ascii=False, indent=2)

    print("Marathi audio and Alexa feed generated.")

asyncio.run(main())
