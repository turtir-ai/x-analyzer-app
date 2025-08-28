#!/usr/bin/env python3

from scraper import analyze_profile_for_app
import json

def test_new_scraper():
    """Test the new app-compatible scraper wrapper"""
    
    test_urls = [
        "https://x.com/ethereum",
        "https://x.com/solana",
        "https://x.com/coinbase"
    ]
    
    for url in test_urls:
        print(f"\n🔍 Testing: {url}")
        print("-" * 50)
        
        try:
            result = analyze_profile_for_app(url)
            
            # Check if we got real data
            user_info = result.get('user_info', {})
            username = user_info.get('username', 'N/A')
            followers = user_info.get('followers_count', 0)
            description = user_info.get('description', '')
            tweets = result.get('tweets', [])
            
            print(f"✓ Username: {username}")
            print(f"✓ Followers: {followers:,}")
            print(f"✓ Bio: {description[:100]}...")
            print(f"✓ Tweets: {len(tweets)}")
            
            # Quality check
            if username and username != 'N/A' and followers > 0:
                print("🎉 HIGH QUALITY DATA!")
                
                # Save as demo data if good
                return result
            else:
                print("⚠️ Low quality or mock data")
                
        except Exception as e:
            print(f"❌ Error: {e}")
        
        print("-" * 50)
    
    return None

if __name__ == "__main__":
    print("=== TESTING NEW SCRAPER WRAPPER ===")
    
    good_result = test_new_scraper()
    
    if good_result:
        print("\n✅ Found working scraper data!")
        print(json.dumps(good_result, indent=2, ensure_ascii=False)[:500] + "...")
    else:
        print("\n❌ Scraper not working properly, using fallback demo data")
