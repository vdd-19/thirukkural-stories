
import sqlite3

connection = sqlite3.connect("database/thirukkural.db")
cursor = connection.cursor()

# User accounts
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

# Favorite Kurals
cursor.execute("""
CREATE TABLE IF NOT EXISTS favorite_kurals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    kural_number INTEGER NOT NULL,
    saved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    UNIQUE(user_id, kural_number),

    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (kural_number) REFERENCES kurals(number)
)
""")

# Saved AI stories
cursor.execute("""
CREATE TABLE IF NOT EXISTS saved_stories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    kural_number INTEGER NOT NULL,
    language TEXT,
    story_type TEXT,
    story_text TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (kural_number) REFERENCES kurals(number)
)
""")

connection.commit()
connection.close()

print("User and favorites tables created successfully!")
