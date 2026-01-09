import sqlite3

DB_PATH = "scores.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS scores (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            best_score INTEGER DEFAULT 999
        )
    """)
    conn.commit()
    conn.close()

def get_best_score(user_id: int, username: str):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT best_score FROM scores WHERE user_id = ?", (user_id,))
    result = cursor.fetchone()
    if result:
        return result[0]
    else:
        cursor.execute("INSERT INTO scores (user_id, username, best_score) VALUES (?, ?, ?)",
                      (user_id, username, 999))
        conn.commit()
        return 999
    conn.close()

def update_best_score(user_id: int, username: str, score: int):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE scores SET best_score = MIN(best_score, ?), username = ? 
        WHERE user_id = ?
    """, (score, username, user_id))
    conn.commit()
    conn.close()

def get_leaderboard(limit=5):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT username, best_score FROM scores ORDER BY best_score LIMIT ?", (limit,))
    return cursor.fetchall()
    conn.close()
