# 🏢 AptiSafe AI — Akıllı Apartman Yönetim Sistemi

Apartman ve site yönetimini **web paneli** ve **iOS/Android mobil uygulama** üzerinden tek sistemde toplayan; faturaları **OpenAI Vision** ile okuyup olağandışı giderleri otomatik tespit eden full-stack bir proje.

<p align="center">
  <img src="docs/screenshots/web-admin-dashboard.png" width="68%" />
  &nbsp;
  <img src="docs/screenshots/mobile-admin-dashboard.png" width="24%" />
</p>

| | |
|---|---|
| 🖥️ **Web** | React 19 + Vite + Tailwind CSS |
| 📱 **Mobil** | Flutter (iOS & Android) |
| ⚙️ **Backend** | Python Flask REST API + JWT |
| 🤖 **Yapay Zeka** | OpenAI Vision (fatura analizi), Tesseract OCR |

---

## ✨ Özellikler

### 👔 Yönetici
- **Dashboard**: kasa, tahsilat oranı, açık talepler, ödenmemiş aidatlar ve aylık gelir-gider grafiği
- **Aidat & Finans**: aidat atama, ödeme takibi, gider kayıtları, net bakiye
- **AI Fatura Analizi**: fatura fotoğrafı yüklenir, OpenAI Vision başlığı, tutarı ve dönemi çıkarır, **önceki faturalara göre anomali tespiti** yapar
- **Talep Yönetimi**: sakin taleplerini yanıtlama ve durumlarını güncelleme
- **Anketler**: anket oluşturma, canlı sonuçları izleme, anketi kapatma
- **Duyurular** ve **Sakin yönetimi**

### 🏠 Sakin
- Borç durumu ve ödeme geçmişi
- **QR misafir kodu**: misafir veya kurye için süreli ya da tek kullanımlık QR kod oluşturma; kapıdaki görevli kodu `/verify/:code` sayfasından doğrular
- Anketlere oy verme
- Talep ve şikayet oluşturma, yönetici yanıtlarını görme
- Duyurular

---

## 📱 Mobil Uygulama (Flutter)

### Yönetici
| Dashboard | Sakinler | Finans | AI Fatura |
|---|---|---|---|
| ![](docs/screenshots/mobile-admin-dashboard.png) | ![](docs/screenshots/mobile-admin-residents.png) | ![](docs/screenshots/mobile-admin-finance.png) | ![](docs/screenshots/mobile-admin-ai-invoice.png) |

| İletişim | Anketler | Giriş |
|---|---|---|
| ![](docs/screenshots/mobile-admin-communication.png) | ![](docs/screenshots/mobile-admin-polls.png) | ![](docs/screenshots/mobile-login.png) |

### Sakin
| Ana Sayfa | Misafir Kodları | QR Kod | Anketler |
|---|---|---|---|
| ![](docs/screenshots/mobile-resident-dashboard.png) | ![](docs/screenshots/mobile-resident-visitor-codes.png) | ![](docs/screenshots/mobile-resident-qr.png) | ![](docs/screenshots/mobile-resident-polls.png) |

| Duyurular | Talepler |
|---|---|
| ![](docs/screenshots/mobile-resident-announcements.png) | ![](docs/screenshots/mobile-resident-requests.png) |

---

## 🖥️ Web Paneli (React)

| Giriş | Yönetici Dashboard |
|---|---|
| ![](docs/screenshots/web-login.png) | ![](docs/screenshots/web-admin-dashboard.png) |

| Aidat & Finans | AI Fatura Analizi |
|---|---|
| ![](docs/screenshots/web-admin-finance.png) | ![](docs/screenshots/web-admin-invoice-ai.png) |

| Anket Yönetimi | Talep Yönetimi |
|---|---|
| ![](docs/screenshots/web-admin-polls.png) | ![](docs/screenshots/web-admin-requests.png) |

| Site Sakinleri | Duyurular |
|---|---|
| ![](docs/screenshots/web-admin-residents.png) | ![](docs/screenshots/web-admin-announcements.png) |

| Sakin — Borç Durumu | Sakin — Talepler |
|---|---|
| ![](docs/screenshots/web-resident-dashboard.png) | ![](docs/screenshots/web-resident-all-requests.png) |

---

## 🚀 Kurulum

### 1. Backend (Flask): `http://localhost:5001`
```bash
cd backend
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env              # OPENAI_API_KEY ve secret key'leri doldur
python add_users.py               # demo kullanıcılar
python app.py
```
> `OPENAI_API_KEY` boş bırakılırsa fatura analizi **simülasyon modunda** çalışır.
> OCR için sistemde Tesseract kurulu olmalıdır (`brew install tesseract`).

### 2. Web (React + Vite): `http://localhost:5173`
```bash
cd web
npm install
npm run dev
```

### 3. Mobil (Flutter)
```bash
cd mobile
flutter pub get
flutter run                       # iOS Simulator / Android Emulator
```
> Fiziksel cihazda çalıştırırken `lib/services/api_service.dart` dosyasındaki `baseUrl` değerini bilgisayarının yerel IP'si ile değiştir.

### 🔑 Demo Hesaplar
| Rol | E-posta | Şifre |
|---|---|---|
| Yönetici | admin@aptisafe.com | admin123 |
| Sakin | user@aptisafe.com | user123 |

---

## 📁 Proje Yapısı

```
aptisafe-ai/
├── backend/                 # Flask REST API
│   ├── app.py               # uygulama + blueprint kayıtları
│   ├── models.py            # User, Due, Invoice, Request, Announcement, VisitorCode, Poll…
│   ├── routes/              # auth, admin, resident, ai
│   └── services/ai_service.py   # OpenAI Vision + OCR fatura analizi
├── web/                     # React 19 + Vite + Tailwind
│   └── src/pages/{admin,resident}/
└── mobile/                  # Flutter uygulaması
    └── lib/{screens,models,services}/
```

## 🔌 API Özeti

| Modül | Örnek Endpoint'ler |
|---|---|
| Auth | `POST /api/auth/login`, `GET /api/auth/verify/:code` |
| Yönetici | `GET /api/admin/dashboard`, `/dues`, `/invoices`, `/requests`, `/polls`, `/residents` |
| Sakin | `GET /api/resident/my-dues`, `/visitor-codes`, `/polls/:id/vote`, `/requests` |
| AI | `POST /api/ai/analyze-invoice` |

---

**Geliştirici:** [@atctaha](https://github.com/atctaha) · Fırat Üniversitesi, Yazılım Mühendisliği
