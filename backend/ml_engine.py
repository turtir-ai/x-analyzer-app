import numpy as np
import pandas as pd
import pickle
import json
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.preprocessing import StandardScaler
from sklearn.feature_selection import SelectKBest, f_classif
import xgboost as xgb
import warnings
import os

warnings.filterwarnings('ignore')

MODEL_PATH = os.path.join(os.path.dirname(__file__), 'profile_classifier.pkl')
SCALER_PATH = os.path.join(os.path.dirname(__file__), 'feature_scaler.pkl')
FEATURE_SELECTOR_PATH = os.path.join(os.path.dirname(__file__), 'feature_selector.pkl')

class AdvancedProfileClassifier:
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.feature_selector = SelectKBest(f_classif, k=15)
        self.feature_names = self._get_feature_names()
        
    def _get_feature_names(self):
        """Returns list of feature names for interpretability"""
        return [
            'follower_count_log', 'following_count_log', 'ff_ratio',
            'engagement_rate', 'avg_likes', 'avg_retweets', 'avg_replies',
            'bio_length', 'tweet_count', 'is_verified',
            'sentiment_polarity', 'sentiment_variance', 'hashtag_diversity',
            'crypto_focus', 'tech_focus', 'influencer_keywords',
            'project_keywords', 'trader_keywords', 'bot_indicators',
            'external_link_ratio', 'network_reach', 'authenticity_score',
            'influence_score', 'bot_risk_score', 'spam_risk_score'
        ]
    
    def extract_features(self, profile_data):
        """Extract comprehensive features from analyzed profile data"""
        # Basic profile metrics
        follower_count = max(profile_data.get('follower_count', 0), 1)
        following_count = max(profile_data.get('following_count', 1), 1)
        tweet_count = profile_data.get('tweet_count', 0)
        bio_length = len(profile_data.get('bio', ''))
        is_verified = int(profile_data.get('is_verified', False))
        
        # Get analysis data
        analysis = profile_data.get('analysis', {})
        
        # Influence metrics
        influence_metrics = analysis.get('influence_metrics', {})
        ff_ratio = influence_metrics.get('follower_following_ratio', 0)
        engagement_rate = influence_metrics.get('engagement_rate', 0)
        avg_engagement = influence_metrics.get('avg_engagement_per_tweet', 0)
        influence_score = influence_metrics.get('influence_score', 0)
        
        # Engagement breakdown
        engagement_stats = profile_data.get('engagement_stats', {})
        total_engagement = (
            engagement_stats.get('total_likes', 0) +
            engagement_stats.get('total_retweets', 0) +
            engagement_stats.get('total_replies', 0)
        )
        
        avg_likes = engagement_stats.get('total_likes', 0) / max(tweet_count, 1)
        avg_retweets = engagement_stats.get('total_retweets', 0) / max(tweet_count, 1)
        avg_replies = engagement_stats.get('total_replies', 0) / max(tweet_count, 1)
        
        # Sentiment analysis
        sentiment_analysis = analysis.get('sentiment_analysis', {})
        sentiment_polarity = sentiment_analysis.get('avg_tweet_polarity', 0)
        sentiment_variance = sentiment_analysis.get('sentiment_variance', 0)
        
        # Network analysis
        network_analysis = analysis.get('network_analysis', {})
        hashtag_diversity = network_analysis.get('hashtag_diversity', 0)
        crypto_focus = network_analysis.get('crypto_focus_score', 0)
        tech_focus = network_analysis.get('tech_focus_score', 0)
        network_reach = network_analysis.get('network_reach', 0)
        
        # Content analysis
        content_analysis = analysis.get('content_analysis', {})
        influencer_keywords = content_analysis.get('influencer_score', 0)
        project_keywords = content_analysis.get('project_score', 0)
        trader_keywords = content_analysis.get('trader_score', 0)
        bot_indicators = content_analysis.get('bot_indicator_score', 0)
        external_link_ratio = content_analysis.get('external_link_frequency', 0)
        
        # Risk assessment
        risk_assessment = analysis.get('risk_assessment', {})
        authenticity_score = risk_assessment.get('authenticity_score', 0.5)
        bot_risk_score = risk_assessment.get('bot_risk_score', 0)
        spam_risk_score = risk_assessment.get('spam_risk_score', 0)
        
        # Create feature vector
        features = [
            np.log10(follower_count),  # Log transform for skewed data
            np.log10(following_count),
            ff_ratio,
            engagement_rate,
            avg_likes,
            avg_retweets,
            avg_replies,
            bio_length,
            tweet_count,
            is_verified,
            sentiment_polarity,
            sentiment_variance,
            hashtag_diversity,
            crypto_focus,
            tech_focus,
            influencer_keywords,
            project_keywords,
            trader_keywords,
            bot_indicators,
            external_link_ratio,
            network_reach,
            authenticity_score,
            influence_score,
            bot_risk_score,
            spam_risk_score
        ]
        
        # Handle NaN values
        features = [0 if np.isnan(x) or np.isinf(x) else x for x in features]
        
        return np.array(features).reshape(1, -1)
    
    def create_training_data(self, profiles_data):
        """Create training dataset from labeled profiles"""
        X = []
        y = []
        
        for profile in profiles_data:
            try:
                features = self.extract_features(profile['data'])
                X.append(features[0])
                y.append(profile['label'])
            except Exception as e:
                print(f"Error processing profile {profile.get('username', 'unknown')}: {e}")
                continue
        
        return np.array(X), np.array(y)
    
    def train_model(self, training_data_path=None, profiles_data=None):
        """Train the classification model with ensemble methods"""
        if profiles_data:
            X, y = self.create_training_data(profiles_data)
        elif training_data_path and os.path.exists(training_data_path):
            df = pd.read_csv(training_data_path)
            X = []
            y = []
            for _, row in df.iterrows():
                try:
                    if 'profile_data' in row:
                        profile_data = json.loads(row['profile_data']) if isinstance(row['profile_data'], str) else row['profile_data']
                    else:
                        profile_data = row.to_dict()
                    
                    features = self.extract_features(profile_data)
                    X.append(features[0])
                    y.append(row['label'])
                except Exception as e:
                    print(f"Error processing row: {e}")
                    continue
            
            X = np.array(X)
            y = np.array(y)
        else:
            # Create synthetic training data for demonstration
            X, y = self._create_synthetic_data()
        
        print(f"Training with {len(X)} samples...")
        
        # Feature scaling
        X_scaled = self.scaler.fit_transform(X)
        
        # Feature selection
        X_selected = self.feature_selector.fit_transform(X_scaled, y)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X_selected, y, test_size=0.2, random_state=42, stratify=y
        )
        
        # Train ensemble model
        models = {
            'RandomForest': RandomForestClassifier(n_estimators=200, max_depth=10, random_state=42),
            'GradientBoosting': GradientBoostingClassifier(n_estimators=100, learning_rate=0.1, random_state=42),
            'XGBoost': xgb.XGBClassifier(n_estimators=100, learning_rate=0.1, random_state=42)
        }
        
        best_model = None
        best_score = 0
        
        for name, model in models.items():
            # Cross-validation
            cv_scores = cross_val_score(model, X_train, y_train, cv=5)
            mean_score = cv_scores.mean()
            
            print(f"{name} CV Score: {mean_score:.3f} (+/- {cv_scores.std() * 2:.3f})")
            
            if mean_score > best_score:
                best_score = mean_score
                best_model = model
        
        # Train best model
        best_model.fit(X_train, y_train)
        
        # Evaluate
        y_pred = best_model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        
        print(f"\nBest Model Test Accuracy: {accuracy:.3f}")
        print("\nClassification Report:")
        print(classification_report(y_test, y_pred))
        
        # Feature importance
        if hasattr(best_model, 'feature_importances_'):
            selected_features = self.feature_selector.get_support()
            important_features = [(self.feature_names[i], best_model.feature_importances_[j]) 
                                for j, i in enumerate(np.where(selected_features)[0])]
            important_features.sort(key=lambda x: x[1], reverse=True)
            
            print("\nTop 10 Important Features:")
            for feature, importance in important_features[:10]:
                print(f"{feature}: {importance:.3f}")
        
        # Save model components
        self.model = best_model
        self._save_model()
        
        return accuracy
    
    def _create_synthetic_data(self):
        """Create synthetic training data for demonstration"""
        np.random.seed(42)
        n_samples = 1000
        
        # Generate synthetic features
        X = np.random.randn(n_samples, len(self.feature_names))
        
        # Create labels based on feature combinations
        y = []
        for i in range(n_samples):
            # Influencer pattern: high followers, high engagement
            if X[i, 0] > 1 and X[i, 3] > 0.5:  # High followers and engagement
                y.append('Influencer')
            # Project pattern: tech focus, project keywords
            elif X[i, 14] > 0.5 and X[i, 16] > 0:  # Tech focus and project keywords
                y.append('Proje')
            # Trader pattern: crypto focus, trader keywords
            elif X[i, 13] > 0.5 and X[i, 17] > 0:  # Crypto focus and trader keywords
                y.append('Trader')
            # Bot pattern: high bot risk
            elif X[i, 23] > 0.7:  # High bot risk score
                y.append('Bot')
            else:
                y.append('Diğer')
        
        return X, np.array(y)
    
    def classify_profile(self, profile_data):
        """Classify a single profile"""
        if not self._load_model():
            raise Exception("Model not found. Please train the model first.")
        
        features = self.extract_features(profile_data)
        features_scaled = self.scaler.transform(features)
        features_selected = self.feature_selector.transform(features_scaled)
        
        # Get prediction and probabilities
        prediction = self.model.predict(features_selected)[0]
        probabilities = self.model.predict_proba(features_selected)[0]
        
        # Get class probabilities
        classes = self.model.classes_
        prob_dict = {cls: prob for cls, prob in zip(classes, probabilities)}
        
        return {
            'prediction': prediction,
            'confidence': max(probabilities),
            'probabilities': prob_dict
        }
    
    def _save_model(self):
        """Save trained model components"""
        with open(MODEL_PATH, 'wb') as f:
            pickle.dump(self.model, f)
        
        with open(SCALER_PATH, 'wb') as f:
            pickle.dump(self.scaler, f)
        
        with open(FEATURE_SELECTOR_PATH, 'wb') as f:
            pickle.dump(self.feature_selector, f)
        
        print(f"Model saved to {MODEL_PATH}")
    
    def _load_model(self):
        """Load trained model components"""
        try:
            with open(MODEL_PATH, 'rb') as f:
                self.model = pickle.load(f)
            
            with open(SCALER_PATH, 'rb') as f:
                self.scaler = pickle.load(f)
            
            with open(FEATURE_SELECTOR_PATH, 'rb') as f:
                self.feature_selector = pickle.load(f)
            
            return True
        except FileNotFoundError:
            return False

# Global classifier instance
classifier = AdvancedProfileClassifier()

# Legacy functions for backward compatibility
def extract_features(profile_data):
    """Legacy function for backward compatibility"""
    return classifier.extract_features(profile_data)

def train_model(training_data_path=None):
    """Legacy function for backward compatibility"""
    return classifier.train_model(training_data_path)

def classify_profile(profile_data):
    """Legacy function for backward compatibility"""
    result = classifier.classify_profile(profile_data)
    return result['prediction']
