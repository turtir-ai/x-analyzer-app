import requests
import json
import re
from typing import Dict, List, Optional
from dataclasses import dataclass

OLLAMA_API_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "gemma3:12b"  # Can be changed to llama2, mistral, etc.

@dataclass
class ClassificationResult:
    """Structure for classification results"""
    classification: str
    confidence: float
    reasoning: str
    alternative_classifications: List[str]
    risk_flags: List[str]

class AdvancedOllamaHandler:
    def __init__(self, model: str = OLLAMA_MODEL, api_url: str = OLLAMA_API_URL):
        self.model = model
        self.api_url = api_url
        self.categories = {
            'Influencer': {
                'keywords': ['influencer', 'content creator', 'follower', 'brand', 'sponsor', 'collaboration'],
                'patterns': ['high engagement', 'promotional content', 'lifestyle content']
            },
            'Proje': {
                'keywords': ['building', 'founder', 'ceo', 'startup', 'developing', 'launching', 'project'],
                'patterns': ['tech focus', 'innovation', 'product development']
            },
            'Trader': {
                'keywords': ['trading', 'trader', 'signals', 'crypto', 'investment', 'portfolio', 'market'],
                'patterns': ['financial advice', 'market analysis', 'trading signals']
            },
            'Bot': {
                'keywords': ['auto', 'bot', 'automated', 'follow back', 'dm for'],
                'patterns': ['repetitive content', 'suspicious activity', 'low authenticity']
            },
            'Diğer': {
                'keywords': ['personal', 'casual', 'hobby', 'fan'],
                'patterns': ['general content', 'personal sharing']
            }
        }
    
    def create_comprehensive_profile_summary(self, analyzed_data: dict) -> str:
        """
        Creates a comprehensive profile summary for advanced LLM analysis.
        """
        username = analyzed_data.get('username', 'N/A')
        bio = analyzed_data.get('bio', 'N/A')
        name = analyzed_data.get('name', 'N/A')
        
        # Basic stats
        follower_count = analyzed_data.get('follower_count', 0)
        following_count = analyzed_data.get('following_count', 0)
        tweet_count = analyzed_data.get('tweet_count', 0)
        is_verified = analyzed_data.get('is_verified', False)
        
        # Analysis data
        analysis = analyzed_data.get('analysis', {})
        
        # Influence metrics
        influence_metrics = analysis.get('influence_metrics', {})
        ff_ratio = influence_metrics.get('follower_following_ratio', 0)
        engagement_rate = influence_metrics.get('engagement_rate', 0)
        influence_score = influence_metrics.get('influence_score', 0)
        
        # Content analysis
        content_analysis = analysis.get('content_analysis', {})
        influencer_score = content_analysis.get('influencer_score', 0)
        project_score = content_analysis.get('project_score', 0)
        trader_score = content_analysis.get('trader_score', 0)
        bot_indicators = content_analysis.get('bot_indicator_score', 0)
        
        # Network analysis
        network_analysis = analysis.get('network_analysis', {})
        crypto_focus = network_analysis.get('crypto_focus_score', 0)
        tech_focus = network_analysis.get('tech_focus_score', 0)
        top_hashtags = network_analysis.get('top_hashtags', {})
        
        # Risk assessment
        risk_assessment = analysis.get('risk_assessment', {})
        bot_risk = risk_assessment.get('bot_risk_score', 0)
        spam_risk = risk_assessment.get('spam_risk_score', 0)
        authenticity_score = risk_assessment.get('authenticity_score', 0.5)
        
        # Sentiment analysis
        sentiment_analysis = analysis.get('sentiment_analysis', {})
        avg_sentiment = sentiment_analysis.get('avg_tweet_polarity', 0)
        sentiment_consistency = sentiment_analysis.get('emotional_consistency', 0)
        
        # Recent tweet samples
        tweets = analyzed_data.get('tweets', [])
        recent_tweets = [tweet.get('text', '')[:100] + '...' for tweet in tweets[:3] if tweet.get('text')]
        
        summary = f"""
=== COMPREHENSIVE X.COM PROFILE ANALYSIS ===

BASIC INFORMATION:
- Username: @{username}
- Display Name: {name}
- Bio: {bio}
- Verified Account: {"Yes" if is_verified else "No"}

AUDIENCE & REACH:
- Followers: {follower_count:,}
- Following: {following_count:,}
- Tweets: {tweet_count:,}
- Follower/Following Ratio: {ff_ratio:.2f}
- Engagement Rate: {engagement_rate:.2f}%

INFLUENCE METRICS:
- Overall Influence Score: {influence_score:.2f}/100
- Authenticity Score: {authenticity_score:.2f}/1.0
- Network Reach: {network_analysis.get('network_reach', 0)} unique connections

CONTENT ANALYSIS:
- Influencer Indicators: {influencer_score}/10
- Project/Startup Indicators: {project_score}/10
- Trading/Finance Indicators: {trader_score}/10
- Bot/Spam Indicators: {bot_indicators}/10
- Crypto Focus Score: {crypto_focus:.2f}
- Tech Focus Score: {tech_focus:.2f}

RISK ASSESSMENT:
- Bot Risk Score: {bot_risk:.2f}/1.0 ({"HIGH" if bot_risk > 0.7 else "MEDIUM" if bot_risk > 0.4 else "LOW"} RISK)
- Spam Risk Score: {spam_risk:.2f}/1.0 ({"HIGH" if spam_risk > 0.7 else "MEDIUM" if spam_risk > 0.4 else "LOW"} RISK)

CONTENT PATTERNS:
- Average Sentiment: {avg_sentiment:.2f} ({"Positive" if avg_sentiment > 0.1 else "Negative" if avg_sentiment < -0.1 else "Neutral"})
- Content Consistency: {sentiment_consistency:.2f}
- Top Hashtags: {', '.join([f"#{k}({v})" for k, v in list(top_hashtags.items())[:5]])}

RECENT CONTENT SAMPLES:
{chr(10).join([f"- {tweet}" for tweet in recent_tweets[:3]])}

KEY BEHAVIORAL INDICATORS:
- High engagement patterns: {"Yes" if engagement_rate > 2 else "No"}
- Promotional content frequency: {"High" if bot_indicators > 2 else "Low"}
- Professional/Business focus: {"Yes" if (project_score + trader_score) > 3 else "No"}
- Suspicious activity patterns: {"Yes" if (bot_risk + spam_risk) > 1 else "No"}
        """
        
        return summary.strip()
    
    def get_advanced_classification(self, analyzed_data: dict) -> ClassificationResult:
        """
        Gets advanced classification with confidence scores and reasoning.
        """
        print("Getting advanced classification from Ollama...")
        
        profile_summary = self.create_comprehensive_profile_summary(analyzed_data)
        
        # Create sophisticated prompt with few-shot examples
        master_prompt = f"""
You are an expert X.com profile analyst with years of experience in social media intelligence and user behavior analysis. Your task is to classify user profiles into one of five specific categories based on comprehensive behavioral, content, and network analysis.

CATEGORIES & CRITERIA:

1. **Influencer**: Content creators with high engagement, promotional activities, brand collaborations
   - High follower count (usually >10k)
   - High engagement rate (>2%)
   - Promotional content indicators
   - Brand collaboration mentions
   - Lifestyle/entertainment focus
   - "KOL Manager", "shill", or "DM for promo" in bio: MUST be Influencer

2. **Proje** (Project Builder): Entrepreneurs, founders, developers building products/services. **This category also includes: (a) established platforms and exchanges (e.g., Gemini, OKCoinJapan), (b) infrastructure providers (e.g., deBridge), (c) L1/L2 blockchain platforms (e.g., SeiNetwork), and (d) large-scale crypto-native events (e.g., EthCC).**
   - Mentions of building, founding, developing, **platform, protocol, infrastructure, exchange**
   - Tech/startup focus, **official company account**
   - Product announcements, **provides a service (e.g., trading, analytics, bridging)**
   - Professional networking, **managed by a Foundation (e.g., Sei_FND)**
   - Innovation-focused content
   - If bio describes as "platform", "exchange", "protocol", "L1/L2 blockchain", or managed by a "Foundation": MUST be Proje

3. **Trader**: Financial/crypto traders, investment advisors, market analysts
   - Trading signals, market analysis
   - Crypto/finance keywords
   - Portfolio discussions
   - Market predictions
   - Financial advice content

4. **Bot**: Automated accounts, spam accounts, fake profiles
   - High bot risk score (>0.7)
   - Repetitive content patterns
   - Suspicious engagement ratios
   - Generic bio content
   - Follow-back schemes

5. **Diğer** (Other): Personal accounts, fans, general users, unclear classification
   - Personal content sharing
   - Casual conversations
   - Hobby discussions
   - Low commercial activity

ANALYSIS INSTRUCTIONS:
1. Carefully analyze all provided metrics and content samples.
2. **Prioritize official identity signals.** If a bio describes the account as a "platform", "exchange", "protocol", "L1/L2 blockchain", or is managed by a "Foundation", you MUST classify it as **"Proje"**, even if other indicators are weak.
3. If the bio explicitly states "KOL Manager", "shill", or "DM for promo", you MUST classify it as **"Influencer"**.
4. Consider risk scores and authenticity indicators to identify **"Bot"** profiles.
5. Provide confidence level (0.0-1.0), explain your reasoning, and list any risk flags.

PROFILE DATA:
{profile_summary}

RESPONSE FORMAT (JSON):
{{
    "classification": "[Category]",
    "confidence": [0.0-1.0],
    "reasoning": "[Detailed explanation of classification decision]",
    "alternative_classifications": ["[Alternative1]", "[Alternative2]"],
    "risk_flags": ["[Flag1]", "[Flag2]"]
}}
"""
        
        try:
            response = requests.post(
                self.api_url,
                json={
                    "model": self.model,
                    "prompt": master_prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.3,  # Lower temperature for more consistent results
                        "top_p": 0.9,
                        "top_k": 40
                    }
                },
                timeout=120
            )
            response.raise_for_status()
            
            llm_response = response.json().get('response', '').strip()
            print(f"Ollama raw response: {llm_response}")
            
            # Try to parse JSON response
            try:
                # Extract JSON from response
                json_match = re.search(r'\{.*\}', llm_response, re.DOTALL)
                if json_match:
                    json_str = json_match.group()
                    parsed_response = json.loads(json_str)
                    
                    return ClassificationResult(
                        classification=parsed_response.get('classification', 'Diğer'),
                        confidence=float(parsed_response.get('confidence', 0.5)),
                        reasoning=parsed_response.get('reasoning', 'No reasoning provided'),
                        alternative_classifications=parsed_response.get('alternative_classifications', []),
                        risk_flags=parsed_response.get('risk_flags', [])
                    )
            except (json.JSONDecodeError, KeyError, ValueError) as e:
                print(f"Failed to parse JSON response: {e}")
            
            # Fallback: extract classification using keyword matching
            classification = self._extract_classification_fallback(llm_response, analyzed_data)
            
            return ClassificationResult(
                classification=classification,
                confidence=0.6,
                reasoning=f"Fallback classification based on response: {llm_response[:200]}...",
                alternative_classifications=[],
                risk_flags=[]
            )
            
        except requests.exceptions.RequestException as e:
            print(f"Error connecting to Ollama: {e}")
            # Fallback to rule-based classification
            return self._rule_based_classification(analyzed_data)
    
    def _extract_classification_fallback(self, response: str, analyzed_data: dict) -> str:
        """
        Fallback method to extract classification from LLM response.
        """
        response_lower = response.lower()
        
        # Look for category mentions
        for category in self.categories.keys():
            if category.lower() in response_lower:
                return category
        
        # Keyword-based fallback
        return self._rule_based_classification(analyzed_data).classification
    
    def _rule_based_classification(self, analyzed_data: dict) -> ClassificationResult:
        """
        Rule-based classification as fallback when LLM fails.
        """
        analysis = analyzed_data.get('analysis', {})
        content_analysis = analysis.get('content_analysis', {})
        risk_assessment = analysis.get('risk_assessment', {})
        
        # Get scores
        influencer_score = content_analysis.get('influencer_score', 0)
        project_score = content_analysis.get('project_score', 0)
        trader_score = content_analysis.get('trader_score', 0)
        bot_risk = risk_assessment.get('bot_risk_score', 0)
        
        # Decision logic
        if bot_risk > 0.7:
            classification = 'Bot'
            confidence = 0.8
            reasoning = f"High bot risk score: {bot_risk:.2f}"
        elif trader_score >= project_score and trader_score >= influencer_score and trader_score > 0:
            classification = 'Trader'
            confidence = 0.7
            reasoning = f"Highest trader indicators: {trader_score}"
        elif project_score >= influencer_score and project_score > 0:
            classification = 'Proje'
            confidence = 0.7
            reasoning = f"Highest project indicators: {project_score}"
        elif influencer_score > 0:
            classification = 'Influencer'
            confidence = 0.7
            reasoning = f"Influencer indicators: {influencer_score}"
        else:
            classification = 'Diğer'
            confidence = 0.5
            reasoning = "No clear indicators for specific categories"
        
        return ClassificationResult(
            classification=classification,
            confidence=confidence,
            reasoning=f"Rule-based classification: {reasoning}",
            alternative_classifications=[],
            risk_flags=["LLM_FALLBACK"]
        )

# Global instance
ollama_handler = AdvancedOllamaHandler()

# Legacy functions for backward compatibility
def create_profile_summary_for_llm(analyzed_data: dict) -> str:
    """Legacy function for backward compatibility"""
    return ollama_handler.create_comprehensive_profile_summary(analyzed_data)

def get_classification(profile_summary: str = None, analyzed_data: dict = None) -> str:
    """
    Legacy function for backward compatibility
    """
    if analyzed_data:
        result = ollama_handler.get_advanced_classification(analyzed_data)
        
        # Print detailed results
        print(f"Classification: {result.classification}")
        print(f"Confidence: {result.confidence:.2f}")
        print(f"Reasoning: {result.reasoning}")
        if result.risk_flags:
            print(f"Risk flags: {', '.join(result.risk_flags)}")
        
        return result.classification
    else:
        # Old method with just summary
        try:
            response = requests.post(
                OLLAMA_API_URL,
                json={
                    "model": OLLAMA_MODEL,
                    "prompt": f"Classify this X.com profile into one category [Influencer, Proje, Trader, Bot, Diğer]: {profile_summary}",
                    "stream": False
                },
                timeout=60
            )
            response.raise_for_status()
            
            llm_response = response.json().get('response', 'Error').strip()
            print(f"Ollama response: {llm_response}")
            
            # Extract first word as classification
            classification = llm_response.split()[0] if llm_response.split() else 'Diğer'
            return classification
            
        except requests.exceptions.RequestException as e:
            print(f"Error connecting to Ollama: {e}")
            return "Error"

if __name__ == '__main__':
    mock_analyzed_data = {
        "username": "elonmusk",
        "bio": "Chief Engineer of SpaceX; CEO of Tesla, Inc.",
        "follower_count": 150000000,
        "following_count": 300,
        "analysis": {
            "stat_score": 150000
        }
    }
    summary = create_profile_summary_for_llm(mock_analyzed_data)
    print("--- Generated Summary for LLM ---")
    print(summary)
    print("\n--- Requesting Classification ---")
    classification = get_classification(summary)
    print(f"\nFinal Classification: {classification}")