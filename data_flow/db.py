import sqlite3
from datetime import datetime, timezone, timedelta
from . import config

def connect_db():
    conn = sqlite3.connect(config.DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("""
        CREATE TABLE IF NOT EXISTS videos (
            id  TEXT PRIMARY KEY,
            source_id TEXT NOT NULL,
            source TEXT NOT NULL,
            title TEXT NOT NULL,
            published_at DATETIME NOT NULL,
            media_url TEXT,
            status TEXT NOT NULL DEFAULT 'discovered',
            attempts INTEGER NOT NULL DEFAULT 0,
            updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
            last_error TEXT
        )
    """)
    return conn


def register(conn, v):
    #should only add unknown videos, known videos should be ignored (INSERT OR IGNORE)
    conn.execute(
        "INSERT OR IGNORE INTO videos(id, source_id, source, title, published_at, media_url, updated_at)" 
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        (f"{v.source}:{v.source_video_id}", v.source_video_id, v.source, v.title, v.published_at.isoformat(), v.media_url, datetime.now(timezone.utc).isoformat()),
    )
    conn.commit()

def next_to_download(conn, limit):
    cutoff = (datetime.now(timezone.utc) - timedelta(days=config.LOOKBACK_DAYS)).isoformat()
    return conn.execute(
        "SELECT * FROM videos WHERE status = 'discovered' AND published_at >= ?"
        "ORDER BY published_at DESC LIMIT ?",
        (cutoff,limit),
    ).fetchall()

def next_to_extract_audio(conn, limit):
    return conn.execute(
        "SELECT * FROM videos WHERE status = 'downloaded' ORDER BY published_at DESC LIMIT ?",
        (limit,),
    ).fetchall()

def next_to_transcribe(conn, limit):
    return conn.execute(
        "SELECT * FROM videos WHERE status = 'extracted audio' ORDER BY published_at DESC LIMIT ?",
        (limit,),
    ).fetchall()

def set_status(conn, id, status):
    conn.execute(
        "UPDATE videos SET status = ?, updated_at = ? WHERE id = ?", 
        (status, datetime.now(timezone.utc).isoformat(), id),
    )
    conn.commit()

def record_failure(conn, video_id, error_msg=None):
    conn.execute(
        "UPDATE videos SET attempts = attempts + 1, "
        "status = CASE WHEN attempts + 1 >= ? THEN 'failed' ELSE 'discovered' END, "
        "last_error = ?, "
        "updated_at = ? WHERE id = ?",
        (config.MAX_ATTEMPTS, error_msg,
         datetime.now(timezone.utc).isoformat(), video_id),
    )
    conn.commit()


