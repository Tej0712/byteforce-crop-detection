import React, { useEffect, useState } from 'react';
import '../styles/HistoryView.css';

const HistoryView = ({ onSelectResult }) => {
  const [history, setHistory] = useState([]);
  const [selectedIndex, setSelectedIndex] = useState(null);
  
  useEffect(() => {
    // Load history from localStorage
    const savedHistory = localStorage.getItem('analysisHistory');
    if (savedHistory) {
      setHistory(JSON.parse(savedHistory));
    }
  }, []);
  
  const handleSelectResult = (result, index) => {
    setSelectedIndex(index);
    if (onSelectResult) {
      onSelectResult(result);
    }
  };
  
  const handleClearHistory = () => {
    if (window.confirm('Are you sure you want to clear your analysis history?')) {
      localStorage.removeItem('analysisHistory');
      setHistory([]);
      setSelectedIndex(null);
      if (onSelectResult) {
        onSelectResult(null);
      }
    }
  };
  
  return (
    <div className="history-view">
      <div className="history-header">
        <h2>Analysis History</h2>
        {history.length > 0 && (
          <button onClick={handleClearHistory} className="clear-btn">
            Clear History
          </button>
        )}
      </div>
      
      {history.length === 0 ? (
        <p className="no-history">No previous analyses found. Upload an image to get started!</p>
      ) : (
        <div className="history-list">
          {history.map((item, index) => (
            <div 
              key={index} 
              className={`history-item ${selectedIndex === index ? 'selected' : ''}`}
              onClick={() => handleSelectResult(item, index)}
            >
              <div className="history-image">
                {item.imagePreview ? (
                  <img src={item.imagePreview} alt="Analysis" />
                ) : (
                  <div className="no-image">No Image</div>
                )}
              </div>
              <div className="history-details">
                <h3>{item.disease}</h3>
                <p className="timestamp">{new Date(item.timestamp).toLocaleString()}</p>
                <div className="confidence-pill" style={{
                  backgroundColor: getConfidenceColor(item.confidence)
                }}>
                  {Math.round(item.confidence * 100)}% confidence
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

// Helper function to get confidence color
const getConfidenceColor = (confidence) => {
  if (confidence >= 0.9) return "#28a745"; // Green
  if (confidence >= 0.7) return "#5cb85c"; // Light green
  if (confidence >= 0.5) return "#ffc107"; // Yellow
  return "#dc3545"; // Red
};

export default HistoryView;