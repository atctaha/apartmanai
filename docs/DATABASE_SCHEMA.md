# Veritabani semasi - Apartman Yonetim Sistemi

## Tablolar Genel Bak1_

1. **users** - Kullan1c1lar (Yonetici & Sakinler)
2. **announcements** - Duyurular
3. **complaints** - Sikayetler/Talepler
4. **complaint_responses** - Sikayet Cevaplar1
5. **payments** - Aidat Odemeleri
6. **expenses** - Giderler (Faturalar)
7. **anomalies** - AI Anomali Tespitleri
8. **apartments** - Daireler

---

## 1. users (Kullan1c1lar)

Hem yonetici hem de sakinlerin bilgilerini tutar.

```sql
CREATE TABLE users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    phone VARCHAR(20),
    role ENUM('manager', 'resident') NOT NULL,
    apartment_id INT NULL,  -- Sadece sakinler i�in
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    FOREIGN KEY (apartment_id) REFERENCES apartments(id) ON DELETE SET NULL,
    INDEX idx_email (email),
    INDEX idx_role (role),
    INDEX idx_apartment (apartment_id)
);
```

**Aciklama:**
- `role`: 'manager' (y�netici) veya 'resident' (sakin)
- `apartment_id`: Sakinler i�in hangi daire, y�netici i�in NULL
- `is_active`: Hesap aktif mi (y�netici sakinleri pasif hale getirebilir)

---

## 2. apartments (Daireler)

Apartmandaki tüm daireleri tutar.

```sql
CREATE TABLE apartments (
    id INT PRIMARY KEY AUTO_INCREMENT,
    apartment_number VARCHAR(10) UNIQUE NOT NULL,  -- �rn: "A-101", "3", "Kat2-Daire5"
    floor INT,
    block VARCHAR(10),  -- Blok bilgisi (opsiyonel)
    size_m2 DECIMAL(6,2),  -- Metrekare (aidat hesab1 i�in kullan1labilir)
    is_occupied BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    INDEX idx_apartment_number (apartment_number),
    INDEX idx_floor (floor)
);
```

**A�1klama:**
- Her daire i�in benzersiz numara
- `is_occupied`: Daire dolu mu bo_ mu
- Y�netici daire ekleyebilir ve sakini bu daireye atayabilir

---

## 3. announcements (Duyurular)

Yoneticinin yayinladigi duyurular.

```sql
CREATE TABLE announcements (
    id INT PRIMARY KEY AUTO_INCREMENT,
    title VARCHAR(255) NOT NULL,
    content TEXT NOT NULL,
    created_by INT NOT NULL,  -- Y�netici ID
    priority ENUM('low', 'medium', 'high', 'urgent') DEFAULT 'medium',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_created_by (created_by),
    INDEX idx_priority (priority),
    INDEX idx_created_at (created_at)
);
```

**Ac1klama:**
- Yonetici t�m sakinlere duyuru yay1nlar
- `priority`: Duyurunun �ncelik seviyesi
- `is_active`: Eski duyurular pasif hale getirilebilir

---

## 4. complaints (^ikayetler/Talepler)

Sakinlerin gonderdigi sikayet ve talepler.

```sql
CREATE TABLE complaints (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,  -- ^ikayeti g�nderen sakin
    title VARCHAR(255) NOT NULL,
    description TEXT NOT NULL,
    category ENUM('maintenance', 'noise', 'cleanliness', 'security', 'other') DEFAULT 'other',
    status ENUM('pending', 'in_progress', 'resolved', 'rejected') DEFAULT 'pending',
    priority ENUM('low', 'medium', 'high') DEFAULT 'medium',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    resolved_at TIMESTAMP NULL,

    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_status (status),
    INDEX idx_category (category),
    INDEX idx_created_at (created_at)
);
```

**A�1klama:**
- Her sakin _ikayet/talep g�nderebilir
- `category`: ^ikayet t�r� (bak1m, g�r�lt�, temizlik vb.)
- `status`: ^ikayetin durumu
- Y�netici durumu g�ncelleyebilir

---

## 5. complaint_responses (^ikayet Cevaplar1)

Y�neticinin _ikayetlere verdii cevaplar.

```sql
CREATE TABLE complaint_responses (
    id INT PRIMARY KEY AUTO_INCREMENT,
    complaint_id INT NOT NULL,
    responder_id INT NOT NULL,  -- Yan1t veren y�netici
    response TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (complaint_id) REFERENCES complaints(id) ON DELETE CASCADE,
    FOREIGN KEY (responder_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_complaint_id (complaint_id),
    INDEX idx_created_at (created_at)
);
```

**A�1klama:**
- Bir _ikayete birden fazla cevap verilebilir
- Sakinler t�m cevaplar1 g�rebilir
- Her cevap hangi yonetici taraf1ndan verildigini gosterir

---

## 6. payments (Aidat �demeleri)

Sakinlerin aidat odemeleri (simulasyon).

```sql
CREATE TABLE payments (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,  -- �deme yapan sakin
    apartment_id INT NOT NULL,
    amount DECIMAL(10,2) NOT NULL,
    payment_month DATE NOT NULL,  -- Hangi ay i�in (�rn: 2024-01-01)
    payment_type ENUM('monthly_fee', 'extra_fee', 'repair', 'other') DEFAULT 'monthly_fee',
    status ENUM('pending', 'paid', 'overdue', 'cancelled') DEFAULT 'pending',
    payment_method VARCHAR(50),  -- Sim�lasyon i�in: "credit_card", "bank_transfer" vb.
    transaction_id VARCHAR(100) UNIQUE,  -- Sim�le edilmi_ i_lem ID
    paid_at TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (apartment_id) REFERENCES apartments(id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_apartment_id (apartment_id),
    INDEX idx_payment_month (payment_month),
    INDEX idx_status (status)
);
```

**A�1klama:**
- Her sakin ayl1k aidat1n1 �deyebilir
- `payment_month`: Hangi ay i�in �deme yap1l1yor
- `status`: �deme durumu (bekliyor, �dendi, gecikmi_)
- `transaction_id`: Sim�le edilmi_ benzersiz i_lem numaras1

---

## 7. expenses (Giderler - Faturalar)

Apartman1n giderleri. Y�netici fatura y�kler, AI analiz eder.

```sql
CREATE TABLE expenses (
    id INT PRIMARY KEY AUTO_INCREMENT,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    amount DECIMAL(10,2) NOT NULL,
    expense_date DATE NOT NULL,  -- Gider tarihi
    category ENUM('electricity', 'water', 'gas', 'cleaning', 'security', 'repair', 'other') NOT NULL,
    invoice_url VARCHAR(500),  -- Fatura dosyas1n1n yolu/URL'si
    uploaded_by INT NOT NULL,  -- Y�kleyen y�netici
    ai_analyzed BOOLEAN DEFAULT FALSE,  -- AI taraf1ndan analiz edildi mi
    ai_category VARCHAR(50),  -- AI'1n belirledii kategori
    ai_confidence DECIMAL(5,2),  -- AI'1n g�ven skoru (0-100)
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    FOREIGN KEY (uploaded_by) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_category (category),
    INDEX idx_expense_date (expense_date),
    INDEX idx_uploaded_by (uploaded_by),
    INDEX idx_ai_analyzed (ai_analyzed)
);
```

**A�1klama:**
- Y�netici fatura y�kler
- OpenAI API faturay1 analiz eder (elektrik, su, gaz vb. kategorize eder)
- `ai_analyzed`: AI analizi tamamland1 m1
- `ai_category`: AI'1n otomatik belirledii kategori
- `ai_confidence`: AI'1n ne kadar emin olduu (0-100%)

---

## 8. anomalies (AI Anomali Tespitleri)

AI'1n tespit ettii olaand1_1 durumlar.

```sql
CREATE TABLE anomalies (
    id INT PRIMARY KEY AUTO_INCREMENT,
    expense_id INT NOT NULL,  -- 0lgili gider
    anomaly_type ENUM('spike', 'drop', 'unusual_pattern') NOT NULL,
    description TEXT NOT NULL,  -- AI'1n a�1klamas1
    severity ENUM('low', 'medium', 'high', 'critical') DEFAULT 'medium',
    percentage_change DECIMAL(6,2),  -- Dei_im y�zdesi (�rn: +30.5 veya -15.2)
    previous_amount DECIMAL(10,2),  -- �nceki ay tutar1
    current_amount DECIMAL(10,2),  -- Bu ay tutar1
    is_acknowledged BOOLEAN DEFAULT FALSE,  -- Y�netici g�rd� m�
    acknowledged_by INT NULL,  -- G�r�p onaylayan y�netici
    acknowledged_at TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (expense_id) REFERENCES expenses(id) ON DELETE CASCADE,
    FOREIGN KEY (acknowledged_by) REFERENCES users(id) ON DELETE SET NULL,
    INDEX idx_expense_id (expense_id),
    INDEX idx_severity (severity),
    INDEX idx_is_acknowledged (is_acknowledged),
    INDEX idx_created_at (created_at)
);
```

**A�1klama:**
- AI fatura analizi yaparken anomali tespit ederse buraya kaydeder
- �rnek: "Elektrik faturas1 bu ay %35 artt1"
- `anomaly_type`: Art1_ (spike), d�_�_ (drop) veya olaand1_1 patern
- `severity`: �nem derecesi
- Y�netici bildirimleri g�r�p onaylayabilir

---

## 0li_kiler ve 0_ Kurallar1

### Kullan1c1 Rolleri:
- **Manager (Y�netici)**:
  - Sadece 1 y�netici olabilir (uygulama ba_lang1c1nda olu_turulur)
  - T�m sakinleri y�netir
  - Duyuru yay1nlar
  - ^ikayetlere cevap verir
  - Fatura y�kler ve AI analizlerini g�r�r

- **Resident (Sakin)**:
  - Y�netici taraf1ndan eklenir
  - Bir daireye atan1r
  - Duyurular1 g�r�r
  - ^ikayet/talep g�nderir
  - Aidat �demesi yapar (sim�lasyon)
  - Kendi _ikayetlerini ve cevaplar1n1 g�r�r

### Veri Ak1_1:
1. Y�netici sisteme giri_ yapar (_ifre �nceden tan1ml1)
2. Y�netici daire ekler ve sakin kayd1 olu_turur (email + _ifre verir)
3. Sakin email/_ifre ile giri_ yapar
4. Y�netici duyuru yay1nlar � T�m sakinler g�r�r
5. Sakin _ikayet g�nderir � Y�netici g�r�r ve cevaplar
6. Y�netici fatura y�kler � AI analiz eder � Anomali varsa tespit eder
7. Sakin aidat �demesi yapar (sim�lasyon)

---

## �nemli Notlar

### Indexes:
- S1k sorgulanan kolonlara index eklenmi_tir (email, role, status, dates)
- Foreign key'ler otomatik olarak index olu_turur

### Cascade Rules:
- Kullan1c1 silinirse � ilgili �demeler, _ikayetler de silinir
- Daire silinirse � ili_kili kullan1c1lar1n apartment_id NULL olur
- ^ikayet silinirse � t�m cevaplar1 da silinir

### G�venlik:
- ^ifreler HASH'lenerek saklan1r (bcrypt veya argon2 kullan1lacak)
- Email unique olmal1
- Sensitive datalar i�in HTTPS kullan1lacak

### AI 0_lemleri:
- Fatura y�klendiginde OpenAI Vision API ile g�rsel analiz
- Metin �1karma (OCR) ve kategori belirleme
- Ge�mi_ aylara g�re anomali tespiti (�rn: �%20 �zeri dei_im)
- AI sonu�lar1 `expenses` ve `anomalies` tablolar1na kaydedilir

---

## �rnek Veri 0li_kileri

```
users (id=1, role=manager)
   > announcements (created_by=1)
   > complaint_responses (responder_id=1)
   > expenses (uploaded_by=1)

users (id=2, role=resident, apartment_id=1)
   > complaints (user_id=2)
   > payments (user_id=2, apartment_id=1)

apartments (id=1, number="A-101")
   > users (apartment_id=1)
   > payments (apartment_id=1)

expenses (id=1, category=electricity)
   > anomalies (expense_id=1, type=spike, change=+35%)
```

---

## 0leri Geli_tirmeler (Opsiyonel)

1. **notifications** tablosu - Ger�ek zamanl1 bildirimler
2. **documents** tablosu - Dier d�k�manlar (y�netmelik, toplant1 tutanaklar1)
3. **meetings** tablosu - Apartman toplant1lar1
4. **voting** tablosu - Online oylama sistemi
5. **maintenance_schedule** tablosu - Bak1m planlamas1
6. **parking** tablosu - Otopark y�netimi

---

**Veritaban1 Ad1**: `apartman_yonetim`
**Karakter Seti**: `utf8mb4` (T�rk�e karakter destei i�in)
**Collation**: `utf8mb4_unicode_ci`
