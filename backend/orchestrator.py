import os
import time
import random
import asyncio
import json
import logging
from dotenv import load_dotenv

import database
import scraper
import analysis_pipeline  # Yeni analiz modülümüz
import ollama_handler

load_dotenv()
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class AdvancedOrchestrator:
    def __init__(self):
        self.processed_users = set()

    async def intelligent_user_discovery(self, profile_data: dict) -> set[str]:
        discovered_users = set()
        username = profile_data.get('username', '').lower()
        for tweet in profile_data.get('tweets', []):
            for mention in tweet.get('mentions', []):
                if mention and mention.lower() != username:
                    discovered_users.add(mention.replace('@', ''))
        return discovered_users

    def add_discovered_users_to_queue(self, conn, users: set[str], context: dict):
        added_count = 0
        for user in users:
            if user not in self.processed_users:
                try:
                    conn.execute("INSERT OR IGNORE INTO discovery_queue (username, priority, discovery_context) VALUES (?, ?, ?)",
                                 (user, 1.0, json.dumps(context)))
                    added_count += 1
                except conn.IntegrityError:
                    pass
        if added_count > 0:
            conn.commit()
            logger.info(f"Added {added_count} new users to discovery queue.")

    async def process_profile_pipeline(self, conn, target_profile):
        username = target_profile['username']
        self.processed_users.add(username)
        logger.info(f"--- Processing profile: {username} ---")

        # 1. Scrape (Sadece ham veri)
        profile_url = f"https://x.com/{username}"
        raw_data = await scraper.analyze_profile(profile_url)
        
        # 2. Merkezi Analiz
        analysis_results = analysis_pipeline.run_analysis_pipeline(raw_data)

        # 3. LLM Sınıflandırması
        llm_input_data = {**raw_data, **analysis_results}
        classification_result = ollama_handler.ollama_handler.get_advanced_classification(llm_input_data)
        final_classification = classification_result.classification
        logger.info(f"Intelligent Classification for {username}: {final_classification}")

        # 4. Veritabanına Tek Seferde Kaydet
        db_data = {
            'username': username,
            'profile_data': json.dumps(raw_data, default=str),
            'analysis_data': json.dumps(analysis_results, default=str),
            'llm_classification': final_classification,
            'ml_classification': None,
            'confidence_score': classification_result.confidence,
            'risk_flags': json.dumps(classification_result.risk_flags),
            'follower_count': raw_data.get('follower_count', 0),
            'following_count': raw_data.get('following_count', 0),
            'tweet_count': raw_data.get('tweet_count', 0),
            'is_verified': raw_data.get('is_verified', False),
            **analysis_results
        }

        columns = ', '.join(db_data.keys())
        placeholders = ', '.join(['?'] * len(db_data))
        
        sql = f"INSERT OR REPLACE INTO analyzed_profiles ({columns}) VALUES ({placeholders})"
        values = tuple(db_data.values())
        
        conn.execute(sql, values)
        conn.execute("DELETE FROM discovery_queue WHERE id = ?", (target_profile['id'],))
        conn.commit()
        logger.info(f"SUCCESS: Full analysis for {username} saved to database.")

        # 5. Keşif
        discovered_users = await self.intelligent_user_discovery(raw_data)
        self.add_discovered_users_to_queue(conn, discovered_users, context={'source_username': username, 'source_classification': final_classification})

    async def run_main_loop(self):
        database.initialize_database()
        seed_profiles = os.getenv('SEED_PROFILES', 'alieweb3').split(',')
        if seed_profiles:
            conn = database.get_db_connection()
            try:
                for username in seed_profiles:
                    if username.strip():
                        conn.execute("INSERT OR IGNORE INTO discovery_queue (username) VALUES (?)", (username.strip(),))
                conn.commit()
                logger.info(f"Seeding queue with: {seed_profiles}")
            finally:
                conn.close()

        while True:
            conn = database.get_db_connection()
            target_profile = conn.execute("SELECT * FROM discovery_queue ORDER BY added_at ASC LIMIT 1").fetchone()
            
            if not target_profile:
                logger.info("Discovery queue is empty. Waiting...")
                conn.close()
                await asyncio.sleep(60)
                continue

            try:
                await self.process_profile_pipeline(conn, target_profile)
            except Exception as e:
                username_for_error = target_profile['username']
                logger.error(f"FATAL ERROR processing {username_for_error}: {e}", exc_info=True)
                # ---- DÜZELTİLMİŞ BÖLÜM ----
                try:
                    conn.execute("INSERT INTO failed_queue (username, error_message) VALUES (?, ?)", (username_for_error, str(e)))
                    conn.execute("DELETE FROM discovery_queue WHERE id = ?", (target_profile['id'],))
                    conn.commit()
                except Exception as db_err:
                    logger.error(f"Could not write error to DB for {username_for_error}: {db_err}")
                # -------------------------
            finally:
                if conn:
                    conn.close()

            await asyncio.sleep(random.randint(15, 30))

def run_orchestrator():
    orchestrator_instance = AdvancedOrchestrator()
    try:
        asyncio.run(orchestrator_instance.run_main_loop())
    except KeyboardInterrupt:
        logger.info("Orchestrator stopped by user.")

if __name__ == '__main__':
    run_orchestrator()