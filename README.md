# 🏢 AptiSafe AI — Yapay Zeka Destekli Apartman Yönetim Sistemi

Apartman/site yöneticileri ve sakinler için aidat, gider, talep ve duyuru yönetimini tek panelde toplayan; faturaları **OpenAI** ile analiz edip olağandışı giderleri otomatik tespit eden web uygulaması.

![Yönetici Dashboard](docs/screenshots/manager-dashboard.png)

---

## ✨ Özellikler

### 👔 Yönetici Paneli
- **Dashboard** — toplam kasa, tahsilat oranı, açık talepler, ödenmemiş aidatlar
- **Sakin Listesi** — daire ve sakin ekleme / düzenleme / silme, doluluk durumu
- **Aidat & Finans** — ödemeleri takip etme, bekleyen ve gecikmiş ödemeler
- **AI Fatura Analizi** — fatura yükleme, OpenAI ile kategori çıkarımı ve **anomali tespiti** (önceki aylara göre %20+ / %50+ sapma)
- **Talep Yönetimi** — sakin taleplerini durum/kategoriye göre filtreleme, yanıtlama, durum güncelleme
- **Duyurular** — öncelik seviyeli (düşük / orta / yüksek / acil) duyuru yayınlama

### 🏠 Sakin Paneli
- Kişisel borç ve ödenmiş aidat özeti
- Talep / şikayet oluşturma ve yanıtları takip etme
- Duyuruları görüntüleme

---

## 📸 Ekran Görüntüleri

| Giriş | Yönetici Dashboard |
|---|---|
| ![Giriş](docs/screenshots/login.png) | ![Dashboard](docs/screenshots/manager-dashboard.png) |

| Sakin Listesi | Aidat & Finans |
|---|---|
| ![Sakinler](docs/screenshots/manager-residents.png) | ![Ödemeler](docs/screenshots/manager-payments.png) |

| AI Fatura Analizi | Talep Yönetimi |
|---|---|
| ![Giderler](docs/screenshots/manager-expenses.png) | ![Talepler](docs/screenshots/manager-complaints.png) |

| Sakin Dashboard | Sakin Talepleri |
|---|---|
| ![Sakin Dashboard](docs/screenshots/resident-dashboard.png) | ![Sakin Talepleri](docs/screenshots/resident-complaints.png) |

---

## 🛠️ Teknolojiler

| Katman | Teknoloji |
|---|---|
| Backend | Python, Flask 3, Flask-SQLAlchemy, Flask-JWT-Extended, Flask-Limiter |
| Veritabanı | SQLite (varsayılan) — MySQL'e geçişe hazır (PyMySQL) |
| Yapay Zeka | OpenAI API (fatura analizi, anomali tespiti) |
| Frontend | HTML, CSS, Vanilla JavaScript |
| Mobil | Flutter (geliştirme aşamasında) |
| Güvenlik | JWT kimlik doğrulama, bcrypt/argon2 şifre hash, rol tabanlı yetkilendirme |

---

## 🚀 Kurulum

```bash
git clone https://github.com/atctaha/apartmanai.git
cd apartmanai/backend

python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env              # OPENAI_API_KEY ve secret key'leri doldur
python scripts/seed_data.py       # örnek veri (opsiyonel)
python run.py
```

Tarayıcıda aç: **http://localhost:5001**

### 🔑 Demo Hesaplar (seed_data ile)

| Rol | E-posta | Şifre |
|---|---|---|
| Yönetici | manager@apartman.com | manager123 |
| Sakin | resident1@apartman.com | resident123 |

---

## 📁 Proje Yapısı

```
apartmanai/
├── backend/
│   ├── app/
│   │   ├── models/      # User, Apartment, Payment, Expense, Complaint, Announcement, Anomaly
│   │   ├── routes/      # auth, manager, resident, payment, expense, complaint, announcement
│   │   ├── services/    # OpenAI, e-posta, ödeme servisleri
│   │   └── utils/       # decorator'lar, validator'lar, yardımcılar
│   ├── config/          # ayarlar ve veritabanı
│   ├── scripts/         # init_db, seed_data, create_admin
│   └── run.py
├── frontend/
│   ├── manager/         # yönetici sayfaları
│   ├── resident/        # sakin sayfaları
│   ├── shared/          # ortak CSS/JS (api.js, auth.js)
│   └── login.html
├── mobile/              # Flutter uygulaması
└── docs/                # API, veritabanı şeması, kurulum, ekran görüntüleri
```

---

## 📚 Dokümantasyon

- [API Dokümantasyonu](docs/API.md)
- [Veritabanı Şeması](docs/DATABASE_SCHEMA.md)
- [Detaylı Kurulum](docs/SETUP.md)

---

## 🗺️ Yol Haritası

- [ ] Aylık gelir-gider grafiği
- [ ] Flutter mobil uygulamanın tamamlanması
- [ ] Online aidat ödeme entegrasyonu
- [ ] E-posta / bildirim ile ödeme hatırlatmaları
- [ ] Docker ile tek komutla kurulum

---

**Geliştirici:** [@atctaha](https://github.com/atctaha) — Fırat Üniversitesi, Yazılım Mühendisliği
