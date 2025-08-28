import React, { useEffect, useState } from 'react';
import { getProfiles, getAnalytics, type Profile } from '../api';
import { useNavigate } from 'react-router-dom';

interface Analytics {
  total_analyzed: number;
  classification_distribution: Record<string, number>;
  quality_metrics: {
    average_confidence: number;
    average_authenticity: number;
    average_influence: number;
    verified_accounts: number;
  };
  discovery_stats: {
    queue_size: number;
  };
  performance_metrics: {
    profiles_last_hour: number;
  };
}

const ProfileList: React.FC = () => {
  const [profiles, setProfiles] = useState<Profile[]>([]);
  const [analytics, setAnalytics] = useState<Analytics | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [filter, setFilter] = useState<string>('all');
  const [sortBy, setSortBy] = useState<string>('analyzed_at');
  const navigate = useNavigate();

  useEffect(() => {
    console.log('Profiles state:', profiles);
    console.log('Analytics state:', analytics);
  }, [profiles, analytics]);

  const fetchData = async () => {
    try {
      console.log('🔄 Fetching data from API...');
      setLoading(true);
      const [profilesData, analyticsData] = await Promise.all([
        getProfiles(),
        getAnalytics()
      ]);
      console.log('✅ Profiles data:', profilesData);
      console.log('✅ Analytics data:', analyticsData);
      
      // Backend'den gelen veri formatını kontrol et
      const profilesArray = Array.isArray(profilesData) ? profilesData : (profilesData?.profiles || []);
      console.log('📋 Processed profiles array:', profilesArray);
      
      setProfiles(profilesArray);
      setAnalytics(analyticsData);
    } catch (err) {
      console.error('❌ API Error:', err);
      setError("Veri yüklenemedi. Backend API'sinin çalıştığından emin olun.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
    // Fetch data every 15 seconds to get updates
    const interval = setInterval(fetchData, 15000);
    return () => clearInterval(interval);
  }, []);

  // Filter and sort profiles - güvenlik kontrolü ile
  type ProfileType = typeof profiles[0];
  const filteredProfiles = Array.isArray(profiles) ? profiles
    .filter((profile: ProfileType) => {
      if (!profile || typeof profile !== 'object') return false;
      if (filter === 'all') return true;
      return (profile.llm_classification || '').toLowerCase() === filter.toLowerCase();
    })
    .sort((a, b) => {
      if (sortBy === 'analyzed_at') {
        const dateA = a.analyzed_at ? new Date(a.analyzed_at).getTime() : 0;
        const dateB = b.analyzed_at ? new Date(b.analyzed_at).getTime() : 0;
        return dateB - dateA;
      }
      if (sortBy === 'influence') {
        return (b.influence_score || 0) - (a.influence_score || 0);
      }
      if (sortBy === 'confidence') {
        return (b.confidence_score || 0) - (a.confidence_score || 0);
      }
      return 0;
    }) : [];
  
  console.log('filteredProfiles:', filteredProfiles);

  const getClassificationColor = (classification: string) => {
    const colors = {
      'Influencer': 'bg-green-500 text-green-900 border-green-300',
      'Proje': 'bg-blue-500 text-blue-900 border-blue-300',
      'Trader': 'bg-yellow-500 text-yellow-900 border-yellow-300',
      'Bot': 'bg-red-500 text-red-900 border-red-300',
      'Diğer': 'bg-gray-500 text-gray-900 border-gray-300'
    };
    return colors[classification] || 'bg-gray-500 text-gray-900 border-gray-300';
  };

  const getQualityBadge = (profile: Profile) => {
    const confidence = profile.confidence_score || 0;
    const authenticity = profile.authenticity_score || 0;
    const avgQuality = (confidence + authenticity) / 2;
    
    if (avgQuality >= 0.8) return { text: 'Yüksek', color: 'text-green-400' };
    if (avgQuality >= 0.6) return { text: 'Orta', color: 'text-yellow-400' };
    return { text: 'Düşük', color: 'text-red-400' };
  };

  if (loading && profiles.length === 0) {
    return (
      <div className="space-y-6">
        <div className="bg-gray-800 p-6 rounded-lg shadow-lg">
          <div className="flex flex-col items-center justify-center py-12">
            <svg className="animate-spin h-12 w-12 text-cyan-400 mb-4" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
              <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
              <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8z"></path>
            </svg>
            <p className="text-center text-gray-400 text-lg">Chimera Intelligence başlatılıyor...</p>
            <p className="text-center text-gray-500 text-sm mt-2">Profiller analiz ediliyor ve ağ keşfediliyor...</p>
          </div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-900/20 border border-red-500/30 p-6 rounded-lg">
        <div className="flex items-center space-x-2 mb-2">
          <svg className="w-6 h-6 text-red-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          <h3 className="text-red-400 font-semibold">Bağlantı Hatası</h3>
        </div>
        <p className="text-red-300">{error}</p>
        <button 
          onClick={fetchData} 
          className="mt-4 px-4 py-2 bg-red-600 hover:bg-red-700 text-white rounded-md transition-colors"
        >
          Tekrar Dene
        </button>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Analytics Dashboard */}
      {analytics && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          <div className="bg-gray-800 p-4 rounded-lg border border-gray-700">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-gray-400 text-sm">Toplam Analiz</p>
                <p className="text-2xl font-bold text-cyan-400">{analytics.total_analyzed}</p>
              </div>
              <div className="text-cyan-400 opacity-60">
                <svg className="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z" />
                </svg>
              </div>
            </div>
          </div>
          
          <div className="bg-gray-800 p-4 rounded-lg border border-gray-700">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-gray-400 text-sm">Saatlik İşlem</p>
                <p className="text-2xl font-bold text-green-400">{analytics.performance_metrics.profiles_last_hour}</p>
              </div>
              <div className="text-green-400 opacity-60">
                <svg className="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6" />
                </svg>
              </div>
            </div>
          </div>
          
          <div className="bg-gray-800 p-4 rounded-lg border border-gray-700">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-gray-400 text-sm">Doğrulanmış</p>
                <p className="text-2xl font-bold text-yellow-400">{analytics.quality_metrics.verified_accounts}</p>
              </div>
              <div className="text-yellow-400 opacity-60">
                <svg className="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
              </div>
            </div>
          </div>
          
          <div className="bg-gray-800 p-4 rounded-lg border border-gray-700">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-gray-400 text-sm">Kuyruk</p>
                <p className="text-2xl font-bold text-purple-400">{analytics.discovery_stats.queue_size}</p>
              </div>
              <div className="text-purple-400 opacity-60">
                <svg className="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" />
                </svg>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Classification Distribution */}
      {analytics && (
        <div className="bg-gray-800 p-6 rounded-lg shadow-lg">
          <h3 className="text-xl font-bold mb-4 text-cyan-300">Sınıflandırma Dağılımı</h3>
          <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
            {Object.entries(analytics.classification_distribution).map(([category, count]) => (
              <div key={category} className="text-center">
                <div className={`inline-flex items-center px-3 py-1 rounded-full text-sm font-medium ${getClassificationColor(category)} mb-2`}>
                  {category}
                </div>
                <p className="text-2xl font-bold text-white">{count}</p>
                <p className="text-gray-400 text-sm">
                  {((count / analytics.total_analyzed) * 100).toFixed(1)}%
                </p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Filters and Controls */}
      <div className="bg-gray-800 p-4 rounded-lg shadow-lg">
        <div className="flex flex-wrap gap-4 items-center justify-between">
          <div className="flex items-center space-x-4">
            <div>
              <label className="text-gray-400 text-sm mr-2">Filtre:</label>
              <select 
                value={filter} 
                onChange={(e) => setFilter(e.target.value)}
                className="bg-gray-700 text-white px-3 py-1 rounded border border-gray-600 focus:border-cyan-400 focus:outline-none"
              >
                <option value="all">Tümü</option>
                <option value="Influencer">Influencer</option>
                <option value="Proje">Proje</option>
                <option value="Trader">Trader</option>
                <option value="Bot">Bot</option>
                <option value="Diğer">Diğer</option>
              </select>
            </div>
            
            <div>
              <label className="text-gray-400 text-sm mr-2">Sırala:</label>
              <select 
                value={sortBy} 
                onChange={(e) => setSortBy(e.target.value)}
                className="bg-gray-700 text-white px-3 py-1 rounded border border-gray-600 focus:border-cyan-400 focus:outline-none"
              >
                <option value="analyzed_at">Tarih</option>
                <option value="influence">Etki Skoru</option>
                <option value="confidence">Güven Skoru</option>
              </select>
            </div>
          </div>
          
          <div className="text-gray-400 text-sm">
            {filteredProfiles.length} profil gösteriliyor
          </div>
        </div>
      </div>

      {/* Profiles List */}
      <div className="bg-gray-800 p-6 rounded-lg shadow-lg">
        <h2 className="text-2xl font-bold mb-6 text-cyan-300 flex items-center">
          <svg className="w-6 h-6 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
          </svg>
          Analiz Edilen Profiller
        </h2>
        
        {filteredProfiles.length === 0 ? (
          <div className="text-center py-12">
            <svg className="w-16 h-16 text-gray-600 mx-auto mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M20 13V6a2 2 0 00-2-2H6a2 2 0 00-2 2v7m16 0v5a2 2 0 01-2 2H6a2 2 0 01-2-2v-5m16 0h-2.586a1 1 0 00-.707.293l-2.414 2.414a1 1 0 01-.707.293h-3.172a1 1 0 01-.707-.293l-2.414-2.414A1 1 0 006.586 13H4" />
            </svg>
            <p className="text-gray-400 text-lg mb-2">Henüz analiz edilmiş profil bulunmuyor</p>
            <p className="text-gray-500 text-sm">Orkestratör otomatik olarak profilleri keşfediyor ve analiz ediyor...</p>
          </div>
        ) : (
          <div className="space-y-3">
            {filteredProfiles.map((profile) => {
              const quality = getQualityBadge(profile);
              return (
                <div 
                  key={profile.username}
                  className="bg-gray-700 p-4 rounded-lg border border-gray-600 hover:border-cyan-400 transition-all duration-200 cursor-pointer group"
                  onClick={() => navigate(`/profile/${profile.username}`)}
                >
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-4">
                      <div className="flex-shrink-0">
                        <div className="w-12 h-12 bg-gray-600 rounded-full flex items-center justify-center group-hover:bg-gray-500 transition-colors">
                          <span className="text-white font-bold text-lg">@</span>
                        </div>
                      </div>
                      
                      <div className="flex-grow">
                        <div className="flex items-center space-x-2">
                          <h3 className="font-bold text-white text-lg">@{profile.username}</h3>
                          {profile.is_verified && (
                            <svg className="w-5 h-5 text-blue-400" fill="currentColor" viewBox="0 0 20 20">
                              <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
                            </svg>
                          )}
                        </div>
                        
                        <div className="flex items-center space-x-4 mt-1">
                          <span className="text-gray-400 text-sm">
                            {profile.follower_count?.toLocaleString() || '0'} takipçi
                          </span>
                          <span className={`text-sm ${quality.color}`}>
                            Kalite: {quality.text}
                          </span>
                          <span className="text-purple-400 text-sm">
                            Etki: {(profile.influence_score ?? 0).toFixed(1)}
                          </span>
                          <span className="text-cyan-400 text-sm">
                            Güven: {((profile.confidence_score ?? 0) * 100).toFixed(0)}%
                          </span>
                          <span className="text-yellow-400 text-sm">
                            Bot: {(profile.bot_risk_score ?? 0)}
                          </span>
                          <span className="text-pink-400 text-sm">
                            Spam: {(profile.spam_score ?? 0)}
                          </span>
                          <span className="text-green-400 text-sm">
                            Crypto: {(profile.crypto_score ?? 0)}
                          </span>
                          <span className="text-blue-400 text-sm">
                            Tech: {(profile.tech_score ?? 0)}
                          </span>
                          <span className="text-indigo-400 text-sm">
                            Net: {(profile.network_score ?? 0)}
                          </span>
                          <span className="text-gray-400 text-sm">
                            Kalite: {(profile.quality_score ?? 0)}
                          </span>
                        </div>
                      </div>
                    </div>
                    
                    <div className="flex items-center space-x-3">
                      {profile.confidence_score && (
                        <div className="text-right">
                          <div className="text-gray-400 text-xs">Güven</div>
                          <div className="text-cyan-400 font-semibold">
                            {(profile.confidence_score * 100).toFixed(0)}%
                          </div>
                        </div>
                      )}
                      
                      <div className={`px-3 py-1 rounded-full text-sm font-semibold border ${getClassificationColor(profile.llm_classification || 'Diğer')}`}>
                        {profile.llm_classification || 'Diğer'}
                      </div>
                      
                      <svg className="w-5 h-5 text-gray-400 group-hover:text-cyan-400 transition-colors" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                      </svg>
                    </div>
                  </div>
                  {profile.discovery_label && (
                    <div><b>Keşif Etiketi:</b> {profile.discovery_label}</div>
                  )}
                  {profile.discovery_scores && (
                    <div>
                      <b>Kripto Skoru:</b> {profile.discovery_scores.crypto_score ?? '-'}<br/>
                      <b>Promo Skoru:</b> {profile.discovery_scores.promo_score ?? '-'}<br/>
                      <b>Proje Skoru:</b> {profile.discovery_scores.project_score ?? '-'}<br/>
                      <b>Network Skoru:</b> {profile.discovery_scores.network_score ?? '-'}<br/>
                      <b>Spam Skoru:</b> {profile.discovery_scores.spam_score ?? '-'}<br/>
                      <b>Etkileşim Kalitesi:</b> {profile.discovery_scores.engagement_quality_score ?? '-'}<br/>
                      <b>Analiz Skoru:</b> {profile.discovery_scores.insight_score ?? '-'}<br/>
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
};

export default ProfileList;
