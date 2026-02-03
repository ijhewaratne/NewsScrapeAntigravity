import sqlite3
import datetime
from . import config

def get_connection():
    return sqlite3.connect(config.DB_FILE)

def init_db():
    conn = get_connection()
    c = conn.cursor()
    # Migration: Check if raw_text exists, if not add it
    # For now, simplistic approach: CREATE IF NOT EXISTS with new schema. 
    # If table exists with old schema, we might need ALTER.
    try:
        c.execute("SELECT raw_text FROM stories LIMIT 1")
    except sqlite3.OperationalError:
        try:
            c.execute("ALTER TABLE stories ADD COLUMN raw_text TEXT")
        except sqlite3.OperationalError:
            pass # Table might not exist yet

    c.execute('''
        CREATE TABLE IF NOT EXISTS stories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            url TEXT UNIQUE,
            title TEXT,
            domain TEXT,
            published_at TEXT,
            topic TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            raw_text TEXT
        )
    ''')
    conn.commit()
    conn.close()

def story_exists(conn, url):
    """Checks if a story with the exact URL exists."""
    c = conn.cursor()
    c.execute("SELECT 1 FROM stories WHERE url = ?", (url,))
    return c.fetchone() is not None

def add_story(conn, story):
    """
    Adds a story to the database.
    story dict must contain: url, title, domain, published_at, topic
    Optional: raw_text
    """
    c = conn.cursor()
    try:
        c.execute('''
            INSERT INTO stories (url, title, domain, published_at, topic, raw_text)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            story['url'], 
            story['title'], 
            story['domain'], 
            story.get('published_at'), 
            story['topic'],
            story.get('raw_text', '')
        ))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
