"""Tiny SQLite store. Saves only anonymous counts, never what people paste."""
import os
import sqlite3
from contextlib import closing

DB_PATH = os.environ.get("DB_PATH", os.path.join("instance", "trustlens.db"))


def _connect():
    folder = os.path.dirname(DB_PATH)
    if folder:
        os.makedirs(folder, exist_ok=True)
    return sqlite3.connect(DB_PATH)


def init_db():
    try:
        with closing(_connect()) as db:
            db.execute(
                """CREATE TABLE IF NOT EXISTS checks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    kind TEXT NOT NULL,
                    verdict TEXT NOT NULL,
                    risk INTEGER NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )"""
            )
            db.commit()
    except sqlite3.Error as exc:
        print("DB init failed:", exc)


def save_check(kind, verdict, risk):
    try:
        with closing(_connect()) as db:
            db.execute(
                "INSERT INTO checks (kind, verdict, risk) VALUES (?, ?, ?)",
                (kind, verdict, int(risk)),
            )
            db.commit()
    except sqlite3.Error as exc:
        print("DB save failed:", exc)


def get_stats():
    try:
        with closing(_connect()) as db:
            total = db.execute("SELECT COUNT(*) FROM checks").fetchone()[0]
            flagged = db.execute(
                "SELECT COUNT(*) FROM checks WHERE verdict IN ('danger','warn')"
            ).fetchone()[0]
            return {"total": total, "flagged": flagged}
    except sqlite3.Error:
        return {"total": 0, "flagged": 0}
