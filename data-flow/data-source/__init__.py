from dataclasses import dataclass
from datetime import datetime


@dataclass
class FoundVideo:
    source: str  # house or senate
    source_video_id: str
    title: str
    published_at: datetime  # potential timezone concerns
    page_url: str
    media_url: str