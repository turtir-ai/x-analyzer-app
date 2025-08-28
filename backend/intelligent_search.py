import json
import requests
import re
import time
import sqlite3
from typing import List, Dict, Optional
from target_finder import TargetFinder
import logging

class IntelligentSearch:
    """
    OLlama AI ile entegre gelişmiş hedef bulma sistemi
    """
    
    def __init__(self, ollama_url: str = "http://localhost:11434", db_path: str = 'tasks.db'):
        self.ollama_url = ollama_url
        self.db_path = db_path
        self.target_finder = TargetFinder(db_path)
        self.logger = logging.getLogger(__name__)
        
        # Kaito.ai benzeri gelişmiş arama stratejileri
        self.search_strategies = {
            'influencer_hunters': {
                'primary_keywords': [
                    'DM for promo', 'collab', 'partnership', 'sponsor',
                    'KOL', 'influencer', 'content creator', 'shill'
                ],
                'secondary_keywords': [
                    'marketing', 'promotion', 'brand ambassador',
                    'social media', 'engagement', 'community'
                ],
                'sector_specific': {
                    'crypto': ['crypto', 'blockchain', 'defi', 'web3', 'nft'],
                    'gaming': ['gaming', 'gamefi', 'p2e', 'nft game'],
                    'ai': ['ai', 'artificial intelligence', 'ml', 'chatbot'],
                    'tech': ['tech', 'startup', 'saas', 'innovation']
                }
            },
            'advertiser_hunters': {
                'funding_signals': [
                    'raised $', 'seed round', 'series A', 'backed by',
                    'investment', 'funding', 'venture capital', 'VC'
                ],
                'launch_signals': [
                    'launching soon', 'mainnet live', 'testnet',
                    'we are building', 'coming soon', 'beta'
                ],
                'hiring_signals': [
                    'we are hiring', 'hiring', 'looking for',
                    'marketing lead', 'KOL manager', 'community manager',
                    'growth hacker', 'business development'
                ],
                'partnership_signals': [
                    'new partnership', 'seeking partners',
                    'partnership opportunity', 'strategic partnership',
                    'integration', 'collaboration'
                ]
            },
            'narrative_leaders': {
                'trending_narratives': [
                    'DePIN', 'RWA', 'AI', 'SocialFi', 'GameFi',
                    'Restaking', 'Modular', 'Layer2', 'zkSync'
                ],
                'emerging_trends': [
                    'Telegram bots', 'Mini apps', 'TON ecosystem',
                    'Solana memes', 'Base ecosystem'
                ]
            }
        }

    def call_ollama(self, prompt: str, model: str = "llama3.1") -> str:
        """OLlama AI ile API çağrısı"""
        try:
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json={
                    "model": model,
                    "prompt": prompt,
                    "stream": False
                },
                timeout=30
            )
            
            if response.status_code == 200:
                return response.json().get('response', '')
            else:
                self.logger.error(f"OLlama API error: {response.status_code}")
                return ""
                
        except Exception as e:
            self.logger.error(f"OLlama connection error: {e}")
            return ""

    def analyze_profile_with_ai(self, profile_data: dict) -> dict:
        """OLlama AI ile profil analizi"""
        
        # Profil özetini hazırla
        user_info = profile_data.get('user_info', {})
        bio = user_info.get('description', '')
        username = user_info.get('username', '')
        followers = user_info.get('followers_count', 0)
        
        tweets_text = ""
        tweets = profile_data.get('tweets', [])[:5]  # Son 5 tweet
        for tweet in tweets:
            tweets_text += tweet.get('text', '') + "\n"
        
        # AI analiz promptu
        prompt = f"""
Analyze this X/Twitter profile for marketing potential:

Username: {username}
Followers: {followers}
Bio: {bio}

Recent tweets:
{tweets_text}

Determine:
1. Is this an INFLUENCER? (someone who promotes/markets content)
2. Is this an ADVERTISER? (project/company seeking marketing)
3. What sector do they focus on? (crypto, gaming, ai, tech, etc.)
4. Their influence level (1-10)
5. Contact willingness (high/medium/low)

Respond in JSON format:
{{
    "is_influencer": true/false,
    "is_advertiser": true/false,
    "sectors": ["sector1", "sector2"],
    "influence_level": 1-10,
    "contact_willingness": "high/medium/low",
    "reasoning": "brief explanation",
    "target_type": "high_value/medium/low"
}}
"""

        ai_response = self.call_ollama(prompt)
        
        try:
            # JSON çıktıyı parse et
            json_match = re.search(r'\{.*\}', ai_response, re.DOTALL)
            if json_match:
                ai_analysis = json.loads(json_match.group())
            else:
                # Fallback analiz
                ai_analysis = {
                    "is_influencer": "promo" in bio.lower() or "collab" in bio.lower(),
                    "is_advertiser": "building" in bio.lower() or "launching" in bio.lower(),
                    "sectors": [],
                    "influence_level": min(int(followers / 1000), 10),
                    "contact_willingness": "medium",
                    "reasoning": "AI analysis failed, using fallback",
                    "target_type": "medium"
                }
        except Exception as e:
            self.logger.error(f"AI analysis parsing error: {e}")
            ai_analysis = {"error": str(e)}
        
        # Mevcut analiz ile birleştir
        existing_analysis = self.target_finder.analyze_profile_for_targeting(profile_data)
        existing_analysis['ai_analysis'] = ai_analysis
        
        return existing_analysis

    def smart_search_influencers(self, sector: Optional[str] = None, min_followers: int = 1000) -> List[dict]:
        """Akıllı influencer arama"""
        
        results = []
        
        # 1. Direkt promo aramaları
        promo_keywords = self.search_strategies['influencer_hunters']['primary_keywords']
        promo_results = self.target_finder.search_targets_by_keywords(promo_keywords, sector)
        
        # 2. Sektör spesifik aramalar
        if sector and sector in self.search_strategies['influencer_hunters']['sector_specific']:
            sector_keywords = self.search_strategies['influencer_hunters']['sector_specific'][sector]
            sector_results = self.target_finder.search_targets_by_keywords(sector_keywords)
            promo_results.extend(sector_results)
        
        # 3. AI ile filtreleme ve skorlama
        for result in promo_results:
            if result.get('username'):
                # Veritabanından tam profil verisini al
                profile_data = self.get_profile_from_db(result['username'])
                if profile_data:
                    ai_enhanced = self.analyze_profile_with_ai(profile_data)
                    
                    # Minimum takipçi kontrolü
                    followers = profile_data.get('user_info', {}).get('followers_count', 0)
                    if followers >= min_followers:
                        # JSON serializable yap
                        serializable_result = self._make_json_serializable(ai_enhanced)
                        results.append(serializable_result)
        
        # Etki skoruna göre sırala
        results.sort(key=lambda x: x.get('influence_score', 0), reverse=True)
        
        return results[:50]  # En iyi 50'yi döndür

    def smart_search_advertisers(self, has_funding: bool = False, sector: Optional[str] = None) -> List[dict]:
        """Akıllı reklam veren arama"""
        
        results = []
        search_keywords = []
        
        # Arama stratejisi belirleme
        if has_funding:
            search_keywords.extend(self.search_strategies['advertiser_hunters']['funding_signals'])
        
        search_keywords.extend(self.search_strategies['advertiser_hunters']['launch_signals'])
        search_keywords.extend(self.search_strategies['advertiser_hunters']['hiring_signals'])
        search_keywords.extend(self.search_strategies['advertiser_hunters']['partnership_signals'])
        
        # Arama yap
        search_results = self.target_finder.search_targets_by_keywords(search_keywords, sector)
        
        # AI ile analiz ve filtreleme
        for result in search_results:
            if result.get('username'):
                profile_data = self.get_profile_from_db(result['username'])
                if profile_data:
                    ai_enhanced = self.analyze_profile_with_ai(profile_data)
                    
                    # Advertiser olma potansiyeli kontrolü
                    ai_analysis = ai_enhanced.get('ai_analysis', {})
                    if ai_analysis.get('is_advertiser') or len(ai_enhanced.get('advertiser_type', [])) > 0:
                        # JSON serializable yap
                        serializable_result = self._make_json_serializable(ai_enhanced)
                        results.append(serializable_result)
        
        # Potansiyel değere göre sırala
        results.sort(key=lambda x: (
            x.get('influence_score', 0),
            len(x.get('targeting_signals', []))
        ), reverse=True)
        
        return results[:30]

    def discover_narrative_leaders(self, narrative: str) -> List[dict]:
        """Belirli bir narrative'in liderlerini bulma"""
        
        # Narrative ile ilgili anahtar kelimeler
        narrative_keywords = [narrative.lower()]
        
        # Yaygın narrative'ler için özel kelimeler
        narrative_expansions = {
            'depin': ['decentralized physical infrastructure', 'iot', 'helium', 'hivemapper'],
            'rwa': ['real world assets', 'tokenization', 'centrifuge', 'goldfinch'],
            'ai': ['artificial intelligence', 'machine learning', 'chatbot', 'gpt'],
            'socialfi': ['social finance', 'creator economy', 'friend.tech'],
            'gamefi': ['play to earn', 'p2e', 'gaming', 'nft games'],
            'defi': ['decentralized finance', 'yield farming', 'liquidity mining'],
            'layer2': ['scaling', 'rollup', 'arbitrum', 'optimism', 'polygon']
        }
        
        if narrative.lower() in narrative_expansions:
            narrative_keywords.extend(narrative_expansions[narrative.lower()])
        
        # Arama yap
        results = self.target_finder.search_targets_by_keywords(narrative_keywords)
        
        # AI ile narrative liderliği analizi
        enhanced_results = []
        for result in results:
            if result.get('username'):
                profile_data = self.get_profile_from_db(result['username'])
                if profile_data:
                    # Özel AI prompt narrative liderliği için
                    leadership_prompt = f"""
Analyze if this profile is a thought leader in the {narrative} space:

Bio: {profile_data.get('user_info', {}).get('description', '')}
Recent content: {' '.join([t.get('text', '') for t in profile_data.get('tweets', [])[:3]])}

Rate their {narrative} expertise (1-10) and leadership potential.
Respond with just a number 1-10.
"""
                    
                    leadership_score = self.call_ollama(leadership_prompt)
                    try:
                        score = float(re.search(r'\d+', leadership_score).group())
                    except:
                        score = 5.0
                    
                    result['narrative_leadership_score'] = score
                    if score >= 6:
                        enhanced_results.append(result)
        
        # Leadership skoruna göre sırala
        enhanced_results.sort(key=lambda x: x.get('narrative_leadership_score', 0), reverse=True)
        
        return enhanced_results[:20]

    def get_profile_from_db(self, username: str) -> Optional[dict]:
        """Veritabanından profil verisi alma"""
        try:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            c.execute('SELECT data FROM analyzed_profiles WHERE username = ?', (username,))
            row = c.fetchone()
            conn.close()
            
            if row:
                return json.loads(row[0])
            return None
        except Exception as e:
            self.logger.error(f"Database error: {e}")
        return None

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

    def batch_discover_targets(self, search_type: str, **kwargs) -> dict:
        """Toplu hedef keşfi"""
        
        results = {
            'timestamp': time.time(),
            'search_type': search_type,
            'parameters': kwargs,
            'results': [],
            'summary': {}
        }
        
        if search_type == 'influencers':
            sector = kwargs.get('sector')
            min_followers = kwargs.get('min_followers', 1000)
            targets = self.smart_search_influencers(sector, min_followers)
            
        elif search_type == 'advertisers':
            has_funding = kwargs.get('has_funding', False)
            sector = kwargs.get('sector')
            targets = self.smart_search_advertisers(has_funding, sector)
            
        elif search_type == 'narrative_leaders':
            narrative = kwargs.get('narrative', 'defi')
            targets = self.discover_narrative_leaders(narrative)
            
        else:
            targets = []
        
        # Sonuçları kaydet
        for target in targets:
            self.target_finder.save_target_to_db(target)
            results['results'].append(target)
        
        # Özet oluştur
        results['summary'] = {
            'total_found': len(targets),
            'high_value_targets': len([t for t in targets if t.get('risk_level') == 'high_value']),
            'sectors_covered': list(set([s for t in targets for s in t.get('sector_focus', [])])),
            'avg_influence_score': sum([t.get('influence_score', 0) for t in targets]) / max(len(targets), 1)
        }
        
        return results

    def generate_outreach_strategy(self, target_data: dict) -> dict:
        """Hedef için özel outreach stratejisi üretme"""
        
        # AI ile kişiselleştirilmiş strateji oluştur
        prompt = f"""
Create a personalized outreach strategy for this target:

Username: {target_data.get('username', '')}
Type: {'Influencer' if target_data.get('is_influencer') else 'Advertiser'}
Influence Score: {target_data.get('influence_score', 0)}
Sectors: {', '.join(target_data.get('sector_focus', []))}
Contact Info: {target_data.get('contact_info', {})}

Generate:
1. Best approach method (DM, email, etc.)
2. Message tone (professional, casual, etc.)
3. Value proposition
4. Timing suggestion
5. Follow-up strategy

Respond in JSON format.
"""
        
        ai_strategy = self.call_ollama(prompt)
        
        try:
            json_match = re.search(r'\{.*\}', ai_strategy, re.DOTALL)
            if json_match:
                strategy = json.loads(json_match.group())
            else:
                strategy = {"error": "Could not parse AI response"}
        except:
            strategy = {"error": "JSON parsing failed"}
        
        return strategy

# API entegrasyonu için yardımcı fonksiyonlar
def create_search_endpoints():
    """API endpoint'leri için hazır fonksiyonlar"""
    
    search_engine = IntelligentSearch()
    
    def search_influencers_endpoint(sector=None, min_followers=1000):
        return search_engine.smart_search_influencers(sector, min_followers)
    
    def search_advertisers_endpoint(has_funding=False, sector=None):
        return search_engine.smart_search_advertisers(has_funding, sector)
    
    def search_narrative_leaders_endpoint(narrative='defi'):
        return search_engine.discover_narrative_leaders(narrative)
    
    def batch_search_endpoint(search_type, **kwargs):
        return search_engine.batch_discover_targets(search_type, **kwargs)
    
    return {
        'search_influencers': search_influencers_endpoint,
        'search_advertisers': search_advertisers_endpoint,
        'search_narrative_leaders': search_narrative_leaders_endpoint,
        'batch_search': batch_search_endpoint
    }

INFLUENCER_KEYWORDS = [
    "dm for promo", "collab", "partnership", "shill", "shilling", "kol", "influencer",
    "giveaway", "airdrop", "whitelist", "testnet guide", "potential airdrop", "points farming",
    "narrative", "layerzero", "depin", "restaking", "rwa", "socialfi", "telegram bots"
]
PROJECT_KEYWORDS = [
    "launching soon", "mainnet is live", "testnet coming next week", "we are building",
    "new partnership", "backed by", "raised $", "seed round", "strategic investment",
    "a16z crypto", "paradigm", "binance labs", "multicoin capital", "we are hiring",
    "marketing", "kol manager", "community manager"
]

def match_keywords(text, keywords):
    text = text.lower()
    return [kw for kw in keywords if kw in text]

def analyze_profile_for_signals(profile_data):
    """
    Profili, influencer ve proje/reklamveren anahtar kelimelerine göre analiz eder.
    profile_data'ya influencer_signals, project_signals ve detected_category alanlarını ekler.
    """
    bio = profile_data.get('bio', '').lower()
    tweets = ' '.join([t.get('text', '').lower() for t in profile_data.get('tweets', [])])
    all_text = bio + ' ' + tweets

    influencer_signals = match_keywords(all_text, INFLUENCER_KEYWORDS)
    project_signals = match_keywords(all_text, PROJECT_KEYWORDS)

    profile_data['influencer_signals'] = influencer_signals
    profile_data['project_signals'] = project_signals
    # Kategori ataması
    if influencer_signals:
        profile_data['detected_category'] = 'influencer'
    elif project_signals:
        profile_data['detected_category'] = 'project'
    else:
        profile_data['detected_category'] = 'other'
    return profile_data

if __name__ == "__main__":
    # Test
    search = IntelligentSearch()
    
    # Influencer arama testi
    influencers = search.smart_search_influencers('crypto', 5000)
    print(f"Found {len(influencers)} crypto influencers")
    
    # Advertiser arama testi
    advertisers = search.smart_search_advertisers(has_funding=True)
    print(f"Found {len(advertisers)} funded advertisers")
    
    # Narrative leader arama testi
    leaders = search.discover_narrative_leaders('DePIN')
    print(f"Found {len(leaders)} DePIN leaders")
