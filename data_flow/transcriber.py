import subprocess
from . import config
from faster_whisper import WhisperModel
import json


def extract_audio(video_row) -> tuple[bool, str]:
    video_path = config.artifact_path(config.VIDEO_DIR, video_row["id"], ".mp4")
    audio_path = config.artifact_path(config.AUDIO_DIR, video_row["id"], ".wav")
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
        text=True
    )
    if result.returncode != 0:
        return False, result.stderr[-300:]
    return True, str(audio_path)

_model = None                     # loaded once, reused across videos

def get_model():
    global _model
    if _model is None:
        _model = WhisperModel(config.WHISPER_MODEL, device="cpu", compute_type="int8")
    return _model

def transcribe(audio_path, video_id) -> tuple[bool, str | None]:
    segments, info = get_model().transcribe(str(audio_path), vad_filter=True)
    out = {
        "video_id": video_id,
        "language": info.language,
        "segments": [
            {"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip()}
            for s in segments
        ],
    }
    path = config.artifact_path(config.TRANSCRIPT_DIR, video_id, ".json")
    tmp = path.with_suffix(".json.partial")
    tmp.write_text(json.dumps(out, indent=2), encoding="utf-8")
    tmp.rename(path)
    return True, str(path)