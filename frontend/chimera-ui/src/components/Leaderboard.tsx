import React, { useEffect, useState } from 'react';

const LABEL_OPTIONS = [
  '', 'promo influencer', 'analyst', 'project', 'shiller', 'regular'
];
const SORT_OPTIONS = [
  'crypto_score', 'promo_score', 'project_score', 'network_score', 'engagement_quality_score', 'insight_score', 'spam_score'
];

export default function Leaderboard() {
  const [profiles, setProfiles] = useState([]);
  const [label, setLabel] = useState('');
  const [sort, setSort] = useState('crypto_score');
  const [minCrypto, setMinCrypto] = useState(0);
  const [minPromo, setMinPromo] = useState(0);
  const [minProject, setMinProject] = useState(0);
  const [minNetwork, setMinNetwork] = useState(0);
  const [minEngagement, setMinEngagement] = useState(0);
  const [minInsight, setMinInsight] = useState(0);
  const [minSpam, setMinSpam] = useState(0);
  const [limit, setLimit] = useState(50);

  useEffect(() => {
    const params = new URLSearchParams();
    if (label) params.append('label', label);
    if (minCrypto) params.append('min_crypto_score', minCrypto);
    if (minPromo) params.append('min_promo_score', minPromo);
    if (minProject) params.append('min_project_score', minProject);
    if (minNetwork) params.append('min_network_score', minNetwork);
    if (minEngagement) params.append('min_engagement_quality', minEngagement);
    if (minInsight) params.append('min_insight_score', minInsight);
    if (minSpam) params.append('min_spam_score', minSpam);
    if (sort) params.append('sort', sort);
    if (limit) params.append('limit', limit);
    fetch(`/leaderboard?${params.toString()}`)
      .then(res => res.json())
      .then(setProfiles);
  }, [label, sort, minCrypto, minPromo, minProject, minNetwork, minEngagement, minInsight, minSpam, limit]);

  return (
    <div>
      <h2>Leaderboard / Sıralama</h2>
      <div style={{ display: 'flex', gap: 16, flexWrap: 'wrap', marginBottom: 16 }}>
        <div>
          <label>Etiket: <select value={label} onChange={e => setLabel(e.target.value)}>
            {LABEL_OPTIONS.map(opt => <option key={opt} value={opt}>{opt || 'Tümü'}</option>)}
          </select></label>
        </div>
        <div>
          <label>Sıralama: <select value={sort} onChange={e => setSort(e.target.value)}>
            {SORT_OPTIONS.map(opt => <option key={opt} value={opt}>{opt}</option>)}
          </select></label>
        </div>
        <div><label>Min Kripto Skoru: <input type="number" min={0} max={10} value={minCrypto} onChange={e => setMinCrypto(Number(e.target.value))} /></label></div>
        <div><label>Min Promo Skoru: <input type="number" min={0} max={10} value={minPromo} onChange={e => setMinPromo(Number(e.target.value))} /></label></div>
        <div><label>Min Proje Skoru: <input type="number" min={0} max={10} value={minProject} onChange={e => setMinProject(Number(e.target.value))} /></label></div>
        <div><label>Min Network Skoru: <input type="number" min={0} max={10} value={minNetwork} onChange={e => setMinNetwork(Number(e.target.value))} /></label></div>
        <div><label>Min Etkileşim Kalitesi: <input type="number" min={0} max={10} value={minEngagement} onChange={e => setMinEngagement(Number(e.target.value))} /></label></div>
        <div><label>Min Analiz Skoru: <input type="number" min={0} max={10} value={minInsight} onChange={e => setMinInsight(Number(e.target.value))} /></label></div>
        <div><label>Min Spam Skoru: <input type="number" min={0} max={10} value={minSpam} onChange={e => setMinSpam(Number(e.target.value))} /></label></div>
        <div><label>Limit: <input type="number" min={1} max={200} value={limit} onChange={e => setLimit(Number(e.target.value))} /></label></div>
      </div>
      <table border={1} cellPadding={6} style={{ width: '100%', background: '#fff' }}>
        <thead>
          <tr>
            <th>Kullanıcı Adı</th>
            <th>Etiket</th>
            <th>Kripto</th>
            <th>Promo</th>
            <th>Proje</th>
            <th>Network</th>
            <th>Etkileşim</th>
            <th>Analiz</th>
            <th>Spam</th>
          </tr>
        </thead>
        <tbody>
          {profiles.map((p: any) => (
            <tr key={p.username}>
              <td>{p.username}</td>
              <td>{p.discovery_label}</td>
              <td>{p.discovery_scores?.crypto_score ?? '-'}</td>
              <td>{p.discovery_scores?.promo_score ?? '-'}</td>
              <td>{p.discovery_scores?.project_score ?? '-'}</td>
              <td>{p.discovery_scores?.network_score ?? '-'}</td>
              <td>{p.discovery_scores?.engagement_quality_score ?? '-'}</td>
              <td>{p.discovery_scores?.insight_score ?? '-'}</td>
              <td>{p.discovery_scores?.spam_score ?? '-'}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
} 