import { useState, useEffect } from 'react';
import Sidebar from '../../components/Sidebar';
import { QrCode, Plus, X, Trash2, Clock, CheckCircle, XCircle } from 'lucide-react';
import axios from 'axios';
import QRCode from 'react-qr-code';

const VisitorCodes = () => {
  const user = JSON.parse(localStorage.getItem('user') || '{"name":"Ayşe Kaya", "apartment_number":"D.3"}');
  const [codes, setCodes] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [selectedCode, setSelectedCode] = useState(null);

  // Form states
  const [visitorName, setVisitorName] = useState('');
  const [visitorPhone, setVisitorPhone] = useState('');
  const [codeType, setCodeType] = useState('single');
  const [durationMinutes, setDurationMinutes] = useState(30);

  const fetchCodes = async () => {
    try {
      setLoading(true);
      const token = localStorage.getItem('token');
      const res = await axios.get('http://localhost:5001/api/resident/visitor-codes', {
        headers: { Authorization: `Bearer ${token}` }
      });
      setCodes(res.data);
    } catch (err) {
      console.error('Kodlar yüklenirken hata:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchCodes();
  }, []);

  const handleCreateCode = async (e) => {
    e.preventDefault();
    try {
      const token = localStorage.getItem('token');
      const res = await axios.post('http://localhost:5001/api/resident/visitor-codes', {
        visitor_name: visitorName,
        visitor_phone: visitorPhone,
        code_type: codeType,
        duration_minutes: parseInt(durationMinutes)
      }, {
        headers: { Authorization: `Bearer ${token}` }
      });

      // QR kodu göster
      setSelectedCode(res.data.code);

      // Formu temizle
      setVisitorName('');
      setVisitorPhone('');
      setCodeType('single');
      setDurationMinutes(30);

      // Listeyi yenile
      fetchCodes();
    } catch (err) {
      alert(err.response?.data?.message || 'Kod oluşturulurken hata oluştu.');
    }
  };

  const handleDeleteCode = async (codeId) => {
    if (!confirm('Bu kodu iptal etmek istediğinize emin misiniz?')) return;

    try {
      const token = localStorage.getItem('token');
      await axios.delete(`http://localhost:5001/api/resident/visitor-codes/${codeId}`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      fetchCodes();
    } catch (err) {
      alert('Kod silinirken hata oluştu.');
    }
  };

  const getQRCodeURL = (code) => {
    return `${window.location.origin}/verify/${code}`;
  };

  const isCodeValid = (code) => {
    const now = new Date();
    const validUntil = new Date(code.valid_until);
    return code.is_active && now < validUntil && code.current_uses < code.max_uses;
  };

  const getTimeRemaining = (validUntil) => {
    const now = new Date();
    const end = new Date(validUntil);
    const diff = end - now;

    if (diff <= 0) return 'Süresi dolmuş';

    const hours = Math.floor(diff / (1000 * 60 * 60));
    const minutes = Math.floor((diff % (1000 * 60 * 60)) / (1000 * 60));

    if (hours > 0) return `${hours}s ${minutes}dk kaldı`;
    return `${minutes}dk kaldı`;
  };

  return (
    <div className="flex h-screen bg-[var(--color-brand-bg)] w-full">
      <Sidebar role="resident" />

      <main className="ml-64 flex-1 overflow-y-auto w-full">
        {/* Header */}
        <header className="bg-white border-b border-gray-100 flex justify-between items-center px-10 py-5 sticky top-0 z-10">
          <div className="flex items-center gap-3">
            <QrCode className="text-[var(--color-brand-primary)]" size={28} />
            <h2 className="text-2xl font-bold text-gray-800">Misafir Kodları</h2>
          </div>
          <div className="flex items-center gap-4">
            <button
              onClick={() => setShowModal(true)}
              className="flex items-center gap-2 bg-[var(--color-brand-primary)] text-white px-5 py-2.5 rounded-xl hover:bg-green-800 transition-all font-semibold shadow-lg"
            >
              <Plus size={20} /> Yeni Kod Oluştur
            </button>
            <div className="text-right">
              <p className="text-sm font-semibold text-gray-800">{user.name}</p>
              <p className="text-xs text-gray-500">Daire {user.apartment_number}</p>
            </div>
            <div className="w-10 h-10 rounded-full bg-blue-600 text-white flex items-center justify-center font-bold shadow-sm">
              {user.name?.split(' ').map(n=>n[0]).join('') || 'AK'}
            </div>
          </div>
        </header>

        {/* Content */}
        <div className="p-10 max-w-7xl mx-auto">
          {loading ? (
            <div className="text-center py-20 text-gray-500">Yükleniyor...</div>
          ) : codes.length === 0 ? (
            <div className="bg-white rounded-2xl shadow-sm border border-gray-100 p-20 text-center">
              <QrCode size={64} className="mx-auto text-gray-300 mb-4" />
              <h3 className="text-xl font-bold text-gray-800 mb-2">Henüz kod oluşturmadınız</h3>
              <p className="text-gray-500 mb-6">Misafir veya kurye için QR kod oluşturun</p>
              <button
                onClick={() => setShowModal(true)}
                className="bg-[var(--color-brand-primary)] text-white px-6 py-3 rounded-xl hover:bg-green-800 transition-all font-semibold"
              >
                <Plus size={20} className="inline mr-2" /> İlk Kodu Oluştur
              </button>
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {codes.map((code) => {
                const valid = isCodeValid(code);
                return (
                  <div key={code.id} className="bg-white rounded-2xl shadow-sm border border-gray-100 p-6 hover:shadow-md transition-shadow">
                    <div className="flex justify-between items-start mb-4">
                      <div>
                        <h3 className="text-lg font-bold text-gray-800">{code.visitor_name}</h3>
                        {code.visitor_phone && (
                          <p className="text-sm text-gray-500">{code.visitor_phone}</p>
                        )}
                      </div>
                      {valid ? (
                        <CheckCircle className="text-green-600" size={24} />
                      ) : (
                        <XCircle className="text-red-500" size={24} />
                      )}
                    </div>

                    <div className="bg-gray-50 rounded-xl p-3 mb-4 text-center">
                      <p className="text-2xl font-mono font-bold text-gray-800 tracking-wider">{code.code}</p>
                    </div>

                    <div className="space-y-2 mb-4 text-sm">
                      <div className="flex items-center gap-2 text-gray-600">
                        <Clock size={16} />
                        <span>{getTimeRemaining(code.valid_until)}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-gray-500">Tip:</span>
                        <span className="font-semibold text-gray-700">
                          {code.code_type === 'single' ? 'Tek Kullanım' : 'Çoklu Kullanım'}
                        </span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-gray-500">Kullanım:</span>
                        <span className="font-semibold text-gray-700">
                          {code.current_uses} / {code.max_uses}
                        </span>
                      </div>
                    </div>

                    <div className="flex gap-2">
                      <button
                        onClick={() => setSelectedCode(code)}
                        className="flex-1 bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 transition-all font-semibold text-sm"
                      >
                        QR Göster
                      </button>
                      <button
                        onClick={() => handleDeleteCode(code.id)}
                        className="bg-red-50 text-red-600 px-4 py-2 rounded-lg hover:bg-red-100 transition-all"
                      >
                        <Trash2 size={16} />
                      </button>
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </div>
      </main>

      {/* Create Code Modal */}
      {showModal && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-2xl shadow-2xl max-w-md w-full p-8">
            <div className="flex justify-between items-center mb-6">
              <h3 className="text-2xl font-bold text-gray-800">Yeni Misafir Kodu</h3>
              <button onClick={() => setShowModal(false)} className="text-gray-400 hover:text-gray-600">
                <X size={24} />
              </button>
            </div>

            <form onSubmit={handleCreateCode} className="space-y-4">
              <div>
                <label className="block text-sm font-semibold text-gray-700 mb-2">
                  Misafir Adı *
                </label>
                <input
                  type="text"
                  value={visitorName}
                  onChange={(e) => setVisitorName(e.target.value)}
                  required
                  className="w-full px-4 py-3 rounded-lg border border-gray-300 focus:outline-none focus:ring-2 focus:ring-green-500"
                  placeholder="Ahmet Yılmaz"
                />
              </div>

              <div>
                <label className="block text-sm font-semibold text-gray-700 mb-2">
                  Telefon (Opsiyonel)
                </label>
                <input
                  type="tel"
                  value={visitorPhone}
                  onChange={(e) => setVisitorPhone(e.target.value)}
                  className="w-full px-4 py-3 rounded-lg border border-gray-300 focus:outline-none focus:ring-2 focus:ring-green-500"
                  placeholder="0555 123 45 67"
                />
              </div>

              <div>
                <label className="block text-sm font-semibold text-gray-700 mb-2">
                  Kod Tipi
                </label>
                <select
                  value={codeType}
                  onChange={(e) => setCodeType(e.target.value)}
                  className="w-full px-4 py-3 rounded-lg border border-gray-300 focus:outline-none focus:ring-2 focus:ring-green-500"
                >
                  <option value="single">Tek Kullanım</option>
                  <option value="multiple">Çoklu Kullanım</option>
                </select>
              </div>

              <div>
                <label className="block text-sm font-semibold text-gray-700 mb-2">
                  Geçerlilik Süresi
                </label>
                <select
                  value={durationMinutes}
                  onChange={(e) => setDurationMinutes(e.target.value)}
                  className="w-full px-4 py-3 rounded-lg border border-gray-300 focus:outline-none focus:ring-2 focus:ring-green-500"
                >
                  <option value="30">30 Dakika</option>
                  <option value="60">1 Saat</option>
                  <option value="120">2 Saat</option>
                  <option value="240">4 Saat</option>
                  <option value="480">8 Saat</option>
                  <option value="1440">24 Saat</option>
                </select>
              </div>

              <button
                type="submit"
                className="w-full bg-[var(--color-brand-primary)] text-white px-6 py-3 rounded-xl hover:bg-green-800 transition-all font-bold text-lg"
              >
                Kod Oluştur
              </button>
            </form>
          </div>
        </div>
      )}

      {/* QR Code Display Modal */}
      {selectedCode && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-2xl shadow-2xl max-w-md w-full p-8">
            <div className="flex justify-between items-center mb-6">
              <h3 className="text-2xl font-bold text-gray-800">QR Kod</h3>
              <button onClick={() => setSelectedCode(null)} className="text-gray-400 hover:text-gray-600">
                <X size={24} />
              </button>
            </div>

            <div className="text-center space-y-6">
              <div>
                <p className="text-gray-600 mb-1">Misafir</p>
                <p className="text-xl font-bold text-gray-800">{selectedCode.visitor_name}</p>
              </div>

              <div className="bg-white p-6 rounded-2xl border-2 border-gray-200">
                <QRCode
                  value={getQRCodeURL(selectedCode.code)}
                  size={256}
                  className="mx-auto"
                />
              </div>

              <div className="bg-gray-50 rounded-xl p-4">
                <p className="text-sm text-gray-500 mb-1">Kod</p>
                <p className="text-3xl font-mono font-bold text-gray-800 tracking-wider">{selectedCode.code}</p>
              </div>

              <div className="text-sm text-gray-600 space-y-1">
                <p><strong>Daire:</strong> {selectedCode.apartment_number}</p>
                <p><strong>Geçerlilik:</strong> {getTimeRemaining(selectedCode.valid_until)}</p>
                <p><strong>Tip:</strong> {selectedCode.code_type === 'single' ? 'Tek Kullanım' : 'Çoklu Kullanım'}</p>
              </div>

              <div className="pt-4 border-t border-gray-200">
                <p className="text-xs text-gray-500">
                  Bu QR kodu telefonla okutarak veya kod numarasını girerek doğrulayabilirsiniz.
                </p>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default VisitorCodes;
