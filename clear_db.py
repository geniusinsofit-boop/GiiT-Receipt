import sqlite3
import os

BASE_DIR = os.path.abspath('.')
DB_PATH = os.path.join(BASE_DIR, 'receipts.db')

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Delete all receipts
cursor.execute('DELETE FROM receipts')

# Reset the auto-increment sequence
cursor.execute("DELETE FROM sqlite_sequence WHERE name='receipts'")

conn.commit()
conn.close()

print('Database cleared and receipt counter reset to 001')