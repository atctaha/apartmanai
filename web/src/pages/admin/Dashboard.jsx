import { useState, useEffect } from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { TrendingUp, TrendingDown, DollarSign, Activity, AlertCircle, CreditCard } from 'lucide-react';
import Sidebar from '../../components/Sidebar';
import axios from 'axios';

// Mock veriler (Eğer backend kapalıysa/boşsa çalışsın diye)
const mockChartData = [
  { name: 'Oca', Gelir: 4000, Gider: 2400 },
  { name: 'Şub', Gelir: 5000, Gider: 2800 },
  { name: 'Mar', Gelir: 4500, Gider: 3200 },
  { name: 'Nis', Gelir: 5200, Gider: 2900 },
  { name: 'May', Gelir: 4800, Gider: 3500 },
  { name: 'Haz', Gelir: 5600, Gider: 3800 },
];

const mockRequests = [
  { resident_name: 'Ayşe K.', apartment_number: 'D.3', subject: 'Asansör arızası', status: 'Açık' },
  { resident_name: 'Murat T.', apartment_number: 'D.7', subject: 'Otopark düzenlemesi', status: 'İnceleniyor' },
  { resident_name: 'Zeynep A.', apartment_number: 'D.12', subject: 'Bahçe aydınlatma', status: 'Çözüldü' },
];

const AdminDashboard = () => {
  const [stats, setStats] = useState({
    total_dues_expected: 0,
    collected_dues: 0,
    unpaid_dues: 0,
    open_requests: 0,
    total_expenses: 0,
    net_balance: 0
  });

  const user = JSON.parse(localStorage.getItem('user') || '{}');

  useEffect(() => {
    // Backend'den gerçek veri çekme denemesi (Açık değilse mock statlar veya 0 kalır)
    const fetchStats = async () => {
      try {
        const token = localStorage.getItem('token');
        const res = await axios.get('http://localhost:5001/api/admin/dashboard', {
          headers: { Authorization: `Bearer ${token}` }
        });
        setStats(res.data);
      } catch (err) {
        console.log("Using default/mock dashboard data because backend is empty/unreachable");
        // Demo amaçlı sahte değerler
        setStats({
          collected_dues: 48250,
          total_dues_expected: 61850,
          unpaid_dues: 8100,
          open_requests: 3,
          net_balance: 48250
        });
      }
    };
    fetchStats();
  }, []);

  const tahsilatOrani = stats.total_dues_expected > 0 
    ? Math.round((stats.collected_dues / stats.total_dues_expected) * 100) 
    : 78; // 78% mock

  return (
    <div className="flex h-screen bg-[var(--color-brand-bg)] w-full">
      <Sidebar role="admin" />
      
      <main className="ml-64 flex-1 overflow-y-auto w-full">
        {/* Header */}
        <header className="bg-white border-b border-gray-100 flex justify-between items-center px-10 py-5 sticky top-0 z-10">
          <h2 className="text-2xl font-bold text-gray-800">Dashboard</h2>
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
          
          {/* Stats Cards */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            <StatCard 
              icon={<DollarSign size={24} className="text-green-600" />}
              iconBg="bg-green-50"
              title="TOPLAM KASA"
              value={`₺${stats.collected_dues.toLocaleString('tr-TR')}`}
              desc="Güncel bakiye"
            />
            <StatCard 
              icon={<Activity size={24} className="text-blue-600" />}
              iconBg="bg-blue-50"
              title="TAHSİLAT ORANI"
              value={`%${tahsilatOrani}`}
              desc="Bu ay 32 / 41 daire"
            />
            <StatCard 
              icon={<AlertCircle size={24} className="text-orange-600" />}
              iconBg="bg-orange-50"
              title="AÇIK TALEPLER"
              value={stats.open_requests || 3}
              desc="1 acil öncelikli"
            />
            <StatCard 
              icon={<CreditCard size={24} className="text-red-500" />}
              iconBg="bg-red-50"
              title="ÖDENMEMİŞ AİDAT"
              value={`₺${stats.unpaid_dues.toLocaleString('tr-TR')}`}
              desc="9 daire borçlu"
            />
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
            {/* Chart */}
            <div className="lg:col-span-2 bg-white rounded-2xl p-6 shadow-sm border border-gray-100">
              <div className="flex justify-between items-center mb-6">
                <h3 className="text-lg font-bold text-gray-800">Aylık Gelir - Gider</h3>
                <span className="px-3 py-1 bg-gray-50 text-gray-600 text-sm font-medium rounded-lg border border-gray-200">2025</span>
              </div>
              <div className="h-72">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={mockChartData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#E5E7EB" />
                    <XAxis dataKey="name" axisLine={false} tickLine={false} tick={{fill: '#6B7280', fontSize: 13}} dy={10} />
                    <YAxis axisLine={false} tickLine={false} tick={{fill: '#6B7280', fontSize: 13}} />
                    <Tooltip cursor={{fill: '#F3F4F6'}} contentStyle={{borderRadius: '12px', border: 'none', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)'}} />
                    <Legend iconType="circle" wrapperStyle={{paddingTop: '20px'}} />
                    <Bar dataKey="Gelir" fill="var(--color-brand-primary)" radius={[4, 4, 0, 0]} maxBarSize={30} />
                    <Bar dataKey="Gider" fill="#D5D0C5" radius={[4, 4, 0, 0]} maxBarSize={30} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            {/* Recent Requests */}
            <div className="bg-white rounded-2xl p-6 shadow-sm border border-gray-100 flex flex-col">
              <div className="flex justify-between items-center mb-6">
                <h3 className="text-lg font-bold text-gray-800">Son Talepler</h3>
                <button className="text-sm font-medium text-gray-600 border border-gray-200 px-3 py-1.5 rounded-lg hover:bg-gray-50 transition-colors">Tümünü Gör</button>
              </div>
              <div className="flex-1 overflow-x-auto">
                <table className="w-full text-sm text-left">
                  <thead className="text-xs text-gray-500 uppercase bg-gray-50/50 border-y border-gray-100">
                    <tr>
                      <th className="px-2 py-3 font-semibold">Sakin</th>
                      <th className="px-2 py-3 font-semibold">Konu</th>
                      <th className="px-2 py-3 font-semibold text-right">Durum</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-gray-50">
                    {mockRequests.map((req, idx) => (
                      <tr key={idx} className="hover:bg-gray-50/50 transition-colors">
                        <td className="px-2 py-4 font-medium text-gray-800">{req.apartment_number} - {req.resident_name}</td>
                        <td className="px-2 py-4 text-gray-600 truncate max-w-[120px]">{req.subject}</td>
                        <td className="px-2 py-4 text-right">
                          <span className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold ${
                            req.status === 'Açık' ? 'bg-orange-50 text-orange-600' :
                            req.status === 'İnceleniyor' ? 'bg-blue-50 text-blue-600' :
                            'bg-green-50 text-green-600'
                          }`}>
                            <span className={`w-1.5 h-1.5 rounded-full ${
                              req.status === 'Açık' ? 'bg-orange-500' :
                              req.status === 'İnceleniyor' ? 'bg-blue-500' :
                              'bg-green-500'
                            }`}></span>
                            {req.status}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

          </div>
        </div>
      </main>
    </div>
  );
};

const StatCard = ({ icon, iconBg, title, value, desc }) => (
  <div className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100 flex flex-col justify-between">
    <div className={`w-12 h-12 rounded-xl flex items-center justify-center mb-4 ${iconBg}`}>
      {icon}
    </div>
    <h4 className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-1">{title}</h4>
    <p className="text-3xl font-bold text-gray-900 mb-2">{value}</p>
    <p className="text-sm text-gray-500">{desc}</p>
  </div>
);

export default AdminDashboard;
