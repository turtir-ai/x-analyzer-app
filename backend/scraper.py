import asyncio
from playwright.async_api import async_playwright
import json
import random
import time
import os

AUTH_STATE_PATH = 'auth_state.json'

async def login_and_save_session(username, password):
    """
    Launches a browser, asks for manual login, and saves the session state.
    NOTE: This is a one-time manual step.
    """
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context()
        page = await context.new_page()
        await page.goto("https://x.com/login")
        print("Please log in manually in the browser window.")
        print("After logging in, press Enter here to continue...")
        input()  # Wait for user to press Enter
        await context.storage_state(path=AUTH_STATE_PATH)
        print(f"Session state saved to {AUTH_STATE_PATH}")
        await browser.close()

async def random_user_agent():
    agents = [
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.1 Safari/605.1.15',
        'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/113.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/117.0',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_14_6) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/112.0.0.0 Safari/537.36',
    ]
    return random.choice(agents)

async def fetch_tweets_via_xhr(page, profile_url, max_count=20):
    tweets = []
    xhr_calls = []
    def intercept_response(response):
        # GraphQL API uç noktalarını hedef al
        if "graphql" in response.url and "UserTweets" in response.url:
            xhr_calls.append(response)
    page.on("response", intercept_response)
    await page.goto(profile_url)
    await asyncio.sleep(random.uniform(3, 7))  # XHR'ların gelmesi için bekle
    # İnsan benzeri davranış: rastgele scroll ve mouse hareketleri
    for _ in range(random.randint(1, 3)):
        await page.mouse.move(random.randint(100, 800), random.randint(100, 600))
        await asyncio.sleep(random.uniform(0.2, 0.7))
        await page.mouse.click(random.randint(100, 800), random.randint(100, 600), delay=random.randint(50, 200))
        await asyncio.sleep(random.uniform(0.2, 0.7))
        await page.keyboard.press('PageDown')
        await asyncio.sleep(random.uniform(0.5, 1.2))
    for xhr in xhr_calls:
        try:
            data = await xhr.json()
            # timeline_v2 veya timeline fallback
            timeline = None
            # Güncel JSON anahtarlarını kontrol et
            if 'data' in data and 'user' in data['data']:
                user_result = data['data']['user']['result']
                if 'timeline_v2' in user_result:
                    timeline = user_result['timeline_v2']['timeline']
                elif 'timeline' in user_result:
                    timeline = user_result['timeline']['timeline']
                elif 'legacy' in user_result and 'tweets' in user_result['legacy']:
                    timeline = user_result['legacy']['tweets']
            if timeline:
                instructions = timeline.get('instructions', []) if isinstance(timeline, dict) else []
                for instr in instructions:
                    if 'entries' in instr:
                        for entry in instr['entries']:
                            if entry['entryId'].startswith('tweet-'):
                                tweet_result = entry['content']['itemContent']['tweet_results']['result']
                                legacy = tweet_result.get('legacy', {})
                                tweets.append({
                                    'text': legacy.get('full_text', ''),
                                    'likes': legacy.get('favorite_count', 0),
                                    'retweets': legacy.get('retweet_count', 0),
                                    'replies': legacy.get('reply_count', 0),
                                    'created_at': legacy.get('created_at', ''),
                                    'id_str': legacy.get('id_str', ''),
                                    'mentions': [m['screen_name'] for m in legacy.get('entities', {}).get('user_mentions', [])],
                                    'hashtags': [h['text'] for h in legacy.get('entities', {}).get('hashtags', [])],
                                    'external_links': [u['expanded_url'] for u in legacy.get('entities', {}).get('urls', [])],
                                })
                                if len(tweets) >= max_count:
                                    break
            # TweetResultByRestId veya TweetDetail için (tekil tweet sayfası)
            elif 'data' in data and ('tweetResult' in data['data'] or 'tweet' in data['data']):
                tweet_result = data['data'].get('tweetResult', data['data'].get('tweet', {})).get('result', {})
                legacy = tweet_result.get('legacy', {})
                tweets.append({
                    'text': legacy.get('full_text', ''),
                    'likes': legacy.get('favorite_count', 0),
                    'retweets': legacy.get('retweet_count', 0),
                    'replies': legacy.get('reply_count', 0),
                    'created_at': legacy.get('created_at', ''),
                    'id_str': legacy.get('id_str', ''),
                    'mentions': [m['screen_name'] for m in legacy.get('entities', {}).get('user_mentions', [])],
                    'hashtags': [h['text'] for h in legacy.get('entities', {}).get('hashtags', [])],
                    'external_links': [u['expanded_url'] for u in legacy.get('entities', {}).get('urls', [])],
                })
        except Exception as e:
            print(f"[XHR JSON parse error]: {e}")
    return tweets[:max_count]

# analyze_profile fonksiyonu sadece ham veri dönecek şekilde sadeleştirilecek
# Analiz, skor ve hesaplama fonksiyonları kaldırılacak
async def analyze_profile(profile_url: str) -> dict:
    """
    Sadece X.com profilinden saf veri çeker. Analiz ve skor işlemleri yapılmaz.
    """
    print(f"Scraping profile: {profile_url}")
    try:
        async with async_playwright() as p:
            browser = await p.chromium.launch(
                headless=True,
                args=[
                    '--disable-blink-features=AutomationControlled',
                    '--disable-dev-shm-usage',
                    '--no-sandbox',
                    '--disable-setuid-sandbox'
                ]
            )
            import os
            if not os.path.exists(AUTH_STATE_PATH):
                raise Exception(f"[ERROR] Login session dosyası ({AUTH_STATE_PATH}) bulunamadı. Lütfen önce login_and_save_session ile giriş yapın.")
            context = await browser.new_context(
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
                viewport={'width': 1920, 'height': 1080},
                storage_state=AUTH_STATE_PATH
            )
            page = await context.new_page()
            try:
                await page.goto(profile_url, wait_until='domcontentloaded', timeout=30000)
            except Exception as e:
                print(f"[ERROR] Page.goto failed for {profile_url}: {e}")
                await browser.close()
                raise
            await asyncio.sleep(2)
            username = profile_url.split("/")[-1]
            profile_data = {
                "url": profile_url,
                "username": username,
                "name": "",
                "bio": "",
                "follower_count": 0,
                "following_count": 0,
                "tweet_count": 0,
                "join_date": "",
                "is_verified": False,
                "location": "",
                "website": "",
                "tweets": []
            }
            # Extract profile information (name, bio, verified, stats, location, website)
            try:
                # Name
                name_selector = '[data-testid="UserName"] span'
                name_element = await page.query_selector(name_selector)
                if name_element:
                    profile_data["name"] = await name_element.inner_text()
                
                # Bio
                bio_selector = '[data-testid="UserDescription"]'
                bio_element = await page.query_selector(bio_selector)
                if bio_element:
                    profile_data["bio"] = await bio_element.inner_text()
                
                # Verification badge
                verified_selector = '[aria-label*="Verified"]'
                verified_element = await page.query_selector(verified_selector)
                profile_data["is_verified"] = verified_element is not None
                
                # Takipçi ve following sayısı için gelişmiş selector ve eşleştirme
                import re
                stat_links = await page.query_selector_all(
                    'a[role="link"][href$="/followers"], a[role="link"][href$="/verified_followers"], a[role="link"][href$="/following"]'
                )
                for link in stat_links:
                    spans = await link.query_selector_all('span')
                    count = None
                    label = None
                    for span in spans:
                        text = await span.inner_text()
                        # K, M, B formatlarını sayıya çevir
                        def parse_count(text):
                            text = text.replace(',', '').replace(' ', '').lower()
                            if 'k' in text:
                                return int(float(text.replace('k', '')) * 1_000)
                            elif 'm' in text:
                                return int(float(text.replace('m', '')) * 1_000_000)
                            elif 'b' in text:
                                return int(float(text.replace('b', '')) * 1_000_000_000)
                            elif text.isdigit():
                                return int(text)
                            else:
                                return None
                        parsed = parse_count(text)
                        if parsed is not None:
                            count = parsed
                        elif 'followers' in text.lower():
                            label = 'followers'
                        elif 'following' in text.lower():
                            label = 'following'
                    if count is not None and label:
                        if label == 'followers':
                            profile_data["follower_count"] = count
                        elif label == 'following':
                            profile_data["following_count"] = count
                # Eğer hala follower_count yoksa, fallback uygulanıyor
                if "follower_count" not in profile_data or profile_data["follower_count"] == 0:
                    print("[WARN] Takipçi sayısı bulunamadı, fallback uygulanıyor.")
                    profile_data["follower_count"] = 0
                if "following_count" not in profile_data or profile_data["following_count"] == 0:
                    print("[WARN] Following sayısı bulunamadı, fallback uygulanıyor.")
                    profile_data["following_count"] = 0
                # Tweet/post sayısı fallback
                if "tweet_count" not in profile_data or profile_data["tweet_count"] == 0:
                    # X.com yeni arayüzünde: <div>122 posts</div>
                    post_divs = await page.query_selector_all('div')
                    for div in post_divs:
                        text = await div.inner_text()
                        if text and "posts" in text.lower():
                            import re
                            match = re.search(r'([\d,.]+)\s*posts', text.lower())
                            if match:
                                num_text = match.group(1).replace(',', '')
                                def parse_count(text):
                                    text = text.lower()
                                    if 'k' in text:
                                        return int(float(text.replace('k', '')) * 1_000)
                                    elif 'm' in text:
                                        return int(float(text.replace('m', '')) * 1_000_000)
                                    elif 'b' in text:
                                        return int(float(text.replace('b', '')) * 1_000_000_000)
                                    elif text.isdigit():
                                        return int(text)
                                    else:
                                        return 0
                                profile_data["tweet_count"] = parse_count(num_text)
                                break
                    # Hâlâ yoksa, fallback olarak tweet listesinin uzunluğunu kullan
                    if "tweet_count" not in profile_data or profile_data["tweet_count"] == 0:
                        print("[WARN] Tweet sayısı bulunamadı, fallback uygulanıyor.")
                        profile_data["tweet_count"] = len(profile_data.get("tweets", []))
                
                # Location
                location_selector = '[data-testid="UserLocation"]'
                location_element = await page.query_selector(location_selector)
                if location_element:
                    profile_data["location"] = await location_element.inner_text()
                
                # Website
                website_selector = '[data-testid="UserUrl"] a'
                website_element = await page.query_selector(website_selector)
                if website_element:
                    profile_data["website"] = await website_element.get_attribute('href')
                
            except Exception as e:
                print(f"Error extracting basic profile data: {e}")
            
            # --- Tweetleri XHR/JSON ile çek ---
            tweets = await fetch_tweets_via_xhr(page, profile_url, max_count=20)
            profile_data['tweets'] = tweets
            profile_data['tweet_count'] = len(tweets)
            await browser.close()
            print(f"Successfully scraped profile: {username}")
            return profile_data
    except Exception as e:
        print(f"Error during scraping for {profile_url}: {e}")
        try:
            await browser.close()
        except:
            pass
        raise

async def fetch_following_list(username, max_count=50):
    from playwright.async_api import async_playwright
    users = set()
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        await page.goto(f"https://x.com/{username}/following")
        await page.wait_for_timeout(2000)
        while len(users) < max_count:
            cards = await page.query_selector_all('div[data-testid="UserCell"]')
            for card in cards:
                handle = await card.query_selector('div[dir="ltr"] > span')
                if handle:
                    text = await handle.inner_text()
                    if text.startswith('@'):
                        users.add(text[1:])
            await page.keyboard.press('PageDown')
            await page.wait_for_timeout(1000)
            if len(cards) == 0:
                break
        await browser.close()
    return list(users)[:max_count]

async def fetch_followers_list(username, max_count=50):
    from playwright.async_api import async_playwright
    users = set()
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        await page.goto(f"https://x.com/{username}/followers")
        await page.wait_for_timeout(2000)
        while len(users) < max_count:
            cards = await page.query_selector_all('div[data-testid="UserCell"]')
            for card in cards:
                handle = await card.query_selector('div[dir="ltr"] > span')
                if handle:
                    text = await handle.inner_text()
                    if text.startswith('@'):
                        users.add(text[1:])
            await page.keyboard.press('PageDown')
            await page.wait_for_timeout(1000)
            if len(cards) == 0:
                break
        await browser.close()
    return list(users)[:max_count]

if __name__ == '__main__':
    # Example of how to run the login function
    # asyncio.run(login_and_save_session("YOUR_USERNAME", "YOUR_PASSWORD"))

    # Example of how to run the analysis function
    async def main():
        test_url = "https://x.com/elonmusk"
        data = await analyze_profile(test_url)
        print(json.dumps(data, indent=2))
    
    # Test the sync wrapper
    def test_sync():
        test_url = "https://x.com/ethereum"
        data = analyze_profile_for_app(test_url)
        print("Sync wrapper result:")
        print(json.dumps(data, indent=2, ensure_ascii=False))
    
    # To run the main async function:
    # asyncio.run(main())
    # test_sync()
