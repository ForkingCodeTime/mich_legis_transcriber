import os
from pathlib import Path

DATA_DIR = Path(os.environ.get("DATA_DIR", "./data_storage"))
VIDEO_DIR = DATA_DIR / "videos"
DB_PATH = DATA_DIR / "state.db"
AUDIO_DIR = DATA_DIR / "audio"
TRANSCRIPT_DIR = DATA_DIR / "transcripts"

SENATE_URL = "https://cloud.castus.tv/vod/misenate/?page=ALL"
SENATE_MEDIA_TEMPLATE = "https://dlttx48mxf9m3.cloudfront.net/outputs/{id}/Default/HLS/1080p.m3u8"
#api endpoint for listing all initially displayed videos
SENATE_LISTING_URL = "https://tf4pr3wftk.execute-api.us-west-2.amazonaws.com/default/api/all"
SENATE_PAGE_TEMPLATE = "https://cloud.castus.tv/vod/misenate/video/{id}?page=ALL"

WHISPER_MODEL = "base"

LOOKBACK_DAYS = 60
CHUNK_SECONDS = 1800

#TEST LIMITS
MAX_DOWNLOADS_PER_RUN = 3
MAX_TRANSCRIBES_PER_RUN = 3
MAX_EXTRACT_AUDIO_PER_RUN = 3  
#setting failure limits on attempted downloads
MAX_ATTEMPTS = 3

def artifact_path(kind_dir: Path, video_id: str, ext: str) -> Path:
    """The one naming rule: id's colon → dash, plus extension.
    All stages derive artifact filenames through this function."""
    return kind_dir / f"{video_id.replace(':', '-')}{ext}"

for d in (VIDEO_DIR,):
    d.mkdir(parents=True, exist_ok=True)


