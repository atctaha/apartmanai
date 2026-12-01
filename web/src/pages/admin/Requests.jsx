import { useState, useEffect } from 'react';
import Sidebar from '../../components/Sidebar';
import { MessageSquare, CheckCircle, Clock, Send } from 'lucide-react';
import axios from 'axios';

const AdminRequests = () => {
  const [requests, setRequests] = useState([]);
  const [loading, setLoading] = useState(true);
  const [replyText, setReplyText] = useState('');
  const [activeReplyId, setActiveReplyId] = useState(null);
  
  const user = JSON.parse(localStorage.getItem('user') || '{"name":"Yönetici Ahmet"}');

  const fetchRequests = async () => {
    try {
      setLoading(true);
      const token = localStorage.getItem('token');
      const res = await axios.get('http://localhost:5001/api/admin/requests', { 
        headers: { Authorization: `Bearer ${token}` } 
      });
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

  const handleReply = async (id) => {
    if(!replyText) return;
    try {
      const token = localStorage.getItem('token');
      await axios.put(`http://localhost:5001/api/admin/requests/${id}/reply`, {
        admin_reply: replyText,
        status: 'Çözüldü'
      }, {
        headers: { Authorization: `Bearer ${token}` }
      });
      
      setReplyText('');
      setActiveReplyId(null);
      fetchRequests(); // Refresh data
    } catch(err) {
      alert("Yanıt gönderilemedi: " + err);
    }
  };

  // Sort: newest first
  const sortedRequests = [...requests].sort((a,b) => new Date(b.created_at) - new Date(a.created_at));

  return (
    <div className="flex h-screen bg-[var(--color-brand-bg)] w-full">
      <Sidebar role="admin" />
      
      <main className="ml-64 flex-1 overflow-y-auto w-full relative">
        {/* Header */}
        <header className="bg-white border-b border-gray-100 flex justify-between items-center px-10 py-5 sticky top-0 z-10">
          <h2 className="text-2xl font-bold text-gray-800">Talep Yönetimi</h2>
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
        <div className="p-10 max-w-5xl mx-auto space-y-6">
          
          {loading ? (
             <div className="text-center p-10 text-gray-500">Yükleniyor...</div>
          ) : sortedRequests.length === 0 ? (
             <div className="text-center p-10 text-gray-500 bg-white rounded-2xl border border-gray-100 shadow-sm">Henüz site sakinlerinden gelen bir talep bulunmuyor.</div>
          ) : sortedRequests.map(req => (
            <div key={req.id} className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100">
              <div className="flex justify-between items-start mb-4">
                <div>
                  <h3 className="text-lg font-bold text-gray-900">{req.subject}</h3>
                  <p className="text-sm font-medium text-gray-500 mt-1">
                    {req.apartment_number || 'D.X'} – {req.resident_name || 'Bilinmiyor'} • {new Date(req.created_at).toLocaleDateString('tr-TR')}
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
              <p className="text-gray-700 mb-6">{req.description}</p>
              
              {/* Admin Reply or Input */}
              {req.admin_reply ? (
                 <div className="bg-gray-50 rounded-xl p-4 border border-gray-100">
                   <div className="flex items-center gap-2 mb-2 text-sm font-bold text-[var(--color-brand-primary)]">
                     <MessageSquare size={16} /> Verdiğiniz Cevap
                   </div>
                   <p className="text-sm text-gray-700">{req.admin_reply}</p>
                 </div>
              ) : activeReplyId === req.id ? (
                 <div className="bg-green-50/50 rounded-xl p-4 border border-green-100 flex gap-3">
                   <input 
                     autoFocus
                     type="text" 
                     value={replyText}
                     onChange={(e) => setReplyText(e.target.value)}
                     className="flex-1 px-4 py-2.5 rounded-lg bg-white border border-green-200 focus:border-green-500 outline-none text-sm text-gray-800"
                     placeholder="Talebe cevabınızı yazın..."
                   />
                   <button 
                     onClick={() => handleReply(req.id)}
                     className="bg-[var(--color-brand-primary)] hover:bg-green-800 text-white px-5 py-2.5 rounded-lg font-semibold flex items-center gap-2 transition-colors text-sm shadow-sm"
                   >
                     <Send size={16} /> Yanıtla & Çöz
                   </button>
                   <button onClick={() => setActiveReplyId(null)} className="text-gray-500 hover:text-gray-700 px-3 text-sm font-medium">İptal</button>
                 </div>
              ) : (
                 <div className="border-t border-gray-100 pt-4 flex gap-3">
                   <button 
                     onClick={() => setActiveReplyId(req.id)}
                     className="text-sm font-semibold text-[var(--color-brand-primary)] hover:bg-green-50 px-4 py-2 rounded-lg transition-colors flex items-center gap-2"
                   >
                     <MessageSquare size={16} /> Bu talebi yanıtla
                   </button>
                 </div>
              )}
            </div>
          ))}

        </div>
      </main>
    </div>
  );
};

export default AdminRequests;
