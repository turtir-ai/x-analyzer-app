#!/usr/bin/env python3

import sqlite3
import json
import time

def manual_insert_test_profile():
    """Manually insert a test profile to verify database schema"""
    
    # Create a test profile in app.py compatible format
    test_profile = {
        'user_info': {
            'username': 'test_manual_user',
            'description': 'This is a manually inserted test profile',
            'followers_count': 5000,
            'following_count': 500,
            'tweets_count': 100,
            'verified': False
        },
        'tweets': [
            {
                'text': 'This is a test tweet for manual insertion',
                'likes': 10,
                'retweets': 5,
                'replies': 2
            }
        ],
        'profile': {
            'bio': 'This is a manually inserted test profile',
            'followers': 5000,
            'following': 500,
            'name': 'Test Manual User',
            'username': 'test_manual_user',
            'verified': False,
            'location': 'Test Location',
            'website': 'https://test.com',
            'total_posts': 100,
            'followers_list': [],
            'following_list': [],
            'likers': [],
            'retweeters': [],
            'comments': [],
            'mentions': [],
        },
        'label': 'Test',
        'analyzed_at': time.time()
    }
    
    # Insert into database
    conn = sqlite3.connect('tasks.db')
    c = conn.cursor()
    
    try:
        c.execute(
            "INSERT OR REPLACE INTO analyzed_profiles (username, data, analyzed_at) VALUES (?, ?, ?)",
            (
                'test_manual_user',
                json.dumps(test_profile, ensure_ascii=False, default=str),
                time.time()
            )
        )
        conn.commit()
        print("✅ Test profile inserted successfully")
        
        # Verify insertion
        c.execute("SELECT username, analyzed_at FROM analyzed_profiles ORDER BY analyzed_at DESC LIMIT 5")
        rows = c.fetchall()
        print("\nLast 5 profiles:")
        for row in rows:
            print(f"  {row[0]} - {row[1]}")
            
    except Exception as e:
        print(f"❌ Error inserting test profile: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    manual_insert_test_profile()
