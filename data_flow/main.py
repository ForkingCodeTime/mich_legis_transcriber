from . import config, db
from .data_source import senate

def run_loop():
    conn = db.connect_db()

    print("polling senate")
    senate.probe()

    print("fetching recent videos")
    recent_videos = senate.fetch_recent_videos()
    print(f"found {len(recent_videos)} recent videos")
    for video in recent_videos:
        db.register(conn, video)

    print("videos registered")
    
    


if __name__ == "__main__":
    run_loop()