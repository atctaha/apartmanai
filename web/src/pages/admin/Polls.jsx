import { useState, useEffect } from 'react';
import Sidebar from '../../components/Sidebar';
import { BarChart3, Plus, X, Clock, Users, Trash2, Eye } from 'lucide-react';
import axios from 'axios';

const Polls = () => {
  const [polls, setPolls] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [showResultsModal, setShowResultsModal] = useState(false);
  const [selectedPoll, setSelectedPoll] = useState(null);

  // Create form states
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [durationDays, setDurationDays] = useState(7);
  const [options, setOptions] = useState(['', '']);

  const fetchPolls = async () => {
    try {
      setLoading(true);
      const token = localStorage.getItem('token');
      const res = await axios.get('http://localhost:5001/api/admin/polls', {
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

  const handleCreatePoll = async (e) => {
    e.preventDefault();

    const validOptions = options.filter(opt => opt.trim() !== '');
    if (validOptions.length < 2) {
      alert('En az 2 seçenek girmelisiniz');
      return;
    }

    try {
      const token = localStorage.getItem('token');
      await axios.post('http://localhost:5001/api/admin/polls', {
        title,
        description,
        duration_days: durationDays,
        options: validOptions
      }, {
        headers: { Authorization: `Bearer ${token}` }
      });

      setShowCreateModal(false);
      setTitle('');
      setDescription('');
      setDurationDays(7);
      setOptions(['', '']);
      fetchPolls();
      alert('Anket başarıyla oluşturuldu');
    } catch (err) {
      alert(err.response?.data?.message || 'Anket oluşturulurken hata oluştu');
    }
  };

  const handleAddOption = () => {
    setOptions([...options, '']);
  };

  const handleOptionChange = (index, value) => {
    const newOptions = [...options];
    newOptions[index] = value;
    setOptions(newOptions);
  };

  const handleRemoveOption = (index) => {
    if (options.length > 2) {
      const newOptions = options.filter((_, i) => i !== index);
      setOptions(newOptions);
    }
  };

  const handleDeletePoll = async (pollId) => {
    if (!confirm('Bu anketi silmek istediğinize emin misiniz?')) return;

    try {
      const token = localStorage.getItem('token');
      await axios.delete(`http://localhost:5001/api/admin/polls/${pollId}`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      fetchPolls();
    } catch (err) {
      alert('Anket silinirken hata oluştu');
    }
  };

  const handleViewResults = async (poll) => {
    try {
      const token = localStorage.getItem('token');
      const res = await axios.get(`http://localhost:5001/api/admin/polls/${poll.id}`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setSelectedPoll(res.data);
      setShowResultsModal(true);
    } catch (err) {
      alert('Anket detayları yüklenirken hata oluştu');
    }
  };

  const getPercentage = (voteCount, total) => {
    if (total === 0) return 0;
    return Math.round((voteCount / total) * 100);
  };

  return (
    <div className="flex h-screen bg-[var(--color-brand-bg)] w-full">
      <Sidebar role="admin" />

      <main className="ml-64 flex-1 overflow-y-auto w-full">
        <header className="bg-white border-b border-gray-100 flex justify-between items-center px-10 py-5 sticky top-0 z-10">
          <div className="flex items-center gap-3">
            <BarChart3 className="text-[var(--color-brand-primary)]" size={28} />
            <h2 className="text-2xl font-bold text-gray-800">Anket Yönetimi</h2>
          </div>
          <button
            onClick={() => setShowCreateModal(true)}
            className="flex items-center gap-2 bg-[var(--color-brand-primary)] text-white px-5 py-2.5 rounded-xl hover:bg-green-800 transition-all font-semibold shadow-lg"
          >
            <Plus size={20} /> Yeni Anket Oluştur
          </button>
        </header>

        <div className="p-10 max-w-7xl mx-auto">
          {loading ? (
            <div className="text-center py-20 text-gray-500">Yükleniyor...</div>
          ) : polls.length === 0 ? (
            <div className="bg-white rounded-2xl shadow-sm border border-gray-100 p-20 text-center">
              <BarChart3 size={64} className="mx-auto text-gray-300 mb-4" />
              <h3 className="text-xl font-bold text-gray-800 mb-2">Henüz anket oluşturmadınız</h3>
              <p className="text-gray-500 mb-6">Sakinler için anket oluşturun</p>
              <button
                onClick={() => setShowCreateModal(true)}
                className="bg-[var(--color-brand-primary)] text-white px-6 py-3 rounded-xl hover:bg-green-800 transition-all font-semibold"
              >
                <Plus size={20} className="inline mr-2" /> İlk Anketi Oluştur
              </button>
            </div>
          ) : (
            <div className="space-y-6">
              {polls.map((poll) => (
                <div key={poll.id} className="bg-white rounded-2xl shadow-sm border border-gray-100 p-6">
                  <div className="flex justify-between items-start mb-4">
                    <div className="flex-1">
                      <h3 className="text-xl font-bold text-gray-800 mb-2">{poll.title}</h3>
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
                          <span>Bitiş: {new Date(poll.end_date).toLocaleDateString('tr-TR')}</span>
                        </div>
                        <span className={`px-3 py-1 rounded-full text-xs font-bold ${
                          poll.is_active ? 'bg-green-100 text-green-700' : 'bg-gray-100 text-gray-600'
                        }`}>
                          {poll.is_active ? 'Aktif' : 'Sona Erdi'}
                        </span>
                      </div>
                    </div>
                    <div className="flex gap-2">
                      <button
                        onClick={() => handleViewResults(poll)}
                        className="bg-blue-50 text-blue-600 px-4 py-2 rounded-lg hover:bg-blue-100 transition-all flex items-center gap-2 font-semibold"
                      >
                        <Eye size={16} /> Sonuçlar
                      </button>
                      <button
                        onClick={() => handleDeletePoll(poll.id)}
                        className="bg-red-50 text-red-600 px-4 py-2 rounded-lg hover:bg-red-100 transition-all"
                      >
                        <Trash2 size={16} />
                      </button>
                    </div>
                  </div>

                  <div className="space-y-2">
                    {poll.options.map((option) => {
                      const percentage = getPercentage(option.vote_count, poll.total_votes);
                      return (
                        <div key={option.id} className="bg-gray-50 rounded-lg p-3">
                          <div className="flex justify-between items-center mb-2">
                            <span className="font-medium text-gray-800">{option.option_text}</span>
                            <span className="text-sm font-bold text-gray-600">{option.vote_count} oy ({percentage}%)</span>
                          </div>
                          <div className="w-full bg-gray-200 rounded-full h-2">
                            <div
                              className="bg-[var(--color-brand-primary)] h-2 rounded-full transition-all"
                              style={{ width: `${percentage}%` }}
                            ></div>
                          </div>
                        </div>
                      );
                    })}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </main>

      {/* Create Poll Modal */}
      {showCreateModal && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4 overflow-y-auto">
          <div className="bg-white rounded-2xl shadow-2xl max-w-2xl w-full p-8 my-8">
            <div className="flex justify-between items-center mb-6">
              <h3 className="text-2xl font-bold text-gray-800">Yeni Anket Oluştur</h3>
              <button onClick={() => setShowCreateModal(false)} className="text-gray-400 hover:text-gray-600">
                <X size={24} />
              </button>
            </div>

            <form onSubmit={handleCreatePoll} className="space-y-4">
              <div>
                <label className="block text-sm font-semibold text-gray-700 mb-2">Anket Başlığı *</label>
                <input
                  type="text"
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                  required
                  className="w-full px-4 py-3 rounded-lg border border-gray-300 focus:outline-none focus:ring-2 focus:ring-green-500"
                  placeholder="Site bahçesine çocuk parkı yapılsın mı?"
                />
              </div>

              <div>
                <label className="block text-sm font-semibold text-gray-700 mb-2">Açıklama (Opsiyonel)</label>
                <textarea
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                  rows={3}
                  className="w-full px-4 py-3 rounded-lg border border-gray-300 focus:outline-none focus:ring-2 focus:ring-green-500"
                  placeholder="Anket hakkında ek bilgi..."
                />
              </div>

              <div>
                <label className="block text-sm font-semibold text-gray-700 mb-2">Süre</label>
                <select
                  value={durationDays}
                  onChange={(e) => setDurationDays(e.target.value)}
                  className="w-full px-4 py-3 rounded-lg border border-gray-300 focus:outline-none focus:ring-2 focus:ring-green-500"
                >
                  <option value="1">1 Gün</option>
                  <option value="3">3 Gün</option>
                  <option value="7">1 Hafta</option>
                  <option value="14">2 Hafta</option>
                  <option value="30">1 Ay</option>
                </select>
              </div>

              <div>
                <label className="block text-sm font-semibold text-gray-700 mb-2">Seçenekler (En az 2) *</label>
                <div className="space-y-2">
                  {options.map((option, index) => (
                    <div key={index} className="flex gap-2">
                      <input
                        type="text"
                        value={option}
                        onChange={(e) => handleOptionChange(index, e.target.value)}
                        required
                        className="flex-1 px-4 py-3 rounded-lg border border-gray-300 focus:outline-none focus:ring-2 focus:ring-green-500"
                        placeholder={`Seçenek ${index + 1}`}
                      />
                      {options.length > 2 && (
                        <button
                          type="button"
                          onClick={() => handleRemoveOption(index)}
                          className="bg-red-50 text-red-600 px-4 py-3 rounded-lg hover:bg-red-100 transition-all"
                        >
                          <X size={20} />
                        </button>
                      )}
                    </div>
                  ))}
                </div>
                <button
                  type="button"
                  onClick={handleAddOption}
                  className="mt-2 text-[var(--color-brand-primary)] font-semibold text-sm hover:underline"
                >
                  + Seçenek Ekle
                </button>
              </div>

              <button
                type="submit"
                className="w-full bg-[var(--color-brand-primary)] text-white px-6 py-3 rounded-xl hover:bg-green-800 transition-all font-bold text-lg"
              >
                Anketi Oluştur
              </button>
            </form>
          </div>
        </div>
      )}

      {/* Results Modal */}
      {showResultsModal && selectedPoll && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4 overflow-y-auto">
          <div className="bg-white rounded-2xl shadow-2xl max-w-3xl w-full p-8 my-8">
            <div className="flex justify-between items-center mb-6">
              <h3 className="text-2xl font-bold text-gray-800">Anket Sonuçları</h3>
              <button onClick={() => setShowResultsModal(false)} className="text-gray-400 hover:text-gray-600">
                <X size={24} />
              </button>
            </div>

            <div className="mb-6">
              <h4 className="text-xl font-bold text-gray-800 mb-2">{selectedPoll.title}</h4>
              {selectedPoll.description && (
                <p className="text-gray-600 mb-3">{selectedPoll.description}</p>
              )}
              <p className="text-sm text-gray-500">Toplam Oy: {selectedPoll.total_votes}</p>
            </div>

            <div className="space-y-3 mb-6">
              {selectedPoll.options.map((option) => {
                const percentage = getPercentage(option.vote_count, selectedPoll.total_votes);
                return (
                  <div key={option.id} className="bg-gray-50 rounded-lg p-4">
                    <div className="flex justify-between items-center mb-2">
                      <span className="font-bold text-gray-800">{option.option_text}</span>
                      <span className="text-lg font-bold text-[var(--color-brand-primary)]">
                        {option.vote_count} oy ({percentage}%)
                      </span>
                    </div>
                    <div className="w-full bg-gray-200 rounded-full h-3">
                      <div
                        className="bg-[var(--color-brand-primary)] h-3 rounded-full transition-all"
                        style={{ width: `${percentage}%` }}
                      ></div>
                    </div>
                  </div>
                );
              })}
            </div>

            {selectedPoll.voters && selectedPoll.voters.length > 0 && (
              <div>
                <h4 className="text-lg font-bold text-gray-800 mb-3">Oy Veren Sakinler</h4>
                <div className="bg-gray-50 rounded-lg p-4 max-h-60 overflow-y-auto">
                  <table className="w-full text-sm">
                    <thead className="border-b border-gray-200">
                      <tr>
                        <th className="text-left py-2 font-semibold text-gray-700">Sakin</th>
                        <th className="text-left py-2 font-semibold text-gray-700">Daire</th>
                        <th className="text-left py-2 font-semibold text-gray-700">Seçim</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-gray-200">
                      {selectedPoll.voters.map((voter, idx) => (
                        <tr key={idx}>
                          <td className="py-2 text-gray-800">{voter.user_name}</td>
                          <td className="py-2 text-gray-600">{voter.apartment_number}</td>
                          <td className="py-2 text-gray-800 font-medium">{voter.option_text}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default Polls;
