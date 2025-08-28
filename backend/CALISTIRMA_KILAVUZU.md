# 🚀 X-REKLAM PROJE ÇALIŞTIRMA KILAVUZU

## 📁 Proje Yapısı
```
x-analyzer-app/
├── backend/
│   ├── app.py              # Ana uygulama (API + Orchestrator)
│   ├── api.py              # Sadece API endpoints  
│   ├── orchestrator.py     # Sadece veri işleme
│   ├── intelligent_search.py  # Yeni eklediğimiz akıllı arama
│   └── target_finder.py    # Hedef bulma motoru
├── frontend/
│   ├── package.json        # React frontend
│   └── src/
└── README.md
```

## 🎯 **SEÇENEK 1: HIZLI BAŞLATMA (ÖNERİLEN)**

### 1. Backend'i Başlat
```bash
cd backend
python app.py
```
✅ Bu komut şunları başlatır:
- Flask API (port 5000)
- Orchestrator (arka plan)
- Intelligent Search sistem
- Veritabanı otomatik kurulumu

### 2. Frontend'i Başlat
```bash
# Yeni terminal aç
cd frontend
npm run dev
```
✅ Bu komut şunları başlatır:
- React uygulaması (port 5173)
- Hot reload
- TailwindCSS

### 3. Tarayıcıda Aç
- **Frontend**: http://localhost:5173
- **API**: http://localhost:5000

---

## 🔧 **SEÇENEK 2: GELİŞTİRİCİ MODU (AYRI AYRI)**

Bu seçenek, backend bileşenlerini ayrı ayrı çalıştırmak isteyenler için:

### Terminal 1: API Server
```bash
cd backend
python api.py
```

### Terminal 2: Orchestrator
```bash
cd backend  
python orchestrator.py
```

### Terminal 3: Frontend
```bash
cd frontend
npm run dev
```

---

## 🧪 **SEÇENEK 3: SADECE INTELLIGENT SEARCH TEST**

Yeni eklediğimiz akıllı arama sistemini test etmek için:

```bash
cd backend

# Basit test
python simple_test.py

# Demo çalıştır
python demo_search.py

# Belirli özellik test et
python demo_search.py influencers
python demo_search.py advertisers
```

---

## 📊 **KULLANILABILIR API ENDPOINT'LER**

### Mevcut API'ler (api.py):
- `GET /profiles` - Tüm profiller
- `GET /analytics` - Analitik veriler
- `POST /analyze` - Profil analizi tetikleme
- `GET /export` - Veri dışa aktarma

### Yeni Intelligent Search API'leri (app.py):
- `POST /search/influencers` - Influencer arama
- `POST /search/advertisers` - Reklam veren arama
- `POST /search/narrative-leaders` - Narrative liderleri
- `POST /search/keywords` - Anahtar kelime arama
- `POST /search/batch` - Toplu arama
- `GET /targets` - Hedef yönetimi
- `POST /outreach/strategy` - İletişim stratejisi

---

## 🎮 **HIZLI TEST KOMUTLARI**

### API Health Check:
```bash
curl http://localhost:5000/health
```

### Influencer Arama Test:
```bash
curl -X POST http://localhost:5000/search/influencers \
  -H "Content-Type: application/json" \
  -d '{"sector": "crypto", "min_followers": 5000}'
```

### Reklam Veren Arama Test:
```bash
curl -X POST http://localhost:5000/search/advertisers \
  -H "Content-Type: application/json" \
  -d '{"has_funding": true, "sector": "defi"}'
```

---

## 🔧 **SORUN GİDERME**

### Yaygın Sorunlar:

#### 1. Port Çakışması
```bash
# Port 5000 meşgulse
python app.py --port=5000
```

#### 2. Veritabanı Hatası
```bash
# Veritabanını sıfırla
rm tasks.db
python app.py
```

#### 3. Dependency Hatası
```bash
# Backend dependencies
pip install Flask Flask-CORS requests numpy textblob python-dotenv

# Frontend dependencies  
cd frontend
npm install
```

#### 4. OLlama Bağlantı Hatası
```bash
# OLlama'yı başlat (opsiyonel)
ollama serve
```

---

## 🌟 **DEVELOPMENT TİPLERİ**

### 1. Backend Geliştirme
```bash
# Auto-reload için
python app.py --debug=True
```

### 2. Frontend Geliştirme
```bash
cd frontend
npm run dev  # Otomatik hot reload
```

### 3. API Test
```bash
# Postman veya curl kullanın
# Ya da browser'da: http://localhost:5000/health
```

### 4. Log İzleme
```bash
# Backend logları
tail -f orchestrator.log

# Terminal çıktısı takip et
```

---

## 📈 **PRODUCTION DEPLOYMENT**

### Backend:
```bash
# Production server için
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Frontend:
```bash
cd frontend
npm run build
# dist/ klasörü static file server'a deploy et
```

---

## 🎯 **YAPS.KAITO.AI İÇİN ÖZEL KULLANIM**

### Günlük Rutin:
```bash
# 1. Backend başlat
cd backend && python app.py

# 2. Frontend başlat  
cd frontend && npm run dev

# 3. Influencer ara
curl -X POST localhost:5000/search/influencers \
  -d '{"sector": "crypto", "min_followers": 1000}'

# 4. Sonuçları kontrol et
curl localhost:5000/targets
```

### Haftalık Batch İşlem:
```bash
# Toplu arama yap
python demo_search.py batch

# Sonuçları export et
curl "localhost:5000/export?format=csv"
```

---

## ✅ **BAŞARILI KURULUM KONTROLÜ**

Tüm sistemler çalışıyorsa şunları göreceksiniz:

1. **Backend Terminal:**
   ```
   🚀 Chimera Intelligence API starting...
   📊 Database initialized successfully  
   🌐 API available at http://localhost:5000
   * Running on http://127.0.0.1:5000
   ```

2. **Frontend Terminal:**
   ```
   VITE v4.x.x ready in xxx ms
   ➜ Local: http://localhost:5173/
   ➜ press h to show help
   ```

3. **Browser Test:**
   - Frontend: ✅ http://localhost:5173
   - API Health: ✅ http://localhost:5000/health
   - Profiles: ✅ http://localhost:5000/profiles

---

**🎉 Artık sistem tamamen hazır! Yaps.kaito.ai için influencer ve advertiser bulmaya başlayabilirsiniz!**
