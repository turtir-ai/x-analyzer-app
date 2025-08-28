import React, { useEffect, useState } from 'react';
import { useParams, Link, useNavigate } from 'react-router-dom';
import { getProfileDetails, getNetworkConnections, type ProfileDetails } from '../api';

const ProfileDetail: React.FC = () => {
  const { username } = useParams<{ username: string }>();
  const [profile, setProfile] = useState<ProfileDetails | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const navigate = useNavigate();

  useEffect(() => {
    if (!username) return;
    const fetchDetails = async () => {
      setLoading(true);
      setError(null);
      const data = await getProfileDetails(username);
      if (!data) {
        setError('Profil detayları yüklenemedi. Backend API çalışıyor mu kontrol edin.');
      } else {
        setProfile(data);
      }
      setLoading(false);
    };
    fetchDetails();
  }, [username]);

  if (loading) return <p className="text-center text-gray-400">Detaylar yükleniyor...</p>;
  if (error) return <p className="text-center text-red-500">{error}</p>;
  if (!profile) return <p className="text-center text-gray-400">Profil bulunamadı.</p>;

  return (
    <div className="bg-gray-800 p-6 rounded-lg shadow-lg">
      <button onClick={() => navigate(-1)} className="mb-4 px-4 py-2 bg-cyan-600 hover:bg-cyan-700 text-white rounded transition-colors">&larr; Geri</button>
      <h2 className="text-2xl font-bold mb-4 text-cyan-300">@{profile.username} Detayları</h2>
      <div className="mb-4">
        <span className="font-semibold">Sınıflandırma:</span> {profile.llm_classification}
      </div>
      <div className="mb-4">
        <span className="font-semibold">Analiz Tarihi:</span> {profile.analyzed_at}
      </div>
      <div className="mb-4">
        <span className="font-semibold">Ham Profil Verisi:</span>
        {profile.profile_data ? (
          <pre className="bg-gray-900 p-2 rounded text-xs overflow-x-auto max-h-64">{JSON.stringify(profile.profile_data, null, 2)}</pre>
        ) : (
          <p className="text-gray-400">Profil verisi bulunamadı.</p>
        )}
      </div>
      <div className="mb-4">
        <span className="font-semibold">Analiz Sonuçları:</span>
        {profile.analysis_data ? (
          <pre className="bg-gray-900 p-2 rounded text-xs overflow-x-auto max-h-64">{JSON.stringify(profile.analysis_data, null, 2)}</pre>
        ) : (
          <p className="text-gray-400">Analiz verisi bulunamadı.</p>
        )}
      </div>
      {
        profile.discovery_label && (
          <div><b>Keşif Etiketi:</b> {profile.discovery_label}</div>
        )
      }
      {
        profile.discovery_scores && (
          <div>
            <b>Kripto Skoru:</b> {profile.discovery_scores.crypto_score ?? '-'}<br/>
            <b>Promo Skoru:</b> {profile.discovery_scores.promo_score ?? '-'}<br/>
            <b>Proje Skoru:</b> {profile.discovery_scores.project_score ?? '-'}<br/>
            <b>Network Skoru:</b> {profile.discovery_scores.network_score ?? '-'}<br/>
            <b>Spam Skoru:</b> {profile.discovery_scores.spam_score ?? '-'}<br/>
            <b>Etkileşim Kalitesi:</b> {profile.discovery_scores.engagement_quality_score ?? '-'}<br/>
            <b>Analiz Skoru:</b> {profile.discovery_scores.insight_score ?? '-'}<br/>
          </div>
        )
      }
    </div>
  );
};

export default ProfileDetail; 