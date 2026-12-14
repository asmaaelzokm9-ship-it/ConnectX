import hashlib
import os
import sqlite3
import threading
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "connectx.db")
_lock = threading.Lock()


def _conn():
    return sqlite3.connect(DB_PATH)


def init_db():
    with _lock, _conn() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL)""")
        c.execute("""CREATE TABLE IF NOT EXISTS messages(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender TEXT NOT NULL, receiver TEXT,
            text TEXT NOT NULL, timestamp TEXT NOT NULL)""")


def _hash(password, salt=None):
    salt = salt or os.urandom(8).hex()
    return salt + ":" + hashlib.sha256((salt + password).encode()).hexdigest()


def register_user(username, password):
    """Return (ok, error)."""
    if not username or not password:
        return False, "Username and password are required"
    try:
        with _lock, _conn() as c:
            c.execute("INSERT INTO users(username, password_hash) VALUES(?,?)",
                      (username, _hash(password)))
        return True, ""
    except sqlite3.IntegrityError:
        return False, "Username already exists"


def check_login(username, password):
    with _lock, _conn() as c:
        row = c.execute("SELECT password_hash FROM users WHERE username=?",
                        (username,)).fetchone()
    if not row:
        return False
    salt = row[0].split(":")[0]
    return _hash(password, salt) == row[0]


def save_message(sender, receiver, text):
    """receiver=None means group message."""
    with _lock, _conn() as c:
        c.execute("INSERT INTO messages(sender, receiver, text, timestamp) VALUES(?,?,?,?)",
                  (sender, receiver, text, datetime.now().isoformat(timespec="seconds")))


def get_history(username, limit=100):
    """Group messages + private messages involving this user, oldest first."""
    with _lock, _conn() as c:
        rows = c.execute("""SELECT sender, receiver, text, timestamp FROM messages
            WHERE receiver IS NULL OR sender=? OR receiver=?
            ORDER BY id DESC LIMIT ?""", (username, username, limit)).fetchall()
    return [{"from": r[0], "to": r[1], "text": r[2], "time": r[3][11:16]}
            for r in reversed(rows)]
