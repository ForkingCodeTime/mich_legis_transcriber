#in the xhr section of network tab, has the json files with names, times, and the _id is the key used in the url.
#the url format is https://dlttx48mxf9m3.cloudfront.net/outputs/{_id value here}}/Default/HLS/1080p.m3u8
# possibly different name basedon resolution quality of video, defaulted to 1080p.m3u8, but I don't see anything in the json api that says the resolution
# if lost, find new url by searching for .m3u8 in search tab


import requests
from datetime import datetime, timezone
from . import DiscoveredVideo
from .. import config

def fetch_recent() -> list[DiscoveredVideo]:
    resp = requests.get(config.SENATE_LISTING_URL, timeout=30)
    resp.raise_for_status()

    video_data = resp.json()

    videos = []
    for item in video_data:
        
