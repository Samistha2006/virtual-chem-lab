"""
ChemLab Storage Utilities
Handles SQLite database operations for the laboratory notebook and experiment history.
"""
import sqlite3
import os
import json
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'database', 'chemlab.db')


def _get_connection():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_database():
    """Create all required tables if they don't exist."""
    conn = _get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS notebook_entries (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            title       TEXT NOT NULL,
            date        TEXT NOT NULL,
            objective   TEXT,
            apparatus   TEXT,
            procedure   TEXT,
            observations TEXT,
            calculations TEXT,
            conclusion  TEXT,
            created_at  TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at  TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS experiment_history (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            module_name     TEXT NOT NULL,
            experiment_name TEXT,
            parameters      TEXT,
            result_summary  TEXT,
            performed_at    TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS quiz_results (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            score       INTEGER,
            total       INTEGER,
            percentage  REAL,
            performed_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()


# ── Notebook CRUD ────────────────────────────────────────────────────────────

def save_notebook_entry(data: dict) -> int:
    """Insert or update a notebook entry. Returns the row id."""
    conn = _get_connection()
    cur = conn.cursor()
    now = datetime.now().isoformat(sep=' ', timespec='seconds')

    if data.get('id'):
        cur.execute("""
            UPDATE notebook_entries
               SET title=?, date=?, objective=?, apparatus=?, procedure=?,
                   observations=?, calculations=?, conclusion=?, updated_at=?
             WHERE id=?
        """, (data.get('title', ''), data.get('date', ''), data.get('objective', ''),
              data.get('apparatus', ''), data.get('procedure', ''),
              data.get('observations', ''), data.get('calculations', ''),
              data.get('conclusion', ''), now, data['id']))
        row_id = data['id']
    else:
        cur.execute("""
            INSERT INTO notebook_entries
                (title, date, objective, apparatus, procedure, observations, calculations, conclusion, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (data.get('title', ''), data.get('date', ''), data.get('objective', ''),
              data.get('apparatus', ''), data.get('procedure', ''),
              data.get('observations', ''), data.get('calculations', ''),
              data.get('conclusion', ''), now, now))
        row_id = cur.lastrowid

    conn.commit()
    conn.close()
    return row_id


def get_all_notebook_entries() -> list:
    conn = _get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM notebook_entries ORDER BY updated_at DESC")
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def get_notebook_entry(entry_id: int) -> dict:
    conn = _get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM notebook_entries WHERE id=?", (entry_id,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else {}


def delete_notebook_entry(entry_id: int):
    conn = _get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM notebook_entries WHERE id=?", (entry_id,))
    conn.commit()
    conn.close()


# ── Experiment history ───────────────────────────────────────────────────────

def log_experiment(module_name: str, experiment_name: str, parameters: dict, result_summary: str):
    conn = _get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO experiment_history (module_name, experiment_name, parameters, result_summary)
        VALUES (?, ?, ?, ?)
    """, (module_name, experiment_name, json.dumps(parameters), result_summary))
    conn.commit()
    conn.close()


def get_experiment_history(limit: int = 50) -> list:
    conn = _get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT * FROM experiment_history ORDER BY performed_at DESC LIMIT ?
    """, (limit,))
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def get_experiment_count() -> int:
    conn = _get_connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM experiment_history")
    count = cur.fetchone()[0]
    conn.close()
    return count


# ── Quiz results ─────────────────────────────────────────────────────────────

def save_quiz_result(score: int, total: int):
    conn = _get_connection()
    cur = conn.cursor()
    pct = round(score / total * 100, 1) if total > 0 else 0
    cur.execute("""
        INSERT INTO quiz_results (score, total, percentage) VALUES (?, ?, ?)
    """, (score, total, pct))
    conn.commit()
    conn.close()


def get_quiz_history(limit: int = 10) -> list:
    conn = _get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM quiz_results ORDER BY performed_at DESC LIMIT ?", (limit,))
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows
