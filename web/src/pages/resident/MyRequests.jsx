import { useState, useEffect } from 'react';
import Sidebar from '../../components/Sidebar';
import { MessageSquare, Plus, CheckCircle, Clock } from 'lucide-react';
import axios from 'axios';

const MyRequests = () => {
  const [requests, setRequests] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [newSubject, setNewSubject] = useState('');
  const [newDesc, setNewDesc] = useState('');
  
  const user = JSON.parse(localStorage.getItem('user') || '{"name":"Sakin Kullanıcı", "role":"resident"}');
  const role = user.role || 'resident';

  const fetchRequests = async () => {
    try {
      setLoading(true);
      const token = localStorage.getItem('token');
      // For residents it fetches all requests, per user request
      const url = role === 'admin' ? 'http://localhost:5001/api/admin/requests' : 'http://localhost:5001/api/resident/all-requests';
      const res = await axios.get(url, { headers: { Authorization: `Bearer ${token}` } });
      setRequests(res.data);
    } catch(err) {
      console.error("Talepler çekilirken hata:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchRequests();
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if(newSubject && newDesc) {
      try {
        const token = localStorage.getItem('token');
        await axios.post('http://localhost:5001/api/resident/requests', {
          subject: newSubject,
          description: newDesc
        }, {
          headers: { Authorization: `Bearer ${token}` }
        });
        
        setShowModal(false);
        setNewSubject('');
        setNewDesc('');
        fetchRequests(); // Refresh
      } catch(err) {
        alert("Talep gönderilemedi: " + err);
      }
    }
  };

  // Ensure requests are sorted by newest first
  const sortedRequests = [...requests].sort((a,b) => new Date(b.created_at) - new Date(a.created_at));

  return (
    <div className="flex h-screen bg-[var(--color-brand-bg)] w-full">
      <Sidebar role={role} />
      
      <main className="ml-64 flex-1 overflow-y-auto w-full relative">
        {/* Header */}
        <header className="bg-white border-b border-gray-100 flex justify-between items-center px-10 py-5 sticky top-0 z-10">
          <h2 className="text-2xl font-bold text-gray-800">Tüm Talepler & Şikayetler</h2>
          
          <div className="flex gap-4">
            {role === 'resident' && (
              <button 
                onClick={() => setShowModal(true)}
                className="flex items-center gap-2 bg-[var(--color-brand-primary)] text-white px-5 py-2.5 rounded-xl hover:bg-green-800 transition-colors font-medium text-sm shadow-sm"
              >
                <Plus size={18} /> Yeni Talep Oluştur
              </button>
            )}
          </div>
        </header>

        {/* Content */}
        <div className="p-10 max-w-5xl mx-auto space-y-6">
          
          {loading ? (
             <div className="text-center p-10 text-gray-500">Yükleniyor...</div>
          ) : sortedRequests.length === 0 ? (
             <div className="text-center p-10 text-gray-500 bg-white rounded-2xl border border-gray-100 shadow-sm">Henüz bir talep oluşturmadınız.</div>
          ) : sortedRequests.map(req => (
            <div key={req.id} className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100">
              <div className="flex justify-between items-start mb-4">
                <div>
                  <h3 className="text-lg font-bold text-gray-900">{req.subject}</h3>
                  <p className="text-sm font-medium text-gray-500 mt-1">
                    {req.apartment_number || user.apartment_number} – {req.resident_name || user.name} • {new Date(req.created_at).toLocaleDateString('tr-TR')}
                  </p>
                </div>
                <span className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-bold ${
                    req.status === 'Açık' ? 'bg-orange-50 text-orange-600' :
                    req.status === 'İnceleniyor' ? 'bg-blue-50 text-blue-600' :
                    'bg-green-50 text-green-600'
                  }`}>
                    {req.status === 'Çözüldü' ? <CheckCircle size={14} /> : <Clock size={14} />}
                    {req.status}
                </span>
              </div>
              <p className="text-gray-700 mb-4">{req.description}</p>
              
              {/* Admin Reply */}
              {req.admin_reply ? (
                 <div className="bg-gray-50 rounded-xl p-4 border border-gray-100">
                   <div className="flex items-center gap-2 mb-2 text-sm font-bold text-[var(--color-brand-primary)]">
                     <MessageSquare size={16} /> Yönetici Cevabı
                   </div>
                   <p className="text-sm text-gray-700">{req.admin_reply}</p>
                 </div>
              ) : role === 'admin' ? (
                 <div className="mt-4 border-t border-gray-100 pt-4">
                   <button className="text-sm font-semibold text-[var(--color-brand-primary)] hover:underline">
                     Senin tarafında yanıtlanmayı bekliyor
                   </button>
                 </div>
              ) : null}
            </div>
          ))}

        </div>
        
        {/* Modal for new request */}
        {showModal && (
          <div className="fixed inset-0 bg-black/40 backdrop-blur-sm flex justify-center items-center z-50 p-4">
            <div className="bg-white rounded-3xl shadow-2xl p-8 max-w-lg w-full transform transition-all">
              <h3 className="text-2xl font-bold text-gray-900 mb-6">Yeni Talep Oluştur</h3>
              <form onSubmit={handleSubmit} className="space-y-4">
                <div>
                  <label className="block text-sm font-semibold text-gray-700 mb-1">Konu Başlığı</label>
                  <input required value={newSubject} onChange={e=>setNewSubject(e.target.value)} type="text" className="w-full px-4 py-3 rounded-xl bg-gray-50 border focus:border-green-600 focus:bg-white transition-all outline-none text-gray-800" placeholder="Örn: Asansör arızası" />
                </div>
                <div>
                  <label className="block text-sm font-semibold text-gray-700 mb-1">Detaylı Açıklama</label>
                  <textarea required value={newDesc} onChange={e=>setNewDesc(e.target.value)} rows="4" className="w-full px-4 py-3 rounded-xl bg-gray-50 border focus:border-green-600 focus:bg-white transition-all outline-none text-gray-800 resize-none" placeholder="Şikayetinizi veya isteğinizi detaylandırın..."></textarea>
                </div>
                <div className="flex gap-3 pt-4">
                  <button type="button" onClick={() => setShowModal(false)} className="flex-1 bg-gray-100 hover:bg-gray-200 text-gray-800 font-semibold py-3 rounded-xl transition-colors">İptal</button>
                  <button type="submit" className="flex-1 bg-[var(--color-brand-primary)] hover:bg-green-800 text-white font-semibold py-3 rounded-xl transition-colors shadow-lg">Talebi Gönder</button>
                </div>
              </form>
            </div>
          </div>
        )}
      </main>
    </div>
  );
};

export default MyRequests;
