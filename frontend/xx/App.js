import React, { useEffect, useState } from 'react';
import axios from 'axios';

export default function App() {
  const [profiles, setProfiles] = useState([]);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    const fetchProfiles = async () => {
      setLoading(true);
      setError('');
      try {
        const res = await axios.get('http://127.0.0.1:5000/profiles');
        setProfiles(Array.isArray(res.data) ? res.data : []);
      } catch (err) {
        setError('Backend bağlantısı başarısız veya veri alınamadı.');
      }
      setLoading(false);
    };
    fetchProfiles();
    const interval = setInterval(fetchProfiles, 5000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div style={{ minHeight: '100vh', background: '#f8fafc', padding: 32 }}>
      <h1 style={{ fontSize: 32, fontWeight: 700, marginBottom: 24, color: '#1e293b' }}>X-Reklam Profilleri</h1>
      {loading && <div style={{ color: '#2563eb', marginBottom: 16 }}>Yükleniyor...</div>}
      {error && <div style={{ color: '#dc2626', marginBottom: 16 }}>{error}</div>}
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: 24 }}>
        {profiles.length === 0 && !loading && (
          <div style={{ color: '#64748b' }}>Hiç profil bulunamadı.</div>
        )}
        {profiles.map((profile, idx) => (
          <div key={profile.username || idx} style={{
            background: '#fff',
            borderRadius: 12,
            boxShadow: '0 2px 8px #0001',
            padding: 20,
            minWidth: 320,
            maxWidth: 400,
            flex: '1 1 320px',
            display: 'flex',
            flexDirection: 'column',
            gap: 8
          }}>
            <div style={{ fontWeight: 600, fontSize: 20, color: '#0f172a' }}>{profile.username || 'Bilinmeyen Kullanıcı'}</div>
            <div style={{ color: '#2563eb', fontWeight: 500 }}>{profile.llm_classification || profile.category || profile.label || '-'}</div>
            <div style={{ color: '#334155', fontSize: 14 }}>Stat Skoru: <b>{profile.analysis_data?.stat_score ?? profile.stat_score ?? '-'}</b></div>
            <div style={{ color: '#334155', fontSize: 14 }}>Bot Risk Skoru: <b>{profile.analysis_data?.bot_risk_score ?? profile.bot_risk_score ?? '-'}</b></div>
            <div style={{ color: '#334155', fontSize: 14 }}>Sentiment: <b>{profile.analysis_data?.sentiment_scores ? JSON.stringify(profile.analysis_data.sentiment_scores) : (profile.sentiment_scores ? JSON.stringify(profile.sentiment_scores) : '-')}</b></div>
            <details style={{ marginTop: 8 }}>
              <summary style={{ cursor: 'pointer', color: '#64748b' }}>Ham JSON Verisi</summary>
              <pre style={{ background: '#f1f5f9', borderRadius: 8, padding: 8, fontSize: 12, overflowX: 'auto' }}>{JSON.stringify(profile, null, 2)}</pre>
            </details>
          </div>
        ))}
      </div>
    </div>
  );
}
