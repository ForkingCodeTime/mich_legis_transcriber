from . import config, db
from .data_source import senate
from . import video_downloader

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
        db.set_status(conn, row['id'], "downloading")
        ok, error = video_downloader.download_video(row)
        if ok:
            db.set_status(conn, row["id"], "downloaded")
        else:
            db.record_failure(conn, row["id"], error_msg=f"Download failed: {error}")


if __name__ == "__main__":
    run_loop()