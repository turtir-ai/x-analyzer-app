# X-Reklam Intelligent Search System

## 🎯 Yaps.kaito.ai için Gelişmiş Hedef Bulma Sistemi

Bu sistem, X (Twitter) platformunda influencer ve reklam veren bulmak için OLlama AI ile entegre edilmiş gelişmiş bir arama motoru sunar. Kaito.ai benzeri akıllı arama stratejileri kullanarak, en potansiyel hedefleri bulur ve analiz eder.

## 🌟 Özellikler

### 🔍 Akıllı Arama Motorları

1. **Influencer Hunter (Influencer Avcısı)**
   - "DM for promo", "collab", "partnership" gibi direkt promosyon sinyalleri
   - Sektör bazlı filtreleme (crypto, gaming, ai, tech)
   - Minimum takipçi sayısı filtreleri
   - AI destekli doğrulama

2. **Advertiser Hunter (Reklam Veren Avcısı)**
   - Funding sinyalleri: "raised $", "seed round", "backed by"
   - Launch sinyalleri: "launching soon", "mainnet live", "testnet"
   - Hiring sinyalleri: "we are hiring", "marketing lead", "KOL manager"
   - Partnership sinyalleri: "seeking partners", "collaboration opportunity"

3. **Narrative Leaders (Anlatı Liderleri)**
   - DePIN, RWA, AI, SocialFi, GameFi liderlerini bulma
   - Trend analizi ve expertise skorlama
   - Thought leadership değerlendirmesi

### 🤖 OLlama AI Entegrasyonu

- **Profil Analizi**: Her profil için AI destekli detaylı analiz
- **Otomatik Sınıflandırma**: Influencer/Advertiser otomatik tespiti
- **Sektör Belirleme**: AI ile akıllı sektör kategorilendirmesi
- **Outreach Stratejisi**: Kişiselleştirilmiş iletişim stratejisi üretimi

### 📊 Gelişmiş Analitik

- **Etki Skoru Hesaplama**: Takipçi, engagement, verification bazlı
- **Risk Seviyesi Analizi**: High-value, medium, low sınıflandırması
- **İletişim Bilgileri Çıkarma**: Email, Telegram, Discord otomatik tespiti
- **Network Analizi**: Mention ve hashtag bazlı bağlantı analizi

## 📁 Dosya Yapısı

```
backend/
├── target_finder.py          # Ana hedef bulma motoru
├── intelligent_search.py     # OLlama AI entegreli akıllı arama
├── demo_search.py            # Test ve demo scripti
├── app.py                    # API endpoint'leri (güncellenmiş)
└── README_INTELLIGENT_SEARCH.md
```

## 🚀 Kurulum ve Çalıştırma

### 1. Bağımlılıkları Yükleyin
```bash
pip install -r requirements.txt
```

### 2. OLlama'yı Başlatın
```bash
# OLlama servisini başlatın (localhost:11434)
ollama serve
```

### 3. Veritabanını Hazırlayın
```bash
# Backend dizininde
python app.py
```

### 4. Demo'yu Çalıştırın
```bash
# Tüm demoyu çalıştır
python demo_search.py

# Belirli bir özelliği test et
python demo_search.py influencers
python demo_search.py advertisers
python demo_search.py leaders
```

## 📚 API Kullanımı

### 🔍 Influencer Arama
```bash
POST /search/influencers
{
    "sector": "crypto",
    "min_followers": 5000
}
```

### 🏢 Reklam Veren Arama
```bash
POST /search/advertisers
{
    "has_funding": true,
    "sector": "defi"
}
```

### 🌟 Narrative Liderleri
```bash
POST /search/narrative-leaders
{
    "narrative": "DePIN"
}
```

### 🔎 Anahtar Kelime Arama
```bash
POST /search/keywords
{
    "keywords": ["DM for promo", "collab", "partnership"],
    "sector": "crypto"
}
```

### 📦 Toplu Arama
```bash
POST /search/batch
{
    "search_type": "influencers",
    "sector": "ai",
    "min_followers": 1000
}
```

### 💌 Outreach Stratejisi
```bash
POST /outreach/strategy
{
    "target_data": {
        "username": "crypto_influencer",
        "is_influencer": true,
        "influence_score": 75.5,
        "sector_focus": ["crypto", "defi"]
    }
}
```

### 📋 Hedef Yönetimi
```bash
# Tüm hedefleri getir
GET /targets

# Filtreleme ile
GET /targets?type=influencer&min_influence=50
```

## 🎯 Yaps.kaito.ai İçin Özel Stratejiler

### Influencer Bulma Kriterleri
- **Direkt Promo**: "DM for promo", "sponsor", "collab"
- **Airdrop Hunters**: "airdrop", "whitelist", "points farming"
- **Community Builders**: "community", "mod", "engagement"
- **Crypto Focus**: "crypto", "defi", "web3", "blockchain"

### Reklam Veren Bulma Kriterleri
- **Funding Signals**: "raised $", "backed by a16z", "seed round"
- **Launch Signals**: "launching soon", "mainnet live", "testnet"
- **Hiring Signals**: "marketing lead", "KOL manager", "growth hacker"
- **Tech Focus**: "building", "startup", "innovation"

### Sektör Odaklı Aramalar
```python
sectors = {
    'gamefi': ['gamefi', 'p2e', 'nft game'],
    'defi': ['defi', 'yield', 'liquidity', 'dex'],
    'ai': ['ai', 'ml', 'chatbot', 'gpt'],
    'socialfi': ['socialfi', 'creator economy'],
    'depin': ['depin', 'iot', 'physical infrastructure'],
    'rwa': ['rwa', 'tokenization', 'real world assets']
}
```

## 📈 Scoring Algoritması

### Etki Skoru Hesaplama
```python
influence_score = (
    log10(followers) * 0.4 +
    follower_following_ratio * 0.3 +
    log10(avg_engagement) * 0.2 +
    verification_bonus * 0.1
)
```

### Risk Seviyesi Belirleme
- **High Value**: Etki skoru > 70 + 5+ targeting signal
- **Medium**: Etki skoru > 40 + 3+ targeting signal  
- **Low**: Düşük etki skoru veya az signal

## 🔧 Özelleştirme

### Yeni Arama Kalıpları Ekleme
```python
# target_finder.py içinde
self.influencer_patterns['yeni_kategori'] = [
    r'\\byeni_kelime\\b',
    r'\\bbaşka_kelime\\b'
]
```

### Yeni Sektör Ekleme
```python
# intelligent_search.py içinde
self.search_strategies['influencer_hunters']['sector_specific']['yeni_sektor'] = [
    'kelime1', 'kelime2', 'kelime3'
]
```

### AI Prompt Özelleştirme
```python
# intelligent_search.py içinde analyze_profile_with_ai fonksiyonunu düzenleyin
prompt = f"""
Özel analiz promptunuz buraya...
"""
```

## 🐛 Hata Ayıklama

### Yaygın Sorunlar

1. **OLlama Bağlantı Hatası**
   ```bash
   # OLlama servisinin çalıştığını kontrol edin
   curl http://localhost:11434/api/tags
   ```

2. **Veritabanı Hatası**
   ```bash
   # Veritabanı dosyasının varlığını kontrol edin
   ls -la tasks.db
   ```

3. **Bağımlılık Hatası**
   ```bash
   # Tüm paketlerin yüklü olduğunu kontrol edin
   pip list | grep -E "(requests|numpy|textblob)"
   ```

### Log Kontrolü
```python
# Detaylı loglar için
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 📊 Performans Optimizasyonu

### Veritabanı İndeksleri
```sql
CREATE INDEX idx_username ON analyzed_profiles(username);
CREATE INDEX idx_targets_type ON targets(target_type);
CREATE INDEX idx_targets_influence ON targets(influence_score);
```

### Önbellek Stratejisi
- Sık aranan sonuçları önbellekle
- AI analizlerini cache'le
- Veritabanı sorgularını optimize et

## 🔮 Gelecek Geliştirmeler

- [ ] Real-time X API entegrasyonu
- [ ] Advanced ML modelleri
- [ ] Daha fazla sosyal platform desteği
- [ ] Web interface
- [ ] Automated outreach sistemi
- [ ] A/B testing özellikleri

## 🤝 Katkıda Bulunma

1. Fork yapın
2. Feature branch oluşturun
3. Değişikliklerinizi commit edin
4. Pull request açın

## 📄 Lisans

MIT License - Detaylar için LICENSE dosyasına bakın.

---

**Yaps.kaito.ai için özel olarak geliştirilmiştir** 🚀
