import React, { useState, useEffect } from 'react';
import axios from 'axios';

// Local interfaces
interface SearchRequest {
  sector?: string;
  min_followers?: number;
  has_funding?: boolean;
  narrative?: string;
  keywords?: string[];
}

interface SearchResult {
  username: string;
  influence_score: number;
  is_influencer: boolean;
  is_advertiser: boolean;
  influencer_type: string[];
  advertiser_type: string[];
  sector_focus: string[];
  risk_level: string;
  contact_info: Record<string, any>;
  targeting_signals: string[];
  keyword_matches?: number;
  matched_keywords?: string[];
}

interface Target {
  username: string;
  target_type: string;
  influence_score: number;
  targeting_data: SearchResult;
  discovered_at: number;
  last_updated: number;
}

const API_URL = 'http://localhost:5000';

// Local API functions
const searchInfluencers = async (params: SearchRequest) => {
  try {
    const response = await axios.post(`${API_URL}/search/influencers`, params);
    return response.data;
  } catch (error) {
    console.error('Error searching influencers:', error);
    return { status: 'error', results: [], total: 0 };
  }
};

const searchAdvertisers = async (params: SearchRequest) => {
  try {
    const response = await axios.post(`${API_URL}/search/advertisers`, params);
    return response.data;
  } catch (error) {
    console.error('Error searching advertisers:', error);
    return { status: 'error', results: [], total: 0 };
  }
};

const searchNarrativeLeaders = async (params: SearchRequest) => {
  try {
    const response = await axios.post(`${API_URL}/search/narrative-leaders`, params);
    return response.data;
  } catch (error) {
    console.error('Error searching narrative leaders:', error);
    return { status: 'error', results: [], total: 0 };
  }
};

const searchByKeywords = async (params: SearchRequest) => {
  try {
    const response = await axios.post(`${API_URL}/search/keywords`, params);
    return response.data;
  } catch (error) {
    console.error('Error searching by keywords:', error);
    return { status: 'error', results: [], total: 0 };
  }
};

const getTargets = async (type?: string, minInfluence?: number): Promise<Target[]> => {
  try {
    const params = new URLSearchParams();
    if (type) params.append('type', type);
    if (minInfluence) params.append('min_influence', minInfluence.toString());
    
    const response = await axios.get(`${API_URL}/targets?${params.toString()}`);
    return response.data.targets || [];
  } catch (error) {
    console.error('Error fetching targets:', error);
    return [];
  }
};

interface IntelligentSearchProps {
  onResultsUpdate?: (results: SearchResult[]) => void;
}

const IntelligentSearch: React.FC<IntelligentSearchProps> = ({ onResultsUpdate }) => {
  const [activeTab, setActiveTab] = useState<'influencers' | 'advertisers' | 'leaders' | 'keywords' | 'targets'>('influencers');
  const [searchParams, setSearchParams] = useState<SearchRequest>({
    sector: '',
    min_followers: 1000,
    has_funding: false,
    narrative: '',
    keywords: []
  });
  const [keywordInput, setKeywordInput] = useState('');
  const [results, setResults] = useState<SearchResult[]>([]);
  const [targets, setTargets] = useState<Target[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Load saved targets on component mount
  useEffect(() => {
    loadTargets();
  }, []);

  const loadTargets = async () => {
    try {
      const savedTargets = await getTargets();
      setTargets(savedTargets);
    } catch (err) {
      console.error('Error loading targets:', err);
    }
  };

  const handleSearch = async () => {
    setLoading(true);
    setError(null);
    
    try {
      let response;
      
      switch (activeTab) {
        case 'influencers':
          response = await searchInfluencers(searchParams);
          break;
        case 'advertisers':
          response = await searchAdvertisers(searchParams);
          break;
        case 'leaders':
          response = await searchNarrativeLeaders(searchParams);
          break;
        case 'keywords':
          const keywords = keywordInput.split(',').map(k => k.trim()).filter(k => k);
          response = await searchByKeywords({ ...searchParams, keywords });
          break;
        default:
          return;
      }
      
      if (response.status === 'success') {
        setResults(response.results);
        onResultsUpdate?.(response.results);
      } else {
        setError('Search failed');
      }
    } catch (err) {
      setError('Search error occurred');
      console.error('Search error:', err);
    } finally {
      setLoading(false);
    }
  };

  const renderSearchForm = () => {
    return (
      <div className="bg-gray-800 p-6 rounded-lg shadow-lg mb-6">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-4">
          {/* Sector Filter */}
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">Sector</label>
            <select
              value={searchParams.sector || ''}
              onChange={(e) => setSearchParams({...searchParams, sector: e.target.value})}
              className="w-full p-2 bg-gray-700 border border-gray-600 rounded text-white"
            >
              <option value="">All Sectors</option>
              <option value="crypto">Crypto</option>
              <option value="defi">DeFi</option>
              <option value="gamefi">GameFi</option>
              <option value="ai">AI</option>
              <option value="tech">Tech</option>
              <option value="socialfi">SocialFi</option>
              <option value="depin">DePIN</option>
              <option value="rwa">RWA</option>
            </select>
          </div>

          {/* Min Followers */}
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">Min Followers</label>
            <input
              type="number"
              value={searchParams.min_followers || 1000}
              onChange={(e) => setSearchParams({...searchParams, min_followers: parseInt(e.target.value)})}
              className="w-full p-2 bg-gray-700 border border-gray-600 rounded text-white"
              min="0"
            />
          </div>

          {/* Has Funding (for advertisers) */}
          {activeTab === 'advertisers' && (
            <div>
              <label className="block text-sm font-medium text-gray-300 mb-2">Has Funding</label>
              <label className="flex items-center">
                <input
                  type="checkbox"
                  checked={searchParams.has_funding || false}
                  onChange={(e) => setSearchParams({...searchParams, has_funding: e.target.checked})}
                  className="mr-2"
                />
                <span className="text-white">Funded Projects Only</span>
              </label>
            </div>
          )}

          {/* Narrative (for leaders) */}
          {activeTab === 'leaders' && (
            <div>
              <label className="block text-sm font-medium text-gray-300 mb-2">Narrative</label>
              <select
                value={searchParams.narrative || ''}
                onChange={(e) => setSearchParams({...searchParams, narrative: e.target.value})}
                className="w-full p-2 bg-gray-700 border border-gray-600 rounded text-white"
              >
                <option value="defi">DeFi</option>
                <option value="depin">DePIN</option>
                <option value="ai">AI</option>
                <option value="gamefi">GameFi</option>
                <option value="socialfi">SocialFi</option>
                <option value="rwa">RWA</option>
              </select>
            </div>
          )}
        </div>

        {/* Keywords Input */}
        {activeTab === 'keywords' && (
          <div className="mb-4">
            <label className="block text-sm font-medium text-gray-300 mb-2">Keywords (comma separated)</label>
            <input
              type="text"
              value={keywordInput}
              onChange={(e) => setKeywordInput(e.target.value)}
              placeholder="DM for promo, collab, partnership, backed by"
              className="w-full p-2 bg-gray-700 border border-gray-600 rounded text-white"
            />
          </div>
        )}

        {/* Search Button */}
        <button
          onClick={handleSearch}
          disabled={loading}
          className="bg-cyan-600 hover:bg-cyan-700 disabled:bg-gray-600 text-white px-6 py-2 rounded font-medium"
        >
          {loading ? 'Searching...' : `Search ${activeTab.charAt(0).toUpperCase() + activeTab.slice(1)}`}
        </button>
      </div>
    );
  };

  const renderResults = () => {
    if (activeTab === 'targets') {
      return (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {targets.map((target, index) => (
            <div key={index} className="bg-gray-800 p-4 rounded-lg border border-gray-700">
              <div className="flex justify-between items-start mb-2">
                <h3 className="font-bold text-cyan-400">@{target.username}</h3>
                <span className={`px-2 py-1 rounded text-xs ${
                  target.target_type === 'influencer' 
                    ? 'bg-purple-600 text-white' 
                    : 'bg-green-600 text-white'
                }`}>
                  {target.target_type}
                </span>
              </div>
              <div className="text-sm text-gray-300 space-y-1">
                <p>Influence Score: <span className="text-yellow-400">{target.influence_score.toFixed(1)}</span></p>
                <p>Risk Level: <span className="text-blue-400">{target.targeting_data.risk_level}</span></p>
                <p>Sectors: {target.targeting_data.sector_focus.join(', ') || 'None'}</p>
                <p className="text-gray-400">
                  Discovered: {new Date(target.discovered_at * 1000).toLocaleDateString()}
                </p>
              </div>
            </div>
          ))}
        </div>
      );
    }

    return (
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {results.map((result, index) => (
          <div key={index} className="bg-gray-800 p-4 rounded-lg border border-gray-700">
            <div className="flex justify-between items-start mb-2">
              <h3 className="font-bold text-cyan-400">@{result.username}</h3>
              <div className="flex gap-1">
                {result.is_influencer && (
                  <span className="px-2 py-1 bg-purple-600 text-white rounded text-xs">Influencer</span>
                )}
                {result.is_advertiser && (
                  <span className="px-2 py-1 bg-green-600 text-white rounded text-xs">Advertiser</span>
                )}
              </div>
            </div>
            
            <div className="text-sm text-gray-300 space-y-1">
              <p>Influence Score: <span className="text-yellow-400">{result.influence_score.toFixed(1)}</span></p>
              <p>Risk Level: <span className="text-blue-400">{result.risk_level}</span></p>
              
              {result.sector_focus.length > 0 && (
                <p>Sectors: <span className="text-green-400">{result.sector_focus.join(', ')}</span></p>
              )}
              
              {result.influencer_type.length > 0 && (
                <p>Influencer Type: <span className="text-purple-400">{result.influencer_type.join(', ')}</span></p>
              )}
              
              {result.advertiser_type.length > 0 && (
                <p>Advertiser Type: <span className="text-green-400">{result.advertiser_type.join(', ')}</span></p>
              )}
              
              {result.keyword_matches && (
                <p>Keyword Matches: <span className="text-orange-400">{result.keyword_matches}</span></p>
              )}
              
              {result.targeting_signals.length > 0 && (
                <details className="mt-2">
                  <summary className="cursor-pointer text-cyan-400 hover:text-cyan-300">
                    Targeting Signals ({result.targeting_signals.length})
                  </summary>
                  <ul className="mt-1 text-xs text-gray-400">
                    {result.targeting_signals.slice(0, 3).map((signal, i) => (
                      <li key={i}>• {signal}</li>
                    ))}
                  </ul>
                </details>
              )}
              
              {Object.keys(result.contact_info).length > 0 && (
                <details className="mt-2">
                  <summary className="cursor-pointer text-cyan-400 hover:text-cyan-300">Contact Info</summary>
                  <div className="mt-1 text-xs text-gray-400">
                    {Object.entries(result.contact_info).map(([type, contacts]) => (
                      <p key={type}>{type}: {Array.isArray(contacts) ? contacts.join(', ') : contacts}</p>
                    ))}
                  </div>
                </details>
              )}
            </div>
          </div>
        ))}
      </div>
    );
  };

  return (
    <div className="space-y-6">
      {/* Tab Navigation */}
      <div className="flex space-x-1 bg-gray-800 p-1 rounded-lg">
        {[
          { key: 'influencers', label: 'Influencers', icon: '📱' },
          { key: 'advertisers', label: 'Advertisers', icon: '🏢' },
          { key: 'leaders', label: 'Leaders', icon: '🌟' },
          { key: 'keywords', label: 'Keywords', icon: '🔍' },
          { key: 'targets', label: 'Saved Targets', icon: '🎯' }
        ].map(tab => (
          <button
            key={tab.key}
            onClick={() => setActiveTab(tab.key as any)}
            className={`flex-1 px-4 py-2 rounded font-medium transition-colors ${
              activeTab === tab.key
                ? 'bg-cyan-600 text-white'
                : 'text-gray-400 hover:text-white hover:bg-gray-700'
            }`}
          >
            {tab.icon} {tab.label}
          </button>
        ))}
      </div>

      {/* Search Form */}
      {activeTab !== 'targets' && renderSearchForm()}

      {/* Results Header */}
      <div className="flex justify-between items-center">
        <h2 className="text-2xl font-bold text-white">
          {activeTab === 'targets' ? `Saved Targets (${targets.length})` : `Search Results (${results.length})`}
        </h2>
        {activeTab === 'targets' && (
          <button
            onClick={loadTargets}
            className="bg-gray-600 hover:bg-gray-700 text-white px-4 py-2 rounded"
          >
            Refresh
          </button>
        )}
      </div>

      {/* Error Display */}
      {error && (
        <div className="bg-red-600 text-white p-4 rounded">
          {error}
        </div>
      )}

      {/* Results */}
      {renderResults()}

      {/* Empty State */}
      {((activeTab !== 'targets' && results.length === 0) || (activeTab === 'targets' && targets.length === 0)) && !loading && (
        <div className="text-center py-12 text-gray-400">
          {activeTab === 'targets' 
            ? 'No saved targets yet. Use search tabs to find and save targets.'
            : 'No results found. Try adjusting your search parameters.'
          }
        </div>
      )}
    </div>
  );
};

export default IntelligentSearch;
