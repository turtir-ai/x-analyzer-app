import sqlite3

conn = sqlite3.connect('tasks.db')
cursor = conn.cursor()

# Check tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()
print('Tables:', tables)

# Check analyzed_profiles table structure
try:
    cursor.execute("PRAGMA table_info(analyzed_profiles)")
    columns = cursor.fetchall()
    print('analyzed_profiles columns:', columns)
    
    # Check if there's any data
    cursor.execute("SELECT COUNT(*) FROM analyzed_profiles")
    count = cursor.fetchone()[0]
    print(f'Records in analyzed_profiles: {count}')
    
    if count > 0:
        cursor.execute("SELECT username FROM analyzed_profiles LIMIT 5")
        samples = cursor.fetchall()
        print('Sample usernames:', samples)
        
except Exception as e:
    print(f'Error checking analyzed_profiles: {e}')

# Check profiles table as fallback
try:
    cursor.execute("PRAGMA table_info(profiles)")
    columns = cursor.fetchall()
    print('profiles columns:', columns)
    
    cursor.execute("SELECT COUNT(*) FROM profiles")
    count = cursor.fetchone()[0]
    print(f'Records in profiles: {count}')
    
    if count > 0:
        cursor.execute("SELECT username, label FROM profiles LIMIT 5")
        samples = cursor.fetchall()
        print('Sample profiles:', samples)
        
except Exception as e:
    print(f'Error checking profiles: {e}')

conn.close()
