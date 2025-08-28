import React from 'react';

export default function ProfileDetail({ profile, onClose }) {
  if (!profile) return null;
  return (
    <div className="fixed inset-0 bg-black bg-opacity-40 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg shadow-lg p-6 w-full max-w-2xl relative">
        <button className="absolute top-2 right-2 text-gray-500" onClick={onClose}>Kapat</button>
        <h2 className="text-2xl font-bold mb-2">@{profile.username} Detaylı Analiz</h2>
        <div className="mb-2">Etiket: <span className="font-semibold">{profile.category || profile.label}</span></div>
        <div className="mb-2">Stat Skoru: <span className="font-semibold">{profile.stat_score?.toFixed(2)}</span></div>
        <div className="mb-2">Bot Risk Skoru: <span className="font-semibold">{(profile.bot_risk_score * 100).toFixed(1)}%</span></div>
        <div className="mb-2">Duygu Skoru: <span className="font-semibold">{profile.sentiment_scores?.avg_tweet_sentiment?.toFixed(2)}</span></div>
        <div className="mb-2">Hashtag Oranı: <span className="font-semibold">{(profile.hashtag_ratio * 100).toFixed(1)}%</span></div>
        <div className="mb-2">Mention Oranı: <span className="font-semibold">{(profile.mention_ratio * 100).toFixed(1)}%</span></div>
        <div className="mb-2">Link Oranı: <span className="font-semibold">{(profile.link_ratio * 100).toFixed(1)}%</span></div>
        <div className="mb-2">İçerik Çeşitliliği: <span className="font-semibold">{(profile.content_diversity * 100).toFixed(1)}%</span></div>
        <div className="mb-2">Tweet Sıklığı: <span className="font-semibold">{profile.tweet_frequency?.toFixed(2)}</span> /yıl</div>
        <div className="mb-2">Bio Uzunluğu: <span className="font-semibold">{profile.bio_length}</span></div>
        <div className="mb-2">Profil Resmi: <span className="font-semibold">{profile.has_profile_image ? 'Var' : 'Yok'}</span></div>
        {/* Daha fazla detay eklenebilir */}
      </div>
    </div>
  );
}
