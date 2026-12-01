import { useState, useEffect } from 'react';
import Sidebar from '../../components/Sidebar';
import { CreditCard } from 'lucide-react';
import axios from 'axios';

const ResidentDashboard = () => {
  const user = JSON.parse(localStorage.getItem('user') || '{"name":"Ayşe Kaya", "apartment_number":"D.3"}');
  const [dues, setDues] = useState([]);
  const [loading, setLoading] = useState(true);

  const fetchDues = async () => {
    try {
      setLoading(true);
      const token = localStorage.getItem('token');
      const res = await axios.get('http://localhost:5001/api/resident/my-dues', {
        headers: { Authorization: `Bearer ${token}` }
      });
      setDues(res.data);
    } catch (err) {
      console.error('Aidatlar yüklenirken hata:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDues();
  }, []);

  const handlePayment = async (dueId) => {
    try {
      const token = localStorage.getItem('token');
      await axios.post(`http://localhost:5001/api/resident/pay-due/${dueId}`, {}, {
        headers: { Authorization: `Bearer ${token}` }
      });
      // Refresh dues after payment
      fetchDues();
      alert('Ödeme başarıyla gerçekleştirildi!');
    } catch (err) {
      alert(err.response?.data?.message || 'Ödeme sırasında bir hata oluştu.');
    }
  };

  const unpaidDues = dues.filter(d => !d.is_paid);
  const totalDebt = unpaidDues.reduce((sum, d) => sum + d.amount, 0);

  return (
    <div className="flex h-screen bg-[var(--color-brand-bg)] w-full">
      <Sidebar role="resident" />
      
      <main className="ml-64 flex-1 overflow-y-auto w-full">
        {/* Header */}
        <header className="bg-white border-b border-gray-100 flex justify-between items-center px-10 py-5 sticky top-0 z-10">
          <h2 className="text-2xl font-bold text-gray-800">Borç Durumu</h2>
          <div className="flex items-center gap-4">
            <div className="text-right">
              <p className="text-sm font-semibold text-gray-800">{user.name}</p>
              <p className="text-xs text-gray-500">Daire {user.apartment_number} – Yeşilyurt Sitesi</p>
            </div>
            <div className="w-10 h-10 rounded-full bg-blue-600 text-white flex items-center justify-center font-bold shadow-sm">
              {user.name?.split(' ').map(n=>n[0]).join('') || 'AK'}
            </div>
          </div>
        </header>

        {/* Content */}
        <div className="p-10 max-w-5xl mx-auto space-y-8">
          
          {/* Main Borç Card */}
          <div className="bg-white p-12 rounded-3xl shadow-sm border border-gray-100 flex flex-col items-center text-center">
            <h3 className="text-sm font-bold text-gray-500 uppercase tracking-widest mb-4">Güncel Borç Tutarınız</h3>
            {loading ? (
              <p className="text-2xl text-gray-400">Yükleniyor...</p>
            ) : (
              <>
                <p className="text-6xl font-black text-[var(--color-brand-danger)] mb-4">₺{totalDebt.toFixed(2)}</p>
                <p className="text-gray-500 mb-8 font-medium">
                  {unpaidDues.length > 0 ? `${unpaidDues.length} aylık aidat borcu bulunmaktadır` : 'Borcunuz bulunmamaktadır'}
                </p>

                {unpaidDues.length > 0 && (
                  <>
                    <div className="flex flex-wrap justify-center gap-3 mb-4">
                      {unpaidDues.slice(0, 3).map((due) => (
                        <button
                          key={due.id}
                          onClick={() => handlePayment(due.id)}
                          className="flex items-center gap-2 bg-[var(--color-brand-primary)] text-white px-6 py-3 rounded-xl hover:bg-green-800 transition-all font-semibold text-sm shadow-lg hover:shadow-green-900/20 active:scale-95"
                        >
                          <CreditCard size={18} /> {due.month} - ₺{due.amount} Öde
                        </button>
                      ))}
                    </div>

                    <div className="flex flex-wrap justify-center gap-8 mt-10 w-full max-w-2xl border-t border-gray-100 pt-8">
                      {unpaidDues.slice(0, 4).map((due, idx) => (
                        <div key={due.id}>
                          <p className="text-2xl font-bold text-gray-900">₺{due.amount}</p>
                          <p className="text-sm text-gray-500 font-medium mt-1">{due.month}</p>
                        </div>
                      ))}
                    </div>
                  </>
                )}
              </>
            )}
          </div>

          {/* History Table */}
          <div className="bg-white rounded-2xl shadow-sm border border-gray-100 overflow-hidden">
            <div className="p-6 border-b border-gray-100">
              <h3 className="text-lg font-bold text-gray-800">Ödeme Geçmişi</h3>
            </div>
            <div className="overflow-x-auto">
              {loading ? (
                <div className="p-10 text-center text-gray-500">Yükleniyor...</div>
              ) : dues.length === 0 ? (
                <div className="p-10 text-center text-gray-500">Henüz aidat kaydı bulunmuyor.</div>
              ) : (
                <table className="w-full text-sm text-left">
                  <thead className="text-xs text-gray-500 uppercase bg-gray-50/50 border-b border-gray-100">
                    <tr>
                      <th className="px-8 py-4 font-semibold w-1/4">Dönem</th>
                      <th className="px-8 py-4 font-semibold w-1/4">Tutar</th>
                      <th className="px-8 py-4 font-semibold w-1/4">Kayıt Tarihi</th>
                      <th className="px-8 py-4 font-semibold w-1/4">Durum</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-gray-50">
                    {dues.map((due) => (
                      <tr key={due.id} className="hover:bg-gray-50/50 transition-colors">
                        <td className="px-8 py-5 font-semibold text-gray-800">{due.month}</td>
                        <td className="px-8 py-5 font-bold text-gray-900">₺{due.amount}</td>
                        <td className="px-8 py-5 text-gray-500 font-medium">
                          {new Date(due.created_at).toLocaleDateString('tr-TR')}
                        </td>
                        <td className="px-8 py-5">
                          <span className={`inline-flex px-4 py-1.5 rounded-full text-xs font-bold ${
                            due.is_paid ? 'bg-green-50 text-green-600' : 'bg-red-50 text-orange-500'
                          }`}>
                            <span className="mr-1.5">•</span> {due.is_paid ? 'Ödendi' : 'Ödenmedi'}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
            </div>
          </div>

        </div>
      </main>
    </div>
  );
};

export default ResidentDashboard;
