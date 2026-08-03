#in the xhr section of network tab, has the json files with names, times, and the _id is the key used in the url.
#the url format is https://dlttx48mxf9m3.cloudfront.net/outputs/{_id value here}}/Default/HLS/1080p.m3u8
# possibly different name basedon resolution quality of video, defaulted to 1080p.m3u8, but I don't see anything in the json api that says the resolution
# if lost, find new url by searching for .m3u8 in search tab


import requests
from datetime import datetime, timezone
from . import FoundVideo
from .. import config
import json

PAYLOAD = {
        "_id": "61b3adc8124d7d000891ca5c",   # misenate channel id (from browser capture)
        "page": 1,
        "results": 50,
    }

HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:128.0) Gecko/20100101 Firefox/128.0",
        "Origin": "https://cloud.castus.tv",
        "Referer": "https://cloud.castus.tv/",
    }

def probe():
    
    resp = requests.post(config.SENATE_LISTING_URL, json=PAYLOAD, headers=HEADERS, timeout=30)
    
    resp.raise_for_status()
    data = resp.json()

    # What shape is the top level?
    print(f"top-level type: {type(data).__name__}")

    if isinstance(data, dict):
        print(f"top-level keys: {list(data.keys())}")
        # Videos are probably under one of these keys — find the list
        for key, value in data.items():
            if isinstance(value, list):
                print(f"  '{key}' is a list with {len(value)} items")

    elif isinstance(data, list):
        print(f"list with {len(data)} items")

    # Dump the whole thing to a file for leisurely inspection
    with open("probe_output.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    print("full response written to probe_output.json")

    for item in data["allFiles"]:
        print(item["_id"])
        print(item["original_date"])
        print(item["metadata"]["filename"])
    

def fetch_recent_videos() -> list[FoundVideo]:

    resp = requests.post(config.SENATE_LISTING_URL, json=PAYLOAD, headers=HEADERS, timeout=30)

    resp.raise_for_status()
    data = resp.json()

    videos = []
    for item in data["allFiles"]:
        id = item["_id"]
        videos.append(FoundVideo(
            source_video_id=id,
            source="senate",
            title=item["metadata"]["filename"],
            published_at=parse_date(item["original_date"]),
            page_url=config.SENATE_PAGE_TEMPLATE.format(id=id),
            media_url=config.SENATE_MEDIA_TEMPLATE.format(id=id),
            ))
    return videos

def parse_date(raw: str) -> datetime:
    return datetime.fromisoformat(raw.replace("Z", "+00:00"))


if __name__ == "__main__":
    probe()
