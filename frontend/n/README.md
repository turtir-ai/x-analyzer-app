# X-Reklam Analiz Paneli (Frontend)

## Proje Hakkında

**X-Reklam Analiz Paneli**, X.com (Twitter) profillerini otomatik olarak analiz eden, makine öğrenimi ve LLM destekli, uçtan uca bir sosyal medya istihbarat platformudur. Bu panel, backend tarafından sağlanan gelişmiş analizleri kullanıcı dostu bir arayüzde sunar.

---

## Ana Özellikler

- **Gerçek Zamanlı Profil Analizi:** X.com profillerinden veri çekme, analiz ve kategorize etme (Influencer, Proje, Trader, Bot, Diğer).
- **Gelişmiş Metrikler:** Stat Score, Etki Skoru, Bot/Spam Risk Skoru, Crypto/Tech Skoru, Kalite Skoru, Güven Skoru ve daha fazlası.
- **Hatalı Profillerin Takibi:** 3 kez hata veren profiller ayrı bir sekmede hata mesajı ile birlikte listelenir.
- **Kategoriye Göre Filtreleme:** Profiller, otomatik olarak kategorilere ayrılır ve sekmelerle kolayca gezilebilir.
- **Modern UI:** Material UI tabanlı, responsive ve kullanıcı dostu arayüz.
- **Backend ile Tam Entegrasyon:** Tüm veriler REST API üzerinden backend'den alınır.

---

## Kurulum ve Çalıştırma

### 1. Bağımlılıkların Kurulumu

```bash
cd x-analyzer-app/frontend/n
npm install
```

### 2. Geliştirme Sunucusunu Başlatma

```bash
npm start
```

Uygulama varsayılan olarak `http://localhost:3000` adresinde çalışır.

> **Not:** Backend (`x-analyzer-app/backend/api.py`) aynı anda çalışıyor olmalıdır. Backend varsayılan olarak `http://127.0.0.1:5000` adresindedir.

---

## Backend Entegrasyonu

Frontend, aşağıdaki ana endpointler üzerinden backend ile haberleşir:

| Endpoint                | Yöntem | Açıklama                                      |
|-------------------------|--------|-----------------------------------------------|
| `/profiles`             | GET    | Tüm analiz edilmiş profilleri getirir          |
| `/failed-queue`         | GET    | Hata veren profilleri ve hata mesajlarını getir|
| `/analytics`            | GET    | Genel analiz ve istatistik verilerini getirir |
| `/analyze`              | POST   | Yeni bir profil analizi başlatır              |
| `/train-model`          | POST   | ML modelini yeniden eğitir                    |
| `/search/influencers`   | POST   | Akıllı influencer arama                       |
| `/search/advertisers`   | POST   | Akıllı reklam veren arama                     |
| `/search/narrative-leaders` | POST | Narratif lider arama                         |
| `/targets`              | GET    | Hedef profilleri getirir                      |
| `/outreach/strategy`    | POST   | Hedef için outreach stratejisi üretir          |
| `/start-discovery`      | POST   | Otonom profil keşif döngüsünü başlatır         |

> **Tüm endpointler JSON response döner.**

---

## Veri Modeli (Örnek /profiles Yanıtı)

```json
[
  {
    "username": "alieweb3",
    "label": "Influencer",
    "ml_classification": "Influencer",
    "confidence_score": 0.98,
    "influence_score": 95.2,
    "engagement_rate": 3.1,
    "follower_count": 150000000,
    "is_verified": true,
    "bio": "Mars, Tesla, Dogecoin...",
    "analyzed_at": "01.06.2024 12:34:56",
    "authenticity_score": 0.95,
    "bot_risk_score": 0.01,
    "spam_risk_score": 0.02,
    "crypto_focus_score": 0.8,
    "tech_focus_score": 0.9,
    "network_reach": 120,
    "quality_score": 0.92,
    "stat_score": 7,
    "tweets": ["Mars'a gidiyoruz! 🚀", "Dogecoin to the moon!", ...]
  },
  ...
]
```

### Hatalı Profiller (failed-queue)

```json
[
  {
    "username": "problematic_user",
    "error_message": "Profil bulunamadı veya erişilemedi.",
    "error_time": "2024-06-01 13:45:00"
  },
  ...
]
```

---

## Kullanım Senaryoları

- **Tüm Profilleri Görüntüleme:**
  - Uygulama açıldığında otomatik olarak `/profiles` endpointinden tüm analiz edilmiş profiller çekilir ve kategorilere ayrılır.
- **Hatalı Profilleri Takip Etme:**
  - "Hatalı Profiller" sekmesinde, 3 kez hata veren ve failed-queue'ya düşen profiller ve hata mesajları listelenir.
- **Yeni Analiz Başlatma:**
  - (Geliştirilebilir) Bir profil URL'si girilerek backend'e `/analyze` ile yeni analiz başlatılabilir.
- **Analytics ve Diğer Endpointler:**
  - (Geliştirilebilir) Analytics, arama ve model eğitimi gibi gelişmiş fonksiyonlar için ek dashboard kartları veya sekmeler eklenebilir.

---

## Geliştirici Notları

- **API_URL** değişkeni ile backend adresini kolayca değiştirebilirsiniz.
- Frontend, backend'den dönen veri modeline tamamen dinamik ve esnek şekilde uyum sağlar.
- Yeni metrikler veya endpointler eklendiğinde, UI'ya kolayca entegre edilebilir.

---

## Katkı ve Lisans

- Katkıda bulunmak için pull request gönderebilir veya issue açabilirsiniz.
- Bu proje MIT lisansı ile lisanslanmıştır.

---

## İletişim

Her türlü soru, öneri veya katkı için lütfen proje sahibiyle iletişime geçin.
