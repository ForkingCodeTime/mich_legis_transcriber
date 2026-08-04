import subprocess, logging
from . import config
import os

def download_video(video_row) -> tuple[bool, str]:

    final_path = config.artifact_path(config.VIDEO_DIR, video_row['id'], ".mp4")
    partial = final_path.with_suffix(".mp4.partial")

    args = ["yt-dlp", "--no-progress", "-o", str(partial), video_row['media_url']]
    env = None
    if video_row["source"] == "house":
        # house.mi.gov omits its intermediate CA cert. Fix requires both:
        #  - SSL_CERT_FILE pointing at our bundled chain (certs/)
        #  - no-certifi, so yt-dlp uses default SSL paths instead of certifi's bundle
        # (see certs/README.md for the full story)
        args += ["--compat-options", "no-certifi"]
        env = os.environ.copy()
        env["SSL_CERT_FILE"] = str(config.MI_GOV_CA_BUNDLE)

    result = subprocess.run(
        args,
        capture_output=True,
        text=True,
        env=env,
    )

    if result.returncode != 0:
        logging.error(f"error downloading video {video_row['id']}: {result.stderr}")
        partial.unlink(missing_ok=True)
        return False, result.stderr[-300:]
    
    if not partial.exists() or partial.stat().st_size == 0:
        logging.error("Download produced no file")
        return False, "Download produced no file"
    
    partial.rename(final_path)
    return True, None