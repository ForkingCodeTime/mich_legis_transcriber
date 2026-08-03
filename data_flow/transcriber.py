import subprocess
from . import config

def extract_audio(video_row) -> tuple[bool, str]:
    video_path = config.VIDEO_DIR / f"{video_row['id']}.mp4"
    audio_path = config.AUDIO_DIR / f"{video_path.stem}.wav"
    result = subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(video_path),
            "-vn",
            "-ac",
            "1",
            "-ar",
            "16000",
            str(audio_path),
        ],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        return False, result.stderr[-300:]
    return True, str(audio_path)