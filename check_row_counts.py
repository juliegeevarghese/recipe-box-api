import sqlite3

def count_rows(path, table):
    conn = sqlite3.connect(path)
    cur = conn.cursor()
    cur.execute(f"SELECT COUNT(*) FROM {table}")
    n = cur.fetchone()[0]
    conn.close()
    return n

print("DEV users:", count_rows("recipes.db", "users"))
print("TEST users:", count_rows("recipes-test.db", "users"))
print("DEV recipes:", count_rows("recipes.db", "recipes"))
print("TEST recipes:", count_rows("recipes-test.db", "recipes"))