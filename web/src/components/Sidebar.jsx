import { NavLink, useNavigate, useLocation } from 'react-router-dom';
import { LayoutDashboard, MessageSquare, DollarSign, BrainCircuit, Users, LogOut, FileText, Bell, QrCode, BarChart3 } from 'lucide-react';

const Sidebar = ({ role }) => {
  const navigate = useNavigate();
  const location = useLocation();

  const adminMenu = [
    { name: 'Dashboard', path: '/admin/dashboard', icon: <LayoutDashboard size={20} /> },
    { name: 'Anketler', path: '/admin/polls', icon: <BarChart3 size={20} /> },
    { name: 'Duyurular', path: '/admin/announcements', icon: <Bell size={20} /> },
    { name: 'Talep Yönetimi', path: '/admin/requests', icon: <MessageSquare size={20} /> },
    { name: 'Aidat & Finans', path: '/admin/finance', icon: <DollarSign size={20} /> },
    { name: 'AI Fatura Analizi', path: '/admin/invoice-ai', icon: <BrainCircuit size={20} /> },
    { name: 'Sakin Listesi', path: '/admin/residents', icon: <Users size={20} /> },
  ];

  const residentMenu = [
    { name: 'Borç Durumu', path: '/resident/dashboard', icon: <DollarSign size={20} /> },
    { name: 'Anketler', path: '/resident/polls', icon: <BarChart3 size={20} /> },
    { name: 'Misafir Kodları', path: '/resident/visitor-codes', icon: <QrCode size={20} /> },
    { name: 'Duyurular', path: '/resident/announcements', icon: <Bell size={20} /> },
    { name: 'Talepler & Şikayetler', path: '/resident/all-requests', icon: <MessageSquare size={20} /> },
  ];

  const menu = role === 'admin' ? adminMenu : residentMenu;

  const handleLogout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    navigate('/login');
  };

  return (
    <div className="w-64 bg-[var(--color-brand-sidebar)] text-white h-screen flex flex-col fixed left-0 top-0">
      <div className="p-6">
        <h1 className="text-2xl font-bold tracking-tight">AptiSafe <span className="text-green-400">AI</span></h1>
        <p className="text-xs text-gray-400 mt-1 uppercase tracking-wider">{role === 'admin' ? 'YÖNETİCİ PANELİ' : 'SAKİN PANELİ'}</p>
      </div>

      <div className="flex-1 mt-6">
        <div className="px-4 mb-2">
          <p className="text-xs text-gray-500 uppercase tracking-wider font-semibold">Ana Menü</p>
        </div>
        <nav className="px-4 space-y-1">
          {menu.map((item, idx) => {
            const isActive = location.pathname.startsWith(item.path.split('?')[0]);
            return (
              <NavLink
                key={idx}
                to={item.path}
                className={`flex items-center gap-3 px-4 py-3 rounded-xl transition-all ${
                  isActive ? 'bg-[var(--color-brand-primary)] text-white shadow-lg' : 'text-gray-400 hover:text-white hover:bg-white/5'
                }`}
              >
                {item.icon}
                <span className="font-medium text-sm">{item.name}</span>
              </NavLink>
            );
          })}
        </nav>
      </div>

      <div className="p-4 border-t border-white/10">
        <button 
          onClick={handleLogout}
          className="flex items-center gap-3 px-4 py-3 text-gray-400 hover:text-white hover:bg-white/5 rounded-xl w-full transition-all"
        >
          <LogOut size={20} />
          <span className="font-medium text-sm">Çıkış Yap</span>
        </button>
      </div>
    </div>
  );
};

export default Sidebar;
