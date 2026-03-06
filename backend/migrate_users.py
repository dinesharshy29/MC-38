import sqlite3
import os

db_path = os.path.join(os.path.dirname(__file__), 'pathfinder.db')
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Check existing columns
cursor.execute("PRAGMA table_info(users)")
existing = [row[1] for row in cursor.fetchall()]
print("Existing columns:", existing)

migrations = [
    ("login_provider", "ALTER TABLE users ADD COLUMN login_provider VARCHAR(50) DEFAULT 'email'"),
    ("profile_photo", "ALTER TABLE users ADD COLUMN profile_photo VARCHAR(500) DEFAULT ''"),
    ("voice_preference", "ALTER TABLE users ADD COLUMN voice_preference VARCHAR(20) DEFAULT 'female'"),
    ("theme_preference", "ALTER TABLE users ADD COLUMN theme_preference VARCHAR(20) DEFAULT 'dark'"),
]

for col_name, sql in migrations:
    if col_name not in existing:
        cursor.execute(sql)
        print(f"Added column: {col_name}")
    else:
        print(f"Column already exists: {col_name}")

conn.commit()
conn.close()
print("Migration complete!")
