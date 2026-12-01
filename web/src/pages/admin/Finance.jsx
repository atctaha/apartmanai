import { useState, useEffect } from 'react';
import Sidebar from '../../components/Sidebar';
import { Plus } from 'lucide-react';
import axios from 'axios';

const Finance = () => {
  const user = JSON.parse(localStorage.getItem('user') || '{}');
  
  const [stats, setStats] = useState({
    collected_dues: 0,
    total_expenses: 0,
    net_balance: 0,
  });
  const [aidatlar, setAidatlar] = useState([]);
  const [giderler, setGiderler] = useState([]);
  const [loading, setLoading] = useState(true);

  // Modal states for adding Dues
  const [showAddDue, setShowAddDue] = useState(false);
  const [residents, setResidents] = useState([]);
  const [selectedUser, setSelectedUser] = useState('');
  const [amount, setAmount] = useState('');
  const [month, setMonth] = useState('');

  // Modal states for adding Expense/Invoice
  const [showAddExpense, setShowAddExpense] = useState(false);
  const [expenseTitle, setExpenseTitle] = useState('');
  const [expenseAmount, setExpenseAmount] = useState('');
  const [expenseDate, setExpenseDate] = useState('');

  const fetchData = async () => {
    try {
      setLoading(true);
      const token = localStorage.getItem('token');
      const headers = { Authorization: `Bearer ${token}` };

      const resStats = await axios.get('http://localhost:5001/api/admin/dashboard', { headers });
      setStats(resStats.data);

      const resDues = await axios.get('http://localhost:5001/api/admin/dues', { headers });
      setAidatlar(resDues.data);

      const resInvoices = await axios.get('http://localhost:5001/api/admin/invoices', { headers });
      setGiderler(resInvoices.data);
      
      const resRes = await axios.get('http://localhost:5001/api/admin/residents', { headers });
      setResidents(resRes.data);
      
    } catch (err) {
      console.error('Veriler çekilirken hata oluştu:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const handleAddDue = async (e) => {
    e.preventDefault();
    try {
      const token = localStorage.getItem('token');
      await axios.post('http://localhost:5001/api/admin/dues', {
        user_id: selectedUser,
        amount: parseFloat(amount),
        month: month
      }, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setShowAddDue(false);
      setSelectedUser('');
      setAmount('');
      setMonth('');
      fetchData(); // Refresh list
    } catch(err) {
      alert("Aidat eklenirken hata: " + err);
    }
  };

  const handleAddExpense = async (e) => {
    e.preventDefault();
    try {
      const token = localStorage.getItem('token');
      await axios.post('http://localhost:5001/api/admin/invoices', {
        title: expenseTitle,
        amount: parseFloat(expenseAmount),
        date: expenseDate
      }, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setShowAddExpense(false);
      setExpenseTitle('');
      setExpenseAmount('');
      setExpenseDate('');
      fetchData(); // Refresh list
      alert('Gider başarıyla eklendi!');
    } catch(err) {
      alert("Gider eklenirken hata: " + (err.response?.data?.message || err.message));
    }
  };

  return (
    <div className="flex h-screen bg-[var(--color-brand-bg)] w-full">
      <Sidebar role="admin" />
      
      <main className="ml-64 flex-1 overflow-y-auto w-full relative">
        {/* Header */}
        <header className="bg-white border-b border-gray-100 flex justify-between items-center px-10 py-5 sticky top-0 z-10">
          <h2 className="text-2xl font-bold text-gray-800">Aidat & Finans</h2>
          <div className="flex items-center gap-4">
            <div className="text-right">
              <p className="text-sm font-semibold text-gray-800">{user.name || 'Yönetici Ahmet'}</p>
              <p className="text-xs text-gray-500">Yeşilyurt Sitesi</p>
            </div>
            <div className="w-10 h-10 rounded-full bg-[var(--color-brand-primary)] text-white flex items-center justify-center font-bold shadow-sm">
              YA
            </div>
          </div>
        </header>

        {/* Content */}
        <div className="p-10 max-w-7xl mx-auto space-y-8">
          
          {/* Summary Cards */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100 flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-500 mb-1">Toplam Tahsilat</p>
                <p className="text-3xl font-bold text-[var(--color-brand-primary)]">₺{stats.collected_dues?.toLocaleString('tr-TR')}</p>
              </div>
            </div>
            <div className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100 flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-500 mb-1">Toplam Gider</p>
                <p className="text-3xl font-bold text-[var(--color-brand-danger)]">₺{stats.total_expenses?.toLocaleString('tr-TR')}</p>
              </div>
            </div>
            <div className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100 flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-500 mb-1">Net Bakiye</p>
                <p className="text-3xl font-bold text-gray-900">₺{stats.net_balance?.toLocaleString('tr-TR')}</p>
              </div>
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
            
            {/* Aidatlar Table */}
            <div className="bg-white rounded-2xl shadow-sm border border-gray-100 overflow-hidden">
              <div className="p-6 border-b border-gray-100 flex justify-between items-center">
                <h3 className="text-lg font-bold text-gray-800">Aidat Durumu</h3>
                <button onClick={()=>setShowAddDue(true)} className="flex items-center gap-2 bg-[var(--color-brand-primary)] text-white px-4 py-2 rounded-xl hover:bg-green-800 transition-colors text-sm font-medium cursor-pointer">
                  <Plus size={16} /> Kayıt Ekle
                </button>
              </div>
              <div className="overflow-x-auto max-h-96">
                <table className="w-full text-sm text-left">
                  <thead className="text-xs text-gray-500 uppercase bg-gray-50/50 sticky top-0 border-b border-gray-100">
                    <tr>
                      <th className="px-6 py-4 font-semibold">Daire & Sakin</th>
                      <th className="px-6 py-4 font-semibold">Dönem</th>
                      <th className="px-6 py-4 font-semibold">Tutar</th>
                      <th className="px-6 py-4 font-semibold text-right">Durum</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-gray-50">
                    {loading ? <tr><td colSpan="4" className="p-4 text-center">Yükleniyor...</td></tr> : 
                     aidatlar.length === 0 ? <tr><td colSpan="4" className="p-4 text-center text-gray-500">Henüz aidat kaydı eklenmemiş.</td></tr> :
                     aidatlar.map((row, idx) => (
                      <tr key={idx} className="hover:bg-gray-50/50 transition-colors">
                        <td className="px-6 py-4 font-medium text-gray-800">
                          {row.apartment_number} <span className="text-gray-400 font-normal">({row.resident_name})</span>
                        </td>
                        <td className="px-6 py-4 text-gray-600">{row.month}</td>
                        <td className="px-6 py-4 font-medium text-gray-800">₺{row.amount}</td>
                        <td className="px-6 py-4 text-right">
                          <span className={`inline-flex px-3 py-1 rounded-full text-xs font-semibold ${
                            row.is_paid ? 'bg-green-50 text-green-600' : 'bg-red-50 text-red-600'
                          }`}>
                            {row.is_paid ? 'Ödendi' : 'Ödenmedi'}
                          </span>
                        </td>
                      </tr>
                     ))}
                  </tbody>
                </table>
              </div>
            </div>

            {/* Giderler Table */}
            <div className="bg-white rounded-2xl shadow-sm border border-gray-100 overflow-hidden">
              <div className="p-6 border-b border-gray-100 flex justify-between items-center">
                <h3 className="text-lg font-bold text-gray-800">Gider Kayıtları (Faturalar)</h3>
                <button onClick={()=>setShowAddExpense(true)} className="flex items-center gap-2 bg-[var(--color-brand-danger)] text-white px-4 py-2 rounded-xl hover:bg-red-700 transition-colors text-sm font-medium cursor-pointer">
                  <Plus size={16} /> Manuel Gider Ekle
                </button>
              </div>
              <div className="overflow-x-auto max-h-96">
                <table className="w-full text-sm text-left">
                  <thead className="text-xs text-gray-500 uppercase bg-gray-50/50 sticky top-0 border-b border-gray-100">
                    <tr>
                      <th className="px-6 py-4 font-semibold">Tarih</th>
                      <th className="px-6 py-4 font-semibold">Açıklama</th>
                      <th className="px-6 py-4 font-semibold text-right">Tutar</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-gray-50">
                    {loading ? <tr><td colSpan="3" className="p-4 text-center">Yükleniyor...</td></tr> : 
                     giderler.length === 0 ? <tr><td colSpan="3" className="p-4 text-center text-gray-500">Kayıtlı gider dosyası bulunamadı. AI Fatura ekranından fatura yükleyin.</td></tr> :
                     giderler.map((row, idx) => (
                      <tr key={idx} className="hover:bg-gray-50/50 transition-colors">
                        <td className="px-6 py-4 text-gray-600 font-medium">{row.date}</td>
                        <td className="px-6 py-4 text-gray-800">{row.title}</td>
                        <td className="px-6 py-4 font-semibold text-[var(--color-brand-danger)] text-right">₺{row.amount}</td>
                      </tr>
                     ))}
                  </tbody>
                </table>
              </div>
            </div>

          </div>
        </div>
        
        {/* Modal for adding due */}
        {showAddDue && (
          <div className="fixed inset-0 bg-black/40 backdrop-blur-sm flex justify-center items-center z-50 p-4">
            <div className="bg-white rounded-3xl shadow-2xl p-8 max-w-sm w-full transform transition-all">
              <h3 className="text-2xl font-bold text-gray-900 mb-6">Aidat Ata</h3>
              <form onSubmit={handleAddDue} className="space-y-4">
                <div>
                  <label className="block text-sm font-semibold text-gray-700 mb-1">Site Sakini</label>
                  <select required value={selectedUser} onChange={e=>setSelectedUser(e.target.value)} className="w-full px-4 py-3 rounded-xl bg-gray-50 border focus:border-green-600 outline-none">
                    <option value="">Seçiniz...</option>
                    {residents.map(r => (
                      <option key={r.id} value={r.id}>{r.apartment_number} - {r.name}</option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-semibold text-gray-700 mb-1">Tutar (₺)</label>
                  <input required value={amount} onChange={e=>setAmount(e.target.value)} type="number" className="w-full px-4 py-3 rounded-xl bg-gray-50 border focus:border-green-600 outline-none" placeholder="Örn: 900" />
                </div>
                <div>
                  <label className="block text-sm font-semibold text-gray-700 mb-1">Dönem</label>
                  <input required value={month} onChange={e=>setMonth(e.target.value)} type="text" className="w-full px-4 py-3 rounded-xl bg-gray-50 border focus:border-green-600 outline-none" placeholder="Örn: Mart 2025" />
                </div>
                <div className="flex gap-3 pt-4">
                  <button type="button" onClick={() => setShowAddDue(false)} className="flex-1 bg-gray-100 hover:bg-gray-200 text-gray-800 font-semibold py-3 rounded-xl">İptal</button>
                  <button type="submit" className="flex-1 bg-[var(--color-brand-primary)] hover:bg-green-800 text-white font-semibold py-3 rounded-xl shadow-lg">Ata</button>
                </div>
              </form>
            </div>
          </div>
        )}

        {/* Modal for adding expense */}
        {showAddExpense && (
          <div className="fixed inset-0 bg-black/40 backdrop-blur-sm flex justify-center items-center z-50 p-4">
            <div className="bg-white rounded-3xl shadow-2xl p-8 max-w-sm w-full transform transition-all">
              <h3 className="text-2xl font-bold text-gray-900 mb-6">Manuel Gider Ekle</h3>
              <form onSubmit={handleAddExpense} className="space-y-4">
                <div>
                  <label className="block text-sm font-semibold text-gray-700 mb-1">Gider Türü / Açıklama</label>
                  <input required value={expenseTitle} onChange={e=>setExpenseTitle(e.target.value)} type="text" className="w-full px-4 py-3 rounded-xl bg-gray-50 border focus:border-red-600 outline-none" placeholder="Örn: Elektrik Faturası, Temizlik Ücreti" />
                </div>
                <div>
                  <label className="block text-sm font-semibold text-gray-700 mb-1">Tutar (₺)</label>
                  <input required value={expenseAmount} onChange={e=>setExpenseAmount(e.target.value)} type="number" step="0.01" className="w-full px-4 py-3 rounded-xl bg-gray-50 border focus:border-red-600 outline-none" placeholder="Örn: 1500.50" />
                </div>
                <div>
                  <label className="block text-sm font-semibold text-gray-700 mb-1">Tarih / Dönem</label>
                  <input required value={expenseDate} onChange={e=>setExpenseDate(e.target.value)} type="text" className="w-full px-4 py-3 rounded-xl bg-gray-50 border focus:border-red-600 outline-none" placeholder="Örn: Mart 2025 veya 15.03.2025" />
                </div>
                <div className="flex gap-3 pt-4">
                  <button type="button" onClick={() => setShowAddExpense(false)} className="flex-1 bg-gray-100 hover:bg-gray-200 text-gray-800 font-semibold py-3 rounded-xl">İptal</button>
                  <button type="submit" className="flex-1 bg-[var(--color-brand-danger)] hover:bg-red-700 text-white font-semibold py-3 rounded-xl shadow-lg">Ekle</button>
                </div>
              </form>
            </div>
          </div>
        )}

      </main>
    </div>
  );
};

export default Finance;
