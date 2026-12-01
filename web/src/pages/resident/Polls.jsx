import { useState, useEffect } from 'react';
import Sidebar from '../../components/Sidebar';
import { BarChart3, Clock, Users, CheckCircle } from 'lucide-react';
import axios from 'axios';

const ResidentPolls = () => {
  const user = JSON.parse(localStorage.getItem('user') || '{"name":"Ayşe Kaya"}');
  const [polls, setPolls] = useState([]);
  const [loading, setLoading] = useState(true);

  const fetchPolls = async () => {
    try {
      setLoading(true);
      const token = localStorage.getItem('token');
      const res = await axios.get('http://localhost:5001/api/resident/polls', {
        headers: { Authorization: `Bearer ${token}` }
      });
      setPolls(res.data);
    } catch (err) {
      console.error('Anketler yüklenirken hata:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchPolls();
  }, []);

  const handleVote = async (pollId, optionId) => {
    try {
      const token = localStorage.getItem('token');
      await axios.post(`http://localhost:5001/api/resident/polls/${pollId}/vote`, {
        option_id: optionId
      }, {
        headers: { Authorization: `Bearer ${token}` }
      });

      fetchPolls();
      alert('Oyunuz başarıyla kaydedildi!');
    } catch (err) {
      alert(err.response?.data?.message || 'Oy verilirken hata oluştu');
    }
  };

  const getPercentage = (voteCount, total) => {
    if (total === 0) return 0;
    return Math.round((voteCount / total) * 100);
  };

  const getRemainingTime = (endDate) => {
    const now = new Date();
    const end = new Date(endDate);
    const diff = end - now;

    if (diff <= 0) return 'Süresi dolmuş';

    const days = Math.floor(diff / (1000 * 60 * 60 * 24));
    const hours = Math.floor((diff % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60));

    if (days > 0) return `${days} gün ${hours} saat kaldı`;
    return `${hours} saat kaldı`;
  };

  return (
    <div className="flex h-screen bg-[var(--color-brand-bg)] w-full">
      <Sidebar role="resident" />

      <main className="ml-64 flex-1 overflow-y-auto w-full">
        <header className="bg-white border-b border-gray-100 flex justify-between items-center px-10 py-5 sticky top-0 z-10">
          <div className="flex items-center gap-3">
            <BarChart3 className="text-[var(--color-brand-primary)]" size={28} />
            <h2 className="text-2xl font-bold text-gray-800">Anketler</h2>
          </div>
          <div className="text-right">
            <p className="text-sm font-semibold text-gray-800">{user.name}</p>
            <p className="text-xs text-gray-500">Daire {user.apartment_number}</p>
          </div>
        </header>

        <div className="p-10 max-w-5xl mx-auto">
          {loading ? (
            <div className="text-center py-20 text-gray-500">Yükleniyor...</div>
          ) : polls.length === 0 ? (
            <div className="bg-white rounded-2xl shadow-sm border border-gray-100 p-20 text-center">
              <BarChart3 size={64} className="mx-auto text-gray-300 mb-4" />
              <h3 className="text-xl font-bold text-gray-800 mb-2">Aktif anket bulunmuyor</h3>
              <p className="text-gray-500">Yönetim tarafından anket oluşturulduğunda burada görünecektir</p>
            </div>
          ) : (
            <div className="space-y-6">
              {polls.map((poll) => {
                const hasVoted = poll.has_voted;
                return (
                  <div key={poll.id} className="bg-white rounded-2xl shadow-sm border border-gray-100 p-6">
                    <div className="mb-4">
                      <div className="flex items-start justify-between mb-2">
                        <h3 className="text-xl font-bold text-gray-800 flex-1">{poll.title}</h3>
                        {hasVoted && (
                          <span className="bg-green-100 text-green-700 px-3 py-1 rounded-full text-xs font-bold flex items-center gap-1">
                            <CheckCircle size={14} /> Oy Verildi
                          </span>
                        )}
                      </div>
                      {poll.description && (
                        <p className="text-gray-600 mb-3">{poll.description}</p>
                      )}
                      <div className="flex items-center gap-6 text-sm text-gray-500">
                        <div className="flex items-center gap-2">
                          <Users size={16} />
                          <span>{poll.total_votes} oy</span>
                        </div>
                        <div className="flex items-center gap-2">
                          <Clock size={16} />
                          <span>{getRemainingTime(poll.end_date)}</span>
                        </div>
                      </div>
                    </div>

                    <div className="space-y-3">
                      {poll.options.map((option) => {
                        const percentage = getPercentage(option.vote_count, poll.total_votes);
                        const isUserChoice = hasVoted && poll.user_vote_option_id === option.id;

                        return (
                          <div key={option.id} className="relative">
                            {hasVoted ? (
                              // Oy verildiyse sonuçları göster
                              <div className={`bg-gray-50 rounded-lg p-4 border-2 ${
                                isUserChoice ? 'border-[var(--color-brand-primary)] bg-green-50' : 'border-transparent'
                              }`}>
                                <div className="flex justify-between items-center mb-2">
                                  <span className={`font-medium ${isUserChoice ? 'text-[var(--color-brand-primary)] font-bold' : 'text-gray-800'}`}>
                                    {option.option_text}
                                    {isUserChoice && ' (Seçiminiz)'}
                                  </span>
                                  <span className="text-sm font-bold text-gray-600">
                                    {option.vote_count} oy ({percentage}%)
                                  </span>
                                </div>
                                <div className="w-full bg-gray-200 rounded-full h-2">
                                  <div
                                    className={`h-2 rounded-full transition-all ${
                                      isUserChoice ? 'bg-[var(--color-brand-primary)]' : 'bg-gray-400'
                                    }`}
                                    style={{ width: `${percentage}%` }}
                                  ></div>
                                </div>
                              </div>
                            ) : (
                              // Oy verilmemişse buton göster
                              <button
                                onClick={() => handleVote(poll.id, option.id)}
                                className="w-full bg-gray-50 hover:bg-[var(--color-brand-primary)] hover:text-white rounded-lg p-4 text-left transition-all border-2 border-transparent hover:border-[var(--color-brand-primary)] font-medium text-gray-800 hover:shadow-lg"
                              >
                                {option.option_text}
                              </button>
                            )}
                          </div>
                        );
                      })}
                    </div>

                    {!hasVoted && (
                      <div className="mt-4 p-3 bg-blue-50 border border-blue-200 rounded-lg text-sm text-blue-800">
                        <strong>Not:</strong> Bir seçeneğe tıklayarak oy verebilirsiniz. Oyunuz verildikten sonra değiştirilemez.
                      </div>
                    )}
                  </div>
                );
              })}
            </div>
          )}
        </div>
      </main>
    </div>
  );
};

export default ResidentPolls;
