
import React, { useState, useEffect } from 'react';
import axios from 'axios';
import DiscoveryPage from './components/DiscoveryPage';

function App() {
  const [page, setPage] = useState('analyze');
  const [url, setUrl] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [loadingMessage, setLoadingMessage] = useState('');
  const [error, setError] = useState('');
  const [results, setResults] = useState(null);
  const [taskId, setTaskId] = useState(null);
  const [intervalId, setIntervalId] = useState(null);
  const [tweetUrl, setTweetUrl] = useState("");
  const [tweetResult, setTweetResult] = useState(null);
  const [tweetLoading, setTweetLoading] = useState(false);
  const [tweetError, setTweetError] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsLoading(true);
    setLoadingMessage('Analiz başlatılıyor...');
    setError('');
    setResults(null);
    try {
      // const res = await axios.post('http://127.0.0.1:5000/analyze', { url });
      // Manuel analiz başlatma endpointi yoksa, bu fonksiyon pasif kalabilir veya ileride eklenebilir.
      setTaskId(res.data.task_id);
      setLoadingMessage('Giriş yapılıyor...');
      const id = setInterval(() => checkStatus(res.data.task_id), 3000);
      setIntervalId(id);
    } catch (err) {
      setError('Sunucuya bağlanılamadı.');
      setIsLoading(false);
    }
  };

  const checkStatus = async (task_id) => {
    try {
      // const res = await axios.get(`http://127.0.0.1:5000/status/${task_id}`);
      if (res.data.status === 'completed') {
        clearInterval(intervalId);
        setLoadingMessage('Analiz tamamlanıyor...');
        fetchResults(task_id);
      } else if (res.data.status === 'error') {
        clearInterval(intervalId);
        setError(res.data.error || 'Analiz sırasında hata oluştu.');
        setIsLoading(false);
      } else if (res.data.status === 'running') {
        setLoadingMessage('Tweetler taranıyor...');
      }
    } catch (err) {
      clearInterval(intervalId);
      setError('Görev durumu alınamadı.');
      setIsLoading(false);
    }
  };

  // Sonuçları getirirken backend'den dönen veriyi konsola yazdır
  const fetchResults = async (task_id) => {
    setLoadingMessage('Sonuçlar getiriliyor...');
    try {
      // const res = await axios.get(`http://127.0.0.1:5000/results/${task_id}`);
      console.log('Backend Sonuç:', res.data); // <-- Konsola yazdır
      if (res.data.error) {
        setError(res.data.error);
        setIsLoading(false);
      } else {
        setResults(res.data);
        setIsLoading(false);
      }
    } catch (err) {
      setError('Sonuçlar alınamadı.');
      setIsLoading(false);
    }
  };

  // Tekil tweet analizinde backend'den dönen veriyi konsola yazdır
  const handleTweetScrape = async (e) => {
    e.preventDefault();
    setTweetLoading(true);
    setTweetError("");
    setTweetResult(null);
    try {
      // const res = await axios.post("http://127.0.0.1:5000/scrape-tweet", { url: tweetUrl });
      console.log('Tekil Tweet Sonuç:', res.data); // <-- Konsola yazdır
      setTweetResult(res.data);
    } catch (err) {
      setTweetError("Tweet verisi alınamadı.");
    }
    setTweetLoading(false);
  };

  return (
    <div className="min-h-screen bg-gray-100 flex flex-col items-center justify-center p-4">
      <h1 className="text-3xl font-bold mb-6">X.com Profil Analiz Platformu</h1>
      <div className="flex gap-4 mb-6">
        <button
          className={`px-4 py-2 rounded ${page === 'analyze' ? 'bg-blue-600 text-white' : 'bg-white border'}`}
          onClick={() => setPage('analyze')}
        >
          Analiz
        </button>
        <button
          className={`px-4 py-2 rounded ${page === 'discovery' ? 'bg-blue-600 text-white' : 'bg-white border'}`}
          onClick={() => setPage('discovery')}
        >
          Keşif
        </button>
      </div>
      {page === 'analyze' ? (
        // ...existing code for analyze page...
        <React.Fragment>
          <form onSubmit={handleSubmit} className="bg-white p-6 rounded shadow-md w-full max-w-md flex flex-col gap-4">
            <input
              type="text"
              className="border p-2 rounded"
              placeholder="X.com profil URL'si girin"
              value={url}
              onChange={e => setUrl(e.target.value)}
              required
            />
            <button
              type="submit"
              className="bg-blue-600 text-white py-2 rounded hover:bg-blue-700 transition"
              disabled={isLoading}
            >
              Analiz Et
            </button>
          </form>
          {isLoading && (
            <div className="mt-6 flex flex-col items-center">
              <div className="loader mb-2"></div>
              <span>{loadingMessage}</span>
            </div>
          )}
          {error && (
            <div className="mt-6 bg-red-100 text-red-700 p-4 rounded shadow max-w-md w-full">{error}</div>
          )}
          {results && (
            <div className="mt-6 grid gap-4 max-w-md w-full">
              {/* Profil Bilgileri Kartı */}
              {results.profile && (
                <div className="bg-white p-4 rounded shadow flex flex-col gap-2">
                  <div className="font-bold text-lg">{results.profile.name}</div>
                  <div className="text-gray-600">Takipçi: {results.profile.followers} | Takip: {results.profile.following}</div>
                  <div className="text-gray-600">Biyografi: {results.profile.bio}</div>
                  <div className="text-gray-600">Toplam Gönderi: {results.profile.total_posts}</div>
                </div>
              )}
              {/* Stat Score Kartı */}
              <div className="bg-blue-100 p-4 rounded shadow">
                <div className="font-semibold">Etkileşim Puanı (Stat Score):</div>
                <div className="text-2xl font-bold">{results.stat_score}</div>
              </div>
              <div className="bg-white p-4 rounded shadow">
                <div className="font-semibold">Ortalama Beğeni:</div>
                <div>{results.ortalama_begeni}</div>
              </div>
              <div className="bg-white p-4 rounded shadow">
                <div className="font-semibold">Ortalama Retweet:</div>
                <div>{results.ortalama_retweet}</div>
              </div>
              <div className="bg-white p-4 rounded shadow">
                <div className="font-semibold">Ortalama Yanıt:</div>
                <div>{results.ortalama_yanit}</div>
              </div>
              <div className="bg-white p-4 rounded shadow">
                <div className="font-semibold">Ortalama Görüntülenme:</div>
                <div>{results.ortalama_goruntulenme}</div>
              </div>
              <div className="bg-white p-4 rounded shadow">
                <div className="font-semibold">Analiz Edilen Tweet Sayısı:</div>
                <div>{results.tweet_sayisi}</div>
              </div>

              {/* Tweet Listesi */}
              <div className="bg-white p-4 rounded shadow overflow-x-auto w-full">
                <div className="font-semibold mb-2">Analiz Edilen Tweetler (En Son 100):</div>
                {/* DEBUG: Tweet JSON'u ekrana yazdır */}
                <pre className="text-xs bg-gray-100 p-2 rounded mb-2">{JSON.stringify(results.tweets, null, 2)}</pre>
                <table className="min-w-full text-xs border border-gray-300">
                  <thead>
                    <tr className="bg-gray-100">
                      <th className="p-2 border">Tarih</th>
                      <th className="p-2 border">Metin</th>
                      <th className="p-2 border">Beğeni</th>
                      <th className="p-2 border">Retweet</th>
                      <th className="p-2 border">Yanıt</th>
                      <th className="p-2 border">Görüntüleme</th>
                    </tr>
                  </thead>
                  <tbody>
                    {Array.isArray(results.tweets) && results.tweets.length > 0 ? (
                      results.tweets.map((tweet, idx) => (
                        <tr key={tweet.id_str || idx} className="border-b hover:bg-blue-50">
                          <td className="p-2 border whitespace-nowrap">{tweet.date ? new Date(tweet.date).toLocaleString() : ''}</td>
                          <td className="p-2 border max-w-xs break-words" title={tweet.text}>{tweet.text}</td>
                          <td className="p-2 border text-center">{tweet.like}</td>
                          <td className="p-2 border text-center">{tweet.retweet}</td>
                          <td className="p-2 border text-center">{tweet.reply}</td>
                          <td className="p-2 border text-center">{tweet.views}</td>
                        </tr>
                      ))
                    ) : (
                      <tr>
                        <td colSpan="6" className="p-4 text-center text-gray-500">Analiz edilen tweet bulunamadı.</td>
                      </tr>
                    )}
                  </tbody>
                </table>
              </div>
            </div>
          )}
          <h2 className="text-xl font-bold mt-10 mb-2">Tekil Tweet Analizi</h2>
          <form onSubmit={handleTweetScrape} className="bg-white p-4 rounded shadow-md w-full max-w-md flex flex-col gap-4 mb-4">
            <input
              type="text"
              className="border p-2 rounded"
              placeholder="Tweet URL'si girin (örn: https://x.com/user/status/123...)"
              value={tweetUrl}
              onChange={e => setTweetUrl(e.target.value)}
              required
            />
            <button
              type="submit"
              className="bg-green-600 text-white py-2 rounded hover:bg-green-700 transition"
              disabled={tweetLoading}
            >
              Tweeti Çek
            </button>
          </form>
          {tweetLoading && <div className="mb-4">Tweet verisi alınıyor...</div>}
          {tweetError && <div className="mb-4 bg-red-100 text-red-700 p-2 rounded">{tweetError}</div>}
          {tweetResult && (
            <div className="bg-white p-4 rounded shadow max-w-md w-full mb-4">
              <div className="font-semibold mb-2">Tweet JSON (Özet):</div>
              <pre className="text-xs bg-gray-100 p-2 rounded overflow-x-auto">{JSON.stringify(tweetResult.parsed, null, 2)}</pre>
            </div>
          )}
          <style>{`
            .loader {
              border: 4px solid #f3f3f3;
              border-top: 4px solid #3498db;
              border-radius: 50%;
              width: 36px;
              height: 36px;
              animation: spin 1s linear infinite;
            }
            @keyframes spin {
              0% { transform: rotate(0deg); }
              100% { transform: rotate(360deg); }
            }
          `}</style>
        </React.Fragment>
      ) : (
        <DiscoveryPage />
      )}
    </div>
  );
}

export default App;
