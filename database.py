import sqlite3
from pathlib import Path

#locates the database file
BASE_DIR = Path(__file__).resolve().parent
#Locates the Database
DATABASE_PATH = BASE_DIR /"Creator Pulse.db"

def get_db_connection():
    print("Database file:", DATABASE_PATH)
    print("Database file exists:", DATABASE_PATH.exists())

    connection = sqlite3.connect(DATABASE_PATH)

    connection.row_factory = sqlite3.Row

    connection.execute("PRAGMA foreign_keys = ON")

    return connection