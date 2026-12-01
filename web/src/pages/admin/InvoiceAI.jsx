import { useState } from 'react';
import Sidebar from '../../components/Sidebar';
import { UploadCloud, CheckCircle, BrainCircuit, ScanLine, FileText, AlertCircle } from 'lucide-react';
import axios from 'axios';

const AdminInvoiceAI = () => {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [analyzing, setAnalyzing] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const user = JSON.parse(localStorage.getItem('user') || '{"name":"Yönetici Ahmet"}');

  const handleFileChange = (e) => {
    const selected = e.target.files[0];
    if (selected) {
      setFile(selected);
      // Create a preview URL for images
      if (selected.type.startsWith('image/')) {
        setPreview(URL.createObjectURL(selected));
      } else {
        setPreview(null); // No preview for PDF etc yet
      }
      setResult(null);
      setError(null);
    }
  };

  const handleAnalyze = async () => {
    if(!file) return;
    setAnalyzing(true);
    setError(null);
    setResult(null);

    const formData = new FormData();
    formData.append('file', file);

    try {
      const token = localStorage.getItem('token');
      const res = await axios.post('http://localhost:5001/api/ai/analyze-invoice', formData, {
        headers: {
          Authorization: `Bearer ${token}`,
          'Content-Type': 'multipart/form-data'
        }
      });
      // Response: { "success": true, "message": "...", "invoice": {...}, "ai_result": {...} }
      setResult(res.data);

      // Başarılı analiz mesajı göster
      if (res.data.success) {
        setTimeout(() => {
          alert(res.data.message + '\n\n' +
            'Gider Türü: ' + res.data.ai_result.title + '\n' +
            'Tutar: ₺' + res.data.ai_result.amount + '\n' +
            'Tarih: ' + res.data.ai_result.date +
            (res.data.ai_result.anomaly_detected ? '\n\n⚠️ ' + res.data.ai_result.anomaly_message : '')
          );
        }, 500);
      }
    } catch(err) {
      console.error(err);
      setError(err.response?.data?.error || "Analiz sırasında bir hata oluştu. Lütfen OpenAI API anahtarınızı kontrol edin.");
    } finally {
      setAnalyzing(false);
    }
  };

  return (
    <div className="flex h-screen bg-[var(--color-brand-bg)] w-full">
      <Sidebar role="admin" />
      
      <main className="ml-64 flex-1 overflow-y-auto w-full relative">
        {/* Header */}
        <header className="bg-white border-b border-gray-100 flex justify-between items-center px-10 py-5 sticky top-0 z-10">
          <h2 className="text-2xl font-bold text-gray-800 flex items-center gap-2">
            <BrainCircuit className="text-[var(--color-brand-primary)]" /> AI Fatura Analiz Merkezi
          </h2>
          <div className="flex items-center gap-4">
            <div className="text-right">
              <p className="text-sm font-semibold text-gray-800">{user.name}</p>
              <p className="text-xs text-gray-500">Yeşilyurt Sitesi</p>
            </div>
            <div className="w-10 h-10 rounded-full bg-[var(--color-brand-primary)] text-white flex items-center justify-center font-bold shadow-sm">
              YA
            </div>
          </div>
        </header>

        {/* Content */}
        <div className="p-10 max-w-6xl mx-auto grid grid-cols-1 lg:grid-cols-12 gap-8">
          
          {/* Left Column: Upload */}
          <div className="lg:col-span-5 space-y-6">
            <div className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100 h-full flex flex-col">
              <h3 className="text-lg font-bold text-gray-800 mb-4">Yeni Fatura Yükle</h3>
              <p className="text-sm text-gray-500 mb-6">Analiz etmek istediğiniz asansör, elektrik, su veya doğalgaz faturasının fotoğrafını yükleyin.</p>
              
              {/* Upload Dropzone */}
              <div className="flex-1 border-2 border-dashed border-gray-200 rounded-xl flex flex-col items-center justify-center p-6 text-center hover:bg-gray-50 transition-colors relative cursor-pointer min-h-[250px]">
                <input 
                  type="file" 
                  accept="image/*" 
                  onChange={handleFileChange} 
                  className="absolute inset-0 w-full h-full opacity-0 cursor-pointer z-10" 
                />
                
                {preview ? (
                  <img src={preview} alt="Fatura" className="max-h-full max-w-full rounded-lg object-contain" />
                ) : file ? (
                  <div className="text-gray-800 font-semibold flex flex-col items-center gap-2">
                    <FileText size={40} className="text-[var(--color-brand-primary)]" />
                    <span>{file.name}</span>
                  </div>
                ) : (
                  <>
                    <div className="w-16 h-16 bg-blue-50 text-blue-500 rounded-full flex items-center justify-center mb-4">
                      <UploadCloud size={30} />
                    </div>
                    <p className="font-semibold text-gray-700">Tıklayın veya Sürükleyip Bırakın</p>
                    <p className="text-xs text-gray-400 mt-1">PNG, JPG formatlarında (*.pdf yakında)</p>
                  </>
                )}
              </div>

              {/* Action Button */}
              <button 
                onClick={handleAnalyze}
                disabled={!file || analyzing}
                className={`mt-6 w-full flex justify-center items-center gap-2 py-3.5 rounded-xl font-bold transition-all shadow-md ${
                  !file ? 'bg-gray-100 text-gray-400 cursor-not-allowed' :
                  analyzing ? 'bg-blue-600 animate-pulse text-white' : 'bg-[var(--color-brand-primary)] text-white hover:bg-green-800'
                }`}
              >
                {analyzing ? (
                  <><ScanLine size={18} className="animate-spin" /> YZ Analiz Ediyor...</>
                ) : (
                  <><BrainCircuit size={18} /> Yapay Zeka ile Analiz Et</>
                )}
              </button>
            </div>
          </div>

          {/* Right Column: AI Results */}
          <div className="lg:col-span-7 flex flex-col gap-6">
            
            {error && (
              <div className="bg-red-50 border border-red-200 text-red-700 p-5 rounded-2xl flex gap-4 items-start shadow-sm">
                <AlertCircle className="flex-shrink-0 mt-0.5" />
                <div>
                  <h4 className="font-bold mb-1">Analiz Başarısız</h4>
                  <p className="text-sm">{error}</p>
                </div>
              </div>
            )}

            {!result && !analyzing && !error && (
              <div className="bg-white border text-center border-gray-100 h-full p-10 rounded-2xl shadow-sm flex flex-col items-center justify-center text-gray-400 gap-4 min-h-[400px]">
                 <ScanLine size={48} className="opacity-20" />
                 <p>Sistem faturayı okumaya hazır. Lütfen bir dosya yükleyip "Analiz Et" butonuna tıklayın.</p>
              </div>
            )}

            {analyzing && (
              <div className="bg-white border text-center border-gray-100 h-full p-10 rounded-2xl shadow-sm flex flex-col items-center justify-center min-h-[400px]">
                 <div className="w-16 h-16 border-4 border-gray-100 border-t-[var(--color-brand-primary)] rounded-full animate-spin mb-4"></div>
                 <h3 className="text-xl font-bold text-gray-800 mb-2">Fatura Okunuyor...</h3>
                 <p className="text-sm text-gray-500">OCR Metin Çıkarımı → OpenAI Karşılaştırması yapılıyor.</p>
              </div>
            )}

            {result && (
              <div className="bg-white border border-gray-100 p-8 rounded-2xl shadow-lg flex-1 overflow-hidden space-y-6 animate-in slide-in-from-bottom-4">
                <div className="flex items-center gap-3 text-green-600 border-b border-gray-100 pb-4">
                  <CheckCircle size={28} />
                  <div>
                    <h3 className="font-extrabold text-xl text-gray-900">Analiz Tamamlandı & Sisteme Eklendi!</h3>
                    <p className="text-sm font-medium opacity-80 mt-1">AI faturayı başarıyla analiz etti ve gider olarak kaydetti.</p>
                  </div>
                </div>

                {/* AI Çıkarımları */}
                <div className="grid grid-cols-3 gap-4">
                  <div className="bg-blue-50 p-4 rounded-xl border border-blue-100">
                    <h4 className="text-xs uppercase tracking-wider font-bold text-gray-500 mb-1">Gider Türü</h4>
                    <p className="text-lg font-bold text-gray-900">{result.ai_result?.title || 'Bilinmiyor'}</p>
                  </div>
                  <div className="bg-green-50 p-4 rounded-xl border border-green-100">
                    <h4 className="text-xs uppercase tracking-wider font-bold text-gray-500 mb-1">Tutar</h4>
                    <p className="text-lg font-bold text-gray-900">₺{result.ai_result?.amount || '0'}</p>
                  </div>
                  <div className="bg-purple-50 p-4 rounded-xl border border-purple-100">
                    <h4 className="text-xs uppercase tracking-wider font-bold text-gray-500 mb-1">Dönem/Tarih</h4>
                    <p className="text-lg font-bold text-gray-900">{result.ai_result?.date || 'Bilinmiyor'}</p>
                  </div>
                </div>

                {/* Anomali Uyarısı */}
                {result.ai_result?.anomaly_detected && (
                  <div className="bg-orange-50 border-2 border-orange-200 p-5 rounded-xl flex gap-4 items-start">
                    <AlertCircle className="flex-shrink-0 text-orange-600 mt-0.5" size={24} />
                    <div>
                      <h4 className="font-bold text-orange-900 mb-1">⚠️ Anomali Tespit Edildi!</h4>
                      <p className="text-sm text-orange-800">{result.ai_result.anomaly_message}</p>
                    </div>
                  </div>
                )}

                {/* AI Analizi */}
                <div>
                  <h4 className="text-xs uppercase tracking-wider font-bold text-gray-400 mb-2">AI Analiz Raporu</h4>
                  <div className="bg-blue-50/50 p-5 rounded-xl border border-blue-100 text-gray-800 leading-relaxed text-sm">
                     {result.ai_result?.analysis || result.invoice?.ai_analysis || 'Analiz bilgisi bulunamadı.'}
                  </div>
                </div>
              </div>
            )}

          </div>

        </div>
      </main>
    </div>
  );
};

export default AdminInvoiceAI;
