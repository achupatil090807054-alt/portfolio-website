import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "antardrishti.db")


def create_database():

    conn = sqlite3.connect(DB_PATH)

    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS complaints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            complaint TEXT NOT NULL,
            priority TEXT DEFAULT 'Pending',
            status TEXT DEFAULT 'Pending'
        )
    """)

    cursor.execute("PRAGMA table_info(complaints)")

    columns = [column[1] for column in cursor.fetchall()]

    if "status" not in columns:

        cursor.execute("""
            ALTER TABLE complaints
            ADD COLUMN status TEXT DEFAULT 'Pending'
        """)

    conn.commit()
    conn.close()

    print("Database Updated Successfully!")
    print("Database Location:", DB_PATH)


if __name__ == "__main__":
    create_database()