import { useState, useEffect } from 'react';
import Sidebar from '../../components/Sidebar';
import { Bell, Plus } from 'lucide-react';
import axios from 'axios';

const AdminAnnouncements = () => {
  const [announcements, setAnnouncements] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  
  const [title, setTitle] = useState('');
  const [content, setContent] = useState('');

  const fetchAnnouncements = async () => {
    try {
      setLoading(true);
      const token = localStorage.getItem('token');
      const res = await axios.get('http://localhost:5001/api/admin/announcements', {
        headers: { Authorization: `Bearer ${token}` }
      });
      setAnnouncements(res.data);
    } catch(err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchAnnouncements();
  }, []);

  const handleAdd = async (e) => {
    e.preventDefault();
    try {
      const token = localStorage.getItem('token');
      await axios.post('http://localhost:5001/api/admin/announcements', {
        title, content
      }, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setShowModal(false);
      setTitle('');
      setContent('');
      fetchAnnouncements();
    } catch(err) {
      alert("Hata: " + err);
    }
  };

  return (
    <div className="flex h-screen bg-[var(--color-brand-bg)] w-full">
      <Sidebar role="admin" />
      <main className="ml-64 flex-1 overflow-y-auto w-full relative">
        <header className="bg-white border-b border-gray-100 flex justify-between items-center px-10 py-5 sticky top-0 z-10">
          <h2 className="text-2xl font-bold text-gray-800">Duyurular</h2>
          <button onClick={() => setShowModal(true)} className="flex items-center gap-2 bg-[var(--color-brand-primary)] text-white px-5 py-2.5 rounded-xl hover:bg-green-800 transition-colors font-medium text-sm shadow-sm">
            <Plus size={18} /> Yeni Duyuru
          </button>
        </header>

        <div className="p-10 max-w-5xl mx-auto space-y-6">
          {loading ? (
             <div className="text-center p-10 text-gray-500">Yükleniyor...</div>
          ) : announcements.length === 0 ? (
             <div className="text-center p-10 text-gray-500 bg-white rounded-2xl border border-gray-100 shadow-sm">Henüz duyuru bulunmuyor.</div>
          ) : announcements.map(ann => (
            <div key={ann.id} className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100">
              <div className="flex justify-between items-start mb-2">
                <h3 className="text-lg font-bold text-[var(--color-brand-primary)] flex items-center gap-2">
                  <Bell size={18} /> {ann.title}
                </h3>
                <span className="text-xs font-semibold text-gray-400 bg-gray-50 px-3 py-1 rounded-full">
                  {new Date(ann.created_at).toLocaleDateString('tr-TR')}
                </span>
              </div>
              <p className="text-gray-700 mt-2">{ann.content}</p>
            </div>
          ))}
        </div>

        {showModal && (
          <div className="fixed inset-0 bg-black/40 backdrop-blur-sm flex justify-center items-center z-50 p-4">
            <div className="bg-white rounded-3xl shadow-2xl p-8 max-w-lg w-full transform transition-all">
              <h3 className="text-2xl font-bold text-gray-900 mb-6">Yeni Duyuru Yayınla</h3>
              <form onSubmit={handleAdd} className="space-y-4">
                <div>
                  <label className="block text-sm font-semibold text-gray-700 mb-1">Başlık</label>
                  <input required value={title} onChange={e=>setTitle(e.target.value)} type="text" className="w-full px-4 py-3 rounded-xl bg-gray-50 border focus:border-green-600 outline-none text-gray-800" placeholder="Örn: Su Kesintisi" />
                </div>
                <div>
                  <label className="block text-sm font-semibold text-gray-700 mb-1">İçerik</label>
                  <textarea required value={content} onChange={e=>setContent(e.target.value)} rows="5" className="w-full px-4 py-3 rounded-xl bg-gray-50 border focus:border-green-600 outline-none text-gray-800 resize-none" placeholder="Duyuru metnini girin..."></textarea>
                </div>
                <div className="flex gap-3 pt-4">
                  <button type="button" onClick={() => setShowModal(false)} className="flex-1 bg-gray-100 hover:bg-gray-200 text-gray-800 font-semibold py-3 rounded-xl">İptal</button>
                  <button type="submit" className="flex-1 bg-[var(--color-brand-primary)] hover:bg-green-800 text-white font-semibold py-3 rounded-xl shadow-lg">Yayınla</button>
                </div>
              </form>
            </div>
          </div>
        )}
      </main>
    </div>
  );
};
export default AdminAnnouncements;
