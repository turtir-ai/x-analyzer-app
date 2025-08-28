import re
import json
import sqlite3
import asyncio
from typing import Dict, List, Set, Tuple
from datetime import datetime, timedelta
import requests
from textblob import TextBlob
import numpy as np
from collections import Counter
import time
import random

class TargetFinder:
    """
    Influencer ve reklam veren bulmak için gelişmiş arama motoru
    """
    
    def __init__(self, db_path: str = 'tasks.db'):
        self.db_path = db_path
        
        # Influencer arama kalıpları
        self.influencer_patterns = {
            'direct_promo': [
                r'\bDM for promo\b',
                r'\bDM for promotion\b',
                r'\bDM for collab\b',
                r'\bDM for collaboration\b',
                r'\bDM for partnership\b',
                r'\bsponsor\b',
                r'\bsponsored\b',
                r'\bpromo\b',
                r'\bpromotion\b'
            ],
            'collaboration': [
                r'\bcollab\b',
                r'\bcollaboration\b',
                r'\bpartnership\b',
                r'\bpartner with\b',
                r'\bworking with\b',
                r'\bteam up\b'
            ],
            'kol_identity': [
                r'\bKOL\b',
                r'\binfluencer\b',
                r'\bcontent creator\b',
                r'\bsocial media\b',
                r'\bbrand ambassador\b',
                r'\bcrypto influencer\b',
                r'\bthought leader\b'
            ],
            'shilling': [
                r'\bshill\b',
                r'\bshilling\b',
                r'\bpromoting\b',
                r'\brecommend\b',
                r'\bcheck out\b',
                r'\bbullish on\b',
                r'\bAPE\b',
                r'\bFOMO\b'
            ],
            'airdrop_hunters': [
                r'\bairdrop\b',
                r'\bgiveaway\b',
                r'\bwhitelist\b',
                r'\bWL\b',
                r'\btestnet\b',
                r'\bpoints farming\b',
                r'\bfree tokens\b',
                r'\bdrop\b'
            ],
            'community_builders': [
                r'\bcommunity\b',
                r'\bmod\b',
                r'\bmoderator\b',
                r'\badmin\b',
                r'\bmanager\b',
                r'\bbuilding community\b',
                r'\bengagement\b'
            ]
        }
        
        # Reklam veren arama kalıpları
        self.advertiser_patterns = {
            'project_launch': [
                r'\blaunching soon\b',
                r'\bmainnet is live\b',
                r'\btestnet coming\b',
                r'\bwe are building\b',
                r'\bunder development\b',
                r'\bcoming soon\b',
                r'\bstay tuned\b',
                r'\bget ready\b'
            ],
            'funding': [
                r'\braised \$\d+\w*\b',
                r'\bseed round\b',
                r'\bseries A\b',
                r'\bstrategic investment\b',
                r'\bbacked by\b',
                r'\bfunding\b',
                r'\binvestment\b',
                r'\bVC\b'
            ],
            'hiring': [
                r'\bwe are hiring\b',
                r'\bhiring\b',
                r'\blooking for\b',
                r'\bjoin our team\b',
                r'\bcareer\b',
                r'\bmarketing lead\b',
                r'\bKOL manager\b',
                r'\bcommunity manager\b',
                r'\bgrowth hacker\b'
            ],
            'partnership_seeking': [
                r'\bnew partnership\b',
                r'\bseeking partners\b',
                r'\bpartnership opportunity\b',
                r'\bstrategic partnership\b',
                r'\bintegration\b',
                r'\bcollaboration opportunity\b'
            ],
            'marketing_signals': [
                r'\bmarketing\b',
                r'\bpromotion\b',
                r'\bgrowth\b',
                r'\buser acquisition\b',
                r'\bcommunity building\b',
                r'\bbrand awareness\b',
                r'\breach out\b'
            ],
            'project_identity': [
                r'\b(platform|protocol|exchange|analytics|infrastructure|marketplace|layer-1|l1|l2|mainnet)\b',
                r'\b(conference|event|summit|hackathon|expo)\b',
                r'\b(gaming|gamefi|onchain game)\b',
                r'\b(cross-chain|multichain|bridge)\b',
                r'app\.[\w\.]+',  # app.debridge.finance gibi linkleri yakalamak için
                r'foundation', # Sei_FND gibi ifadeler için
                r'the fastest l1', # "The Fastest L1 Blockchain" gibi ifadeler için
                r'modular oracles', # "Modular oracles for DeFi" gibi ifadeler için
                r'\b(exchange|trading platform|onchain capital markets|crypto rails)\b',
                r'\b(buys, sells, and stores crypto)\b',
                r'powered by @\w+', # 'powered by @seinetwork' gibi ifadeler için
            ],
        }
        
        # Özel sektör anahtar kelimeleri
        self.sector_keywords = {
            'gamefi': ['gamefi', 'game', 'gaming', 'nft game', 'play to earn', 'p2e'],
            'defi': ['defi', 'decentralized finance', 'yield', 'liquidity', 'swap', 'dex'],
            'ai': ['ai', 'artificial intelligence', 'machine learning', 'ml', 'chatbot'],
            'socialfi': ['socialfi', 'social', 'creator economy', 'content creator'],
            'depin': ['depin', 'decentralized physical infrastructure'],
            'rwa': ['rwa', 'real world assets', 'tokenization'],
            'meme': ['meme', 'memecoin', 'community driven', 'viral'],
            'layer2': ['layer2', 'l2', 'scaling', 'rollup'],
            'nft': ['nft', 'non-fungible', 'digital art', 'collectible'],
            'dao': ['dao', 'decentralized autonomous', 'governance', 'voting']
        }
        
        # Büyük yatırımcılar ve fon isimleri
        self.major_investors = [
            'a16z crypto', 'paradigm', 'binance labs', 'multicoin capital',
            'coinbase ventures', 'pantera capital', 'andreessen horowitz',
            'sequoia capital', 'tiger global', 'framework ventures',
            'polychain capital', 'delphi digital', 'alameda research',
            'jump crypto', 'three arrows capital', 'galaxy digital'
        ]

    def calculate_influence_score(self, profile_data: dict) -> float:
        """Etki skoru hesaplama"""
        user_info = profile_data.get('user_info', {})
        
        followers = user_info.get('followers_count', 0)
        following = user_info.get('following_count', 1)
        tweets = user_info.get('tweets_count', 0)
        verified = user_info.get('verified', False)
        
        # Temel metrikler
        ff_ratio = followers / max(following, 1)
        
        # Engagement hesaplama
        engagement_score = 0
        tweets_data = profile_data.get('tweets', [])
        if tweets_data:
            total_engagement = 0
            for tweet in tweets_data:
                likes = tweet.get('likes', {}).get('count', 0) if isinstance(tweet.get('likes'), dict) else tweet.get('likes', 0)
                retweets = tweet.get('retweets', {}).get('count', 0) if isinstance(tweet.get('retweets'), dict) else tweet.get('retweets', 0)
                replies = tweet.get('replies', {}).get('count', 0) if isinstance(tweet.get('replies'), dict) else tweet.get('replies', 0)
                total_engagement += likes + retweets + replies
            
            engagement_score = total_engagement / max(len(tweets_data), 1)
        
        # Toplam etki skoru
        influence_score = (
            np.log10(max(followers, 1)) * 0.4 +
            min(ff_ratio / 10, 10) * 0.3 +
            np.log10(max(engagement_score, 1)) * 0.2 +
            (50 if verified else 0) * 0.1
        )
        
        return min(influence_score, 100)

    def analyze_profile_for_targeting(self, profile_data: dict) -> dict:
        """Profili hedef kitle analizi için değerlendirme"""
        
        # Tüm metin içeriğini birleştir
        bio = profile_data.get('user_info', {}).get('description', '')
        tweets = profile_data.get('tweets', [])
        all_text = bio + ' ' + ' '.join([tweet.get('text', '') for tweet in tweets])
        all_text = all_text.lower()
        
        result = {
            'username': profile_data.get('user_info', {}).get('username', ''),
            'influence_score': self.calculate_influence_score(profile_data),
            'is_influencer': False,
            'is_advertiser': False,
            'influencer_type': [],
            'advertiser_type': [],
            'sector_focus': [],
            'risk_level': 'low',
            'contact_info': {},
            'targeting_signals': []
        }
        
        # Influencer analizi
        influencer_score = 0
        for category, patterns in self.influencer_patterns.items():
            matches = sum(1 for pattern in patterns if re.search(pattern, all_text, re.IGNORECASE))
            if matches > 0:
                result['influencer_type'].append(category)
                result['targeting_signals'].append(f"Influencer signal: {category} ({matches} matches)")
                influencer_score += matches
        
        # Reklam veren analizi
        advertiser_score = 0
        for category, patterns in self.advertiser_patterns.items():
            matches = sum(1 for pattern in patterns if re.search(pattern, all_text, re.IGNORECASE))
            if matches > 0:
                result['advertiser_type'].append(category)
                result['targeting_signals'].append(f"Advertiser signal: {category} ({matches} matches)")
                advertiser_score += matches
        
        # Sektör analizi
        for sector, keywords in self.sector_keywords.items():
            matches = sum(1 for keyword in keywords if keyword in all_text)
            if matches > 0:
                result['sector_focus'].append(sector)
                result['targeting_signals'].append(f"Sector focus: {sector} ({matches} matches)")
        
        # Büyük yatırımcı bağlantıları
        for investor in self.major_investors:
            if investor in all_text:
                result['targeting_signals'].append(f"Connected to major investor: {investor}")
                advertiser_score += 2
        
        # Sonuç belirleme
        result['is_influencer'] = influencer_score >= 2 or result['influence_score'] > 30
        result['is_advertiser'] = advertiser_score >= 1
        
        # İletişim bilgileri çıkarma
        result['contact_info'] = self.extract_contact_info(all_text)
        
        # Risk seviyesi
        if result['influence_score'] > 70 and len(result['targeting_signals']) > 5:
            result['risk_level'] = 'high_value'
        elif result['influence_score'] > 40 and len(result['targeting_signals']) > 3:
            result['risk_level'] = 'medium'
        else:
            result['risk_level'] = 'low'
        
        return result

    def extract_contact_info(self, text: str) -> dict:
        """İletişim bilgilerini çıkarma"""
        contact_info = {}
        
        # Email adresleri
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(email_pattern, text)
        if emails:
            contact_info['emails'] = emails
        
        # Telegram kullanıcı adları
        telegram_pattern = r'@\w+|t\.me/\w+'
        telegram_matches = re.findall(telegram_pattern, text)
        if telegram_matches:
            contact_info['telegram'] = telegram_matches
        
        # Discord kullanıcı adları
        discord_pattern = r'discord\.gg/\w+|discord\.com/\w+'
        discord_matches = re.findall(discord_pattern, text)
        if discord_matches:
            contact_info['discord'] = discord_matches
        
        # Website linkleri
        url_pattern = r'https?://(?:[-\w.])+(?:[:\d]+)?(?:/(?:[\w/_.])*(?:\?(?:[\w&=%.])*)?(?:#(?:[\w.])*)?)?'
        urls = re.findall(url_pattern, text)
        if urls:
            contact_info['websites'] = urls
        
        return contact_info

    def _make_json_serializable(self, obj):
        """Make object JSON serializable by converting problematic types"""
        if isinstance(obj, dict):
            return {key: self._make_json_serializable(value) for key, value in obj.items()}
        elif isinstance(obj, list):
            return [self._make_json_serializable(item) for item in obj]
        elif isinstance(obj, set):
            return list(obj)
        elif isinstance(obj, (int, float, str, bool)) or obj is None:
            return obj
        elif hasattr(obj, '__dict__'):
            return self._make_json_serializable(obj.__dict__)
        else:
            return str(obj)

    def save_target_to_db(self, target_data: dict):
        """Hedef kişiyi veritabanına kaydetme"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        # Targets tablosunu oluştur
        c.execute('''CREATE TABLE IF NOT EXISTS targets (
            username TEXT PRIMARY KEY,
            target_type TEXT,
            influence_score REAL,
            targeting_data TEXT,
            discovered_at REAL,
            last_updated REAL,
            status TEXT DEFAULT 'active'
        )''')
        
        # JSON serialization için veriyi hazırla
        safe_data = self._make_json_serializable(dict(target_data))
        
        now = time.time()
        c.execute('''INSERT OR REPLACE INTO targets 
                     (username, target_type, influence_score, targeting_data, discovered_at, last_updated, status)
                     VALUES (?, ?, ?, ?, ?, ?, ?)''',
                  (target_data['username'],
                   'influencer' if target_data['is_influencer'] else 'advertiser',
                   target_data['influence_score'],
                   json.dumps(safe_data, ensure_ascii=False, default=str),
                   now, now, 'active'))
        
        conn.commit()
        conn.close()

    def get_targets_by_type(self, target_type: str = None, min_influence: float = 0) -> List[dict]:
        """Hedef kişileri türe göre getirme"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        query = '''SELECT username, target_type, influence_score, targeting_data, discovered_at, last_updated
                   FROM targets WHERE status = 'active' AND influence_score >= ?'''
        params = [min_influence]
        
        if target_type:
            query += ' AND target_type = ?'
            params.append(target_type)
        
        query += ' ORDER BY influence_score DESC, discovered_at DESC'
        
        c.execute(query, params)
        rows = c.fetchall()
        conn.close()
        
        targets = []
        for row in rows:
            try:
                targeting_data = json.loads(row[3])
                targets.append({
                    'username': row[0],
                    'target_type': row[1],
                    'influence_score': row[2],
                    'targeting_data': targeting_data,
                    'discovered_at': row[4],
                    'last_updated': row[5]
                })
            except json.JSONDecodeError:
                continue
        
        return targets

    def search_targets_by_keywords(self, keywords: List[str], sector: str = None) -> List[dict]:
        """Anahtar kelimelere göre hedef arama"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        # Analyzed profiles tablosundan ara
        c.execute('SELECT username, data FROM analyzed_profiles')
        rows = c.fetchall()
        conn.close()
        
        matching_targets = []
        
        for row in rows:
            try:
                profile_data = json.loads(row[1])
                
                # Profili analiz et
                target_analysis = self.analyze_profile_for_targeting(profile_data)
                
                # Anahtar kelime eşleşmesi kontrolü
                bio = profile_data.get('user_info', {}).get('description', '').lower()
                tweets = profile_data.get('tweets', [])
                all_text = bio + ' ' + ' '.join([tweet.get('text', '') for tweet in tweets]).lower()
                
                keyword_matches = sum(1 for keyword in keywords if keyword.lower() in all_text)
                
                # Sektör filtresi
                sector_match = True
                if sector and sector not in target_analysis['sector_focus']:
                    sector_match = False
                
                if keyword_matches > 0 and sector_match:
                    target_analysis['keyword_matches'] = keyword_matches
                    target_analysis['matched_keywords'] = [kw for kw in keywords if kw.lower() in all_text]
                    # JSON serializable yap
                    serializable_result = self._make_json_serializable(target_analysis)
                    matching_targets.append(serializable_result)
                    
            except (json.JSONDecodeError, KeyError):
                continue
        
        # Etki skoruna göre sırala
        matching_targets.sort(key=lambda x: (x['influence_score'], x['keyword_matches']), reverse=True)
        
        return matching_targets

    def get_discovery_suggestions(self, profile_data: dict) -> List[str]:
        """Yeni keşif önerileri"""
        suggestions = []
        
        # Tweets'lerden mention çıkar
        tweets = profile_data.get('tweets', [])
        mentioned_users = set()
        
        for tweet in tweets:
            text = tweet.get('text', '')
            mentions = re.findall(r'@(\w+)', text)
            mentioned_users.update(mentions)
        
        # Profil bilgilerinden bağlantılar
        if 'profile' in profile_data:
            profile = profile_data['profile']
            for key in ['likers', 'retweeters', 'comments', 'mentions', 'followers_list', 'following_list']:
                users = profile.get(key, [])
                for user in users:
                    if isinstance(user, str):
                        mentioned_users.add(user)
                    elif isinstance(user, dict) and 'username' in user:
                        mentioned_users.add(user['username'])
        
        # Önerileri sınırla
        suggestions = list(mentioned_users)[:50]
        
        return suggestions

# Kullanım örneği
if __name__ == "__main__":
    finder = TargetFinder()
    
    # Test profili
    test_profile = {
        'user_info': {
            'username': 'test_user',
            'description': 'DM for promo. Building the future of DeFi. Backed by a16z crypto.',
            'followers_count': 10000,
            'following_count': 500,
            'verified': True
        },
        'tweets': [
            {'text': 'Excited to announce our new partnership with @example!'},
            {'text': 'Airdrop coming soon! Join our community.'}
        ]
    }
    
    # Analiz et
    analysis = finder.analyze_profile_for_targeting(test_profile)
    print(json.dumps(analysis, indent=2))
