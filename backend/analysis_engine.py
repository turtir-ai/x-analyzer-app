from textblob import TextBlob
import json
import numpy as np
import re
from datetime import datetime
from collections import Counter
import math
import random
from profile_discovery import analyze_tweets, engagement_quality, network_score, spam_score, classify_profile

def safe_engagement_value(val):
    # Hem eski dict ({"count": x}) hem yeni int için güvenli değer döndürür
    if isinstance(val, dict):
        return val.get('count', 0)
    if isinstance(val, int):
        return val
    return 0

def analyze_data(profile_data: dict) -> dict:
    """
    Performs comprehensive analysis on scraped profile data using NLP and mathematical models.
    Implements advanced sentiment analysis, network analysis, and influence scoring.
    """
    print(f"Analyzing data for user: {profile_data.get('username')}")
    
    # Initialize analysis results
    analysis_results = {
        "sentiment_analysis": {},
        "influence_metrics": {},
        "network_analysis": {},
        "content_analysis": {},
        "engagement_analysis": {},
        "risk_assessment": {},
        "final_scores": {}
    }
    
    # 1. ADVANCED SENTIMENT ANALYSIS
    bio_text = profile_data.get('bio', '')
    tweets = profile_data.get('tweets', [])
    
    # Bio sentiment
    bio_blob = TextBlob(bio_text)
    analysis_results["sentiment_analysis"]["bio_polarity"] = bio_blob.sentiment.polarity
    analysis_results["sentiment_analysis"]["bio_subjectivity"] = bio_blob.sentiment.subjectivity
    
    # Tweet sentiment analysis with variance
    tweet_sentiments = []
    tweet_subjectivity = []
    emotional_words = []
    
    for tweet in tweets:
        text = tweet.get('text', '')
        if text:
            blob = TextBlob(text)
            tweet_sentiments.append(blob.sentiment.polarity)
            tweet_subjectivity.append(blob.sentiment.subjectivity)
            
            # Extract emotional indicators
            emotion_patterns = {
                'excitement': r'\b(amazing|awesome|incredible|fantastic|love|excited)\b',
                'negativity': r'\b(terrible|awful|hate|disgusting|horrible)\b',
                'urgency': r'\b(now|urgent|asap|immediately|hurry)\b',
                'promotional': r'\b(buy|sale|discount|promo|deal|offer)\b'
            }
            
            for emotion, pattern in emotion_patterns.items():
                matches = len(re.findall(pattern, text.lower()))
                emotional_words.append((emotion, matches))
    
    analysis_results["sentiment_analysis"].update({
        "avg_tweet_polarity": np.mean(tweet_sentiments) if tweet_sentiments else 0,
        "sentiment_variance": np.var(tweet_sentiments) if tweet_sentiments else 0,
        "avg_subjectivity": np.mean(tweet_subjectivity) if tweet_subjectivity else 0,
        "emotional_consistency": 1 - (np.var(tweet_sentiments) if tweet_sentiments else 0)
    })
    
    # 2. INFLUENCE METRICS CALCULATION
    follower_count = profile_data.get('follower_count', 0)
    following_count = profile_data.get('following_count', 1)
    tweet_count = profile_data.get('tweet_count', 0)
    is_verified = profile_data.get('is_verified', False)
    
    # Follower-to-following ratio (influence indicator)
    ff_ratio = follower_count / max(following_count, 1)
    
    # Engagement rate calculation
    total_engagement = 0
    if tweets:
        for tweet in tweets:
            likes = safe_engagement_value(tweet.get('likes', 0))
            retweets = safe_engagement_value(tweet.get('retweets', tweet.get('reposts', 0)))
            replies = safe_engagement_value(tweet.get('replies', tweet.get('comments', 0)))
            total_engagement += likes + retweets + replies
    
    avg_engagement_per_tweet = total_engagement / max(len(tweets), 1)
    engagement_rate = avg_engagement_per_tweet / max(follower_count, 1) * 100
    
    # Influence score calculation (mathematical model)
    influence_score = (
        math.log10(max(follower_count, 1)) * 0.3 +
        math.log10(max(avg_engagement_per_tweet, 1)) * 0.25 +
        min(ff_ratio / 10, 10) * 0.2 +
        (50 if is_verified else 0) * 0.15 +
        min(engagement_rate, 10) * 0.1
    )
    
    analysis_results["influence_metrics"].update({
        "follower_following_ratio": ff_ratio,
        "engagement_rate": engagement_rate,
        "avg_engagement_per_tweet": avg_engagement_per_tweet,
        "influence_score": influence_score,
        "verification_bonus": is_verified
    })
    
    # 3. NETWORK ANALYSIS
    hashtags_used = profile_data.get('network_analysis', {}).get('hashtags_used', [])
    mentioned_users = profile_data.get('network_analysis', {}).get('mentioned_users', [])
    
    # Hashtag diversity and frequency
    hashtag_counter = Counter(hashtags_used)
    unique_hashtags = len(set(hashtags_used))
    hashtag_diversity = unique_hashtags / max(len(hashtags_used), 1)
    
    # Network reach estimation
    network_reach = len(set(mentioned_users))
    
    # Crypto/Tech focus detection
    crypto_keywords = ['bitcoin', 'crypto', 'blockchain', 'defi', 'nft', 'ethereum', 'web3']
    tech_keywords = ['ai', 'ml', 'tech', 'startup', 'innovation', 'code', 'programming']
    
    crypto_focus = sum(1 for tag in hashtags_used if any(kw in tag.lower() for kw in crypto_keywords))
    tech_focus = sum(1 for tag in hashtags_used if any(kw in tag.lower() for kw in tech_keywords))
    
    analysis_results["network_analysis"].update({
        "hashtag_diversity": hashtag_diversity,
        "network_reach": network_reach,
        "crypto_focus_score": crypto_focus / max(len(hashtags_used), 1),
        "tech_focus_score": tech_focus / max(len(hashtags_used), 1),
        "top_hashtags": dict(hashtag_counter.most_common(5))
    })
    
    # 4. CONTENT ANALYSIS
    all_text = bio_text + ' ' + ' '.join([tweet.get('text', '') for tweet in tweets])
    
    # Keyword analysis for classification
    influencer_keywords = ['influencer', 'content', 'creator', 'follow', 'subscribe', 'dm for promo']
    project_keywords = ['building', 'founder', 'ceo', 'startup', 'project', 'launching']
    trader_keywords = ['trading', 'trader', 'signals', 'portfolio', 'investment', 'market']
    bot_indicators = ['dm for', 'follow back', 'auto', 'bot', 'link in bio']
    
    keyword_scores = {
        'influencer_score': sum(1 for kw in influencer_keywords if kw in all_text.lower()),
        'project_score': sum(1 for kw in project_keywords if kw in all_text.lower()),
        'trader_score': sum(1 for kw in trader_keywords if kw in all_text.lower()),
        'bot_indicator_score': sum(1 for kw in bot_indicators if kw in all_text.lower())
    }
    
    # Link analysis
    external_links = 0
    for tweet in tweets:
        external_links += len(tweet.get('external_links', []))
    
    analysis_results["content_analysis"].update({
        **keyword_scores,
        "external_link_frequency": external_links / max(len(tweets), 1),
        "bio_length": len(bio_text),
        "avg_tweet_length": np.mean([len(tweet.get('text', '')) for tweet in tweets]) if tweets else 0
    })
    
    # 5. ENGAGEMENT PATTERN ANALYSIS
    engagement_stats = profile_data.get('engagement_stats', {})
    
    # Engagement distribution analysis
    like_ratio = engagement_stats.get('total_likes', 0) / max(total_engagement, 1)
    retweet_ratio = engagement_stats.get('total_retweets', 0) / max(total_engagement, 1)
    reply_ratio = engagement_stats.get('total_replies', 0) / max(total_engagement, 1)
    
    # Engagement authenticity score
    authenticity_score = 1.0
    if engagement_rate > 10:  # Suspiciously high engagement
        authenticity_score -= 0.3
    if like_ratio > 0.9:  # Too many likes compared to other engagement
        authenticity_score -= 0.2
    
    analysis_results["engagement_analysis"].update({
        "like_ratio": like_ratio,
        "retweet_ratio": retweet_ratio,
        "reply_ratio": reply_ratio,
        "engagement_authenticity": max(authenticity_score, 0.1)
    })
    
    # 6. RISK ASSESSMENT
    # Bot detection algorithm
    bot_risk_factors = {
        "ff_ratio_suspicious": ff_ratio < 0.1 or ff_ratio > 100,
        "low_tweet_count": tweet_count < 10,
        "high_following": following_count > 5000,
        "generic_bio": len(bio_text) < 20,
        "excessive_hashtags": len(hashtags_used) / max(len(tweets), 1) > 5,
        "bot_keywords": keyword_scores['bot_indicator_score'] > 2
    }
    
    bot_risk_score = sum(bot_risk_factors.values()) / len(bot_risk_factors)
    
    # Spam/promotional account detection
    spam_indicators = {
        "excessive_external_links": external_links / max(len(tweets), 1) > 0.5,
        "promotional_language": keyword_scores['bot_indicator_score'] > 0,
        "low_engagement_quality": reply_ratio < 0.1,
        "repetitive_content": analysis_results["sentiment_analysis"]["sentiment_variance"] < 0.1
    }
    
    spam_risk_score = sum(spam_indicators.values()) / len(spam_indicators)
    
    analysis_results["risk_assessment"].update({
        "bot_risk_score": bot_risk_score,
        "spam_risk_score": spam_risk_score,
        "authenticity_score": 1 - (bot_risk_score + spam_risk_score) / 2,
        "bot_risk_factors": bot_risk_factors,
        "spam_indicators": spam_indicators
    })
    
    # 7. FINAL COMPOSITE SCORES
    # Influencer Score
    influencer_score = (
        influence_score * 0.4 +
        keyword_scores['influencer_score'] * 10 * 0.3 +
        engagement_rate * 0.2 +
        (1 - bot_risk_score) * 50 * 0.1
    )
    
    # Project Builder Score
    project_score = (
        keyword_scores['project_score'] * 15 * 0.4 +
        analysis_results["network_analysis"]["tech_focus_score"] * 50 * 0.3 +
        influence_score * 0.2 +
        (1 - spam_risk_score) * 50 * 0.1
    )
    
    # Trader Score
    trader_score = (
        keyword_scores['trader_score'] * 15 * 0.4 +
        analysis_results["network_analysis"]["crypto_focus_score"] * 50 * 0.3 +
        engagement_rate * 0.2 +
        (1 - bot_risk_score) * 50 * 0.1
    )
    
    analysis_results["final_scores"].update({
        "influencer_score": max(influencer_score, 0),
        "project_score": max(project_score, 0),
        "trader_score": max(trader_score, 0),
        "overall_quality": (influence_score + (1 - bot_risk_score) * 50) / 2
    })
    
    # --- EK: Scraper'dan gelen metrikleri ve varsa analizde hesaplananları ekle ---
    for key in ["spam_score", "crypto_score", "tech_score", "network_score", "quality_score"]:
        # Scraper'dan geleni öncelikli olarak al, yoksa analizde hesaplananı kullan
        val = profile_data.get(key)
        if val is None:
            # Network ve quality için analizdeki network_analysis veya final_scores'tan al
            if key == "network_score":
                val = analysis_results["network_analysis"].get("network_reach", 0)
            elif key == "quality_score":
                val = analysis_results["final_scores"].get("overall_quality", 0)
            else:
                val = 0
        analysis_results["final_scores"][key] = val
        profile_data[key] = val
    
    # --- KOL/Influencer/Promo/Project Discovery Analizi ---
    tweets_texts = [t.get('text', '') for t in profile_data.get('tweets', [])]
    tweets_data = profile_data.get('tweets', [])
    followers = profile_data.get('followers', [])  # follower id veya dict listesi olabilir
    smart_followers = profile_data.get('smart_followers', [])  # kripto KOL/proje takipçileri

    # Stat oranları hesaplama (her analizde otomatik)
    tweet_count = len(tweets_data) or 1
    hashtag_count = sum(len(t.get('hashtags', [])) for t in tweets_data)
    mention_count = sum(len(t.get('mentions', [])) for t in tweets_data)
    link_count = sum(len(t.get('external_links', [])) for t in tweets_data)
    # İçerik çeşitliliği: farklı içerik türü (text, link, mention, hashtag) oranı
    content_types = set()
    for t in tweets_data:
        if t.get('hashtags'): content_types.add('hashtag')
        if t.get('mentions'): content_types.add('mention')
        if t.get('external_links'): content_types.add('link')
        if t.get('text'): content_types.add('text')
    icerik_cesitliligi = len(content_types) / 4 if content_types else 0
    tweet_sikligi = tweet_count / 30
    bio_uzunlugu = len(profile_data.get('bio', ''))

    # Stat oranlarını hem analysis_results'a hem profile_data'ya ekle
    stat_fields = {
        'hashtag_oran': hashtag_count / tweet_count,
        'mention_oran': mention_count / tweet_count,
        'link_oran': link_count / tweet_count,
        'icerik_cesitliligi': icerik_cesitliligi,
        'tweet_sikligi': tweet_sikligi,
        'bio_uzunlugu': bio_uzunlugu
    }
    analysis_results['stat_fields'] = stat_fields
    profile_data.update(stat_fields)

    # Anahtar kelime ve içerik skorları
    discovery_scores = analyze_tweets(tweets_texts)
    # Etkileşim kalitesi
    discovery_scores['engagement_quality_score'] = engagement_quality(tweets_data)
    # Network skoru
    discovery_scores['network_score'] = network_score(followers, smart_followers)
    # Spam skoru
    discovery_scores['spam_score'] = spam_score(tweets_texts)
    # Otomatik etiket
    discovery_scores['label'] = classify_profile(discovery_scores)

    # Sonuçları profile_data'ya ekle
    profile_data['discovery'] = discovery_scores
    # Ayrıca analysis_results'a da ekle (varsa)
    if 'analysis' in profile_data:
        profile_data['analysis']['discovery'] = discovery_scores

    # Add analysis to the profile data
    profile_data['analysis'] = analysis_results
    print("Advanced analysis complete.")
    return profile_data

if __name__ == '__main__':
    # Example Usage
    mock_data = {
        "url": "https://x.com/elonmusk",
        "username": "elonmusk",
        "name": "Elon Musk",
        "bio": "Chief Engineer of SpaceX; CEO of Tesla, Inc., The Boring Company, and Neuralink; Founder of xAI; President of the Musk Foundation.",
        "follower_count": 150000000,
        "following_count": 300,
        "tweets": [
            {"text": "I love the new update! It's amazing."},
            {"text": "This is a great day for science."},
            {"text": "Feeling optimistic about the future."}
        ]
    }
    analyzed = analyze_data(mock_data)
    print(json.dumps(analyzed, indent=2))