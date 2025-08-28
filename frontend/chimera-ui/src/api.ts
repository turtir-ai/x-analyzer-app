import axios from 'axios';

const API_URL = 'http://127.0.0.1:5000'; // Backend API address

export interface Profile {
  username: string;
  llm_classification: string;
  ml_classification?: string;
  confidence_score?: number;
  influence_score?: number;
  engagement_rate?: number;
  follower_count?: number;
  following_count?: number;
  tweet_count?: number;
  is_verified?: boolean;
  authenticity_score?: number;
  bot_risk_score?: number;
  spam_risk_score?: number;
  crypto_focus_score?: number;
  tech_focus_score?: number;
  network_reach?: number;
  quality_score?: number;
  analyzed_at: string;
  last_updated?: string;
}

export interface ProfileDetails extends Profile {
  profile_data: any;
  analysis_data: any;
  risk_flags?: string[];
}

export interface Analytics {
  total_analyzed: number;
  classification_distribution: Record<string, number>;
  quality_metrics: {
    average_confidence: number;
    average_authenticity: number;
    average_bot_risk: number;
    average_influence: number;
    verified_accounts: number;
  };
  discovery_stats: {
    queue_size: number;
    average_priority: number;
  };
  performance_metrics: {
    profiles_last_hour: number;
  };
}

export interface NetworkConnection {
  username: string;
  connection_type: string;
  interaction_count: number;
}

export interface HighValueProfile {
  username: string;
  llm_classification: string;
  confidence_score: number;
  influence_score: number;
  engagement_rate: number;
  follower_count: number;
  authenticity_score: number;
  analyzed_at: string;
}

export const getProfiles = async (): Promise<Profile[]> => {
  try {
    const response = await axios.get(`${API_URL}/profiles`);
    return response.data;
  } catch (error) {
    console.error("Error fetching profiles:", error);
    return [];
  }
};

export const getProfileDetails = async (username: string): Promise<ProfileDetails | null> => {
  try {
    const response = await axios.get(`${API_URL}/profiles/${username}`);
    return response.data;
  } catch (error) {
    console.error(`Error fetching details for ${username}:`, error);
    return null;
  }
};

export const getAnalytics = async (): Promise<Analytics> => {
  try {
    const response = await axios.get(`${API_URL}/analytics`);
    return response.data;
  } catch (error) {
    console.error("Error fetching analytics:", error);
    // Return default analytics structure
    return {
      total_analyzed: 0,
      classification_distribution: {},
      quality_metrics: {
        average_confidence: 0,
        average_authenticity: 0,
        average_bot_risk: 0,
        average_influence: 0,
        verified_accounts: 0
      },
      discovery_stats: {
        queue_size: 0,
        average_priority: 0
      },
      performance_metrics: {
        profiles_last_hour: 0
      }
    };
  }
};

export const getNetworkConnections = async (username: string, limit: number = 50): Promise<NetworkConnection[]> => {
  try {
    const response = await axios.get(`${API_URL}/network/${username}?limit=${limit}`);
    return response.data;
  } catch (error) {
    console.error(`Error fetching network for ${username}:`, error);
    return [];
  }
};

export const getHighValueProfiles = async (limit: number = 100, category?: string): Promise<HighValueProfile[]> => {
  try {
    const params = new URLSearchParams();
    params.append('limit', limit.toString());
    if (category) {
      params.append('category', category);
    }
    
    const response = await axios.get(`${API_URL}/high-value?${params.toString()}`);
    return response.data;
  } catch (error) {
    console.error("Error fetching high-value profiles:", error);
    return [];
  }
};

export const triggerAnalysis = async (username: string): Promise<boolean> => {
  try {
    const response = await axios.post(`${API_URL}/analyze`, { username });
    return response.status === 200;
  } catch (error) {
    console.error(`Error triggering analysis for ${username}:`, error);
    return false;
  }
};

export const exportProfiles = async (format: 'csv' | 'json' = 'csv', category?: string): Promise<Blob | null> => {
  try {
    const params = new URLSearchParams();
    params.append('format', format);
    if (category) {
      params.append('category', category);
    }
    
    const response = await axios.get(`${API_URL}/export?${params.toString()}`, {
      responseType: 'blob'
    });
    
    return response.data;
  } catch (error) {
    console.error("Error exporting profiles:", error);
    return null;
  }
};

// ===== NEW INTELLIGENT SEARCH API =====

export interface SearchRequest {
  sector?: string;
  min_followers?: number;
  has_funding?: boolean;
  narrative?: string;
  keywords?: string[];
}

export interface SearchResult {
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

export interface SearchResponse {
  status: string;
  results: SearchResult[];
  total: number;
  search_params?: Record<string, any>;
}

export interface Target {
  username: string;
  target_type: string;
  influence_score: number;
  targeting_data: SearchResult;
  discovered_at: number;
  last_updated: number;
}

export interface OutreachStrategy {
  approach_method?: string;
  message_tone?: string;
  value_proposition?: string;
  timing_suggestion?: string;
  follow_up_strategy?: string;
}

// Intelligent Search Functions
export const searchInfluencers = async (params: SearchRequest): Promise<SearchResponse> => {
  try {
    const response = await axios.post(`${API_URL}/search/influencers`, params);
    return response.data;
  } catch (error) {
    console.error("Error searching influencers:", error);
    return { status: 'error', results: [], total: 0 };
  }
};

export const searchAdvertisers = async (params: SearchRequest): Promise<SearchResponse> => {
  try {
    const response = await axios.post(`${API_URL}/search/advertisers`, params);
    return response.data;
  } catch (error) {
    console.error("Error searching advertisers:", error);
    return { status: 'error', results: [], total: 0 };
  }
};

export const searchNarrativeLeaders = async (params: SearchRequest): Promise<SearchResponse> => {
  try {
    const response = await axios.post(`${API_URL}/search/narrative-leaders`, params);
    return response.data;
  } catch (error) {
    console.error("Error searching narrative leaders:", error);
    return { status: 'error', results: [], total: 0 };
  }
};

export const searchByKeywords = async (params: SearchRequest): Promise<SearchResponse> => {
  try {
    const response = await axios.post(`${API_URL}/search/keywords`, params);
    return response.data;
  } catch (error) {
    console.error("Error searching by keywords:", error);
    return { status: 'error', results: [], total: 0 };
  }
};

export const batchSearch = async (searchType: string, params: SearchRequest): Promise<any> => {
  try {
    const requestData = { search_type: searchType, ...params };
    const response = await axios.post(`${API_URL}/search/batch`, requestData);
    return response.data;
  } catch (error) {
    console.error("Error in batch search:", error);
    return { status: 'error', batch_results: { results: [], summary: {} } };
  }
};

export const getTargets = async (type?: string, minInfluence?: number): Promise<Target[]> => {
  try {
    const params = new URLSearchParams();
    if (type) params.append('type', type);
    if (minInfluence) params.append('min_influence', minInfluence.toString());
    
    const response = await axios.get(`${API_URL}/targets?${params.toString()}`);
    return response.data.targets || [];
  } catch (error) {
    console.error("Error fetching targets:", error);
    return [];
  }
};

export const generateOutreachStrategy = async (targetData: SearchResult): Promise<OutreachStrategy> => {
  try {
    const response = await axios.post(`${API_URL}/outreach/strategy`, { target_data: targetData });
    return response.data.strategy || {};
  } catch (error) {
    console.error("Error generating outreach strategy:", error);
    return {};
  }
};

// Health check for new APIs
export const checkApiHealth = async (): Promise<boolean> => {
  try {
    const response = await axios.get(`${API_URL}/health`);
    return response.status === 200;
  } catch (error) {
    console.error("API health check failed:", error);
    return false;
  }
};
