
import json
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# Read the JSON dataset
json_path = BASE_DIR / "data" / "kurals.json"

with open(json_path, "r", encoding="utf-8") as file:
    dataset = json.load(file)

kurals = dataset["allKural"]

# Connect to SQLite database
db_path = BASE_DIR / "database" / "thirukkural.db"
connection = sqlite3.connect(db_path)
cursor = connection.cursor()

for item in kurals:
    cursor.execute("""
        INSERT OR REPLACE INTO kurals
        (number, chapter_tamil, chapter_english, kural_tamil,
         translation, explanation, meaning_mv, meaning_mk, meaning_sp)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        item["number"],
        item.get("adikaram"),
        item.get("adikaram_en"),
        "\n".join(item.get("kural", [])),
        item.get("translation"),
        item.get("explanation"),
        item.get("mv"),
        item.get("mk"),
        item.get("sp")
    ))

connection.commit()

cursor.execute("SELECT COUNT(*) FROM kurals")
count = cursor.fetchone()[0]

connection.close()

print(f"Successfully imported {count} Kurals!")
