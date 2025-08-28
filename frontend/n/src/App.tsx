import React, { useEffect, useState } from 'react';
import axios from 'axios';
import 'bootstrap/dist/css/bootstrap.min.css';
import { Modal, Button } from 'react-bootstrap'; // Bootstrap'in modal bileşenini import et

// Veri arayüzü, backend'den gelen standart anahtarlarla eşleşiyor
interface Profile {
  username: string;
  label: string;
  ml_label: string;
  follower_count: number;
  is_verified: boolean;
  bio: string;
  confidence_score: number;
  influence_score: number;
  engagement_rate: number;
  authenticity_score: number;
  bot_risk_score: number;
  spam_score: number;
  crypto_score: number;
  tech_score: number;
  network_reach: number;
  quality_score: number;
  stat_score: number;
  bio_length: number;
  content_diversity: number;
  hashtag_ratio: number;
  link_ratio: number;
  mention_ratio: number;
  tweet_frequency: number;
  analyzed_at: string;
  tweets: { text: string }[];
}

const API_URL = 'http://127.0.0.1:5000';

// CSV indirme fonksiyonu
function downloadCSV(data: any[], filename = "analizler.csv") {
  if (!data.length) return;
  const replacer = (key: string, value: any) => value === null ? '' : value;
  const header = Object.keys(data[0]);
  const csv = [
    header.join(','),
    ...data.map(row => header.map(fieldName => 
      JSON.stringify(row[fieldName], replacer)).join(','))
  ].join('\r\n');

  const blob = new Blob([csv], { type: 'text/csv' });
  const url = window.URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  a.click();
  window.URL.revokeObjectURL(url);
}

// TXT indirme fonksiyonu
function downloadTXT(data: Profile[], filename = "analizler.txt") {
  if (!data.length) return;
  const txt = data.map(profile => {
    const tweets = profile.tweets && profile.tweets.length > 0
      ? profile.tweets.map(t => `- ${t.text}`).join("\n")
      : "- (Tweet yok)";
    return [
      `Kullanıcı: ${profile.username}`,
      `Label: ${profile.label}`,
      `ML: ${profile.ml_label}`,
      `Takipçi: ${profile.follower_count}`,
      `Doğrulama: ${profile.is_verified ? 'Evet' : 'Hayır'}`,
      `Bio: ${profile.bio}`,
      `Güven: ${profile.confidence_score}`,
      `Etki: ${profile.influence_score}`,
      `Engage: ${profile.engagement_rate}`,
      `Auth.: ${profile.authenticity_score}`,
      `Bot: ${profile.bot_risk_score}`,
      `Spam: ${profile.spam_score}`,
      `Crypto: ${profile.crypto_score}`,
      `Tech: ${profile.tech_score}`,
      `Net: ${profile.network_reach}`,
      `Kalite: ${profile.quality_score}`,
      `Stat Score: ${profile.stat_score}`,
      `Bio Uzunluğu: ${profile.bio_length}`,
      `İçerik Çeşitliliği: ${profile.content_diversity}`,
      `Hashtag Oranı: ${profile.hashtag_ratio}`,
      `Link Oranı: ${profile.link_ratio}`,
      `Mention Oranı: ${profile.mention_ratio}`,
      `Tweet Sıklığı: ${profile.tweet_frequency}`,
      `Tarih: ${profile.analyzed_at}`,
      `Tweetler:\n${tweets}`,
      "--------------------------"
    ].join("\n");
  }).join("\n\n");

  const blob = new Blob([txt], { type: 'text/plain' });
  const url = window.URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  a.click();
  window.URL.revokeObjectURL(url);
}

const App: React.FC = () => {
  const [profiles, setProfiles] = useState<Profile[]>([]);
  const [filteredProfiles, setFilteredProfiles] = useState<Profile[]>([]);
  const [activeFilter, setActiveFilter] = useState<string>('Influencer');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  
  // YENİ: Modal durumu için state'ler
  const [showModal, setShowModal] = useState(false);
  const [selectedProfile, setSelectedProfile] = useState<Profile | null>(null);

  useEffect(() => {
    axios.get<Profile[]>(`${API_URL}/profiles`)
      .then(res => {
        setProfiles(res.data);
        setLoading(false);
      })
      .catch((err) => {
        setError('Veriler alınamadı: ' + err.message);
        setLoading(false);
      });
  }, []);

  useEffect(() => {
    // Filtreleme mantığı artık çok daha basit
    if (activeFilter === 'Hepsi') {
      setFilteredProfiles(profiles); // "Hepsi" seçiliyse tüm profilleri göster
    } else {
      const newFiltered = profiles.filter(p => {
        // p.label (LLM) veya p.ml_label (kural) doğrudan filtre ile eşleşiyor mu?
        const label = p.label || '';
        const ml_label = p.ml_label || '';
        return label === activeFilter || ml_label === activeFilter;
      });
      setFilteredProfiles(newFiltered);
    }
  }, [profiles, activeFilter]);

  // YENİ: Modal'ı açan ve kapatan fonksiyonlar
  const handleShowModal = (profile: Profile) => {
    setSelectedProfile(profile);
    setShowModal(true);
  };
  const handleCloseModal = () => setShowModal(false);

  const formatNumber = (num: number | undefined) => num ? num.toFixed(2) : '-';

  return (
    <div className="bg-light min-vh-100">
      <nav className="navbar navbar-dark bg-primary shadow-sm">
        <div className="container-fluid">
          <span className="navbar-brand fw-bold fs-5">X-Reklam Analiz Paneli</span>
        </div>
      </nav>
      <div className="container-xl py-3">
        <div className="d-flex align-items-center justify-content-between mb-3">
          <h2 className="fw-semibold fs-4">Analiz Edilen Profiller</h2>
          <div>
            {/* YENİ: "Hepsi" butonu eklendi */}
            <button
              className={`btn btn-sm me-2 ${activeFilter === 'Hepsi' ? 'btn-primary' : 'btn-outline-primary'}`}
              onClick={() => setActiveFilter('Hepsi')}
            >
              Hepsi
            </button>
            {/* Butonlar artık standart İngilizce değerler set ediyor */}
            <button className={`btn btn-sm me-2 ${activeFilter === 'Influencer' ? 'btn-primary' : 'btn-outline-primary'}`} onClick={() => setActiveFilter('Influencer')}>Influencer</button>
            <button className={`btn btn-sm me-2 ${activeFilter === 'Project' ? 'btn-primary' : 'btn-outline-primary'}`} onClick={() => setActiveFilter('Project')}>Proje</button>
            <button className={`btn btn-sm me-2 ${activeFilter === 'Analyst' ? 'btn-primary' : 'btn-outline-primary'}`} onClick={() => setActiveFilter('Analyst')}>Analist</button>
            <button className={`btn btn-sm me-2 ${activeFilter === 'Bot' ? 'btn-primary' : 'btn-outline-primary'}`} onClick={() => setActiveFilter('Bot')}>Bot</button>
            <button className={`btn btn-sm me-2 ${activeFilter === 'Community' ? 'btn-primary' : 'btn-outline-primary'}`} onClick={() => setActiveFilter('Community')}>Diğer</button>
            <button
              className="btn btn-success btn-sm me-2"
              onClick={() => downloadCSV(filteredProfiles)}
            >
              CSV İndir
            </button>
            {/* YENİ: TXT İndir butonu */}
            <button
              className="btn btn-secondary btn-sm"
              onClick={() => downloadTXT(filteredProfiles)}
            >
              TXT İndir
            </button>
          </div>
        </div>
        <div className="table-responsive bg-white p-2 shadow-sm rounded">
          {loading ? <p>Yükleniyor...</p> : error ? <p className="text-danger">{error}</p> : (
            <table className="table table-sm table-hover align-middle mb-0">
              {/* ... thead kısmı aynı kalabilir ... */}
              <thead className="table-light">
                 <tr>
                    <th>Kullanıcı</th><th>Label</th><th>ML</th><th>Takipçi</th><th>Doğrul.</th><th>Bio</th>
                    <th>Güven</th><th>Etki</th><th>Engage</th><th>Auth.</th><th>Bot</th><th>Spam</th>
                    <th>Crypto</th><th>Tech</th><th>Net</th><th>Kalite</th><th>Stat Score</th>
                    <th>Bio Uzunluğu</th><th>İçerik Çeşitliliği</th><th>Hashtag Oranı</th>
                    <th>Link Oranı</th><th>Mention Oranı</th><th>Tweet Sıklığı</th><th>Tarih</th><th>Tweet</th>
                 </tr>
              </thead>
              <tbody>
                {filteredProfiles.map(p => (
                  <tr key={p.username}>
                    <td>
                      {/* Kullanıcı adına tıklandığında modal'ı aç, aynı zamanda kopyalanabilir olsun */}
                      <a
                        href="#"
                        onClick={e => { e.preventDefault(); handleShowModal(p); }}
                        style={{ userSelect: "text", cursor: "pointer" }}
                        className="text-decoration-none p-0 btn btn-link btn-sm"
                      >
                        {p.username}
                      </a>
                    </td>
                    <td>{p.label}</td><td>{p.ml_label}</td><td>{p.follower_count}</td>
                    <td>{p.is_verified ? 'Evet' : 'Hayır'}</td>
                    <td title={p.bio} style={{maxWidth: '150px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap'}}>{p.bio}</td>
                    <td>{formatNumber(p.confidence_score)}</td><td>{formatNumber(p.influence_score)}</td>
                    <td>{formatNumber(p.engagement_rate)}</td><td>{formatNumber(p.authenticity_score)}</td>
                    <td>{formatNumber(p.bot_risk_score)}</td><td>{formatNumber(p.spam_score)}</td>
                    <td>{formatNumber(p.crypto_score)}</td><td>{formatNumber(p.tech_score)}</td>
                    <td>{p.network_reach}</td><td>{formatNumber(p.quality_score)}</td>
                    <td>{p.stat_score}</td><td>{p.bio_length}</td>
                    <td>{formatNumber(p.content_diversity)}</td><td>{formatNumber(p.hashtag_ratio)}</td>
                    <td>{formatNumber(p.link_ratio)}</td><td>{formatNumber(p.mention_ratio)}</td>
                    <td>{formatNumber(p.tweet_frequency)}</td>
                    <td>{p.analyzed_at ? new Date(p.analyzed_at).toLocaleDateString('tr-TR') : '-'}</td>
                    <td title={p.tweets?.[0]?.text} style={{maxWidth: '200px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap'}}>{p.tweets?.[0]?.text || '-'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </div>

      {/* YENİ: Detayları Gösteren Modal Bileşeni */}
      {selectedProfile && (
        <Modal show={showModal} onHide={handleCloseModal} size="lg">
          <Modal.Header closeButton>
            <Modal.Title>@{selectedProfile.username} Detayları</Modal.Title>
          </Modal.Header>
          <Modal.Body>
            <h5>Bio</h5>
            <p style={{whiteSpace: 'pre-line'}}>{selectedProfile.bio}</p>
            <hr />
            <h5>Son Tweet'ler</h5>
            {selectedProfile.tweets.length > 0 ? (
              <ul className="list-group">
                {selectedProfile.tweets.map((tweet, index) => (
                  <li key={index} className="list-group-item" style={{whiteSpace: 'pre-line'}}>
                    {tweet.text}
                  </li>
                ))}
              </ul>
            ) : (
              <p>Tweet bulunamadı.</p>
            )}
          </Modal.Body>
          <Modal.Footer>
            <Button variant="secondary" onClick={handleCloseModal}>
              Kapat
            </Button>
          </Modal.Footer>
        </Modal>
      )}
    </div>
  );
};

export default App;