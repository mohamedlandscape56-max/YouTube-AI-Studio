"""Persistent, metadata-only social publishing review queue.

This module deliberately does not publish media. It records a user's explicit
approval so a separately implemented publisher can enforce that gate later.
"""
import json
import os
import secrets
import sqlite3
import time
from pathlib import Path


def _db():
    path = Path(os.getenv("SOCIAL_TOKEN_DB_PATH", "./data/social_tokens.db"))
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute("""
        CREATE TABLE IF NOT EXISTS publish_reviews (
            review_id TEXT PRIMARY KEY,
            provider TEXT NOT NULL,
            title TEXT NOT NULL,
            caption TEXT NOT NULL,
            video_url TEXT,
            status TEXT NOT NULL,
            created_at INTEGER NOT NULL,
            approved_at INTEGER
        )
    """)
    db.commit()
    return db


def create_review(provider: str, title: str, caption: str, video_url: str | None = None):
    review_id = secrets.token_urlsafe(18)
    created_at = int(time.time())
    with _db() as db:
        db.execute(
            "INSERT INTO publish_reviews VALUES (?, ?, ?, ?, ?, 'pending_review', ?, NULL)",
            (review_id, provider, title, caption, video_url, created_at),
        )
    return get_review(review_id)


def get_review(review_id: str):
    with _db() as db:
        row = db.execute("SELECT * FROM publish_reviews WHERE review_id=?", (review_id,)).fetchone()
    return dict(row) if row else None


def list_reviews():
    with _db() as db:
        rows = db.execute(
            "SELECT * FROM publish_reviews ORDER BY created_at DESC LIMIT 100"
        ).fetchall()
    return [dict(row) for row in rows]


def approve_review(review_id: str):
    approved_at = int(time.time())
    with _db() as db:
        cur = db.execute(
            "UPDATE publish_reviews SET status='approved', approved_at=? "
            "WHERE review_id=? AND status='pending_review'",
            (approved_at, review_id),
        )
        if cur.rowcount != 1:
            return None
    return get_review(review_id)
