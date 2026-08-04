import os
from pathlib import Path

DATA_DIR = Path(os.environ.get("DATA_DIR", "./data_storage"))
VIDEO_DIR = DATA_DIR / "videos"
DB_PATH = DATA_DIR / "state.db"
AUDIO_DIR = DATA_DIR / "audio"
TRANSCRIPT_DIR = DATA_DIR / "transcripts"
LOOKBACK_DAYS = 60
CHUNK_SECONDS = 1800

#setting failure limits on attempted downloads
MAX_ATTEMPTS = 3

#SENATE Variables
SENATE_URL = "https://cloud.castus.tv/vod/misenate/?page=ALL"
SENATE_MEDIA_TEMPLATE = "https://dlttx48mxf9m3.cloudfront.net/outputs/{id}/Default/HLS/1080p.m3u8"
#api endpoint for listing all initially displayed videos
SENATE_LISTING_URL = "https://tf4pr3wftk.execute-api.us-west-2.amazonaws.com/default/api/all"
SENATE_PAGE_TEMPLATE = "https://cloud.castus.tv/vod/misenate/video/{id}?page=ALL"

WHISPER_MODEL = "base"

#House variables
HOUSE_ARCHIVE_URL = "https://house.mi.gov/VideoArchive"
HOUSE_MEDIA_TEMPLATE = "https://www.house.mi.gov/ArchiveVideoFiles/{filename}"

HOUSE_TYPE_CODES = {
"HAGRI" : "Agriculture",
"HAPPR" : "Appropriations",
"AGRR" : "Appropriations - Agriculture and Rural Development and Natural Resources",
"CORR" : "Appropriations - Corrections and Judiciary",
"ENVI" : "Appropriations - Environment, Great Lakes, and Energy",
"GENR" : "Appropriations - General Government",
"HIGH" : "Appropriations - Higher Education and Community Colleges",
"HUMN" : "Appropriations - Human Services",
"LABO" : "Appropriations - Labor and Economic Opportunity",
"LICE" : "Appropriations - Licensing and Regulatory Affairs and Insurance and Financial Services",
"MEDI" : "Appropriations - Medicaid and Behavioral Health",
"MSPO" : "Appropriations - Michigan State Police",
"MILT" : "Appropriations - Military and Veterans Affairs",
"PUBL" : "Appropriations - Public Health",
"SCHO" : "Appropriations - School Aid and Department of Education",
"SLTR" : "Appropriations - State and Local Transportation",
"HCOMT":"Communications and Technology",
"HECON" : "Economic Competitiveness",
"HEDUC" : "Education and Workforce",
"HELEC" : "Election Integrity",
"HENER" : "Energy",
"HFAMI" : "Families and Veterans",
"HFINA" : "Finance",
"HGOV" : "Government Operations",
"HHEAL" : "Health Policy",
"HINSU" : "Insurance",
"HJUDI" : "Judiciary",
"HNATU" : "Natural Resources and Tourism",
"HOVER" : "Oversight",
"CHIL" : "Oversight - Child Welfare System",
"CORP" : "Oversight - Corporate Subsidies and State Investments",
"HOME" : "Oversight - Homeland Security and Foreign Influence",
"PUBF" : "Oversight - Public Health and Food Security",
"STAT" : "Oversight - State and Local Public Assistance Programs",
"WEAP" : "Oversight - Weaponization of State Government",
"HREGU" : "Regulatory Reform",
"HRULE" : "Rules and Legislative Procedure",
"Session" : "Session",
"HTRAN" : "Transportation and Infrastructure",

}

MI_GOV_CA_BUNDLE = Path(__file__).parent.parent / "certs" / "house-mi-gov-chain.pem"

#TEST LIMITS
MAX_DOWNLOADS_PER_RUN = 3
MAX_TRANSCRIBES_PER_RUN = 3
MAX_EXTRACT_AUDIO_PER_RUN = 3  
POLL_INTERVAL_MINUTES = 180


def artifact_path(kind_dir: Path, video_id: str, ext: str) -> Path:
    """The one naming rule: id's colon → dash, plus extension.
    All stages derive artifact filenames through this function."""
    return kind_dir / f"{video_id.replace(':', '-')}{ext}"

for d in (VIDEO_DIR,):
    d.mkdir(parents=True, exist_ok=True)


