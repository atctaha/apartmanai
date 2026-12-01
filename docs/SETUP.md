# Kurulum Rehberi - Apartman Yonetim Sistemi

Bu dokumanda projeyi sifirdan nasil kuracaginizi adim adim bulacaksiniz.

---

## Gereksinimler

### Backend icin:
- Python 3.9+
- pip (Python paket yoneticisi)
- SQLite (Python ile birlikte gelir, ekstra kurulum gerekmez!)
- OpenAI API Key

### Frontend icin:
- Modern web tarayicisi (Chrome, Firefox, Safari)
- (Opsiyonel) Live Server Extension

### Mobile icin:
- Flutter SDK 3.0+
- Dart 3.0+
- Android Studio veya VS Code
- Android/iOS emulator veya fiziksel cihaz

---

## 1. Backend Kurulumu (Flask)

### Adim 1: Python'i kontrol edin
```bash
python --version  # Python 3.9+ olmali
```

### Adim 2: Projeyi klonlayin (veya indirin)
```bash
cd /path/to/apartmanai
```

### Adim 3: Virtual environment olusturun
```bash
cd backend
python -m venv venv
```

### Adim 4: Virtual environment'i aktif edin

**macOS/Linux:**
```bash
source venv/bin/activate
```

**Windows:**
```bash
venv\Scripts\activate
```

### Adim 5: Gerekli paketleri yukleyin
```bash
pip install -r requirements.txt
```

### Adim 6: .env dosyasini olusturun
```bash
cp .env.example .env
```

Sonra `.env` dosyasini bir metin editoru ile acin ve asagidaki bilgileri doldurun:

```env
# Database (SQLite - otomatik olusturulur!)
DATABASE_URL=sqlite:///apartman.db

# OpenAI API Key'inizi buraya yazin
OPENAI_API_KEY=sk-your-openai-api-key

# Secret key'leri degistirin (rastgele stringler olmali)
SECRET_KEY=rastgele-gizli-anahtar-12345
JWT_SECRET_KEY=baska-bir-rastgele-anahtar-67890

# Email ayarlari (Gmail kullaniyorsaniz - opsiyonel)
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
```

### Adim 7: Veritabanini olusturun

**SQLite kullandigimiz icin hicbir sey yapmaniza gerek yok!**
Veritabani otomatik olarak `backend/apartman.db` dosyasi olarak olusturulacak.

### Adim 8: Tablolari olusturun

Flask-Migrate kullanarak tablolari otomatik olusturun:
```bash
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
```

### Adim 9: Ilk yonetici kullanicisini olusturun

Backend'i calistirmadan once, ilk yonetici kullanicisini manuel olarak olusturmaniz gerekir.

Python shell'i acin:
```bash
python
```

Sonra su komutlari calistirin:
```python
from app import create_app, db
from app.models.user import User
import bcrypt

app = create_app()
with app.app_context():
    # Sifreyi hash'le
    hashed_password = bcrypt.hashpw('admin123'.encode('utf-8'), bcrypt.gensalt())

    # Yonetici olustur
    admin = User(
        email='admin@apartman.com',
        password_hash=hashed_password.decode('utf-8'),
        full_name='Yonetici',
        role='manager',
        is_active=True
    )

    db.session.add(admin)
    db.session.commit()
    print("Yonetici olusturuldu!")
    exit()
```

### Adim 10: Backend'i calistirin
```bash
python run.py
```

Backend simdi `http://localhost:5000` adresinde calisiyor olmali.

Test etmek icin:
```bash
curl http://localhost:5000/api/v1/auth/login -X POST -H "Content-Type: application/json" -d '{"email":"admin@apartman.com","password":"admin123"}'
```

---

## 2. Frontend Kurulumu (Web)

### Adim 1: Frontend klasorune gidin
```bash
cd ../frontend
```

### Adim 2: API URL'ini ayarlayin

`frontend/shared/js/api.js` dosyasini acin ve backend URL'inizi dogrulayin:

```javascript
const API_BASE_URL = 'http://localhost:5000/api/v1';
```

### Adim 3: Web sayfalarini acin

**Yontem 1: Dogrudan tarayicida acin**
- `frontend/shared/index.html` dosyasini tarayicinizda acin

**Yontem 2: VS Code Live Server kullanin**
1. VS Code'da Live Server extension'ini yukleyin
2. `frontend/shared/index.html` dosyasina sag tiklayin
3. "Open with Live Server" secin
4. `http://127.0.0.1:5500/frontend/shared/index.html` adresinde acilacak

**Yontem 3: Python HTTP Server kullanin**
```bash
cd frontend
python -m http.server 8000
```
Sonra tarayicinizda `http://localhost:8000/shared/index.html` adresine gidin.

### Adim 4: Giris yapin

**Yonetici girisi:**
- Email: `admin@apartman.com`
- Sifre: `admin123`

---

## 3. Mobile Kurulumu (Flutter)

### Adim 1: Flutter SDK'yi yukleyin

Flutter'i yuklemediyseniz: https://docs.flutter.dev/get-started/install

Flutter'i kontrol edin:
```bash
flutter doctor
```

### Adim 2: Mobile klasorune gidin
```bash
cd ../mobile
```

### Adim 3: Dependencies'leri yukleyin
```bash
flutter pub get
```

### Adim 4: API URL'ini ayarlayin

`mobile/lib/config/app_config.dart` dosyasini olusturun ve duzenleyin:

```dart
class AppConfig {
  // Gercek cihazda test ederken bilgisayarinizin IP adresini kullanin
  static const String apiBaseUrl = 'http://localhost:5000/api/v1';

  // Ornek: static const String apiBaseUrl = 'http://192.168.1.100:5000/api/v1';
}
```

**NOT:** Android emulator'de `localhost` yerine `10.0.2.2` kullanin:
```dart
static const String apiBaseUrl = 'http://10.0.2.2:5000/api/v1';
```

### Adim 5: Uygulamayi calistirin

**Android Emulator:**
```bash
flutter run
```

**iOS Simulator (sadece macOS):**
```bash
flutter run -d ios
```

**Fiziksel cihaz:**
1. USB debugging'i acin (Android) veya Developer Mode'u acin (iOS)
2. Cihazi bilgisayara baglayın
3. `flutter devices` ile cihazi kontrol edin
4. `flutter run` komutunu calistirin

---

## 4. SENIN YAPMAN GEREKENLER

### A) SQLite Veritabani (Otomatik!)

**Hicbir sey yapmaniza gerek yok!** SQLite veritabani otomatik olusturulur.

Veritabani dosyasi: `backend/apartman.db`

---

### B) OpenAI API Key Al

1. https://platform.openai.com adresine git
2. API Keys bolumunden yeni bir key olustur
3. Key'i kopyala ve `.env` dosyasina yaz:
```env
OPENAI_API_KEY=sk-your-key-here
```

---

### C) Email Ayarlarini Yap (Opsiyonel - Gmail kullaniyorsan)

1. Gmail hesabina gir
2. "App Passwords" olustur:
   - Google Account → Security → 2-Step Verification → App Passwords
3. "Mail" ve "Other" secip bir isim ver
4. Oluşturulan 16 karakterlik sifreyi kopyala
5. `.env` dosyasina yaz:
```env
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=abcd-efgh-ijkl-mnop
```

---

### D) Secret Key'leri Olustur

Guvenli rastgele string'ler olustur:

**Python ile:**
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Sonucu `.env` dosyasina yaz:
```env
SECRET_KEY=generated-secret-key-here
JWT_SECRET_KEY=another-generated-key-here
```

---

## 5. Test Etme

### Backend Test
```bash
# Backend klasorundeyken
curl http://localhost:5000/api/v1/auth/login -X POST \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@apartman.com","password":"admin123"}'
```

Basarili olursa JSON response alacaksin (token ile).

### Frontend Test
1. Tarayicida frontend'i ac
2. Yonetici olarak giris yap
3. Dashboard'u gor

### Mobile Test
1. `flutter run` komutunu calistir
2. Uygulamayi ac
3. Giris yap ve test et

---

## 6. Yaygin Sorunlar ve Cozumleri

### "Connection refused" hatasi
- Backend calisiyor mu kontrol et: `curl http://localhost:5000`
- Firewall backend portunu engelliyor olabilir

### SQLite permission hatasi
- `backend` klasorune yazma izni var mi kontrol et
- Linux/macOS'ta: `chmod 755 backend/`

### CORS hatasi
- Backend'in `.env` dosyasinda `CORS_ORIGINS` ayarini kontrol et
- Frontend URL'ini buraya ekle

### OpenAI API hatasi
- API key dogru mu kontrol et
- Hesabinda bakiye var mi kontrol et (https://platform.openai.com/usage)

### Email gonderilmiyor
- Gmail App Password olusturdun mu?
- 2-Step Verification aktif mi?
- SMTP ayarlari dogru mu?

---

## 7. Production'a Hazirlik

Production'a almadan once:

1. **Debug mode'u kapat:**
```env
FLASK_ENV=production
DEBUG=False
```

2. **Secret key'leri degistir:** Guclu, rastgele string'ler kullan

3. **HTTPS kullan:** SSL sertifikasi ekle

4. **Database backup:** Duzenli yedekleme sistemi kur (SQLite dosyasini kopyala)

5. **Rate limiting:** API isteklerini sinirla (zaten var)

6. **Logging:** Hata loglarini kaydet ve izle

7. **SQLite yerine PostgreSQL kullan:** Production icin daha iyi (opsiyonel)

---

## 8. Sonraki Adimlar

Kurulumu tamamladiktan sonra:

1. **Ilk yonetici sifresini degistir**
2. **Daire kayitlari ekle** (yonetici panelinden)
3. **Sakin kayitlari olustur** (yonetici panelinden)
4. **Test duyurulari yayinla**
5. **Test faturasi yukle** (AI analizini test et)
6. **Anomali tespitini test et**

---

## Yardim ve Destek

Sorun yasarsan:
- `docs/API.md` - API dokumantasyonu
- `docs/DATABASE_SCHEMA.md` - Veritabani semasi
- `docs/FEATURES.md` - Ozellikler listesi

---

## SQLite'dan MySQL/PostgreSQL'e Gecis

Ileride production icin MySQL veya PostgreSQL kullanmak istersen:

1. `.env` dosyasinda `DATABASE_URL`'i degistir:
```env
# PostgreSQL
DATABASE_URL=postgresql://user:password@host:5432/apartman_yonetim

# MySQL
DATABASE_URL=mysql+pymysql://user:password@host:3306/apartman_yonetim
```

2. Gerekli driver'i yukle:
```bash
# PostgreSQL icin
pip install psycopg2-binary

# MySQL icin
pip install PyMySQL
```

3. Migration'lari yeniden calistir:
```bash
flask db upgrade
```

---

**ONEMLI:** Ilk kurulumda mutlaka test verileri ile dene. Gercek verileri eklemeden once tum ozelliklerin calistiginden emin ol!
