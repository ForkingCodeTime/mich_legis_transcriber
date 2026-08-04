from . import config, db
from .data_source import senate
from . import video_downloader
from . import transcriber
from datetime import datetime, timezone

def reconcile_failures(conn):
    print("reconciling failures")
    removed = 0
    for f in config.VIDEO_DIR.glob("*.partial*"):
        f.unlink()
        removed += 1
    for f in config.AUDIO_DIR.glob("*"):
        f.unlink()
        removed += 1
    for f in config.TRANSCRIPT_DIR.glob("*.partial*"):
        f.unlink()
        removed += 1
    
    cur = conn.execute(
        "UPDATE videos SET status = 'discovered', updated_at = ? "
        "WHERE status = 'downloading'",
        (datetime.now(timezone.utc).isoformat(),),
    )
    cur2 = conn.execute(
        "UPDATE videos SET status = 'downloaded', updated_at = ? "
        "WHERE status IN ('extracting audio', 'extracted audio', 'transcribing')",
        (datetime.now(timezone.utc).isoformat(),),
    )
    
    conn.commit()
    if removed or cur.rowcount or cur2.rowcount:
        print(f"reconcile: removed {removed} partial files, "
              f"reset {cur.rowcount} downloads, {cur2.rowcount} transcriptions")

def run_loop():
    conn = db.connect_db()

    print("fetching recent videos")
    recent_videos = senate.fetch_recent_videos()
    print(f"found {len(recent_videos)} recent videos")
    for video in recent_videos:
        db.register(conn, video)

    print("videos registered")

    print("downloading videos")
    for row in db.next_to_download(conn, config.MAX_DOWNLOADS_PER_RUN):
        print(f"downloading {row['title']}…")
        print(f"video id: {row['id']}")
        print(f"page url: {row['media_url']}")
        db.set_status(conn, row['id'], "downloading")
        ok, error = video_downloader.download_video(row)
        if ok:
            db.set_status(conn, row["id"], "downloaded")
        else:
            db.record_failure(conn, row["id"], error_msg=f"Download failed: {error}")

    print("extracting audio")
    for row in db.next_to_extract_audio(conn, config.MAX_EXTRACT_AUDIO_PER_RUN):
        print(f"extracting audio {row['title']}…")
        db.set_status(conn, row['id'], "extracting audio")
        ok, error = transcriber.extract_audio(row)
        if ok:
            db.set_status(conn, row["id"], "extracted audio")
        else:
            db.record_failure(conn, row["id"], error_msg=f"Extract audio failed: {error}")

    print("transcribing audio")
    for row in db.next_to_transcribe(conn, config.MAX_TRANSCRIBES_PER_RUN):
        print(f"transcribing {row['title']}…")
        db.set_status(conn, row['id'], "transcribing")
        ok, error = transcriber.transcribe(config.artifact_path(config.AUDIO_DIR, row['id'], ".wav"), row['id'])
        if ok:
            db.set_status(conn, row["id"], "transcribed")
        else:
            db.record_failure(conn, row["id"], error_msg=f"Transcribe failed: {error}")

if __name__ == "__main__":
    reconcile_failures(db.connect_db())
    run_loop()