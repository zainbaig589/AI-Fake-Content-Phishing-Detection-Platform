"""
database.py - SQLite database layer for scan history storage.

Tables:
  - history: stores all fake news and URL scan results
"""

import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "scan_history.db")


def get_connection():
    """Return a SQLite connection with row_factory for dict-like access."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create tables if they don't exist. Called at startup."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            type      TEXT    NOT NULL,
            input     TEXT    NOT NULL,
            result    TEXT    NOT NULL,
            confidence REAL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()
    print(f"[DB] Initialized at: {DB_PATH}")


def save_scan(scan_type: str, input_text: str, result: str, confidence: float = None):
    """
    Persist a scan result to history.
    
    Args:
        scan_type:  "news" or "url"
        input_text: The text or URL that was scanned
        result:     The prediction/classification result
        confidence: Confidence score (0-100)
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO history (type, input, result, confidence) VALUES (?, ?, ?, ?)",
        (scan_type, input_text[:500], result, confidence)  # Cap input length
    )
    conn.commit()
    conn.close()


def get_history(limit: int = 50, scan_type: str = None) -> list:
    """
    Retrieve scan history, newest first.
    
    Args:
        limit:     Max records to return
        scan_type: Filter by "news" or "url" (None = all)
    """
    conn = get_connection()
    cursor = conn.cursor()

    if scan_type:
        cursor.execute(
            "SELECT * FROM history WHERE type = ? ORDER BY timestamp DESC LIMIT ?",
            (scan_type, limit)
        )
    else:
        cursor.execute(
            "SELECT * FROM history ORDER BY timestamp DESC LIMIT ?",
            (limit,)
        )

    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return rows


def get_stats() -> dict:
    """Return aggregate statistics for the dashboard."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM history")
    total = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM history WHERE type = 'news'")
    news_count = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM history WHERE type = 'url'")
    url_count = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM history WHERE type = 'news' AND result = 'Fake'"
    )
    fake_news_count = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM history WHERE type = 'url' AND result = 'Phishing'"
    )
    phishing_count = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM history WHERE type = 'url' AND result = 'Suspicious'"
    )
    suspicious_count = cursor.fetchone()[0]

    conn.close()

    return {
        "total_scans": total,
        "news_scans": news_count,
        "url_scans": url_count,
        "fake_news_detected": fake_news_count,
        "phishing_detected": phishing_count,
        "suspicious_urls": suspicious_count,
    }
