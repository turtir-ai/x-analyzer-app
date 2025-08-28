import re

CRYPTO_KEYWORDS = [
    "crypto", "web3", "blockchain", "defi", "nft", "airdrop", "ido", "token", "launch", "partnership", "promo", "shill", "giveaway", "presale", "ico"
]
PROMO_KEYWORDS = [
    "promo", "partnership", "sponsored", "ad", "giveaway", "collab", "launch", "airdrop"
]
PROJECT_KEYWORDS = [
    "token", "project", "launch", "ido", "ico", "presale", "mainnet", "testnet"
]


def keyword_score(text, keywords):
    score = sum(1 for kw in keywords if re.search(rf"\\b{kw}\\b", text, re.IGNORECASE))
    return min(score, 5)  # max 5


def analyze_tweets(tweets):
    crypto_score = 0
    promo_score = 0
    project_score = 0
    insight_score = 0
    for tweet in tweets:
        crypto_score += keyword_score(tweet, CRYPTO_KEYWORDS)
        promo_score += keyword_score(tweet, PROMO_KEYWORDS)
        project_score += keyword_score(tweet, PROJECT_KEYWORDS)
        # Basit özgünlük/analiz puanı: uzunluk, soru, analiz kelimeleri
        if len(tweet) > 100 or "analysis" in tweet.lower() or "thread" in tweet.lower():
            insight_score += 1
    n = max(len(tweets), 1)
    return {
        "crypto_score": crypto_score // n,
        "promo_score": promo_score // n,
        "project_score": project_score // n,
        "insight_score": insight_score // n
    }


def engagement_quality(tweets_data):
    # tweets_data: [{'likes': 10, 'retweets': 2, 'replies': 1, ...}, ...]
    
    def safe_get_int(tweet, key, default=0):
        """Güvenli şekilde integer değer al"""
        val = tweet.get(key, default)
        if isinstance(val, (int, float)):
            return int(val)
        elif isinstance(val, dict) and 'count' in val:
            return int(val['count'])
        else:
            return default
    
    likes = sum(safe_get_int(t, 'likes') for t in tweets_data)
    retweets = sum(safe_get_int(t, 'retweets') for t in tweets_data)
    replies = sum(safe_get_int(t, 'replies') for t in tweets_data)
    
    n = max(len(tweets_data), 1)
    return (likes + 2*retweets + 3*replies) // n  # ağırlıklı ortalama


def network_score(followers, smart_followers):
    # smart_followers: kripto KOL veya proje hesabı olan takipçiler
    if not followers:
        return 0
    return min(10 * len(smart_followers) // len(followers), 10)


def spam_score(tweets):
    # Çok tekrar, kısa tweet, sürekli aynı kelime, çok fazla mention, link, vs.
    spammy = sum(1 for t in tweets if t.count("@") > 3 or t.count("http") > 1 or len(t) < 20)
    return min(10 * spammy // max(len(tweets), 1), 10)


def classify_profile(scores):
    if scores.get("crypto_score", 0) > 3 and scores.get("promo_score", 0) > 2:
        return "promo influencer"
    elif scores.get("crypto_score", 0) > 3 and scores.get("insight_score", 0) > 2:
        return "analyst"
    elif scores.get("project_score", 0) > 2:
        return "project"
    elif scores.get("spam_score", 0) > 5:
        return "shiller"
    else:
        return "regular" 