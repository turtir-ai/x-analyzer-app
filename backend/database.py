import sqlite3
import json
import os

DB_PATH = os.path.join(os.path.dirname(__file__), 'chimera.db')

def get_db_connection():
    """Creates a database connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def initialize_database():
    """Initializes the database and creates tables if they don't exist. Also handles migrations."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # 1. ADIM: ÖNCE TÜM TABLOLARIN VAR OLDUĞUNDAN EMİN OL
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS discovery_queue (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            priority REAL DEFAULT 1.0,
            discovery_context TEXT,
            source_user TEXT,
            attempts INTEGER DEFAULT 0,
            last_attempt TIMESTAMP,
            added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS analyzed_profiles (
            username TEXT PRIMARY KEY,
            profile_data TEXT,
            analysis_data TEXT,
            llm_classification TEXT,
            ml_classification TEXT,
            confidence_score REAL,
            risk_flags TEXT,
            follower_count INTEGER,
            following_count INTEGER,
            tweet_count INTEGER,
            is_verified BOOLEAN,
            ff_ratio REAL,
            stat_score REAL,
            engagement_rate REAL,
            bio_polarity REAL,
            avg_tweet_polarity REAL,
            sentiment_variance REAL,
            crypto_score REAL,
            promo_score REAL,
            project_score REAL,
            insight_score REAL,      -- YENİ EKLENDİ
            profile_type TEXT,       -- YENİ EKLENDİ
            spam_score REAL,
            network_reach INTEGER,
            hashtag_diversity REAL,
            influence_score REAL,
            bot_risk_score REAL,
            authenticity_score REAL,
            quality_score REAL,
            hashtag_oran REAL,
            mention_oran REAL,
            link_oran REAL,
            bio_uzunlugu INTEGER,
            analyzed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS network_connections (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source_username TEXT NOT NULL,
            target_username TEXT NOT NULL,
            connection_type TEXT NOT NULL,
            interaction_count INTEGER DEFAULT 1,
            first_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(source_username, target_username, connection_type)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS classification_accuracy (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            llm_classification TEXT,
            ml_classification TEXT,
            manual_classification TEXT,
            confidence_score REAL,
            is_correct BOOLEAN,
            feedback_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS system_metrics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            metric_name TEXT NOT NULL,
            metric_value REAL,
            metric_data TEXT,
            recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS processing_errors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            error_type TEXT,
            error_message TEXT,
            error_data TEXT,
            error_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS discovery_graph (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            discovered_username TEXT NOT NULL,
            source_username TEXT,
            discovery_method TEXT,
            discovery_context TEXT,
            discovery_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS failed_queue (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            error_message TEXT,
            error_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 2. ADIM: ŞİMDİ GÜVENLE MEVCUT TABLOLARI GÜNCELLE (MIGRATION)
    cursor.execute("PRAGMA table_info(discovery_queue)")
    columns = [row[1] for row in cursor.fetchall()]
    if 'attempts' not in columns:
        cursor.execute("ALTER TABLE discovery_queue ADD COLUMN attempts INTEGER DEFAULT 0")
    if 'last_attempt' not in columns:
        cursor.execute("ALTER TABLE discovery_queue ADD COLUMN last_attempt TIMESTAMP")

    # Migration: stat_score ve stat oranları sütunları yoksa ekle
    cursor.execute("PRAGMA table_info(analyzed_profiles)")
    columns = [row[1] for row in cursor.fetchall()]
    if 'stat_score' not in columns:
        cursor.execute("ALTER TABLE analyzed_profiles ADD COLUMN stat_score REAL")
    for col, typ in [
        ('hashtag_oran', 'REAL'),
        ('mention_oran', 'REAL'),
        ('link_oran', 'REAL'),
        ('icerik_cesitliligi', 'REAL'),
        ('tweet_sikligi', 'REAL'),
        ('bio_uzunlugu', 'REAL')
    ]:
        if col not in columns:
            cursor.execute(f"ALTER TABLE analyzed_profiles ADD COLUMN {col} {typ}")

    # 3. ADIM: INDEX'LERİ OLUŞTUR
    indexes = [
        "CREATE INDEX IF NOT EXISTS idx_analyzed_profiles_classification ON analyzed_profiles(llm_classification)",
        "CREATE INDEX IF NOT EXISTS idx_analyzed_profiles_analyzed_at ON analyzed_profiles(analyzed_at)",
        "CREATE INDEX IF NOT EXISTS idx_discovery_queue_priority ON discovery_queue(priority DESC)",
        "CREATE INDEX IF NOT EXISTS idx_network_connections_source ON network_connections(source_username)",
        "CREATE INDEX IF NOT EXISTS idx_network_connections_target ON network_connections(target_username)",
        "CREATE INDEX IF NOT EXISTS idx_system_metrics_name ON system_metrics(metric_name)",
        "CREATE INDEX IF NOT EXISTS idx_discovery_graph_source ON discovery_graph(source_username)"
    ]
    for index_sql in indexes:
        cursor.execute(index_sql)

    conn.commit()
    conn.close()
    print("Refactored database initialized successfully.")

def get_analytics_summary():
    """Get comprehensive analytics summary"""
    conn = get_db_connection()
    
    analytics = {
        'total_analyzed': 0,
        'classification_distribution': {},
        'quality_metrics': {},
        'discovery_stats': {},
        'performance_metrics': {}
    }
    
    try:
        # Total analyzed profiles
        analytics['total_analyzed'] = conn.execute(
            "SELECT COUNT(*) FROM analyzed_profiles"
        ).fetchone()[0]
        
        # Classification distribution
        classifications = conn.execute(
            "SELECT llm_classification, COUNT(*) as count FROM analyzed_profiles GROUP BY llm_classification"
        ).fetchall()
        
        analytics['classification_distribution'] = {
            row['llm_classification']: row['count'] for row in classifications
        }
        
        # Quality metrics
        quality_stats = conn.execute(
            """SELECT 
                AVG(confidence_score) as avg_confidence,
                AVG(authenticity_score) as avg_authenticity,
                AVG(bot_risk_score) as avg_bot_risk,
                AVG(influence_score) as avg_influence,
                COUNT(CASE WHEN is_verified = 1 THEN 1 END) as verified_count
               FROM analyzed_profiles"""
        ).fetchone()
        
        analytics['quality_metrics'] = {
            'average_confidence': quality_stats['avg_confidence'] or 0,
            'average_authenticity': quality_stats['avg_authenticity'] or 0,
            'average_bot_risk': quality_stats['avg_bot_risk'] or 0,
            'average_influence': quality_stats['avg_influence'] or 0,
            'verified_accounts': quality_stats['verified_count'] or 0
        }
        
        # Discovery statistics
        discovery_stats = conn.execute(
            """SELECT 
                COUNT(*) as queue_size,
                AVG(priority) as avg_priority
               FROM discovery_queue"""
        ).fetchone()
        
        analytics['discovery_stats'] = {
            'queue_size': discovery_stats['queue_size'] or 0,
            'average_priority': discovery_stats['avg_priority'] or 0
        }
        
        # Recent processing rate
        recent_processed = conn.execute(
            """SELECT COUNT(*) as recent_count 
               FROM analyzed_profiles 
               WHERE analyzed_at > datetime('now', '-1 hour')"""
        ).fetchone()
        
        analytics['performance_metrics'] = {
            'profiles_last_hour': recent_processed['recent_count'] or 0
        }
        
        return analytics
        
    finally:
        conn.close()

def record_system_metric(metric_name: str, metric_value: float, metric_data: dict = None):
    """Record a system performance metric"""
    conn = get_db_connection()
    try:
        conn.execute(
            "INSERT INTO system_metrics (metric_name, metric_value, metric_data) VALUES (?, ?, ?)",
            (metric_name, metric_value, json.dumps(metric_data) if metric_data else None)
        )
        conn.commit()
    finally:
        conn.close()

def log_processing_error(username: str, error_type: str, error_message: str, error_data: dict = None):
    """Log a processing error"""
    conn = get_db_connection()
    try:
        conn.execute(
            "INSERT INTO processing_errors (username, error_type, error_message, error_data) VALUES (?, ?, ?, ?)",
            (username, error_type, error_message, json.dumps(error_data) if error_data else None)
        )
        conn.commit()
    finally:
        conn.close()

def record_network_connection(source_username: str, target_username: str, connection_type: str):
    """Record a network connection between users"""
    conn = get_db_connection()
    try:
        # Try to update existing connection
        conn.execute(
            """INSERT OR REPLACE INTO network_connections 
               (source_username, target_username, connection_type, interaction_count, last_seen)
               VALUES (?, ?, ?, 
                       COALESCE((SELECT interaction_count FROM network_connections 
                                WHERE source_username = ? AND target_username = ? AND connection_type = ?), 0) + 1,
                       CURRENT_TIMESTAMP)""",
            (source_username, target_username, connection_type, source_username, target_username, connection_type)
        )
        conn.commit()
    finally:
        conn.close()

def get_user_network(username: str, limit: int = 50):
    """Get network connections for a user"""
    conn = get_db_connection()
    try:
        connections = conn.execute(
            """SELECT target_username, connection_type, interaction_count 
               FROM network_connections 
               WHERE source_username = ? 
               ORDER BY interaction_count DESC 
               LIMIT ?""",
            (username, limit)
        ).fetchall()
        
        return [{
            'username': row['target_username'],
            'connection_type': row['connection_type'],
            'interaction_count': row['interaction_count']
        } for row in connections]
        
    finally:
        conn.close()

def get_high_value_profiles(limit: int = 100, category: str = None):
    """Get high-value profiles based on multiple criteria"""
    conn = get_db_connection()
    
    where_clause = ""
    params = []
    
    if category:
        where_clause = "WHERE llm_classification = ?"
        params.append(category)
    
    try:
        query = f"""SELECT username, llm_classification, confidence_score, influence_score, 
                      engagement_rate, follower_count, authenticity_score, analyzed_at
               FROM analyzed_profiles 
               {where_clause}
               ORDER BY influence_score DESC, authenticity_score DESC, engagement_rate DESC
               LIMIT ?"""
        
        profiles = conn.execute(query, params + [limit]).fetchall()
        
        return [dict(row) for row in profiles]
        
    finally:
        conn.close()

if __name__ == '__main__':
    initialize_database()