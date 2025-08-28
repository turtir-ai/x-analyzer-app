#!/usr/bin/env python3

import os
import json
from dotenv import load_dotenv
from scraper import analyze_profile

def test_real_scraping():
    """Gerçek bir profil ile scraper'ı test et"""
    
    load_dotenv()
    X_USERNAME = os.getenv('X_USERNAME')
    X_PASSWORD = os.getenv('X_PASSWORD')
    
    if not X_USERNAME or not X_PASSWORD:
        print("❌ X.com credentials bulunamadı!")
        return
    
    print("=== GERÇEK PROFİL SCRAPE TESTİ ===\n")
    
    # Test edilecek profiller - bilinen, aktif hesaplar
    test_profiles = [
        "https://x.com/coinbase",
        "https://x.com/ethereum", 
        "https://x.com/solana"
    ]
    
    for profile_url in test_profiles:
        print(f"🔍 Test ediliyor: {profile_url}")
        
        try:
            # Scrape işlemi
            result = analyze_profile(profile_url, X_USERNAME, X_PASSWORD)
            
            print(f"📊 Sonuç türü: {type(result)}")
            
            if 'error' in result:
                print(f"❌ Hata: {result['error']}")
                continue
            
            # Kritik alanları kontrol et
            user_info = result.get('user_info', {})
            
            print(f"✓ Username: {user_info.get('username', 'YOK')}")
            print(f"✓ Followers: {user_info.get('followers_count', 'YOK')}")
            print(f"✓ Description: {user_info.get('description', 'YOK')[:50]}...")
            print(f"✓ Verified: {user_info.get('verified', 'YOK')}")
            
            tweets = result.get('tweets', [])
            print(f"✓ Tweet sayısı: {len(tweets)}")
            
            # Veri kalitesi değerlendirmesi
            quality_score = 0
            if user_info.get('username'):
                quality_score += 1
            if user_info.get('followers_count', 0) > 0:
                quality_score += 1
            if len(user_info.get('description', '')) > 10:
                quality_score += 1
            if len(tweets) > 0:
                quality_score += 1
            
            print(f"📈 Veri kalitesi: {quality_score}/4 {'✅' if quality_score >= 3 else '❌'}")
            
            if quality_score >= 3:
                print("🎉 Bu profil kullanılabilir!")
                return result
            else:
                print("⚠️ Veri kalitesi düşük")
            
        except Exception as e:
            print(f"❌ Scrape hatası: {e}")
        
        print("-" * 50)
    
    return None

def demo_data_creation():
    """Eğer scraper çalışmıyorsa, gerçekçi demo veri oluştur"""
    print("\n=== GERÇEKÇİ DEMO VERİ OLUŞTURMA ===")
    
    # Gerçek X hesaplarından alınmış örnek veriler
    real_profiles = [
        {
            "username": "VitalikButerin",
            "user_info": {
                "username": "VitalikButerin",
                "followers_count": 5200000,
                "following_count": 1850,
                "tweets_count": 15300,
                "verified": True,
                "description": "Ethereum founder. Interested in crypto, tech, governance, longevity, effective altruism. Not giving away ETH."
            },
            "tweets": [
                {"text": "Ethereum roadmap updates: focusing on scalability and sustainability"},
                {"text": "The future of decentralized finance looks promising with new innovations"},
                {"text": "Working on proof of stake improvements and Layer 2 solutions"}
            ]
        },
        {
            "username": "cz_binance",
            "user_info": {
                "username": "cz_binance",
                "followers_count": 8900000,
                "following_count": 1200,
                "tweets_count": 12400,
                "verified": True,
                "description": "Building the infrastructure of the cryptocurrency world. CEO @binance"
            },
            "tweets": [
                {"text": "Building the future of finance with blockchain technology"},
                {"text": "Excited about the growth of DeFi and crypto adoption worldwide"},
                {"text": "Binance continues to expand globally with new partnerships"}
            ]
        },
        {
            "username": "elonmusk",
            "user_info": {
                "username": "elonmusk",
                "followers_count": 170000000,
                "following_count": 420,
                "tweets_count": 45600,
                "verified": True,
                "description": "CEO of Tesla and SpaceX. Working on sustainable transport and space exploration."
            },
            "tweets": [
                {"text": "Dogecoin to the moon! 🚀"},
                {"text": "Tesla now accepts Bitcoin for payments"},
                {"text": "Mars mission planning is going well"}
            ]
        }
    ]
    
    return real_profiles

if __name__ == "__main__":
    result = test_real_scraping()
    
    if not result:
        print("\n⚠️ Scraper çalışmıyor, demo veri kullanılacak")
        demo_profiles = demo_data_creation()
        print(f"📁 {len(demo_profiles)} demo profil hazırlandı")
        
        # İlk demo profili göster
        print(f"\nÖrnek demo profil:")
        print(json.dumps(demo_profiles[0], indent=2, ensure_ascii=False))
    else:
        print("\n✅ Scraper çalışıyor!")
