import subprocess
from . import config
from faster_whisper import WhisperModel
import json
from pathlib import Path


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



def split_audio(audio_path) -> list[Path]:
    """Split WAV into CHUNK_SECONDS pieces via ffmpeg. Returns chunk paths in order."""
    pattern = config.AUDIO_DIR / f"{audio_path.stem}_chunk_%03d.wav"
    result = subprocess.run(
        ["ffmpeg", "-y", "-i", str(audio_path),
         "-f", "segment", "-segment_time", str(config.CHUNK_SECONDS),
         "-c", "copy", str(pattern)],
        capture_output=True, text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(f"chunking failed: {result.stderr[-300:]}")
    return sorted(config.AUDIO_DIR.glob(f"{audio_path.stem}_chunk_*.wav"))


def transcribe(audio_path, video_id) -> tuple[bool, str | None]:
    if not audio_path.exists():
        return False, f"Audio file not found: {audio_path}"
    
    try:
        chunks = split_audio(audio_path)
        all_segments, language = [], None
        for i, chunk in enumerate(chunks):
            offset = i * config.CHUNK_SECONDS
            segments, info = get_model().transcribe(str(chunk), vad_filter=True)
            language = language or info.language
            all_segments.extend(
                {"start": round(s.start + offset, 2),
                 "end": round(s.end + offset, 2),
                 "text": s.text.strip()}
                for s in segments
            )
            chunk.unlink()                    # done with this piece
        out = {
            "video_id": video_id,
            "language": language,
            "segments": all_segments,
        }
    except Exception as e:
        return False, f"Error transcribing audio: {e}"
        
    path = config.artifact_path(config.TRANSCRIPT_DIR, video_id, ".json")
    tmp = path.with_suffix(".json.partial")
    tmp.write_text(json.dumps(out, indent=2), encoding="utf-8")
    tmp.rename(path)
    return True, str(path)