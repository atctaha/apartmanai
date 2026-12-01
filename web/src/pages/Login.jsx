import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';
import { LogIn } from 'lucide-react';

const Login = () => {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const handleLogin = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    // For demo purposes and testing if backend is not ready, mock login:
    // navigate('/admin/dashboard')

    try {
      const res = await axios.post('http://localhost:5001/api/auth/login', { email, password });
      localStorage.setItem('token', res.data.token);
      localStorage.setItem('user', JSON.stringify(res.data.user));

      if(res.data.user.role === 'admin') {
        navigate('/admin/dashboard');
      } else {
        navigate('/resident/dashboard');
      }
    } catch (err) {
      console.error('Login error:', err);
      if (err.response) {
        // Backend'den gelen hata mesajı
        setError(err.response.data.message || 'Geçersiz e-posta veya şifre.');
      } else if (err.request) {
        // Backend'e ulaşılamadı
        setError('Sunucuya bağlanılamıyor. Backend çalıştığından emin olun.');
      } else {
        // Başka bir hata
        setError('Bir hata oluştu. Lütfen tekrar deneyin.');
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-[var(--color-brand-bg)] flex items-center justify-center p-4">
      <div className="bg-white rounded-3xl shadow-xl w-full max-w-md p-8 border border-gray-100 relative overflow-hidden">
        {/* Decorative elements */}
        <div className="absolute top-0 right-0 w-32 h-32 bg-green-50 rounded-bl-full -z-10 opacity-70"></div>
        <div className="absolute bottom-0 left-0 w-24 h-24 bg-red-50 rounded-tr-full -z-10 opacity-70"></div>

        <div className="text-center mb-10">
          <h1 className="text-4xl font-black text-gray-900 tracking-tight">AptiSafe <span className="text-[var(--color-brand-primary)]">AI</span></h1>
          <p className="text-gray-500 mt-2 text-sm">Akıllı Apartman Yönetim Sistemi</p>
        </div>

        {error && <div className="bg-red-50 text-red-600 p-3 rounded-lg text-sm mb-6 text-center">{error}</div>}

        <form onSubmit={handleLogin} className="space-y-5">
          <div>
            <label className="block text-sm font-semibold text-gray-700 mb-1">E-posta Adresi</label>
            <input 
              type="email" 
              className="w-full px-4 py-3 rounded-xl bg-gray-50 border-transparent focus:border-[var(--color-brand-primary)] focus:bg-white focus:ring-0 transition-all outline-none border text-gray-800"
              placeholder="admin@aptisafe.com"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />
          </div>
          <div>
            <label className="block text-sm font-semibold text-gray-700 mb-1">Şifre</label>
            <input 
              type="password" 
              className="w-full px-4 py-3 rounded-xl bg-gray-50 border-transparent focus:border-[var(--color-brand-primary)] focus:bg-white focus:ring-0 transition-all outline-none border text-gray-800"
              placeholder="••••••••"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
          </div>

          <button 
            type="submit" 
            disabled={loading}
            className="w-full bg-[var(--color-brand-primary)] hover:bg-green-800 text-white font-semibold py-3.5 rounded-xl transition-all shadow-lg hover:shadow-green-900/20 active:scale-[0.98] flex justify-center items-center gap-2 mt-4"
          >
            {loading ? 'Giriş yapılıyor...' : <><LogIn size={20} /> Sisteme Giriş Yap</>}
          </button>
        </form>

        <div className="mt-8 text-center border-t border-gray-100 pt-6">
          <p className="text-xs text-gray-400">Veritabanı bağlantısı yoksa <b>admin@aptisafe.com / admin123</b> ile test için backend üzerinden kurulum yapabilirsiniz.</p>
        </div>
      </div>
    </div>
  );
};

export default Login;
