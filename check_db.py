import sqlite3
import os

BASE_DIR = os.path.abspath('.')
DB_PATH = os.path.join(BASE_DIR, 'receipts.db')

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Check count
cursor.execute('SELECT COUNT(*) FROM receipts')
count = cursor.fetchone()[0]
print(f'Receipts in DB: {count}')

# Check next id
cursor.execute("SELECT seq FROM sqlite_sequence WHERE name='receipts'")
seq = cursor.fetchone()
if seq:
    print(f'Next receipt ID: {seq[0] + 1}')
else:
    print('No sequence, next ID will be 1')

conn.close()