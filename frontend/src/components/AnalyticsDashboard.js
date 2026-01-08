import React, { useState, useEffect } from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, PieChart, Pie, Cell, BarChart, Bar } from 'recharts';
import '../styles/AnalyticsDashboard.css';

const AnalyticsDashboard = () => {
  const [historyData, setHistoryData] = useState([]);
  const [timeframe, setTimeframe] = useState('all');
  const [diseaseDistribution, setDiseaseDistribution] = useState([]);
  const [confidenceLevels, setConfidenceLevels] = useState([]);
  
  useEffect(() => {
    // Load history from localStorage
    const savedHistory = localStorage.getItem('analysisHistory');
    if (savedHistory) {
      const history = JSON.parse(savedHistory);
      processAnalyticsData(history);
    }
  }, [timeframe]);
  
  const processAnalyticsData = (history) => {
    if (!history || history.length === 0) {
      setHistoryData([]);
      setDiseaseDistribution([]);
      setConfidenceLevels([]);
      return;
    }
    
    // Filter by timeframe if needed
    let filteredHistory = [...history];
    if (timeframe !== 'all') {
      const cutoffDate = new Date();
      if (timeframe === 'week') {
        cutoffDate.setDate(cutoffDate.getDate() - 7);
      } else if (timeframe === 'month') {
        cutoffDate.setMonth(cutoffDate.getMonth() - 1);
      }
      
      filteredHistory = history.filter(item => 
        new Date(item.timestamp) >= cutoffDate
      );
    }
    
    // Process disease distribution
    const diseaseCount = {};
    filteredHistory.forEach(item => {
      diseaseCount[item.disease] = (diseaseCount[item.disease] || 0) + 1;
    });
    
    const diseaseData = Object.keys(diseaseCount).map(disease => ({
      name: disease,
      value: diseaseCount[disease]
    }));
    
    setDiseaseDistribution(diseaseData);
    
    // Process confidence levels
    const confidenceData = [
      { name: 'Very High (90-100%)', value: 0 },
      { name: 'High (70-89%)', value: 0 },
      { name: 'Moderate (50-69%)', value: 0 },
      { name: 'Low (0-49%)', value: 0 }
    ];
    
    filteredHistory.forEach(item => {
      const confidence = item.confidence;
      if (confidence >= 0.9) {
        confidenceData[0].value++;
      } else if (confidence >= 0.7) {
        confidenceData[1].value++;
      } else if (confidence >= 0.5) {
        confidenceData[2].value++;
      } else {
        confidenceData[3].value++;
      }
    });
    
    setConfidenceLevels(confidenceData);
    
    // Process timeline data (group by day)
    const timelineData = {};
    filteredHistory.forEach(item => {
      const date = new Date(item.timestamp).toLocaleDateString();
      if (!timelineData[date]) {
        timelineData[date] = { date, count: 0, diseases: {} };
      }
      timelineData[date].count++;
      
      const disease = item.disease;
      timelineData[date].diseases[disease] = (timelineData[date].diseases[disease] || 0) + 1;
    });
    
    const timelineArray = Object.values(timelineData).sort((a, b) => 
      new Date(a.date) - new Date(b.date)
    );
    
    setHistoryData(timelineArray);
  };
  
  const DISEASE_COLORS = ['#FF8042', '#FFBB28', '#00C49F', '#0088FE', '#8884d8', '#82ca9d'];
  const CONFIDENCE_COLORS = ['#28a745', '#5cb85c', '#ffc107', '#dc3545'];
  
  const diseaseCountTotal = diseaseDistribution.reduce((sum, item) => sum + item.value, 0);
  
  return (
    <div className="analytics-dashboard">
      <div className="dashboard-header">
        <h2>Crop Health Analytics</h2>
        <div className="timeframe-selector">
          <button 
            className={timeframe === 'week' ? 'active' : ''} 
            onClick={() => setTimeframe('week')}
          >
            Last Week
          </button>
          <button 
            className={timeframe === 'month' ? 'active' : ''} 
            onClick={() => setTimeframe('month')}
          >
            Last Month
          </button>
          <button 
            className={timeframe === 'all' ? 'active' : ''} 
            onClick={() => setTimeframe('all')}
          >
            All Time
          </button>
        </div>
      </div>
      
      {historyData.length === 0 ? (
        <div className="no-data">
          <p>No analytics data available. Upload images to see insights!</p>
        </div>
      ) : (
        <div className="dashboard-grid">
          <div className="chart-container">
            <h3>Analysis Timeline</h3>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={historyData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="date" />
                <YAxis />
                <Tooltip />
                <Legend />
                <Line type="monotone" dataKey="count" stroke="#8884d8" name="Analyses" />
              </LineChart>
            </ResponsiveContainer>
          </div>
          
          <div className="chart-container">
            <h3>Disease Distribution</h3>
            <div className="pie-container">
              <ResponsiveContainer width="100%" height={300}>
                <PieChart>
                  <Pie
                    data={diseaseDistribution}
                    cx="50%"
                    cy="50%"
                    labelLine={false}
                    outerRadius={80}
                    fill="#8884d8"
                    dataKey="value"
                    label={({name, percent}) => `${name}: ${(percent * 100).toFixed(0)}%`}
                  >
                    {diseaseDistribution.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={DISEASE_COLORS[index % DISEASE_COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip formatter={(value) => [`${value} (${((value/diseaseCountTotal)*100).toFixed(1)}%)`, 'Count']} />
                </PieChart>
              </ResponsiveContainer>
              
              <div className="pie-legend">
                {diseaseDistribution.map((entry, index) => (
                  <div key={index} className="legend-item">
                    <div className="color-box" style={{backgroundColor: DISEASE_COLORS[index % DISEASE_COLORS.length]}}></div>
                    <span>{entry.name}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
          
          <div className="chart-container">
            <h3>Confidence Levels</h3>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={confidenceLevels}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="value" name="Analyses">
                  {confidenceLevels.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={CONFIDENCE_COLORS[index % CONFIDENCE_COLORS.length]} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}
    </div>
  );
};

export default AnalyticsDashboard;