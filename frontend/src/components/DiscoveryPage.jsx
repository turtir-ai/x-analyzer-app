
import React, { useState, useEffect } from 'react';
import axios from 'axios';
import ProfileDetail from './ProfileDetail';
import ProfileStatsChart from './ProfileStatsChart';


export default function DiscoveryPage() {
  const [profiles, setProfiles] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [discoveryStatus, setDiscoveryStatus] = useState('');
  const [selectedProfile, setSelectedProfile] = useState(null);

  // Keşif başlat
  const startDiscovery = async () => {
    setLoading(true);
    setError('');
    try {
      // const res = await axios.post('http://127.0.0.1:5000/start-discovery');
      // Otomatik keşif başlatma endpointi yoksa, bu buton pasif kalabilir veya ileride eklenebilir.
      setDiscoveryStatus('Otonom keşif backend tarafından yönetiliyor.');
      setDiscoveryStatus(res.data.status);
    } catch (err) {
      setError('Keşif başlatılamadı.');
    }
    setLoading(false);
  };

  // Profilleri çek

  const fetchProfiles = async () => {
    try {
      const res = await axios.get('http://127.0.0.1:5000/profiles');
      // API'den gelen veriyi normalize et
      setProfiles(Array.isArray(res.data) ? res.data.map(p => ({
        ...p,
        category: (p.llm_classification || '').replace(/\.|,/g, '').trim(),
        stat_score: p.analysis_data?.stat_score || p.stat_score,
        bot_risk_score: p.analysis_data?.bot_risk_score || p.bot_risk_score,
        sentiment_scores: p.analysis_data?.sentiment_scores || p.sentiment_scores,
      })) : []);
    } catch (err) {
      setError('Profiller alınamadı.');
    }
  };

  useEffect(() => {
    fetchProfiles();
    const interval = setInterval(fetchProfiles, 5000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="p-6">
      <h2 className="text-2xl font-bold mb-4">Keşif Modu</h2>
      <button
        className="bg-blue-600 text-white px-4 py-2 rounded mb-4"
        onClick={startDiscovery}
        disabled={loading}
      >
        {loading ? 'Başlatılıyor...' : 'Keşfi Başlat'}
      </button>
      {discoveryStatus && <div className="mb-2 text-green-700">{discoveryStatus}</div>}
      {error && <div className="mb-2 text-red-600">{error}</div>}
      <h3 className="text-xl font-semibold mt-6 mb-2">Keşfedilen Profiller</h3>
      <ProfileStatsChart profiles={profiles} />
      <div className="overflow-x-auto">
        <table className="min-w-full border">
          <thead>
            <tr className="bg-gray-100">
              <th className="px-4 py-2 border">Kullanıcı Adı</th>
              <th className="px-4 py-2 border">Etiket</th>
              <th className="px-4 py-2 border">Stat Skoru</th>
              <th className="px-4 py-2 border">Bot Risk Skoru</th>
              <th className="px-4 py-2 border">Sentiment</th>
              <th className="px-4 py-2 border">Ham Veri</th>
            </tr>
          </thead>
          <tbody>
            {profiles.map((p, idx) => (
              <tr key={p.username || idx} className="cursor-pointer hover:bg-blue-50" onClick={() => setSelectedProfile(p)}>
                <td className="border px-4 py-2">{p.username}</td>
                <td className="border px-4 py-2 font-bold">{p.category || p.label}</td>
                <td className="border px-4 py-2">{p.stat_score !== undefined ? p.stat_score : '-'}</td>
                <td className="border px-4 py-2">{p.bot_risk_score !== undefined ? p.bot_risk_score : '-'}</td>
                <td className="border px-4 py-2">{p.sentiment_scores ? JSON.stringify(p.sentiment_scores) : '-'}</td>
                <td className="border px-4 py-2 text-xs max-w-xs overflow-x-auto">
                  <pre className="whitespace-pre-wrap break-all">{JSON.stringify(p, null, 2)}</pre>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <ProfileDetail profile={selectedProfile} onClose={() => setSelectedProfile(null)} />
    </div>
  );
}
