import subprocess
from . import config

def download_video(video_row) -> tuple[bool, str]:

    final_path = config.artifact_path(config.VIDEO_DIR, video_row['id'], ".mp4")
    partial = final_path.with_suffix(".mp4.partial")

    result = subprocess.run(
        [
            "yt-dlp",
            #"--no-progress",
            "-o",
            str(partial),
            video_row['media_url']
        ],
        capture_output=True,
        text=True,
    )

    if result.returncode != 0:
        print(f"error downloading video {video_row['id']}: {result.stderr}")
        partial.unlink(missing_ok=True)
        return False, result.stderr[-300:]
    
    if not partial.exists() or partial.stat().st_size == 0:
        print("Download produced no file for some reason")
        return False, "Download produced no file"
    
    partial.rename(final_path)
    return True, None