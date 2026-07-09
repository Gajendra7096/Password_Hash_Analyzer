"""
History Module
Saves and loads analysis results from local text files.
Each entry is timestamped and stored in the history/ directory.
"""

import os
from datetime import datetime

HISTORY_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "history")


def _ensure_dir():
    """Create history directory if it doesn't exist."""
    os.makedirs(HISTORY_DIR, exist_ok=True)


def save_entry(entry_type: str, details: str):
    """
    Save an analysis entry to a dated history file.
    entry_type: e.g., 'Hash Generated', 'Hash Checked', 'Dictionary Attack', 'Strength Check'
    details: descriptive string with result data.
    """
    _ensure_dir()
    now = datetime.now()
    filename = f"history_{now.strftime('%Y-%m')}.txt"
    filepath = os.path.join(HISTORY_DIR, filename)

    timestamp = now.strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{timestamp}] [{entry_type}] {details}\n"

    with open(filepath, "a", encoding="utf-8") as f:
        f.write(line)


def load_history(month: str = None) -> str:
    """
    Load history entries. If month is None, loads the current month's file.
    Month format: YYYY-MM (e.g., '2026-07')
    Returns the full content as a string, or a 'No history found' message.
    """
    _ensure_dir()
    if month is None:
        month = datetime.now().strftime("%Y-%m")

    filename = f"history_{month}.txt"
    filepath = os.path.join(HISTORY_DIR, filename)

    if not os.path.exists(filepath):
        return f"No history found for {month}."

    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    return content if content.strip() else f"No history found for {month}."


def list_history_files() -> list:
    """Return a sorted list of available history filenames."""
    _ensure_dir()
    files = [f for f in os.listdir(HISTORY_DIR) if f.startswith("history_") and f.endswith(".txt")]
    return sorted(files)


if __name__ == "__main__":
    save_entry("Test", "This is a test entry.")
    print(load_history())
