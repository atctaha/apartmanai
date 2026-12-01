import { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import { CheckCircle, XCircle, Clock, User, Phone, Home, QrCode } from 'lucide-react';
import axios from 'axios';

const VerifyCode = () => {
  const { code } = useParams();
  const [verificationData, setVerificationData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [isValid, setIsValid] = useState(false);

  useEffect(() => {
    const verifyCode = async () => {
      try {
        setLoading(true);
        const res = await axios.get(`http://localhost:5001/api/auth/verify/${code}`);
        setVerificationData(res.data);
        setIsValid(res.data.valid);
      } catch (err) {
        setVerificationData(err.response?.data || { valid: false, message: 'Kod doğrulanamadı' });
        setIsValid(false);
      } finally {
        setLoading(false);
      }
    };

    if (code) {
      verifyCode();
    }
  }, [code]);

  const getTimeRemaining = (validUntil) => {
    const now = new Date();
    const end = new Date(validUntil);
    const diff = end - now;

    if (diff <= 0) return 'Süresi dolmuş';

    const hours = Math.floor(diff / (1000 * 60 * 60));
    const minutes = Math.floor((diff % (1000 * 60 * 60)) / (1000 * 60));

    if (hours > 0) return `${hours} saat ${minutes} dakika`;
    return `${minutes} dakika`;
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 flex items-center justify-center p-4">
        <div className="bg-white rounded-3xl shadow-2xl p-12 max-w-md w-full text-center">
          <div className="animate-spin rounded-full h-16 w-16 border-b-4 border-green-600 mx-auto mb-6"></div>
          <p className="text-xl text-gray-600 font-medium">Kod doğrulanıyor...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 flex items-center justify-center p-4">
      <div className="bg-white rounded-3xl shadow-2xl max-w-md w-full overflow-hidden">
        {/* Header */}
        <div className={`p-8 text-center ${isValid ? 'bg-gradient-to-br from-green-500 to-green-600' : 'bg-gradient-to-br from-red-500 to-red-600'} text-white`}>
          <div className="flex justify-center mb-4">
            {isValid ? (
              <CheckCircle size={80} strokeWidth={2} />
            ) : (
              <XCircle size={80} strokeWidth={2} />
            )}
          </div>
          <h1 className="text-3xl font-black mb-2">
            {isValid ? 'GEÇERLİ KOD' : 'GEÇERSİZ KOD'}
          </h1>
          <p className="text-green-50 text-lg font-medium">
            {verificationData?.message}
          </p>
        </div>

        {/* Content */}
        <div className="p-8">
          {isValid && verificationData?.data ? (
            <div className="space-y-6">
              <div className="bg-gray-50 rounded-2xl p-6 space-y-4">
                <div className="flex items-center gap-4">
                  <div className="w-12 h-12 rounded-full bg-green-100 flex items-center justify-center">
                    <User className="text-green-600" size={24} />
                  </div>
                  <div className="flex-1">
                    <p className="text-sm text-gray-500 font-medium">Misafir</p>
                    <p className="text-xl font-bold text-gray-800">{verificationData.data.visitor_name}</p>
                  </div>
                </div>

                {verificationData.data.visitor_phone && (
                  <div className="flex items-center gap-4">
                    <div className="w-12 h-12 rounded-full bg-blue-100 flex items-center justify-center">
                      <Phone className="text-blue-600" size={24} />
                    </div>
                    <div className="flex-1">
                      <p className="text-sm text-gray-500 font-medium">Telefon</p>
                      <p className="text-lg font-semibold text-gray-800">{verificationData.data.visitor_phone}</p>
                    </div>
                  </div>
                )}

                <div className="flex items-center gap-4">
                  <div className="w-12 h-12 rounded-full bg-purple-100 flex items-center justify-center">
                    <Home className="text-purple-600" size={24} />
                  </div>
                  <div className="flex-1">
                    <p className="text-sm text-gray-500 font-medium">Daire & Sakin</p>
                    <p className="text-lg font-semibold text-gray-800">
                      Daire {verificationData.data.apartment_number}
                    </p>
                    <p className="text-sm text-gray-600">{verificationData.data.user_name}</p>
                  </div>
                </div>

                <div className="flex items-center gap-4">
                  <div className="w-12 h-12 rounded-full bg-orange-100 flex items-center justify-center">
                    <Clock className="text-orange-600" size={24} />
                  </div>
                  <div className="flex-1">
                    <p className="text-sm text-gray-500 font-medium">Geçerlilik Süresi</p>
                    <p className="text-lg font-semibold text-gray-800">
                      {getTimeRemaining(verificationData.data.valid_until)} kaldı
                    </p>
                  </div>
                </div>
              </div>

              <div className="bg-green-50 border-2 border-green-200 rounded-xl p-4">
                <div className="flex items-start gap-3">
                  <CheckCircle className="text-green-600 flex-shrink-0 mt-1" size={24} />
                  <div>
                    <p className="font-bold text-green-800 mb-1">Giriş İzni Verildi</p>
                    <p className="text-sm text-green-700">
                      Bu misafir siteye giriş yapabilir.
                      {verificationData.data.code_type === 'single'
                        ? ' (Tek kullanımlık kod)'
                        : ` (${verificationData.data.current_uses}/${verificationData.data.max_uses} kullanım)`
                      }
                    </p>
                  </div>
                </div>
              </div>

              <div className="text-center pt-4 border-t border-gray-200">
                <p className="text-sm text-gray-500">
                  Kod: <span className="font-mono font-bold text-gray-800">{code}</span>
                </p>
              </div>
            </div>
          ) : (
            <div className="space-y-6">
              <div className="bg-red-50 border-2 border-red-200 rounded-xl p-6 text-center">
                <XCircle className="text-red-600 mx-auto mb-4" size={48} />
                <p className="text-red-800 font-bold text-lg mb-2">Giriş İzni Verilmedi</p>
                <p className="text-red-700">
                  {verificationData?.message || 'Bu kod geçersiz veya süresi dolmuş'}
                </p>
              </div>

              {verificationData?.data && (
                <div className="bg-gray-50 rounded-xl p-4 text-sm text-gray-600">
                  <p><strong>Misafir:</strong> {verificationData.data.visitor_name}</p>
                  {verificationData.data.created_at && (
                    <p><strong>Oluşturulma:</strong> {new Date(verificationData.data.created_at).toLocaleString('tr-TR')}</p>
                  )}
                  {verificationData.data.valid_until && (
                    <p><strong>Geçerlilik Bitiş:</strong> {new Date(verificationData.data.valid_until).toLocaleString('tr-TR')}</p>
                  )}
                </div>
              )}

              <div className="text-center pt-4 border-t border-gray-200">
                <p className="text-sm text-gray-500">
                  Kod: <span className="font-mono font-bold text-gray-800">{code}</span>
                </p>
              </div>
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="bg-gray-50 px-8 py-6 text-center border-t border-gray-200">
          <div className="flex items-center justify-center gap-2 text-gray-600 mb-2">
            <QrCode size={20} />
            <span className="font-bold text-lg">AptiSafe AI</span>
          </div>
          <p className="text-xs text-gray-500">Akıllı Site Yönetim Sistemi</p>
        </div>
      </div>
    </div>
  );
};

export default VerifyCode;
