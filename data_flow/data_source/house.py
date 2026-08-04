import requests, logging
from bs4 import BeautifulSoup
from datetime import datetime
from urllib.parse import urlparse, parse_qs
from zoneinfo import ZoneInfo
from . import FoundVideo
from .. import config


def fetch_recent_videos() -> list[FoundVideo]:
    resp = requests.get(config.HOUSE_ARCHIVE_URL, timeout=30)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    videos = []
    for a in soup.find_all("a", href=lambda h: h and "VideoArchivePlayer" in h):
        try:
            filename = parse_qs(urlparse(a["href"]).query)["video"][0]
            org_code = filename.split("-")[0]
            
            raw_date = a.get_text(strip=True)                            # "Friday, January 16, 2026"
            date_part, _, extra = raw_date.partition(" - ")      # ("Wednesday, July 29, 2026", " - ", "Part 2")
            published = parse_date(date_part)
            video_title = f"{config.HOUSE_TYPE_CODES.get(org_code, org_code)} {published.date().isoformat()}"
            if extra:
                video_title += f" - {extra}"
            videos.append(FoundVideo(
                source="house",
                source_video_id=filename,
                title=video_title,
                published_at=published,
                page_url=f"https://house.mi.gov/VideoArchivePlayer?video={filename}",
                media_url=config.HOUSE_MEDIA_TEMPLATE.format(filename=filename)
            ))
        except Exception as e:
            logging.error(f"House: skipping malformed entry:{e}")
        
    return videos

def parse_date(raw_date: str) -> datetime:
    return datetime.strptime(raw_date, "%A, %B %d, %Y").replace(tzinfo=ZoneInfo("America/Detroit"))