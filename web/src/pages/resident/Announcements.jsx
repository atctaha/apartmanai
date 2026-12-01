import { useState, useEffect } from 'react';
import Sidebar from '../../components/Sidebar';
import { Bell } from 'lucide-react';
import axios from 'axios';

const ResidentAnnouncements = () => {
  const [announcements, setAnnouncements] = useState([]);
  const [loading, setLoading] = useState(true);

  const fetchAnnouncements = async () => {
    try {
      setLoading(true);
      const token = localStorage.getItem('token');
      const res = await axios.get('http://localhost:5001/api/resident/announcements', {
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

  return (
    <div className="flex h-screen bg-[var(--color-brand-bg)] w-full">
      <Sidebar role="resident" />
      <main className="ml-64 flex-1 overflow-y-auto w-full relative">
        <header className="bg-white border-b border-gray-100 flex justify-between items-center px-10 py-5 sticky top-0 z-10">
          <h2 className="text-2xl font-bold text-gray-800">Site Duyuruları</h2>
        </header>

        <div className="p-10 max-w-5xl mx-auto space-y-6">
          {loading ? (
             <div className="text-center p-10 text-gray-500">Yükleniyor...</div>
          ) : announcements.length === 0 ? (
             <div className="text-center p-10 text-gray-500 bg-white rounded-2xl border border-gray-100 shadow-sm">Henüz yayınlanmış bir duyuru bulunmuyor.</div>
          ) : announcements.map(ann => (
            <div key={ann.id} className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100 border-l-4 border-l-[var(--color-brand-primary)]">
              <div className="flex justify-between items-start mb-2">
                <h3 className="text-lg font-bold text-gray-900 flex items-center gap-2">
                  <Bell size={18} className="text-[var(--color-brand-primary)]" /> {ann.title}
                </h3>
                <span className="text-xs font-semibold text-gray-400 bg-gray-50 px-3 py-1 rounded-full">
                  {new Date(ann.created_at).toLocaleDateString('tr-TR')}
                </span>
              </div>
              <p className="text-gray-700 mt-2">{ann.content}</p>
            </div>
          ))}
        </div>
      </main>
    </div>
  );
};
export default ResidentAnnouncements;
