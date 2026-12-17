
import sqlite3

connection = sqlite3.connect("database/thirukkural.db")
cursor = connection.cursor()

cursor.execute("""
DROP TABLE IF EXISTS kurals
""")

cursor.execute("""
CREATE TABLE kurals (
    number INTEGER PRIMARY KEY,
    chapter_tamil TEXT,
    chapter_english TEXT,
    kural_tamil TEXT NOT NULL,
    translation TEXT,
    explanation TEXT,
    meaning_mv TEXT,
    meaning_mk TEXT,
    meaning_sp TEXT
)
""")

connection.commit()
connection.close()

print("Kural database table created successfully!")
