"""
Database Module
Handles SQLite operations for users, BMI history, and settings.
"""

import sqlite3
import json
import hashlib
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "database", "users.db")


def get_connection():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    return sqlite3.connect(DB_PATH)


def init_db():
    """Initialize all database tables."""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            name TEXT,
            age INTEGER,
            gender TEXT,
            profile_photo BLOB,
            created_at TEXT DEFAULT (datetime('now')),
            last_login TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS bmi_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            date TEXT,
            weight_kg REAL,
            height_cm REAL,
            bmi REAL,
            category TEXT,
            activity_level TEXT,
            notes TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS app_settings (
            user_id INTEGER PRIMARY KEY,
            settings_json TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    conn.commit()
    conn.close()


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


# ── User auth ──────────────────────────────────────────────────────────────

def register_user(username: str, password: str, name: str, age: int, gender: str) -> bool:
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO users (username, password_hash, name, age, gender) VALUES (?,?,?,?,?)",
            (username, hash_password(password), name, age, gender),
        )
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        return False


def authenticate_user(username: str, password: str):
    """Return user dict if credentials match, else None."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT id, name, age, gender FROM users WHERE username=? AND password_hash=?",
        (username, hash_password(password)),
    )
    row = cur.fetchone()
    if row:
        cur.execute("UPDATE users SET last_login=? WHERE id=?",
                    (datetime.now().isoformat(), row[0]))
        conn.commit()
    conn.close()
    if row:
        return {"id": row[0], "name": row[1], "age": row[2], "gender": row[3]}
    return None


def update_profile(user_id: int, name: str, age: int, gender: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE users SET name=?, age=?, gender=? WHERE id=?",
                (name, age, gender, user_id))
    conn.commit()
    conn.close()


def save_profile_photo(user_id: int, photo_bytes: bytes):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE users SET profile_photo=? WHERE id=?", (photo_bytes, user_id))
    conn.commit()
    conn.close()


def get_profile_photo(user_id: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT profile_photo FROM users WHERE id=?", (user_id,))
    row = cur.fetchone()
    conn.close()
    return row[0] if row else None


# ── BMI Records ─────────────────────────────────────────────────────────────

def save_bmi_record(user_id: int, weight_kg: float, height_cm: float,
                    bmi: float, category: str, activity_level: str, notes: str = ""):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """INSERT INTO bmi_records (user_id, date, weight_kg, height_cm, bmi, category, activity_level, notes)
           VALUES (?,?,?,?,?,?,?,?)""",
        (user_id, datetime.now().strftime("%Y-%m-%d %H:%M"), weight_kg, height_cm,
         bmi, category, activity_level, notes),
    )
    conn.commit()
    conn.close()


def get_bmi_history(user_id: int, limit: int = 100):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """SELECT date, weight_kg, height_cm, bmi, category, activity_level
           FROM bmi_records WHERE user_id=? ORDER BY date DESC LIMIT ?""",
        (user_id, limit),
    )
    rows = cur.fetchall()
    conn.close()
    cols = ["date", "weight_kg", "height_cm", "bmi", "category", "activity_level"]
    return [dict(zip(cols, r)) for r in rows]


def get_last_bmi_record(user_id: int):
    records = get_bmi_history(user_id, limit=1)
    return records[0] if records else None


# ── Settings ────────────────────────────────────────────────────────────────

DEFAULT_SETTINGS = {
    "theme": "dark",
    "accent_color": "#D4AF37",
    "units": "metric",
    "font_size": "medium",
    "voice_enabled": False,
    "notifications": True,
}


def get_settings(user_id: int) -> dict:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT settings_json FROM app_settings WHERE user_id=?", (user_id,))
    row = cur.fetchone()
    conn.close()
    if row:
        return {**DEFAULT_SETTINGS, **json.loads(row[0])}
    return DEFAULT_SETTINGS.copy()


def save_settings(user_id: int, settings: dict):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT OR REPLACE INTO app_settings (user_id, settings_json) VALUES (?,?)",
        (user_id, json.dumps(settings)),
    )
    conn.commit()
    conn.close()
