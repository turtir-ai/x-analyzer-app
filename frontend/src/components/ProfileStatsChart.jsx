import React from 'react';
import { Bar } from 'react-chartjs-2';
import { Chart, BarElement, CategoryScale, LinearScale, Tooltip, Legend } from 'chart.js';

Chart.register(BarElement, CategoryScale, LinearScale, Tooltip, Legend);

export default function ProfileStatsChart({ profiles }) {
  if (!profiles || profiles.length === 0) return null;
  const labels = profiles.map(p => p.username);
  const statScores = profiles.map(p => p.stat_score || 0);
  const botRisks = profiles.map(p => (p.bot_risk_score || 0) * 100);
  const sentiment = profiles.map(p => (p.sentiment_scores?.avg_tweet_sentiment || 0) * 100);

  const data = {
    labels,
    datasets: [
      {
        label: 'Stat Skoru',
        data: statScores,
        backgroundColor: 'rgba(59,130,246,0.6)',
      },
      {
        label: 'Bot Risk (%)',
        data: botRisks,
        backgroundColor: 'rgba(239,68,68,0.6)',
      },
      {
        label: 'Duygu Skoru (%)',
        data: sentiment,
        backgroundColor: 'rgba(16,185,129,0.6)',
      },
    ],
  };

  const options = {
    responsive: true,
    plugins: {
      legend: { position: 'top' },
      tooltip: { enabled: true },
    },
    scales: {
      x: { stacked: true },
      y: { beginAtZero: true },
    },
  };

  return (
    <div className="my-8">
      <h4 className="text-lg font-bold mb-2">Profil Skorları ve Bot Risk Dağılımı</h4>
      <Bar data={data} options={options} />
    </div>
  );
}
