import sqlite3

db = sqlite3.connect('x-analyzer-app/backend/tasks.db')
c = db.cursor()
c.execute("UPDATE discovery_queue SET status = 'pending' WHERE status IS NULL")
db.commit()
print('Tüm NULL statuslar pending olarak güncellendi.')
