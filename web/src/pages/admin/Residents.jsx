import { useState, useEffect } from 'react';
import Sidebar from '../../components/Sidebar';
import { Plus, UserPlus, Search } from 'lucide-react';
import axios from 'axios';

const AdminResidents = () => {
  const [residents, setResidents] = useState([]);
  const [showModal, setShowModal] = useState(false);
  const [loading, setLoading] = useState(true);
  
  // New Resident Form
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [apartmentNumber, setApartmentNumber] = useState('');
  const [error, setError] = useState(null);

  const fetchResidents = async () => {
    try {
      setLoading(true);
      const token = localStorage.getItem('token');
      const res = await axios.get('http://localhost:5001/api/admin/residents', {
        headers: { Authorization: `Bearer ${token}` }
      });
      setResidents(res.data);
    } catch (err) {
      console.error('Sakinler yüklenirken hata:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchResidents();
  }, []);

  const handleAddResident = async (e) => {
    e.preventDefault();
    setError(null);
    try {
      const token = localStorage.getItem('token');
      await axios.post('http://localhost:5001/api/admin/residents', {
        name,
        email,
        password,
        apartment_number: apartmentNumber
      }, {
        headers: { Authorization: `Bearer ${token}` }
      });
      
      setShowModal(false);
      setName('');
      setEmail('');
      setPassword('');
      setApartmentNumber('');
      fetchResidents(); // Refresh list
    } catch (err) {
      setError(err.response?.data?.error || 'Sakin eklenirken bir hata oluştu.');
    }
  };

  return (
    <div className="flex h-screen bg-[var(--color-brand-bg)] w-full">
      <Sidebar role="admin" />
      
      <main className="ml-64 flex-1 overflow-y-auto w-full relative">
        {/* Header */}
        <header className="bg-white border-b border-gray-100 flex justify-between items-center px-10 py-5 sticky top-0 z-10">
          <h2 className="text-2xl font-bold text-gray-800">Site Sakinleri</h2>
          
          <button 
            onClick={() => setShowModal(true)}
            className="flex items-center gap-2 bg-[var(--color-brand-primary)] text-white px-5 py-2.5 rounded-xl hover:bg-green-800 transition-colors font-medium text-sm shadow-sm"
          >
            <UserPlus size={18} /> Yeni Sakin Ekle
          </button>
        </header>

        {/* Content */}
        <div className="p-10 max-w-6xl mx-auto space-y-6">
          
          <div className="bg-white rounded-2xl shadow-sm border border-gray-100 overflow-hidden">
            <div className="p-6 border-b border-gray-100 flex justify-between items-center bg-gray-50/30">
              <div className="relative w-64">
                <Search size={16} className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400" />
                <input 
                  type="text" 
                  placeholder="İsim veya Daire No Ara..." 
                  className="w-full pl-9 pr-4 py-2 bg-white border border-gray-200 rounded-lg text-sm outline-none focus:border-green-600 focus:ring-1 focus:ring-green-600 transition-all"
                />
              </div>
              <span className="text-sm font-semibold text-gray-500">Toplam {residents.length} Sakin</span>
            </div>
            
            <div className="overflow-x-auto">
              {loading ? (
                <div className="p-10 text-center text-gray-500">Yükleniyor...</div>
              ) : residents.length === 0 ? (
                <div className="p-10 text-center text-gray-500">Henüz kayıtlı bir site sakini bulunmuyor.</div>
              ) : (
                <table className="w-full text-sm text-left">
                  <thead className="text-xs text-gray-500 uppercase bg-gray-50/50 border-b border-gray-100">
                    <tr>
                      <th className="px-8 py-4 font-semibold">Daire No</th>
                      <th className="px-8 py-4 font-semibold">Ad Soyad</th>
                      <th className="px-8 py-4 font-semibold">E-posta</th>
                      <th className="px-8 py-4 font-semibold">Kayıt Tarihi</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-gray-50">
                    {residents.map((res, idx) => (
                      <tr key={idx} className="hover:bg-gray-50/50 transition-colors">
                        <td className="px-8 py-5 font-bold text-[var(--color-brand-primary)] bg-green-50/30 w-24 text-center">{res.apartment_number}</td>
                        <td className="px-8 py-5 font-semibold text-gray-800">
                          <div className="flex items-center gap-3">
                            <div className="w-8 h-8 rounded-full bg-blue-100 text-blue-600 flex items-center justify-center font-bold text-xs">
                              {res.name.substring(0,2).toUpperCase()}
                            </div>
                            {res.name}
                          </div>
                        </td>
                        <td className="px-8 py-5 text-gray-500 font-medium">{res.email}</td>
                        <td className="px-8 py-5 text-gray-500 whitespace-nowrap">{new Date(res.created_at).toLocaleDateString('tr-TR')}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
            </div>
          </div>

        </div>
        
        {/* Modal for adding resident */}
        {showModal && (
          <div className="fixed inset-0 bg-black/40 backdrop-blur-sm flex justify-center items-center z-50 p-4">
            <div className="bg-white rounded-3xl shadow-2xl p-8 max-w-md w-full transform transition-all">
              <h3 className="text-2xl font-bold text-gray-900 mb-6 flex items-center gap-3">
                <UserPlus className="text-[var(--color-brand-primary)]" /> Yeni Sakin Tanımla
              </h3>
              
              {error && (
                <div className="bg-red-50 text-red-600 p-3 rounded-lg text-sm mb-4 font-medium border border-red-100">
                  {error}
                </div>
              )}

              <form onSubmit={handleAddResident} className="space-y-4">
                <div>
                  <label className="block text-sm font-semibold text-gray-700 mb-1">Ad Soyad</label>
                  <input required value={name} onChange={e=>setName(e.target.value)} type="text" className="w-full px-4 py-2.5 rounded-xl bg-gray-50 border focus:border-green-600 focus:bg-white transition-all outline-none text-gray-800" placeholder="Örn: Mehmet Yılmaz" />
                </div>
                <div className="flex gap-4">
                  <div className="flex-1">
                    <label className="block text-sm font-semibold text-gray-700 mb-1">Daire No</label>
                    <input required value={apartmentNumber} onChange={e=>setApartmentNumber(e.target.value)} type="text" className="w-full px-4 py-2.5 rounded-xl bg-gray-50 border focus:border-green-600 focus:bg-white transition-all outline-none text-gray-800" placeholder="Örn: D.5" />
                  </div>
                </div>
                <div>
                  <label className="block text-sm font-semibold text-gray-700 mb-1">E-posta</label>
                  <input required value={email} onChange={e=>setEmail(e.target.value)} type="email" className="w-full px-4 py-2.5 rounded-xl bg-gray-50 border focus:border-green-600 focus:bg-white transition-all outline-none text-gray-800" placeholder="E-posta adresi (Giriş için)" />
                </div>
                <div>
                  <label className="block text-sm font-semibold text-gray-700 mb-1">Geçici Şifre</label>
                  <input required value={password} onChange={e=>setPassword(e.target.value)} type="password" className="w-full px-4 py-2.5 rounded-xl bg-gray-50 border focus:border-green-600 focus:bg-white transition-all outline-none text-gray-800" placeholder="Kullanıcıya vereceğiniz şifre" />
                </div>
                <div className="flex gap-3 pt-4">
                  <button type="button" onClick={() => setShowModal(false)} className="flex-1 bg-gray-100 hover:bg-gray-200 text-gray-800 font-semibold py-3 rounded-xl transition-colors">İptal</button>
                  <button type="submit" className="flex-1 bg-[var(--color-brand-primary)] hover:bg-green-800 text-white font-semibold py-3 rounded-xl transition-colors shadow-lg">Kaydet</button>
                </div>
              </form>
            </div>
          </div>
        )}
      </main>
    </div>
  );
};

export default AdminResidents;
