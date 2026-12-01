import os
import base64
import pytesseract
from PIL import Image
from openai import OpenAI

def extract_text_from_image(image_path):
    """
    Kabul edilen bir resim dosyasından (fatura) OCR ile metin çıkartır.
    """
    try:
        text = pytesseract.image_to_string(Image.open(image_path), lang='tur+eng')
        return text
    except Exception as e:
        print(f"OCR Error: {e}")
        return ""

def analyze_invoice_with_vision(image_path, previous_invoices=[]):
    """
    OpenAI Vision API kullanarak fatura görselini analiz eder ve bilgileri çıkartır.
    Ayrıca önceki faturalara göre anomali tespiti yapar.

    Args:
        image_path: Fatura görselinin dosya yolu
        previous_invoices: Önceki faturaların listesi [{'title': '...', 'amount': 1500, 'date': '...'}]

    Returns:
        dict: {
            'title': 'Elektrik Faturası',
            'amount': 1234.56,
            'date': 'Mart 2025',
            'analysis': 'AI analiz metni',
            'anomaly_detected': True/False,
            'anomaly_message': 'Anomali mesajı'
        }
    """
    api_key = os.environ.get("OPENAI_API_KEY")

    if not api_key or api_key == "sk-..._openai_api_anahtariniz_...":
        # API key yoksa simüle et
        return {
            'title': 'Simüle Edilmiş Fatura',
            'amount': 1500.0,
            'date': 'Mart 2025',
            'analysis': 'OpenAI API anahtarı bulunamadığı için simülasyon modu aktif.',
            'anomaly_detected': False,
            'anomaly_message': ''
        }

    try:
        # Görseli base64'e çevir
        with open(image_path, "rb") as image_file:
            base64_image = base64.b64encode(image_file.read()).decode('utf-8')

        client = OpenAI(api_key=api_key)

        # Önceki faturaları formatlayalım
        previous_context = ""
        if previous_invoices:
            previous_context = "\n\nÖnceki Faturalar (Anomali Tespiti İçin):\n"
            for inv in previous_invoices[-6:]:  # Son 6 ay
                previous_context += f"- {inv.get('title', 'Bilinmiyor')}: {inv.get('amount', 0)} TL ({inv.get('date', 'Bilinmiyor')})\n"

        prompt = f"""Bu bir apartman/site yönetimi faturasıdır. Lütfen faturayı analiz et ve aşağıdaki bilgileri JSON formatında çıkart:

1. **title**: Fatura türü (örn: "Elektrik Faturası", "Su Faturası", "Doğalgaz Faturası", "Temizlik Ücreti" vb.)
2. **amount**: Toplam tutar (sadece sayı, TL olmadan, örn: 1234.56)
3. **date**: Fatura dönemi veya tarihi (örn: "Mart 2025" veya "15.03.2025")
4. **analysis**: Fatura hakkında kısa analiz (1-2 cümle)
{previous_context}

**ÖNEMLİ - ANOMALİ TESPİTİ:**
Eğer önceki faturalar varsa, bu faturanın tutarını önceki faturalarla karşılaştır:
- Eğer tutar önceki faturalara göre %40 veya daha fazla ARTMIŞ veya AZALMIŞ ise:
  - anomaly_detected: true
  - anomaly_message: "ANOMALİ TESPİT EDİLDİ: Bu fatura önceki aylara göre %X artış/azalış gösteriyor. Detaylı kontrol önerilir."
- Eğer normal aralıktaysa:
  - anomaly_detected: false
  - anomaly_message: ""

Sadece JSON formatında yanıt ver, başka açıklama ekleme:
{{
  "title": "...",
  "amount": 0.0,
  "date": "...",
  "analysis": "...",
  "anomaly_detected": true/false,
  "anomaly_message": "..."
}}"""

        response = client.chat.completions.create(
            model="gpt-4o",  # Vision için gpt-4o kullanıyoruz
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{base64_image}"
                            }
                        }
                    ]
                }
            ],
            max_tokens=500
        )

        # JSON yanıtını parse et
        import json
        result_text = response.choices[0].message.content.strip()

        # Debug için yanıtı yazdır
        print(f"OpenAI Raw Response: {result_text}")

        # JSON'u temizle (bazen ```json ... ``` formatında geliyor)
        if result_text.startswith("```json"):
            result_text = result_text.replace("```json", "").replace("```", "").strip()
        elif result_text.startswith("```"):
            result_text = result_text.replace("```", "").strip()

        result = json.loads(result_text)

        # Değerlerin doğru tipte olduğundan emin ol
        result['amount'] = float(result.get('amount', 0.0)) if result.get('amount') not in [None, "", "..."] else 0.0
        result['title'] = str(result.get('title', 'Bilinmeyen Fatura'))
        result['date'] = str(result.get('date', 'Bilinmiyor'))
        result['analysis'] = str(result.get('analysis', ''))
        result['anomaly_detected'] = bool(result.get('anomaly_detected', False))
        result['anomaly_message'] = str(result.get('anomaly_message', ''))

        print(f"Parsed Result: {result}")

        return result

    except Exception as e:
        print(f"OpenAI Vision Error: {e}")
        import traceback
        traceback.print_exc()
        return {
            'title': 'Analiz Hatası',
            'amount': 0.0,
            'date': 'Bilinmiyor',
            'analysis': f'Fatura analiz edilirken hata oluştu: {str(e)}',
            'anomaly_detected': False,
            'anomaly_message': ''
        }

def analyze_invoice_text(text, amount, title, date):
    """
    OCR ile okunan metni ve fatura bilgilerini OpenAI API'sine gönderip analiz alır.
    (Eski fonksiyon - geriye dönük uyumluluk için korundu)
    """
    client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

    if not os.environ.get("OPENAI_API_KEY"):
        return f"Yapay Zeka Analizi (Simüle): Bu ayki {title} tutarı ({amount} TL) için detaylı analiz API anahtarı olmadığı için yapılamadı. Gözlemlerinize göre geçmiş aylara oranla normal seviyelerde görünmektedir."

    prompt = f"""
Aşağıda bir apartman/site yönetimine ait faturanın OCR çıktısı ve temel bilgileri yer almaktadır:
Fatura Türü: {title}
Tarih/Ay: {date}
Belirtilen Tutar: {amount} TL

OCR Metni:
{text}

Lütfen bu faturayı bir apartman yöneticisi gözüyle analiz et. Tutarı değerlendir (çok mu yüksek, normal mi?), OCR metninde dikkat çeken bir anormallik (örn. gecikme cezası, ek vergi) varsa belirt ve kısa, öz bir yönetici özeti sun.
"""

    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "Sen deneyimli ve dikkatli bir akıllı apartman yöneticisi asistanısın. Faturaları analiz edip anormallikleri tespit edersin."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=300
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"OpenAI Error: {e}")
        return f"Yapay Zeka Analizi: Bu ayki {title} tutarı ({amount} TL) kaydedildi. OpenAI bağlantısında bir sorun oluştu (API anahtarı eksik veya geçersiz olabilir)."
