import os
import threading
from flask import Flask, jsonify, request, send_file, send_from_directory
from flask_cors import CORS
import database
from orchestrator import run_orchestrator # Orchestrator'ı çalıştırmak için fonksiyonu import et
import json

# --- Initialization ---
app = Flask(__name__, static_folder="../frontend/dist", static_url_path="/")
CORS(app)

# --- Frontend Serving ---
@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve_frontend(path):
    static_folder = app.static_folder or "../frontend/dist"
    if path != "" and os.path.exists(os.path.join(static_folder, path)):
        return send_from_directory(static_folder, path)
    else:
        return send_from_directory(static_folder, 'index.html')

# --- API Endpoints ---
@app.route('/profiles', methods=['GET'])
def get_profiles():
    """Tüm analiz edilmiş profilleri, standart İngilizce anahtarlarla frontend'e hazırlar."""
    conn = database.get_db_connection()
    try:
        profiles_raw = conn.execute(
            """SELECT * FROM analyzed_profiles ORDER BY influence_score DESC"""
        ).fetchall()
        
        result_list = []
        for row in profiles_raw:
            profile_dict = dict(row)
            try:
                raw_data = json.loads(profile_dict.get('profile_data', '{}'))
            except (json.JSONDecodeError, TypeError):
                raw_data = {}

            # Frontend için standart, İngilizce anahtarlarla temiz bir nesne oluştur
            clean_profile = {
                "username": profile_dict.get("username"),
                "label": profile_dict.get("llm_classification"),
                "ml_label": profile_dict.get("profile_type"),
                "follower_count": profile_dict.get("follower_count"),
                "is_verified": bool(profile_dict.get("is_verified")),
                "bio": raw_data.get("bio", "-"),
                "confidence_score": profile_dict.get("confidence_score"),
                "influence_score": profile_dict.get("influence_score"),
                "engagement_rate": profile_dict.get("engagement_rate"),
                "authenticity_score": profile_dict.get("authenticity_score"),
                "bot_risk_score": profile_dict.get("bot_risk_score"),
                "spam_score": profile_dict.get("spam_score"),
                "crypto_score": profile_dict.get("crypto_score"),
                "tech_score": 0,
                "network_reach": profile_dict.get("network_reach"),
                "quality_score": profile_dict.get("quality_score"),
                "stat_score": profile_dict.get("stat_score"),
                "bio_length": profile_dict.get("bio_uzunlugu"),
                "content_diversity": profile_dict.get("icerik_cesitliligi"),
                "hashtag_ratio": profile_dict.get("hashtag_oran"),
                "link_ratio": profile_dict.get("link_oran"),
                "mention_ratio": profile_dict.get("mention_oran"),
                "tweet_frequency": profile_dict.get("tweet_sikligi"),
                "analyzed_at": profile_dict.get("analyzed_at"),
                "tweets": raw_data.get("tweets", [])
            }
            result_list.append(clean_profile)
        
        return jsonify(result_list)
    finally:
        conn.close()

@app.route('/analytics', methods=['GET'])
def get_analytics():
    """Kapsamlı analiz özetini alır."""
    try:
        analytics = database.get_analytics_summary()
        return jsonify(analytics)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/health', methods=['GET'])
def health_check():
    """Sistem sağlık durumunu kontrol eder."""
    return jsonify({"status": "healthy", "message": "API is running."})

# --- Main Execution ---
if __name__ == '__main__':
    database.initialize_database()
    print("🚀 Chimera Intelligence API starting...")
    print("🤖 Starting Orchestrator in the background...")
    orchestrator_thread = threading.Thread(target=run_orchestrator, daemon=True)
    orchestrator_thread.start()
    print("🌐 API available at http://localhost:5000")
    app.run(debug=False, host='0.0.0.0', port=5000, use_reloader=False)
