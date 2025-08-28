import React from 'react';
import { BrowserRouter as Router, Routes, Route, Link, useLocation } from 'react-router-dom';
import IntelligentSearch from './components/IntelligentSearch';
import ProfileList from './components/ProfileList';
import Leaderboard from './components/Leaderboard';

const Navigation = () => {
  const location = useLocation();
  
  const navItems = [
    { path: '/', label: 'Ana Sayfa', icon: '🏠' },
    { path: '/search', label: 'Intelligent Search', icon: '🎯' },
    { path: '/profiles', label: 'Profiles', icon: '👥' },
    { path: '/leaderboard', label: 'Leaderboard', icon: '🏆' },
  ];
  
  return (
    <nav className="flex justify-center mb-8">
      <div className="flex space-x-1 bg-gray-800 p-1 rounded-lg">
        {navItems.map(item => (
          <Link
            key={item.path}
            to={item.path}
            className={`px-4 py-2 rounded font-medium transition-colors ${
              location.pathname === item.path
                ? 'bg-cyan-600 text-white'
                : 'text-gray-400 hover:text-white hover:bg-gray-700'
            }`}
          >
            {item.icon} {item.label}
          </Link>
        ))}
      </div>
    </nav>
  );
};

function App() {
  return (
    <Router>
      <div className="bg-gray-900 min-h-screen text-white p-8">
        <header className="text-center mb-8">
          <h1 className="text-5xl font-bold text-cyan-400">X-Reklam Intelligence</h1>
          <p className="text-gray-400 mt-2">Yaps.kaito.ai için Gelişmiş Hedef Bulma Sistemi</p>
        </header>
        
        <Navigation />
        
        <main>
          <Routes>
            <Route path="/" element={
              <div className="text-center py-12">
                <h2 className="text-3xl font-bold text-cyan-400 mb-4">Hoş Geldiniz! 🚀</h2>
                <p className="text-gray-300 mb-8">X-Reklam Intelligence sistemine hoş geldiniz.</p>
                
                <div className="grid grid-cols-1 md:grid-cols-2 gap-8 max-w-4xl mx-auto">
                  <div className="bg-gray-800 p-6 rounded-lg">
                    <h3 className="text-xl font-bold text-cyan-300 mb-4">🎯 Intelligent Search</h3>
                    <p className="text-gray-300 mb-4">Influencer ve reklam veren bulmak için gelişmiş arama sistemi</p>
                    <Link to="/search" className="bg-cyan-600 hover:bg-cyan-700 text-white px-4 py-2 rounded font-medium inline-block">
                      Aramaya Başla
                    </Link>
                  </div>
                  
                  <div className="bg-gray-800 p-6 rounded-lg">
                    <h3 className="text-xl font-bold text-cyan-300 mb-4">👥 Profiles</h3>
                    <p className="text-gray-300 mb-4">Analiz edilmiş profilleri görüntüleme ve yönetme</p>
                    <Link to="/profiles" className="bg-green-600 hover:bg-green-700 text-white px-4 py-2 rounded font-medium inline-block">
                      Profilleri Gör
                    </Link>
                  </div>
                </div>
                
                <div className="mt-8">
                  <button 
                    onClick={() => {
                      fetch('http://localhost:5000/profiles')
                        .then(response => response.json())
                        .then(data => {
                          alert(`Backend test: ${data.profiles ? 'Başarılı! ' + data.profiles.length + ' profil bulundu' : 'Veri bulunamadı'}`);
                        })
                        .catch(error => {
                          alert('Backend test: Hata - ' + error.message);
                        });
                    }}
                    className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-3 rounded font-medium"
                  >
                    🔍 Backend API Test
                  </button>
                </div>
              </div>
            } />
            
            <Route path="/search" element={<IntelligentSearch />} />
            
            <Route path="/profiles" element={<ProfileList />} />
            
            <Route path="/leaderboard" element={<Leaderboard />} />
          </Routes>
        </main>
      
        <footer className="text-center mt-12 text-gray-500">
          <p>&copy; 2025 X-Reklam Intelligence. Test Mode.</p>
        </footer>
      </div>
    </Router>
  );
}

export default App;