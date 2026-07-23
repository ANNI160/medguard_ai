import React from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';
import { Activity, AlertTriangle, Users } from 'lucide-react';
import './Dashboard.css';

const Analytics = () => {
  // Dummy data for demo purposes
  const topAdrs = [
    { name: 'Headache', count: 142 },
    { name: 'Nausea', count: 98 },
    { name: 'Dizziness', count: 86 },
    { name: 'Fatigue', count: 65 },
    { name: 'Rash', count: 42 }
  ];

  const severityData = [
    { name: 'Non-Serious', value: 310, color: '#10B981' },
    { name: 'Serious', value: 85, color: '#F59E0B' },
    { name: 'Critical', value: 12, color: '#EF4444' }
  ];

  return (
    <div className="analytics-container">
      <div className="inbox-header">
        <h1>Analytics Overview</h1>
      </div>

      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-icon"><Activity size={24} className="text-accent" /></div>
          <div className="stat-content">
            <h3>Total Reports</h3>
            <p className="stat-value">407</p>
            <span className="stat-trend positive">+12% this week</span>
          </div>
        </div>
        <div className="stat-card">
          <div className="stat-icon"><AlertTriangle size={24} className="text-warning" /></div>
          <div className="stat-content">
            <h3>Serious Cases</h3>
            <p className="stat-value">97</p>
            <span className="stat-trend negative">+3% this week</span>
          </div>
        </div>
        <div className="stat-card">
          <div className="stat-icon"><Users size={24} className="text-accent" /></div>
          <div className="stat-content">
            <h3>Unique Patients</h3>
            <p className="stat-value">385</p>
          </div>
        </div>
      </div>

      <div className="charts-grid">
        <div className="chart-card">
          <h3>Top Reported ADRs (MedDRA PTs)</h3>
          <div className="chart-wrapper">
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={topAdrs} layout="vertical" margin={{ top: 5, right: 30, left: 20, bottom: 5 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#262626" horizontal={false} />
                <XAxis type="number" stroke="#64748B" />
                <YAxis dataKey="name" type="category" stroke="#64748B" width={80} />
                <Tooltip 
                  contentStyle={{ backgroundColor: '#171717', borderColor: '#262626' }}
                  itemStyle={{ color: '#F8FAFC' }}
                />
                <Bar dataKey="count" fill="#2563EB" radius={[0, 4, 4, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="chart-card">
          <h3>Case Severity Distribution</h3>
          <div className="chart-wrapper flex-center">
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={severityData}
                  cx="50%"
                  cy="50%"
                  innerRadius={60}
                  outerRadius={100}
                  paddingAngle={5}
                  dataKey="value"
                >
                  {severityData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip 
                  contentStyle={{ backgroundColor: '#171717', borderColor: '#262626' }}
                  itemStyle={{ color: '#F8FAFC' }}
                />
              </PieChart>
            </ResponsiveContainer>
            <div className="pie-legend">
              {severityData.map(item => (
                <div key={item.name} className="legend-item">
                  <span className="legend-color" style={{ backgroundColor: item.color }}></span>
                  <span className="legend-label">{item.name} ({item.value})</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Analytics;
