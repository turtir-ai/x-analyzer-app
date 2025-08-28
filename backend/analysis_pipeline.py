import re
import math
import numpy as np
from textblob import TextBlob
from collections import Counter

def run_analysis_pipeline(profile_data: dict) -> dict:
    """
    Ham profil verisini alır, tüm analiz ve skorlama işlemlerini yapar, 
    sonuçları tek bir dict olarak döndürür.
    """
    result = {}
    
    # 1. Temel metrikleri al
    follower_count = profile_data.get('follower_count', 0)
    following_count = profile_data.get('following_count', 1)
    is_verified = profile_data.get('is_verified', False)
    tweets = profile_data.get('tweets', [])
    bio = profile_data.get('bio', '')
    tweet_count = len(tweets)
    n = max(tweet_count, 1)
    
    # 2. Temel Oranlar ve Skorlar
    result['ff_ratio'] = follower_count / max(following_count, 1)
    
    # 3. Engagement ve Ağırlıklı Stat Score
    likes = sum(int(t.get('likes', 0)) for t in tweets)
    retweets = sum(int(t.get('retweets', 0)) for t in tweets)
    replies = sum(int(t.get('replies', 0)) for t in tweets)
    
    result['stat_score'] = (likes + (2 * retweets) + (3 * replies)) // n
    result['engagement_rate'] = (likes + retweets + replies) / n / max(follower_count, 1) * 100 if follower_count > 0 else 0

    # 4. Sentiment Analizi
    result['bio_polarity'] = TextBlob(bio).sentiment.polarity
    tweet_sentiments = [TextBlob(t.get('text','')).sentiment.polarity for t in tweets if t.get('text')]
    result['avg_tweet_polarity'] = float(np.mean(tweet_sentiments)) if tweet_sentiments else 0
    result['sentiment_variance'] = float(np.var(tweet_sentiments)) if tweet_sentiments else 0

    # 5. İçerik, Sinyal ve Risk Analizi
    tweets_text = [t.get('text', '') for t in tweets]
    all_text = (bio + ' ' + ' '.join(tweets_text)).lower()
    
    CRYPTO_KEYWORDS = ["crypto", "web3", "blockchain", "defi", "nft", "airdrop", "token", "launch", "shill", "giveaway", "btc", "eth"]
    PROMO_KEYWORDS = ["promo", "partnership", "sponsored", "ad", "giveaway", "collab", "dm for", "($/acc)"]
    PROJECT_KEYWORDS = ["building", "launching", "mainnet", "testnet", "backed by", "raised", "hiring", "platform", "protocol"]
    
    result['crypto_score'] = sum(kw in all_text for kw in CRYPTO_KEYWORDS)
    result['promo_score'] = sum(kw in all_text for kw in PROMO_KEYWORDS)
    result['project_score'] = sum(kw in all_text for kw in PROJECT_KEYWORDS)
    
    result['insight_score'] = sum(1 for t in tweets_text if len(t) > 200 or "thread" in t.lower() or "analysis" in t.lower())
    
    spammy_tweets = sum(1 for t in tweets_text if t.count("@") > 3 or t.count("http") > 2)
    result['spam_score'] = min(10 * spammy_tweets / n, 10)

    # 6. Network Analizi
    mentions = {m.lower() for t in tweets for m in t.get('mentions', [])}
    hashtags = [h.lower() for t in tweets for h in t.get('hashtags', [])]
    result['network_reach'] = len(mentions)
    result['hashtag_diversity'] = len(set(hashtags)) / max(len(hashtags), 1) if hashtags else 0

    # 7. Final Kompozit Skorlar
    result['influence_score'] = (math.log10(max(follower_count, 1)) * 4) + (min(result['ff_ratio'], 5) * 2) + (math.log10(max(result['stat_score'], 1)) * 3) + (10 if is_verified else 0)
    result['bot_risk_score'] = 1.0 if result['ff_ratio'] < 0.1 or (following_count > 5000 and result['ff_ratio'] < 1) else 0.0
    result['authenticity_score'] = 1.0 - result['bot_risk_score']
    result['quality_score'] = (result['influence_score'] / 10) * result['authenticity_score'] - result['spam_score']

    # 8. Stat Oranları (EKSİK OLANLAR EKLENDİ)
    result['hashtag_oran'] = sum(len(t.get('hashtags', [])) for t in tweets) / n
    result['mention_oran'] = sum(len(t.get('mentions', [])) for t in tweets) / n
    result['link_oran'] = sum(len(t.get('external_links', [])) for t in tweets) / n
    result['bio_uzunlugu'] = len(bio)
    
    # İçerik Çeşitliliği
    content_types = set()
    for t in tweets:
        if t.get('hashtags'): content_types.add('hashtag')
        if t.get('mentions'): content_types.add('mention')
        if t.get('external_links'): content_types.add('link')
        if t.get('text'): content_types.add('text')
    result['icerik_cesitliligi'] = len(content_types) / 4.0 if content_types else 0.0

    # Tweet Sıklığı (son 30 gün içinde atılan tweet sayısı olarak varsayalım)
    result['tweet_sikligi'] = tweet_count / 30.0
    
    # Kural Tabanlı Ön Sınıflandırma (İNGİLİZCE ETİKETLERLE)
    if result['promo_score'] >= 2 and result['crypto_score'] >= 1:
        result['profile_type'] = "Influencer"
    elif result['project_score'] >= 2:
        result['profile_type'] = "Project"
    elif result['insight_score'] >= 1 and result['crypto_score'] >= 2:
        result['profile_type'] = "Analyst"
    elif result['spam_score'] > 5:
        result['profile_type'] = "Shiller"
    else:
        result['profile_type'] = "Community"
    
    return result
