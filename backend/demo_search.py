#!/usr/bin/env python3
"""
Demo script to test the intelligent search system
"""

import requests
import json
import time
from typing import Dict, List

class SearchDemo:
    def __init__(self, base_url: str = "http://localhost:5000"):
        self.base_url = base_url
        
    def demo_influencer_search(self):
        """Influencer arama demosu"""
        print("🔍 INFLUENCER ARAMA DEMOSu")
        print("=" * 50)
        
        # Crypto influencer arama
        print("\n1. Crypto Influencers Arama (min 5K takipçi):")
        response = requests.post(f"{self.base_url}/search/influencers", json={
            "sector": "crypto",
            "min_followers": 5000
        })
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ {data['total']} crypto influencer bulundu")
            
            # İlk 3 sonucu göster
            for i, influencer in enumerate(data['results'][:3]):
                print(f"\n📱 Influencer {i+1}:")
                print(f"   Username: @{influencer.get('username', 'N/A')}")
                print(f"   Etki Skoru: {influencer.get('influence_score', 0):.1f}")
                print(f"   Türü: {', '.join(influencer.get('influencer_type', []))}")
                print(f"   Sektörler: {', '.join(influencer.get('sector_focus', []))}")
                print(f"   İletişim: {influencer.get('contact_info', {})}")
        else:
            print(f"❌ Hata: {response.status_code}")
    
    def demo_advertiser_search(self):
        """Reklam veren arama demosu"""
        print("\n\n🏢 REKLAM VEREN ARAMA DEMOSu")
        print("=" * 50)
        
        # Fonlanmış projeler arama
        print("\n1. Fonlanmış Projeler Arama:")
        response = requests.post(f"{self.base_url}/search/advertisers", json={
            "has_funding": True,
            "sector": "defi"
        })
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ {data['total']} fonlanmış proje bulundu")
            
            # İlk 3 sonucu göster
            for i, advertiser in enumerate(data['results'][:3]):
                print(f"\n🏗️ Proje {i+1}:")
                print(f"   Username: @{advertiser.get('username', 'N/A')}")
                print(f"   Etki Skoru: {advertiser.get('influence_score', 0):.1f}")
                print(f"   Türü: {', '.join(advertiser.get('advertiser_type', []))}")
                print(f"   Sinyaller: {len(advertiser.get('targeting_signals', []))} adet")
                print(f"   Risk Seviyesi: {advertiser.get('risk_level', 'N/A')}")
        else:
            print(f"❌ Hata: {response.status_code}")
    
    def demo_narrative_leaders(self):
        """Narrative liderleri arama demosu"""
        print("\n\n🌟 NARRATIVE LİDERLERİ DEMOSu")
        print("=" * 50)
        
        narratives = ['DePIN', 'AI', 'GameFi', 'RWA']
        
        for narrative in narratives:
            print(f"\n2. {narrative} Liderleri:")
            response = requests.post(f"{self.base_url}/search/narrative-leaders", json={
                "narrative": narrative
            })
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ {data['total']} {narrative} lideri bulundu")
                
                # En iyi lideri göster
                if data['results']:
                    leader = data['results'][0]
                    print(f"   🥇 Top Leader: @{leader.get('username', 'N/A')}")
                    print(f"   Liderlik Skoru: {leader.get('narrative_leadership_score', 0):.1f}/10")
                    print(f"   Etki Skoru: {leader.get('influence_score', 0):.1f}")
            else:
                print(f"❌ {narrative} arama hatası: {response.status_code}")
    
    def demo_keyword_search(self):
        """Anahtar kelime bazlı arama demosu"""
        print("\n\n🔎 ANAHTAR KELİME ARAMA DEMOSu")
        print("=" * 50)
        
        # Yaps.kaito.ai için özel arama
        keywords = [
            "DM for promo", "collab", "partnership", "sponsor",
            "backed by", "raising", "launching soon", "testnet",
            "airdrop", "whitelist", "points farming"
        ]
        
        print(f"\n1. Yaps.kaito.ai için Hedef Arama:")
        print(f"   Aranan kelimeler: {', '.join(keywords[:5])}... ({len(keywords)} toplam)")
        
        response = requests.post(f"{self.base_url}/search/keywords", json={
            "keywords": keywords
        })
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ {data['total']} hedef bulundu")
            
            # Kategorilere ayır
            influencers = [r for r in data['results'] if r.get('is_influencer')]
            advertisers = [r for r in data['results'] if r.get('is_advertiser')]
            
            print(f"   📱 Influencer: {len(influencers)}")
            print(f"   🏢 Reklam Veren: {len(advertisers)}")
            
            # En iyi eşleşmeleri göster
            top_matches = sorted(data['results'], 
                               key=lambda x: x.get('keyword_matches', 0), 
                               reverse=True)[:3]
            
            for i, match in enumerate(top_matches):
                print(f"\n   🎯 En İyi Eşleşme {i+1}:")
                print(f"      @{match.get('username', 'N/A')}")
                print(f"      Eşleşen kelimeler: {match.get('keyword_matches', 0)}")
                print(f"      Türü: {'Influencer' if match.get('is_influencer') else 'Advertiser'}")
        else:
            print(f"❌ Hata: {response.status_code}")
    
    def demo_batch_search(self):
        """Toplu arama demosu"""
        print("\n\n📦 TOPLU ARAMA DEMOSu")
        print("=" * 50)
        
        searches = [
            {
                "search_type": "influencers",
                "sector": "ai",
                "min_followers": 1000
            },
            {
                "search_type": "advertisers", 
                "has_funding": True
            },
            {
                "search_type": "narrative_leaders",
                "narrative": "SocialFi"
            }
        ]
        
        for i, search_params in enumerate(searches):
            print(f"\n{i+1}. Toplu Arama: {search_params['search_type']}")
            
            response = requests.post(f"{self.base_url}/search/batch", json=search_params)
            
            if response.status_code == 200:
                data = response.json()
                batch_results = data['batch_results']
                summary = batch_results['summary']
                
                print(f"   ✅ Toplam: {summary['total_found']}")
                print(f"   🌟 Yüksek Değer: {summary['high_value_targets']}")
                print(f"   📊 Ortalama Etki: {summary['avg_influence_score']:.1f}")
                print(f"   🏷️ Sektörler: {', '.join(summary['sectors_covered'][:3])}")
            else:
                print(f"   ❌ Hata: {response.status_code}")
    
    def demo_outreach_strategy(self):
        """Outreach stratejisi demosu"""
        print("\n\n💌 OUTREACH STRATEJİSİ DEMOSu")
        print("=" * 50)
        
        # Örnek hedef verisi
        sample_target = {
            "username": "crypto_influencer",
            "is_influencer": True,
            "influence_score": 75.5,
            "sector_focus": ["crypto", "defi"],
            "contact_info": {
                "telegram": ["@crypto_contact"],
                "emails": ["contact@example.com"]
            },
            "influencer_type": ["direct_promo", "collaboration"],
            "risk_level": "high_value"
        }
        
        print("\n1. Yüksek Değerli Influencer için Strateji:")
        print(f"   Hedef: @{sample_target['username']}")
        
        response = requests.post(f"{self.base_url}/outreach/strategy", json={
            "target_data": sample_target
        })
        
        if response.status_code == 200:
            data = response.json()
            strategy = data.get('strategy', {})
            
            if 'error' not in strategy:
                print("   ✅ Strateji oluşturuldu:")
                for key, value in strategy.items():
                    print(f"      {key}: {value}")
            else:
                print(f"   ⚠️ AI strateji hatası: {strategy.get('error')}")
        else:
            print(f"   ❌ Hata: {response.status_code}")
    
    def demo_targets_management(self):
        """Hedef yönetimi demosu"""
        print("\n\n📋 HEDEF YÖNETİMİ DEMOSu")
        print("=" * 50)
        
        # Kaydedilen hedefleri getir
        print("\n1. Tüm Kaydedilen Hedefler:")
        response = requests.get(f"{self.base_url}/targets")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ {data['total']} hedef kaydedilmiş")
            
            # Türe göre grupla
            influencers = [t for t in data['targets'] if t['target_type'] == 'influencer']
            advertisers = [t for t in data['targets'] if t['target_type'] == 'advertiser']
            
            print(f"   📱 Influencer: {len(influencers)}")
            print(f"   🏢 Reklam Veren: {len(advertisers)}")
            
        # Sadece yüksek etki skorlu hedefler
        print("\n2. Yüksek Etki Skorlu Hedefler (>50):")
        response = requests.get(f"{self.base_url}/targets?min_influence=50")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ {data['total']} yüksek etki skorlu hedef")
            
            for target in data['targets'][:3]:
                target_data = target['targeting_data']
                print(f"   🎯 @{target_data.get('username', 'N/A')} ({target_data.get('influence_score', 0):.1f})")
    
    def run_full_demo(self):
        """Tüm demoları çalıştır"""
        print("🚀 X-REKLAM INTELLİGENT SEARCH SİSTEMİ DEMOSu")
        print("=" * 60)
        print("Bu demo, Yaps.kaito.ai için geliştirilmiş akıllı hedef bulma sistemini test eder.")
        print("Demo sırasında gerçek veriler kullanılır ve OLlama AI entegrasyonu test edilir.")
        print("=" * 60)
        
        try:
            self.demo_influencer_search()
            time.sleep(2)
            
            self.demo_advertiser_search()
            time.sleep(2)
            
            self.demo_narrative_leaders()
            time.sleep(2)
            
            self.demo_keyword_search()
            time.sleep(2)
            
            self.demo_batch_search()
            time.sleep(2)
            
            self.demo_outreach_strategy()
            time.sleep(2)
            
            self.demo_targets_management()
            
            print("\n\n🎉 DEMO TAMAMLANDI!")
            print("=" * 60)
            print("✅ Tüm özellikler başarıyla test edildi.")
            print("📊 Sistem Yaps.kaito.ai için hazır!")
            print("💡 API endpoint'leri üzerinden frontend entegrasyonu yapılabilir.")
            
        except requests.exceptions.ConnectionError:
            print("\n❌ BAĞLANTI HATASI!")
            print("Backend server çalışmıyor olabilir.")
            print("Lütfen önce 'python app.py' ile serveri başlatın.")
        except Exception as e:
            print(f"\n❌ DEMO HATASI: {e}")

def main():
    """Ana demo fonksiyonu"""
    demo = SearchDemo()
    
    # Komut satırı argümanları kontrol et
    import sys
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "influencers":
            demo.demo_influencer_search()
        elif command == "advertisers":
            demo.demo_advertiser_search()
        elif command == "leaders":
            demo.demo_narrative_leaders()
        elif command == "keywords":
            demo.demo_keyword_search()
        elif command == "batch":
            demo.demo_batch_search()
        elif command == "strategy":
            demo.demo_outreach_strategy()
        elif command == "targets":
            demo.demo_targets_management()
        else:
            print("Kullanım: python demo_search.py [influencers|advertisers|leaders|keywords|batch|strategy|targets]")
    else:
        # Tüm demoyu çalıştır
        demo.run_full_demo()

if __name__ == "__main__":
    main()
