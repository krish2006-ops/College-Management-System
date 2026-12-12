import sqlite3
from pathlib import Path

# Find the main project folder
BASE_DIR = Path(__file__).resolve().parent.parent

# Set the database file location
DATABASE_PATH = BASE_DIR / "database" / "college.db"

# Connect to SQLite database
def get_db_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection