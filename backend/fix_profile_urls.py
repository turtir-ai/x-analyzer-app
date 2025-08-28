import sqlite3

db = sqlite3.connect('x-analyzer-app/backend/tasks.db')
c = db.cursor()
c.execute('SELECT username FROM discovery_queue WHERE profile_url IS NULL OR profile_url = ""')
rows = c.fetchall()
for (username,) in rows:
    url = f'https://x.com/{username}'
    c.execute('UPDATE discovery_queue SET profile_url = ? WHERE username = ?', (url, username))
db.commit()
print('Tüm NULL veya boş profile_url alanları dolduruldu.')
