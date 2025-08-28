#!/usr/bin/env python3

import sqlite3
import json

def check_profile_data():
    """Veritabanındaki profil verilerinin gerçekliğini kontrol et"""
    
    conn = sqlite3.connect('tasks.db')
    cursor = conn.cursor()
    
    print("=== VERİTABANI İÇERİK ANALİZİ ===\n")
    
    # Analyzed profiles tablosunu kontrol et
    cursor.execute("SELECT COUNT(*) FROM analyzed_profiles")
    count = cursor.fetchone()[0]
    print(f"Toplam analyzed_profiles: {count}")
    
    # İlk 3 profili detaylı incele
    cursor.execute("SELECT username, data FROM analyzed_profiles LIMIT 3")
    profiles = cursor.fetchall()
    
    for i, (username, data_str) in enumerate(profiles, 1):
        print(f"\n--- PROFİL {i}: {username} ---")
        
        try:
            data = json.loads(data_str)
            
            # Profil kaynağını kontrol et
            user_info = data.get('user_info', {})
            profile_info = data.get('profile', {})
            
            print(f"Username: {user_info.get('username', 'N/A')}")
            print(f"Followers: {user_info.get('followers_count', 'N/A')}")
            print(f"Description: {user_info.get('description', 'N/A')[:100]}...")
            print(f"Verified: {user_info.get('verified', 'N/A')}")
            
            # Tweet örnekleri
            tweets = data.get('tweets', [])
            print(f"Tweet sayısı: {len(tweets)}")
            if tweets:
                print(f"İlk tweet: {tweets[0].get('text', 'N/A')[:100]}...")
            
            # Profil verilerinin gerçekliğini değerlendirme
            is_real = True
            problems = []
            
            # Follower count kontrolü
            followers = user_info.get('followers_count', 0)
            if isinstance(followers, int) and followers > 0 and followers < 1000000:
                # Makul görünüyor
                pass
            else:
                is_real = False
                problems.append("Şüpheli follower sayısı")
            
            # Bio kontrolü
            bio = user_info.get('description', '')
            if len(bio) > 10 and 'DM for promo' in bio:
                # Test verisi gibi görünüyor
                is_real = False
                problems.append("Test verisi benzeri bio")
            
            # Tweet kontrolü
            if tweets:
                tweet_texts = [t.get('text', '') for t in tweets]
                if any('Building the future of' in text for text in tweet_texts):
                    is_real = False
                    problems.append("Jenerik test tweet'leri")
            
            print(f"Gerçek profil olasılığı: {'YÜksek' if is_real else 'DÜŞÜK'}")
            if problems:
                print(f"Problemler: {', '.join(problems)}")
                
        except json.JSONDecodeError:
            print("JSON parse hatası!")
    
    # Profiles tablosunu da kontrol et
    print(f"\n=== PROFILES TABLOSU ===")
    cursor.execute("SELECT COUNT(*) FROM profiles")
    old_count = cursor.fetchone()[0]
    print(f"Eski profiles tablosunda: {old_count} kayıt")
    
    if old_count > 0:
        cursor.execute("SELECT username, label FROM profiles LIMIT 5")
        old_profiles = cursor.fetchall()
        print("Eski profil örnekleri:")
        for username, label in old_profiles:
            print(f"  - {username}: {label}")
    
    conn.close()

def check_scraper_functionality():
    """Scraper'ın çalışıp çalışmadığını kontrol et"""
    print(f"\n=== SCRAPER KONTROL ===")
    
    try:
        from scraper import analyze_profile
        print("✓ Scraper modülü import edildi")
        
        # Test profili - gerçek bir X hesabı
        test_url = "https://x.com/elonmusk"  # Bilinen bir profil
        print(f"Test URL: {test_url}")
        
        # Not: Gerçek scrape yapmayacağız, sadece fonksiyon var mı kontrol
        print("Scraper fonksiyonu mevcut, ancak test scrape yapmayacağız")
        
    except ImportError as e:
        print(f"❌ Scraper modülü problemi: {e}")
    
    except Exception as e:
        print(f"❌ Scraper hatası: {e}")

def check_ollama_status():
    """Ollama servisinin durumunu kontrol et"""
    print(f"\n=== OLLAMA KONTROL ===")
    
    import requests
    
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code == 200:
            models = response.json()
            print(f"✓ Ollama çalışıyor")
            print(f"Mevcut modeller: {[m['name'] for m in models.get('models', [])]}")
        else:
            print(f"❌ Ollama yanıt vermiyor: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("❌ Ollama servisine bağlanamıyor (localhost:11434)")
    except Exception as e:
        print(f"❌ Ollama kontrol hatası: {e}")

if __name__ == "__main__":
    check_profile_data()
    check_scraper_functionality()
    check_ollama_status()
    
    print(f"\n=== ÖNERİLER ===")
    print("1. Gerçek profil verisi için scraper'ı çalıştırın")
    print("2. Ollama servisini başlatın: ollama serve")
    print("3. Test verilerini temizleyip gerçek scrape yapın")
    print("4. X.com API credential'larını kontrol edin")
