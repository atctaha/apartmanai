# API Dokümantasyonu - Apartman Yönetim Sistemi

**Base URL**: `http://localhost:5000/api/v1`

**Authentication**: JWT Bearer Token (Header: `Authorization: Bearer <token>`)

---

## 0çindekiler
1. [Authentication](#1-authentication)
2. [Manager Endpoints](#2-manager-endpoints)
3. [Resident Endpoints](#3-resident-endpoints)
4. [Announcements](#4-announcements)
5. [Complaints](#5-complaints)
6. [Payments](#6-payments)
7. [Expenses & AI](#7-expenses--ai)

---

## 1. Authentication

### POST /auth/login
Kullan1c1 giri_i (Manager veya Resident)

**Request:**
```json
{
  "email": "yonetici@apartman.com",
  "password": "sifre123"
}
```

**Response (200):**
```json
{
  "success": true,
  "data": {
    "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "user": {
      "id": 1,
      "email": "yonetici@apartman.com",
      "full_name": "Ahmet Y1lmaz",
      "role": "manager",
      "apartment_id": null
    }
  }
}
```

**Error (401):**
```json
{
  "success": false,
  "error": "Email veya _ifre hatal1"
}
```

---

### POST /auth/logout
Kullan1c1 ç1k1_1 (Token'1 geçersiz k1l)

**Headers:** `Authorization: Bearer <token>`

**Response (200):**
```json
{
  "success": true,
  "message": "Ba_ar1yla ç1k1_ yap1ld1"
}
```

---

### GET /auth/me
Mevcut kullan1c1 bilgilerini getir

**Headers:** `Authorization: Bearer <token>`

**Response (200):**
```json
{
  "success": true,
  "data": {
    "id": 2,
    "email": "sakin@apartman.com",
    "full_name": "Ay_e Demir",
    "phone": "05551234567",
    "role": "resident",
    "apartment_id": 5,
    "apartment": {
      "id": 5,
      "apartment_number": "A-101",
      "floor": 1,
      "block": "A"
    },
    "is_active": true
  }
}
```

---

## 2. Manager Endpoints

**Tüm manager endpoint'leri yönetici yetkisi gerektirir**

### POST /manager/residents
Yeni sakin ekle

**Headers:** `Authorization: Bearer <manager_token>`

**Request:**
```json
{
  "email": "yenisakin@email.com",
  "password": "gecici123",
  "full_name": "Mehmet Kaya",
  "phone": "05559876543",
  "apartment_id": 3
}
```

**Response (201):**
```json
{
  "success": true,
  "data": {
    "id": 10,
    "email": "yenisakin@email.com",
    "full_name": "Mehmet Kaya",
    "role": "resident",
    "apartment_id": 3,
    "is_active": true,
    "created_at": "2024-03-17T10:30:00Z"
  },
  "message": "Sakin ba_ar1yla eklendi. Giri_ bilgileri email'e gönderildi."
}
```

---

### GET /manager/residents
Tüm sakinleri listele

**Headers:** `Authorization: Bearer <manager_token>`

**Query Params:**
- `page` (optional): Sayfa numaras1 (default: 1)
- `limit` (optional): Sayfa ba_1na kay1t (default: 20)
- `apartment_id` (optional): Daire filtresi
- `is_active` (optional): Aktiflik durumu (true/false)

**Response (200):**
```json
{
  "success": true,
  "data": {
    "residents": [
      {
        "id": 2,
        "email": "sakin1@email.com",
        "full_name": "Ay_e Demir",
        "phone": "05551234567",
        "apartment": {
          "id": 5,
          "apartment_number": "A-101",
          "floor": 1
        },
        "is_active": true,
        "created_at": "2024-01-15T08:00:00Z"
      }
    ],
    "pagination": {
      "current_page": 1,
      "total_pages": 3,
      "total_count": 45,
      "limit": 20
    }
  }
}
```

---

### PUT /manager/residents/:id
Sakin bilgilerini güncelle

**Headers:** `Authorization: Bearer <manager_token>`

**Request:**
```json
{
  "full_name": "Ay_e Y1lmaz",
  "phone": "05559999999",
  "apartment_id": 7,
  "is_active": true
}
```

**Response (200):**
```json
{
  "success": true,
  "data": {
    "id": 2,
    "email": "sakin1@email.com",
    "full_name": "Ay_e Y1lmaz",
    "phone": "05559999999",
    "apartment_id": 7,
    "is_active": true,
    "updated_at": "2024-03-17T11:00:00Z"
  }
}
```

---

### DELETE /manager/residents/:id
Sakini sil

**Headers:** `Authorization: Bearer <manager_token>`

**Response (200):**
```json
{
  "success": true,
  "message": "Sakin ba_ar1yla silindi"
}
```

---

### POST /manager/apartments
Yeni daire ekle

**Headers:** `Authorization: Bearer <manager_token>`

**Request:**
```json
{
  "apartment_number": "B-205",
  "floor": 2,
  "block": "B",
  "size_m2": 120.5
}
```

**Response (201):**
```json
{
  "success": true,
  "data": {
    "id": 15,
    "apartment_number": "B-205",
    "floor": 2,
    "block": "B",
    "size_m2": 120.5,
    "is_occupied": false,
    "created_at": "2024-03-17T12:00:00Z"
  }
}
```

---

### GET /manager/apartments
Tüm daireleri listele

**Headers:** `Authorization: Bearer <manager_token>`

**Response (200):**
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "apartment_number": "A-101",
      "floor": 1,
      "block": "A",
      "size_m2": 100.0,
      "is_occupied": true,
      "resident": {
        "id": 2,
        "full_name": "Ay_e Demir"
      }
    }
  ]
}
```

---

### GET /manager/dashboard/stats
Yönetici dashboard istatistikleri

**Headers:** `Authorization: Bearer <manager_token>`

**Response (200):**
```json
{
  "success": true,
  "data": {
    "total_apartments": 50,
    "occupied_apartments": 42,
    "total_residents": 45,
    "active_residents": 43,
    "pending_complaints": 8,
    "pending_payments": 12,
    "total_monthly_revenue": 85000.00,
    "total_monthly_expenses": 32500.50,
    "recent_anomalies": 3
  }
}
```

---

## 3. Resident Endpoints

**Sakin yetkisi gerektirir**

### GET /resident/profile
Kendi profil bilgilerini görüntüle

**Headers:** `Authorization: Bearer <resident_token>`

**Response (200):**
```json
{
  "success": true,
  "data": {
    "id": 2,
    "email": "sakin@email.com",
    "full_name": "Ay_e Demir",
    "phone": "05551234567",
    "apartment": {
      "id": 5,
      "apartment_number": "A-101",
      "floor": 1,
      "block": "A",
      "size_m2": 100.0
    },
    "outstanding_payments": [
      {
        "id": 45,
        "amount": 2000.00,
        "payment_month": "2024-03-01",
        "status": "pending"
      }
    ]
  }
}
```

---

### PUT /resident/profile
Kendi profil bilgilerini güncelle (sadece telefon)

**Headers:** `Authorization: Bearer <resident_token>`

**Request:**
```json
{
  "phone": "05559876543"
}
```

**Response (200):**
```json
{
  "success": true,
  "data": {
    "id": 2,
    "phone": "05559876543",
    "updated_at": "2024-03-17T13:00:00Z"
  }
}
```

---

## 4. Announcements

### POST /announcements
Duyuru olu_tur (sadece manager)

**Headers:** `Authorization: Bearer <manager_token>`

**Request:**
```json
{
  "title": "Bak1m Çal1_mas1",
  "content": "Yar1n saat 10:00-12:00 aras1 su kesintisi olacakt1r.",
  "priority": "high"
}
```

**Response (201):**
```json
{
  "success": true,
  "data": {
    "id": 25,
    "title": "Bak1m Çal1_mas1",
    "content": "Yar1n saat 10:00-12:00 aras1 su kesintisi olacakt1r.",
    "priority": "high",
    "is_active": true,
    "created_by": 1,
    "created_at": "2024-03-17T14:00:00Z"
  }
}
```

---

### GET /announcements
Duyurular1 listele (tüm kullan1c1lar)

**Headers:** `Authorization: Bearer <token>`

**Query Params:**
- `page` (optional): Sayfa numaras1
- `limit` (optional): Sayfa ba_1na kay1t
- `priority` (optional): Öncelik filtresi (low, medium, high, urgent)

**Response (200):**
```json
{
  "success": true,
  "data": {
    "announcements": [
      {
        "id": 25,
        "title": "Bak1m Çal1_mas1",
        "content": "Yar1n saat 10:00-12:00 aras1 su kesintisi olacakt1r.",
        "priority": "high",
        "is_active": true,
        "created_by": {
          "id": 1,
          "full_name": "Yönetici"
        },
        "created_at": "2024-03-17T14:00:00Z"
      }
    ],
    "pagination": {
      "current_page": 1,
      "total_pages": 2,
      "total_count": 15
    }
  }
}
```

---

### GET /announcements/:id
Tek duyuru detay1

**Headers:** `Authorization: Bearer <token>`

**Response (200):**
```json
{
  "success": true,
  "data": {
    "id": 25,
    "title": "Bak1m Çal1_mas1",
    "content": "Yar1n saat 10:00-12:00 aras1 su kesintisi olacakt1r.",
    "priority": "high",
    "is_active": true,
    "created_by": {
      "id": 1,
      "full_name": "Yönetici"
    },
    "created_at": "2024-03-17T14:00:00Z",
    "updated_at": "2024-03-17T14:00:00Z"
  }
}
```

---

### PUT /announcements/:id
Duyuru güncelle (sadece manager)

**Headers:** `Authorization: Bearer <manager_token>`

**Request:**
```json
{
  "title": "Bak1m Çal1_mas1 - GÜNCELLEND0",
  "content": "Bak1m saati 14:00-16:00 olarak dei_tirildi.",
  "priority": "urgent",
  "is_active": true
}
```

**Response (200):**
```json
{
  "success": true,
  "data": {
    "id": 25,
    "title": "Bak1m Çal1_mas1 - GÜNCELLEND0",
    "content": "Bak1m saati 14:00-16:00 olarak dei_tirildi.",
    "priority": "urgent",
    "is_active": true,
    "updated_at": "2024-03-17T15:00:00Z"
  }
}
```

---

### DELETE /announcements/:id
Duyuru sil (sadece manager)

**Headers:** `Authorization: Bearer <manager_token>`

**Response (200):**
```json
{
  "success": true,
  "message": "Duyuru silindi"
}
```

---

## 5. Complaints

### POST /complaints
^ikayet/talep olu_tur (sadece resident)

**Headers:** `Authorization: Bearer <resident_token>`

**Request:**
```json
{
  "title": "Asansör ar1zal1",
  "description": "3 gündür asansör çal1_m1yor, acilen bak1m gerekiyor.",
  "category": "maintenance",
  "priority": "high"
}
```

**Response (201):**
```json
{
  "success": true,
  "data": {
    "id": 50,
    "user_id": 2,
    "title": "Asansör ar1zal1",
    "description": "3 gündür asansör çal1_m1yor, acilen bak1m gerekiyor.",
    "category": "maintenance",
    "status": "pending",
    "priority": "high",
    "created_at": "2024-03-17T16:00:00Z"
  }
}
```

---

### GET /complaints
^ikayetleri listele

**Headers:** `Authorization: Bearer <token>`

**Query Params:**
- `page`, `limit`: Pagination
- `status`: Durum filtresi (pending, in_progress, resolved, rejected)
- `category`: Kategori filtresi

**Manager için:** Tüm _ikayetler
**Resident için:** Sadece kendi _ikayetleri

**Response (200):**
```json
{
  "success": true,
  "data": {
    "complaints": [
      {
        "id": 50,
        "title": "Asansör ar1zal1",
        "description": "3 gündür asansör çal1_m1yor...",
        "category": "maintenance",
        "status": "pending",
        "priority": "high",
        "user": {
          "id": 2,
          "full_name": "Ay_e Demir",
          "apartment_number": "A-101"
        },
        "response_count": 0,
        "created_at": "2024-03-17T16:00:00Z"
      }
    ],
    "pagination": {
      "current_page": 1,
      "total_pages": 3,
      "total_count": 42
    }
  }
}
```

---

### GET /complaints/:id
^ikayet detay1 ve tüm cevaplar1

**Headers:** `Authorization: Bearer <token>`

**Response (200):**
```json
{
  "success": true,
  "data": {
    "id": 50,
    "title": "Asansör ar1zal1",
    "description": "3 gündür asansör çal1_m1yor...",
    "category": "maintenance",
    "status": "in_progress",
    "priority": "high",
    "user": {
      "id": 2,
      "full_name": "Ay_e Demir",
      "apartment_number": "A-101"
    },
    "responses": [
      {
        "id": 10,
        "response": "Asansör tamircisi yar1n gelecek, sorunu çözecek.",
        "responder": {
          "id": 1,
          "full_name": "Yönetici"
        },
        "created_at": "2024-03-17T17:00:00Z"
      }
    ],
    "created_at": "2024-03-17T16:00:00Z",
    "updated_at": "2024-03-17T17:00:00Z"
  }
}
```

---

### POST /complaints/:id/responses
^ikayete cevap ekle (sadece manager)

**Headers:** `Authorization: Bearer <manager_token>`

**Request:**
```json
{
  "response": "Asansör tamircisi yar1n gelecek, sorunu çözecek.",
  "status": "in_progress"
}
```

**Response (201):**
```json
{
  "success": true,
  "data": {
    "id": 10,
    "complaint_id": 50,
    "response": "Asansör tamircisi yar1n gelecek, sorunu çözecek.",
    "responder_id": 1,
    "created_at": "2024-03-17T17:00:00Z"
  },
  "message": "Cevap eklendi ve durum güncellendi"
}
```

---

### PUT /complaints/:id/status
^ikayet durumunu güncelle (sadece manager)

**Headers:** `Authorization: Bearer <manager_token>`

**Request:**
```json
{
  "status": "resolved"
}
```

**Response (200):**
```json
{
  "success": true,
  "data": {
    "id": 50,
    "status": "resolved",
    "resolved_at": "2024-03-18T10:00:00Z",
    "updated_at": "2024-03-18T10:00:00Z"
  }
}
```

---

## 6. Payments

### GET /payments
Ödemeleri listele

**Headers:** `Authorization: Bearer <token>`

**Manager için:** Tüm ödemeler
**Resident için:** Sadece kendi ödemeleri

**Query Params:**
- `page`, `limit`: Pagination
- `status`: Durum filtresi (pending, paid, overdue)
- `payment_month`: Ay filtresi (YYYY-MM-DD)
- `apartment_id`: Daire filtresi (manager için)

**Response (200):**
```json
{
  "success": true,
  "data": {
    "payments": [
      {
        "id": 100,
        "user": {
          "id": 2,
          "full_name": "Ay_e Demir"
        },
        "apartment": {
          "id": 5,
          "apartment_number": "A-101"
        },
        "amount": 2000.00,
        "payment_month": "2024-03-01",
        "payment_type": "monthly_fee",
        "status": "pending",
        "created_at": "2024-03-01T00:00:00Z"
      }
    ],
    "pagination": {
      "current_page": 1,
      "total_pages": 5,
      "total_count": 100
    }
  }
}
```

---

### POST /payments
Ödeme olu_tur (simülasyon - resident)

**Headers:** `Authorization: Bearer <resident_token>`

**Request:**
```json
{
  "payment_id": 100,
  "payment_method": "credit_card"
}
```

**Response (200):**
```json
{
  "success": true,
  "data": {
    "id": 100,
    "amount": 2000.00,
    "payment_month": "2024-03-01",
    "status": "paid",
    "payment_method": "credit_card",
    "transaction_id": "TRX-20240317-ABC123",
    "paid_at": "2024-03-17T18:00:00Z"
  },
  "message": "Ödeme ba_ar1yla gerçekle_tirildi (simülasyon)"
}
```

---

### GET /payments/my-outstanding
Sakin için bekleyen ödemeler

**Headers:** `Authorization: Bearer <resident_token>`

**Response (200):**
```json
{
  "success": true,
  "data": [
    {
      "id": 100,
      "amount": 2000.00,
      "payment_month": "2024-03-01",
      "payment_type": "monthly_fee",
      "status": "pending",
      "days_overdue": 17
    },
    {
      "id": 95,
      "amount": 2000.00,
      "payment_month": "2024-02-01",
      "payment_type": "monthly_fee",
      "status": "overdue",
      "days_overdue": 47
    }
  ]
}
```

---

## 7. Expenses & AI

### POST /expenses
Fatura yükle ve AI analizi yap (sadece manager)

**Headers:** `Authorization: Bearer <manager_token>`

**Content-Type:** `multipart/form-data`

**Request:**
```
title: "Elektrik Faturas1 - Mart 2024"
description: "Apartman ortak alan elektrik faturas1"
amount: 4500.50
expense_date: 2024-03-15
category: electricity
invoice_file: [FILE]
```

**Response (201):**
```json
{
  "success": true,
  "data": {
    "id": 75,
    "title": "Elektrik Faturas1 - Mart 2024",
    "description": "Apartman ortak alan elektrik faturas1",
    "amount": 4500.50,
    "expense_date": "2024-03-15",
    "category": "electricity",
    "invoice_url": "/uploads/invoices/2024-03-17-abc123.pdf",
    "uploaded_by": 1,
    "ai_analyzed": true,
    "ai_category": "electricity",
    "ai_confidence": 95.5,
    "created_at": "2024-03-17T19:00:00Z"
  },
  "ai_analysis": {
    "detected_category": "electricity",
    "confidence": 95.5,
    "extracted_data": {
      "provider": "BEDA^",
      "period": "Mart 2024",
      "consumption": "3250 kWh"
    },
    "anomaly_detected": true,
    "anomaly": {
      "id": 12,
      "type": "spike",
      "severity": "high",
      "percentage_change": 32.5,
      "description": "Elektrik tüketimi geçen aya göre %32.5 artt1. Normal: 2450 kWh, Bu ay: 3250 kWh"
    }
  },
  "message": "Fatura yüklendi ve AI analizi tamamland1"
}
```

---

### GET /expenses
Giderleri listele

**Headers:** `Authorization: Bearer <token>`

**Query Params:**
- `page`, `limit`: Pagination
- `category`: Kategori filtresi
- `start_date`, `end_date`: Tarih aral11
- `ai_analyzed`: AI analizi durumu

**Response (200):**
```json
{
  "success": true,
  "data": {
    "expenses": [
      {
        "id": 75,
        "title": "Elektrik Faturas1 - Mart 2024",
        "amount": 4500.50,
        "expense_date": "2024-03-15",
        "category": "electricity",
        "ai_analyzed": true,
        "ai_category": "electricity",
        "ai_confidence": 95.5,
        "has_anomaly": true,
        "created_at": "2024-03-17T19:00:00Z"
      }
    ],
    "pagination": {
      "current_page": 1,
      "total_pages": 4,
      "total_count": 68
    },
    "summary": {
      "total_amount": 125000.75,
      "by_category": {
        "electricity": 18500.00,
        "water": 8500.50,
        "gas": 12000.00,
        "cleaning": 15000.00
      }
    }
  }
}
```

---

### GET /expenses/:id
Gider detay1

**Headers:** `Authorization: Bearer <token>`

**Response (200):**
```json
{
  "success": true,
  "data": {
    "id": 75,
    "title": "Elektrik Faturas1 - Mart 2024",
    "description": "Apartman ortak alan elektrik faturas1",
    "amount": 4500.50,
    "expense_date": "2024-03-15",
    "category": "electricity",
    "invoice_url": "/uploads/invoices/2024-03-17-abc123.pdf",
    "uploaded_by": {
      "id": 1,
      "full_name": "Yönetici"
    },
    "ai_analyzed": true,
    "ai_category": "electricity",
    "ai_confidence": 95.5,
    "ai_extracted_data": {
      "provider": "BEDA^",
      "period": "Mart 2024",
      "consumption": "3250 kWh"
    },
    "anomalies": [
      {
        "id": 12,
        "anomaly_type": "spike",
        "description": "Elektrik tüketimi geçen aya göre %32.5 artt1",
        "severity": "high",
        "percentage_change": 32.5,
        "previous_amount": 3400.00,
        "current_amount": 4500.50,
        "is_acknowledged": false,
        "created_at": "2024-03-17T19:00:00Z"
      }
    ],
    "created_at": "2024-03-17T19:00:00Z"
  }
}
```

---

### GET /expenses/analytics/summary
Gider analitii ve özet (manager)

**Headers:** `Authorization: Bearer <manager_token>`

**Query Params:**
- `start_date`, `end_date`: Tarih aral11

**Response (200):**
```json
{
  "success": true,
  "data": {
    "total_expenses": 125000.75,
    "expense_count": 68,
    "by_category": {
      "electricity": {
        "total": 18500.00,
        "count": 12,
        "average": 1541.67
      },
      "water": {
        "total": 8500.50,
        "count": 12,
        "average": 708.38
      }
    },
    "monthly_trend": [
      {
        "month": "2024-01",
        "total": 38500.00
      },
      {
        "month": "2024-02",
        "total": 41200.25
      },
      {
        "month": "2024-03",
        "total": 45300.50
      }
    ],
    "anomaly_summary": {
      "total_anomalies": 8,
      "by_severity": {
        "critical": 1,
        "high": 3,
        "medium": 4
      },
      "unacknowledged": 5
    }
  }
}
```

---

### GET /anomalies
Anomalileri listele

**Headers:** `Authorization: Bearer <manager_token>`

**Query Params:**
- `page`, `limit`: Pagination
- `severity`: Önem derecesi
- `is_acknowledged`: Onaylanma durumu

**Response (200):**
```json
{
  "success": true,
  "data": {
    "anomalies": [
      {
        "id": 12,
        "expense": {
          "id": 75,
          "title": "Elektrik Faturas1 - Mart 2024",
          "category": "electricity",
          "amount": 4500.50
        },
        "anomaly_type": "spike",
        "description": "Elektrik tüketimi geçen aya göre %32.5 artt1",
        "severity": "high",
        "percentage_change": 32.5,
        "previous_amount": 3400.00,
        "current_amount": 4500.50,
        "is_acknowledged": false,
        "created_at": "2024-03-17T19:00:00Z"
      }
    ],
    "pagination": {
      "current_page": 1,
      "total_pages": 2,
      "total_count": 15
    }
  }
}
```

---

### PUT /anomalies/:id/acknowledge
Anomaliyi onaylama (manager)

**Headers:** `Authorization: Bearer <manager_token>`

**Request:**
```json
{
  "note": "0ncelendi, k1_ ay1 olduu için normal"
}
```

**Response (200):**
```json
{
  "success": true,
  "data": {
    "id": 12,
    "is_acknowledged": true,
    "acknowledged_by": 1,
    "acknowledged_at": "2024-03-17T20:00:00Z"
  }
}
```

---

## Error Responses

Tüm error response'lar a_a1daki formatta:

```json
{
  "success": false,
  "error": "Hata mesaj1",
  "code": "ERROR_CODE"
}
```

### HTTP Status Kodlar1:
- **200**: Ba_ar1l1
- **201**: Olu_turuldu
- **400**: Geçersiz istek
- **401**: Yetkisiz (token yok/geçersiz)
- **403**: Yasak (yetki yok)
- **404**: Bulunamad1
- **500**: Sunucu hatas1

---

## Rate Limiting

- Genel: 100 istek/dakika
- Login: 5 istek/dakika
- File Upload: 10 istek/dakika

---

## Notlar

1. **JWT Token Süreleri:**
   - Access Token: 24 saat
   - Refresh Token: 7 gün

2. **File Upload Limits:**
   - Max dosya boyutu: 10MB
   - 0zin verilen formatlar: PDF, JPG, PNG

3. **Pagination:**
   - Default limit: 20
   - Max limit: 100

4. **Date Format:**
   - ISO 8601: `YYYY-MM-DDTHH:mm:ssZ`

5. **AI Processing:**
   - Fatura yüklendiinde asenkron olarak i_lenir
   - 30 saniye içinde tamamlan1r
   - Hata durumunda `ai_analyzed: false` olarak kaydedilir
