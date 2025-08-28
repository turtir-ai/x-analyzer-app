import React, { useEffect, useState } from 'react';
import axios from 'axios';

const endpoints = [
  { name: 'Tüm Profiller', method: 'GET', url: '/profiles' },
  { name: 'Profil Detayı (örnek: demo_user)', method: 'GET', url: '/profiles/demo_user' },
  { name: 'Analytics', method: 'GET', url: '/analytics' },
  { name: 'Ağ (örnek: demo_user)', method: 'GET', url: '/network/demo_user' },
  { name: 'Değerli Profiller', method: 'GET', url: '/high-value' },
  { name: 'Sistem İstatistikleri', method: 'GET', url: '/system/stats' },
  { name: 'Sistem Hataları', method: 'GET', url: '/system/errors' },
  { name: 'Sağlık Durumu', method: 'GET', url: '/health' },
];

const API_BASE = 'http://127.0.0.1:5000';

export default function App() {
  const [results, setResults] = useState({});
  const [loading, setLoading] = useState({});
  const [error, setError] = useState({});

  const fetchEndpoint = async (ep) => {
    setLoading((l) => ({ ...l, [ep.url]: true }));
    setError((e) => ({ ...e, [ep.url]: '' }));
    try {
      const res = await axios({
        method: ep.method.toLowerCase(),
        url: API_BASE + ep.url,
      });
      setResults((r) => ({ ...r, [ep.url]: res.data }));
    } catch (err) {
      setError((e) => ({ ...e, [ep.url]: err.message }));
      setResults((r) => ({ ...r, [ep.url]: null }));
    }
    setLoading((l) => ({ ...l, [ep.url]: false }));
  };

  useEffect(() => {
    endpoints.forEach(fetchEndpoint);
    // Otomatik güncelleme isterseniz aşağıdaki satırı açın:
    // const interval = setInterval(() => endpoints.forEach(fetchEndpoint), 10000);
    // return () => clearInterval(interval);
  }, []);

  // Helper to format date robustly
  const formatDate = (dateStr) => {
    if (!dateStr) return '-';
    let d = new Date(dateStr);
    if (isNaN(d)) {
      // Try replacing space with T (for 'YYYY-MM-DD HH:mm:ss' format)
      d = new Date(dateStr.replace(' ', 'T'));
    }
    if (isNaN(d)) return '-';
    return d.toLocaleString('tr-TR', { year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit' });
  };

  // All analytics fields to show
  const analyticsFields = [
    { key: 'username', label: 'Kullanıcı', get: p => p.profile?.username || p.username || '-' },
    { key: 'label', label: 'Label' },
    { key: 'stat_score', label: 'Stat Score' },
    { key: 'authenticity_score', label: 'Auth' },
    { key: 'bot_risk_score', label: 'Bot' },
    { key: 'spam_score', label: 'Spam' },
    { key: 'crypto_score', label: 'Crypto' },
    { key: 'tech_score', label: 'Tech' },
    { key: 'net_score', label: 'Net' },
    { key: 'kalite_score', label: 'Kalite' },
    { key: 'confidence_score', label: 'Güven' },
    { key: 'influence_score', label: 'Influence' },
    { key: 'engagement_rate', label: 'Engagement' },
    { key: 'sentiment_score', label: 'Sentiment' },
    { key: 'bio_uzunlugu', label: 'Bio Uzunluğu' },
    { key: 'icerik_cesitliligi', label: 'İçerik Çeşitliliği' },
    { key: 'hashtag_oran', label: 'Hashtag Oranı' },
    { key: 'link_oran', label: 'Link Oranı' },
    { key: 'mention_oran', label: 'Mention Oranı' },
    { key: 'tweet_sikligi', label: 'Tweet Sıklığı' },
    { key: 'analyzed_at', label: 'Tarih', get: p => formatDate(p.analyzed_at) },
  ];

  // Optionally add LLM reasoning/risk_flags if present
  const hasLLM = Array.isArray(results['/profiles']) && results['/profiles'].some(p => p.risk_flags || p.llm_reasoning);

  // Helper to render profile analytics table
  const renderProfilesTable = (profiles) => {
    if (!Array.isArray(profiles) || profiles.length === 0) return <div>Profil bulunamadı.</div>;
    return (
      <div style={{ overflowX: 'auto', marginTop: 16 }}>
        <table style={{ borderCollapse: 'collapse', minWidth: 1200, width: '100%', background: '#f9fafb', borderRadius: 8, boxShadow: '0 1px 4px #0001' }}>
          <thead>
            <tr style={{ background: '#e0e7ef', color: '#1e293b' }}>
              {analyticsFields.map(f => (
                <th key={f.key} style={{ padding: 8, fontWeight: 700 }}>{f.label}</th>
              ))}
              {hasLLM && <th style={{ padding: 8, fontWeight: 700 }}>LLM Risk/Reasoning</th>}
            </tr>
          </thead>
          <tbody>
            {profiles.map((p, i) => (
              <tr key={p.username || p.profile?.username || i} style={{ borderBottom: '1px solid #e5e7eb' }}>
                {analyticsFields.map(f => {
                  let val = f.get ? f.get(p) : p[f.key];
                  if (val === undefined || val === null || val === '') val = (typeof val === 'number') ? 0 : '-';
                  if (typeof val === 'number') val = val.toFixed(3).replace(/\.000$/, '');
                  return <td key={f.key} style={{ padding: 8 }}>{val}</td>;
                })}
                {hasLLM && (
                  <td style={{ padding: 8 }}>
                    {p.risk_flags ? (
                      <span title={typeof p.risk_flags === 'string' ? p.risk_flags : JSON.stringify(p.risk_flags)}>
                        {typeof p.risk_flags === 'string' ? p.risk_flags : 'Var'}
                      </span>
                    ) : p.llm_reasoning ? (
                      <span title={typeof p.llm_reasoning === 'string' ? p.llm_reasoning : JSON.stringify(p.llm_reasoning)}>
                        {typeof p.llm_reasoning === 'string' ? p.llm_reasoning.slice(0, 32) + (p.llm_reasoning.length > 32 ? '...' : '') : 'Var'}
                      </span>
                    ) : '-'}
                  </td>
                )}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    );
  };

  return (
    <div style={{ minHeight: '100vh', background: '#f8fafc', padding: 32 }}>
      <h1 style={{ fontSize: 32, fontWeight: 700, marginBottom: 24, color: '#1e293b' }}>X-Reklam Backend Endpoint Test</h1>
      {endpoints.map((ep) => (
        <div key={ep.url} style={{ background: '#fff', borderRadius: 12, boxShadow: '0 2px 8px #0001', marginBottom: 32, padding: 24 }}>
          <div style={{ fontWeight: 600, fontSize: 20, color: '#0f172a', marginBottom: 8 }}>{ep.name}</div>
          <div style={{ color: '#64748b', fontSize: 14, marginBottom: 8 }}>{ep.method} <b>{ep.url}</b></div>
          <button onClick={() => fetchEndpoint(ep)} style={{ background: '#2563eb', color: '#fff', border: 'none', borderRadius: 6, padding: '6px 16px', marginBottom: 12, cursor: 'pointer' }} disabled={loading[ep.url]}>Yenile</button>
          {loading[ep.url] && <div style={{ color: '#2563eb' }}>Yükleniyor...</div>}
          {error[ep.url] && <div style={{ color: '#dc2626' }}>{error[ep.url]}</div>}
          {/* Special rendering for /profiles endpoint: show analytics table */}
          {ep.url === '/profiles' && Array.isArray(results[ep.url]) && results[ep.url].length > 0 && (
            <>
              <div style={{ fontWeight: 700, fontSize: 18, margin: '16px 0 8px 0', color: '#334155' }}>Profil Analitik Tablosu</div>
              {renderProfilesTable(results[ep.url])}
            </>
          )}
          <pre style={{ background: '#f1f5f9', borderRadius: 8, padding: 12, fontSize: 13, overflowX: 'auto', maxHeight: 400 }}>
            {results[ep.url] !== undefined ? JSON.stringify(results[ep.url], null, 2) : 'Henüz veri yok.'}
          </pre>
        </div>
      ))}
    </div>
  );
}
