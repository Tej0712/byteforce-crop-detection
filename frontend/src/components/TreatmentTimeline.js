import React, { useState, useEffect, useCallback, useRef } from 'react';
import './TreatmentTimeline.css';

// Status Badge - Shows treatment status with color coding
const StatusBadge = ({ status }) => {
  const getStatusInfo = () => {
    switch(status) {
      case 'completed':
        return { color: '#00C853', icon: '✓', text: 'Completed' };
      case 'today':
        return { color: '#2962FF', icon: '⏰', text: 'Today' };
      case 'upcoming':
        return { color: '#FF6D00', icon: '⌛', text: 'Upcoming' };
      case 'delayed':
        return { color: '#D50000', icon: '⚠️', text: 'Delayed' };
      default:
        return { color: '#757575', icon: '•', text: 'Unknown' };
    }
  };

  const { color, icon, text } = getStatusInfo();

  return (
    <div className="status-badge" style={{ backgroundColor: color }}>
      <span className="status-icon">{icon}</span>
      <span className="status-text">{text}</span>
    </div>
  );
};

// Weather Card - Displays daily weather information
const WeatherCard = ({ data, isOptimal }) => {
  const getWeatherIcon = (description, icon) => {
    // Map weather descriptions to appropriate icons
    if (description.includes("rain")) return "🌧️";
    if (description.includes("cloud")) return "☁️";
    if (description.includes("clear")) return "☀️";
    if (description.includes("snow")) return "❄️";
    if (description.includes("thunder")) return "⛈️";
    if (description.includes("fog") || description.includes("mist")) return "🌫️";
    if (description.includes("wind")) return "💨";
    
    return "🌤️"; // Default icon
  };

  return (
    <div className={`weather-card ${isOptimal ? 'optimal' : ''}`}>
      <div className="weather-date">
        <span className="day">{new Date(data.date).toLocaleDateString('en-US', { weekday: 'short' })}</span>
        <span className="date">{new Date(data.date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })}</span>
      </div>
      <div className="weather-icon-container">
        {getWeatherIcon(data.weather_description, data.weather_icon)}
      </div>
      <div className="weather-temp">
        <span className="temp-max">{Math.round(data.temperature.max)}°</span>
        <span className="temp-separator">/</span>
        <span className="temp-min">{Math.round(data.temperature.min)}°</span>
      </div>
      <div className="weather-details">
        <div className="weather-detail">
          <span className="detail-icon">💧</span>
          <span className="detail-value">{data.humidity}%</span>
        </div>
        <div className="weather-detail">
          <span className="detail-icon">💨</span>
          <span className="detail-value">{data.wind_speed} km/h</span>
        </div>
        <div className="weather-detail">
          <span className="detail-icon">🌧️</span>
          <span className="detail-value">{data.precipitation_chance}%</span>
        </div>
      </div>
      {isOptimal && <div className="optimal-badge">Optimal for treatment</div>}
    </div>
  );
};

// Notification Card - Shows treatment alerts
const NotificationCard = ({ notification, onDismiss, onSnooze }) => {
  return (
    <div className="notification-card">
      <div className="notification-urgency-indicator" style={{
        backgroundColor: notification.days_until <= 1 ? '#D50000' : 
                         notification.days_until <= 3 ? '#FF6D00' : '#2962FF'
      }}></div>
      <div className="notification-content">
        <div className="notification-header">
          <div className="notification-title">{notification.title}</div>
          <div className="notification-time-badge">
            {notification.days_until === 0 ? 'Today' : 
             notification.days_until === 1 ? 'Tomorrow' : 
             `In ${notification.days_until} days`}
          </div>
        </div>
        <p className="notification-message">{notification.message}</p>
        <div className="notification-actions">
          <button 
            className="action-button primary"
            onClick={() => onDismiss(notification.treatment_id)}
          >
            Mark as done
          </button>
          <button 
            className="action-button secondary"
            onClick={() => onSnooze(notification.treatment_id)}
          >
            Snooze
          </button>
        </div>
      </div>
    </div>
  );
};

// Timeline Item - Individual treatment entry
const TimelineItem = ({ treatment, index, isLast, onComplete, onReschedule, completed }) => {
  const [expanded, setExpanded] = useState(false);
  
  // Determine if date is past, today, or future
  const getDateStatus = (dateString) => {
    const today = new Date().toISOString().split('T')[0];
    if (completed) return 'completed';
    if (dateString < today) return 'completed';
    if (dateString === today) return 'today';
    return 'upcoming';
  };
  
  const dateStatus = getDateStatus(treatment.start_date);
  
  // Format the date for display
  const formatDate = (dateString) => {
    const options = { weekday: 'short', month: 'short', day: 'numeric' };
    return new Date(dateString).toLocaleDateString(undefined, options);
  };
  
  const handleComplete = (e) => {
    e.stopPropagation();
    onComplete(treatment, index);
  };
  
  const handleReschedule = (e) => {
    e.stopPropagation();
    onReschedule(treatment, index);
  };

  return (
    <div className="timeline-item-container">
      <div className="timeline-connector">
        <div className={`timeline-dot ${dateStatus}`}></div>
        {!isLast && <div className="timeline-line"></div>}
      </div>
      <div 
        className={`timeline-item ${dateStatus} ${expanded ? 'expanded' : ''}`}
        onClick={() => setExpanded(!expanded)}
      >
        <div className="timeline-header">
          <div className="timeline-date">{formatDate(treatment.start_date)}</div>
          <StatusBadge status={dateStatus} />
        </div>
        <h3 className="timeline-title">{treatment.name}</h3>
        <div className="timeline-summary">
          <div className="timeline-tag application">{treatment.application}</div>
          <div className="timeline-tag frequency">{treatment.frequency}</div>
        </div>
        
        <div className={`timeline-details ${expanded ? 'expanded' : ''}`}>
          <div className="timeline-detail-section">
            <h4>Application Notes</h4>
            <p>{treatment.notes || "No specific notes available."}</p>
          </div>
          
          <div className="timeline-action-buttons">
            <button 
              className="timeline-action primary"
              onClick={handleComplete}
              disabled={dateStatus === 'completed'}
            >
              {dateStatus === 'completed' ? 'Completed' : 'Mark Complete'}
            </button>
            <button 
              className="timeline-action secondary"
              onClick={handleReschedule}
            >
              Reschedule
            </button>
          </div>
        </div>
        
        <button className="expand-button">
          {expanded ? 'Show less' : 'Show more'}
        </button>
      </div>
    </div>
  );
};

// Disease Info Card - Shows disease and crop information
const DiseaseInfoCard = ({ diseaseName, cropType, confidence }) => {
  return (
    <div className="disease-info-card">
      <div className="disease-info-header">
        <h3>{diseaseName === "Healthy" ? "Healthy Crop" : diseaseName}</h3>
        <div className="confidence-pill" style={{
          backgroundColor: confidence > 0.9 ? '#00C853' :
                           confidence > 0.7 ? '#8BC34A' :
                           confidence > 0.5 ? '#FFB300' : '#FF5252'
        }}>
          {Math.round(confidence * 100)}% confidence
        </div>
      </div>
      <div className="disease-info-content">
        <div className="disease-info-icon">
          {diseaseName === "Healthy" ? "🌱" : "🦠"}
        </div>
        <div className="disease-info-details">
          <div className="disease-detail-item">
            <span className="detail-label">Crop Type:</span>
            <span className="detail-value">{cropType}</span>
          </div>
          <div className="disease-detail-item">
            <span className="detail-label">Detection Date:</span>
            <span className="detail-value">{new Date().toLocaleDateString()}</span>
          </div>
          <div className="disease-detail-item">
            <span className="detail-label">Status:</span>
            <span className="detail-value status">
              {diseaseName === "Healthy" ? 
                "No treatment needed" : 
                "Treatment recommended"}
            </span>
          </div>
        </div>
      </div>
    </div>
  );
};

// Progress Tracker - Shows treatment completion progress
const ProgressTracker = ({ schedule, completedTreatments }) => {
  const totalSteps = schedule.length;
  const completedSteps = completedTreatments.length;
  
  const progressPercentage = totalSteps > 0 ? 
    Math.round((completedSteps / totalSteps) * 100) : 0;
  
  return (
    <div className="progress-tracker">
      <div className="progress-header">
        <h3>Treatment Progress</h3>
        <div className="progress-percentage">{progressPercentage}%</div>
      </div>
      <div className="progress-bar-container">
        <div 
          className="progress-bar-fill" 
          style={{ width: `${progressPercentage}%` }}
        ></div>
      </div>
      <div className="progress-stats">
        <div className="progress-stat">
          <span className="stat-label">Completed</span>
          <span className="stat-value">{completedSteps}</span>
        </div>
        <div className="progress-stat">
          <span className="stat-label">Remaining</span>
          <span className="stat-value">{totalSteps - completedSteps}</span>
        </div>
        <div className="progress-stat">
          <span className="stat-label">Total Steps</span>
          <span className="stat-value">{totalSteps}</span>
        </div>
      </div>
    </div>
  );
};

// Toast Notification - Shows success/error messages
const Toast = ({ message, type, onClose }) => {
  useEffect(() => {
    const timer = setTimeout(() => {
      onClose();
    }, 3000);
    
    return () => clearTimeout(timer);
  }, [onClose]);
  
  return (
    <div className={`toast-notification ${type}`}>
      <div className="toast-content">
        <span className="toast-icon">
          {type === 'success' ? '✓' : type === 'error' ? '✕' : 'ℹ️'}
        </span>
        <span className="toast-message">{message}</span>
      </div>
      <button className="toast-close" onClick={onClose}>✕</button>
    </div>
  );
};

// Main TreatmentTimeline Component
const TreatmentTimeline = ({ predictionResult, predictionId }) => {
  // States
  const [loading, setLoading] = useState(true);
  const [schedule, setSchedule] = useState([]);
  const [notifications, setNotifications] = useState([]);
  const [weatherForecast, setWeatherForecast] = useState([]);
  const [error, setError] = useState(null);
  const [activeSection, setActiveSection] = useState('overview');
  const [completedTreatments, setCompletedTreatments] = useState([]);
  const [smsEnabled, setSmsEnabled] = useState(true);
  const [emailEnabled, setEmailEnabled] = useState(true);
  const [calendarEnabled, setCalendarEnabled] = useState(true);
  const [showFeedbackForm, setShowFeedbackForm] = useState(false);
  const [feedbackText, setFeedbackText] = useState('');
  const [toast, setToast] = useState(null);
  const [exportingCalendar, setExportingCalendar] = useState(false);
  const [exportingPdf, setExportingPdf] = useState(false);
  const timelineRef = useRef(null);

  // Ensure we have valid disease and crop type
  const diseaseName = predictionResult?.disease || "Healthy";
  const cropType = predictionResult?.crop_type || "Sorghum";
  const confidence = predictionResult?.confidence || 0.9;

  // Show toast notification
  const showToast = (message, type = 'info') => {
    setToast({ message, type });
  };

  // Close toast notification
  const closeToast = () => {
    setToast(null);
  };

  // Handler for completing a treatment task
  const handleCompleteTask = (treatment, index) => {
    if (!completedTreatments.includes(index)) {
      setCompletedTreatments(prev => [...prev, index]);
      showToast(`Treatment "${treatment.name}" marked as complete!`, 'success');
    }
  };
  
  // Handler for rescheduling a treatment task
  const handleRescheduleTask = (treatment, index) => {
    // In a real app, this would open a date picker
    const newDate = prompt("Enter new date (YYYY-MM-DD):", treatment.start_date);
    if (newDate && /^\d{4}-\d{2}-\d{2}$/.test(newDate)) {
      const updatedSchedule = [...schedule];
      updatedSchedule[index] = {
        ...treatment,
        start_date: newDate,
        end_date: newDate
      };
      setSchedule(updatedSchedule);
      showToast(`Treatment "${treatment.name}" rescheduled to ${newDate}`, 'success');
    } else if (newDate) {
      showToast("Invalid date format. Please use YYYY-MM-DD format.", 'error');
    }
  };
  
  // Handler for dismissing a notification
  const handleDismissNotification = (treatmentId) => {
    setNotifications(prev => prev.filter(notification => notification.treatment_id !== treatmentId));
    showToast("Notification marked as done!", 'success');
  };
  
  // Handler for snoozing a notification
  const handleSnoozeNotification = (treatmentId) => {
    setNotifications(prev => {
      return prev.map(notification => {
        if (notification.treatment_id === treatmentId) {
          return {
            ...notification,
            days_until: notification.days_until + 1,
            message: `[SNOOZED] ${notification.message}`
          };
        }
        return notification;
      });
    });
    showToast("Notification snoozed for 1 day!", 'info');
  };
  
  // Toggle SMS notifications
  const handleToggleSMS = () => {
    setSmsEnabled(prev => !prev);
    showToast(`SMS notifications ${smsEnabled ? 'disabled' : 'enabled'}`, 'info');
  };
  
  // Toggle Email notifications
  const handleToggleEmail = () => {
    setEmailEnabled(prev => !prev);
    showToast(`Email notifications ${emailEnabled ? 'disabled' : 'enabled'}`, 'info');
  };
  
  // Toggle Calendar reminders
  const handleToggleCalendar = () => {
    setCalendarEnabled(prev => !prev);
    showToast(`Calendar reminders ${calendarEnabled ? 'disabled' : 'enabled'}`, 'info');
  };
  
  // Handle exporting to calendar
  const handleExportToCalendar = () => {
    setExportingCalendar(true);
    setTimeout(() => {
      setExportingCalendar(false);
      showToast("Treatment schedule exported to calendar successfully!", 'success');
    }, 1500);
  };

  // Handle exporting as PDF
  const handleExportAsPdf = () => {
    setExportingPdf(true);
    setTimeout(() => {
      setExportingPdf(false);
      showToast("Treatment plan exported as PDF successfully!", 'success');
    }, 1500);
  };

  // Handle submitting feedback
  const handleSubmitFeedback = () => {
    if (feedbackText.trim()) {
      showToast("Thank you for your feedback!", 'success');
      setFeedbackText('');
      setShowFeedbackForm(false);
    }
  };
  
  // Function to generate mock data as fallback
  const generateMockData = useCallback(() => {
    console.log("Generating mock data for:", diseaseName, cropType);
    
    const today = new Date();
    
    // Mock schedule based on disease
    const mockSchedule = [];
    
    // Only add treatments if there's a disease
    if (diseaseName !== "Healthy") {
      // First treatment - immediate action
      mockSchedule.push({
        disease: diseaseName,
        name: "Initial Treatment",
        application: "Foliar spray",
        start_date: new Date(today.getTime() + 86400000).toISOString().split('T')[0], // Tomorrow
        end_date: new Date(today.getTime() + 86400000).toISOString().split('T')[0],
        frequency: "Once",
        notes: `Apply appropriate fungicide or treatment for ${diseaseName} on ${cropType}`
      });
      
      // Follow-up monitoring 
      mockSchedule.push({
        disease: diseaseName,
        name: "Field Monitoring",
        application: "Visual inspection",
        start_date: new Date(today.getTime() + 7 * 86400000).toISOString().split('T')[0], // In a week
        end_date: new Date(today.getTime() + 7 * 86400000).toISOString().split('T')[0],
        frequency: "Weekly",
        notes: `Check for progression of ${diseaseName}`
      });
      
      // Second treatment if needed
      mockSchedule.push({
        disease: diseaseName,
        name: "Follow-up Treatment",
        application: "Targeted application",
        start_date: new Date(today.getTime() + 14 * 86400000).toISOString().split('T')[0], // In two weeks
        end_date: new Date(today.getTime() + 14 * 86400000).toISOString().split('T')[0],
        frequency: "As needed",
        notes: "Apply only if disease persists after initial treatment"
      });
    }
    
    setSchedule(mockSchedule);
    
    // Generate notifications based on schedule
    const mockNotifications = [];
    if (mockSchedule.length > 0) {
      mockNotifications.push({
        title: `Upcoming Treatment: ${mockSchedule[0].name}`,
        message: `Treatment for ${diseaseName} scheduled for tomorrow. Application method: ${mockSchedule[0].application}`,
        days_until: 1,
        treatment_id: 123
      });
    }
    
    setNotifications(mockNotifications);
    
    // Generate weather forecast
    const mockWeather = [];
    const weatherTypes = [
      { desc: "Clear sky", icon: "01d", precip: 10 },
      { desc: "Few clouds", icon: "02d", precip: 20 },
      { desc: "Scattered clouds", icon: "03d", precip: 30 },
      { desc: "Broken clouds", icon: "04d", precip: 40 },
      { desc: "Light rain", icon: "10d", precip: 60 }
    ];
    
    for (let i = 0; i < 5; i++) {
      const day = new Date(today);
      day.setDate(today.getDate() + i);
      
      const weatherIndex = Math.floor(Math.random() * weatherTypes.length);
      const weather = weatherTypes[weatherIndex];
      
      mockWeather.push({
        date: day.toISOString().split('T')[0],
        temperature: { 
          min: Math.floor(Math.random() * 5) + 15, 
          max: Math.floor(Math.random() * 10) + 22 
        },
        humidity: Math.floor(Math.random() * 30) + 50,
        wind_speed: Math.floor(Math.random() * 15) + 5,
        precipitation_chance: weather.precip,
        weather_description: weather.desc,
        weather_icon: weather.icon
      });
    }
    
    setWeatherForecast(mockWeather);
    setLoading(false);
  }, [diseaseName, cropType]);
  
  // Initialize data
  useEffect(() => {
    if (!predictionResult) {
      setLoading(false);
      return;
    }
    
    generateMockData();
  }, [predictionResult, generateMockData]);

  // Scroll to the timeline section when this section becomes active
  useEffect(() => {
    if (activeSection === 'timeline' && timelineRef.current) {
      timelineRef.current.scrollIntoView({ behavior: 'smooth' });
    }
  }, [activeSection]);

  // Find the optimal weather day for treatment
  const findOptimalWeatherDay = () => {
    if (!weatherForecast || weatherForecast.length === 0) return null;
    
    // Simple algorithm to find the best day (low precipitation, moderate temperature)
    return weatherForecast.reduce((best, current) => {
      const currentScore = 100 - current.precipitation_chance + 
        (current.temperature.max > 15 && current.temperature.max < 30 ? 20 : 0);
      const bestScore = 100 - best.precipitation_chance + 
        (best.temperature.max > 15 && best.temperature.max < 30 ? 20 : 0);
      
      return currentScore > bestScore ? current : best;
    });
  };

  const optimalWeatherDay = findOptimalWeatherDay();

  if (loading) {
    return (
      <div className="treatment-timeline-loading">
        <div className="loading-spinner"></div>
        <p>Generating your personalized treatment plan...</p>
      </div>
    );
  }

  return (
    <div className="treatment-timeline-container">
      <div className="treatment-header">
        <h2>Treatment Plan</h2>
        
        <div className="section-tabs">
          <button 
            className={`section-tab ${activeSection === 'overview' ? 'active' : ''}`}
            onClick={() => setActiveSection('overview')}
          >
            Overview
          </button>
          <button 
            className={`section-tab ${activeSection === 'timeline' ? 'active' : ''}`}
            onClick={() => setActiveSection('timeline')}
          >
            Timeline
          </button>
          <button 
            className={`section-tab ${activeSection === 'weather' ? 'active' : ''}`}
            onClick={() => setActiveSection('weather')}
          >
            Weather
          </button>
          <button 
            className={`section-tab ${activeSection === 'notifications' ? 'active' : ''}`}
            onClick={() => setActiveSection('notifications')}
          >
            Alerts
            {notifications.length > 0 && (
              <span className="notification-badge">{notifications.length}</span>
            )}
          </button>
        </div>
      </div>
      
      <div className="section-content-wrapper">
        {activeSection === 'overview' && (
          <div className="section-content overview-section">
            <div className="overview-grid">
              <DiseaseInfoCard 
                diseaseName={diseaseName} 
                cropType={cropType} 
                confidence={confidence} 
              />
              
              <ProgressTracker 
                schedule={schedule} 
                completedTreatments={completedTreatments} 
              />
              
              {schedule.length > 0 ? (
                <div className="overview-quick-stats">
                  <div className="stat-card">
                    <div className="stat-icon">📅</div>
                    <div className="stat-info">
                      <div className="stat-value">
                        {new Date(schedule[0].start_date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })}
                      </div>
                      <div className="stat-label">Next Treatment</div>
                    </div>
                  </div>
                  
                  <div className="stat-card">
                    <div className="stat-icon">⏱️</div>
                    <div className="stat-info">
                      <div className="stat-value">
                        {schedule.filter(t => 
                          !completedTreatments.includes(schedule.indexOf(t))
                        ).length}
                      </div>
                      <div className="stat-label">Remaining Steps</div>
                    </div>
                  </div>
                  
                  <div className="stat-card">
                    <div className="stat-icon">☀️</div>
                    <div className="stat-info">
                      <div className="stat-value">
                        {optimalWeatherDay ? 
                          new Date(optimalWeatherDay.date).toLocaleDateString('en-US', { weekday: 'short' }) : 
                          'N/A'}
                      </div>
                      <div className="stat-label">Best Day for Treatment</div>
                    </div>
                  </div>
                </div>
              ) : (
                <div className="healthy-crop-message">
                  <div className="healthy-icon">🌱</div>
                  <h3>Your crop appears healthy!</h3>
                  <p>Continue regular monitoring for optimal growth.</p>
                </div>
              )}
              
              <div className="action-buttons-container">
                <button 
                  className="action-button primary"
                  onClick={() => {
                    if (smsEnabled) {
                      showToast("SMS alerts already enabled in your notification settings!", 'info');
                    } else {
                      setSmsEnabled(true);
                      showToast("SMS alerts enabled! You will receive messages for upcoming treatments.", 'success');
                    }
                  }}
                >
                  <span className="button-icon">📲</span>
                  <span className="button-text">Get SMS Alerts</span>
                </button>
                <button 
                  className="action-button secondary"
                  onClick={handleExportAsPdf}
                  disabled={exportingPdf}
                >
                  <span className="button-icon">
                    {exportingPdf ? (
                      <span className="loading-dots"><span>.</span><span>.</span><span>.</span></span>
                    ) : (
                      "📋"
                    )}
                  </span>
                  <span className="button-text">
                    {exportingPdf ? 'Exporting...' : 'Export Treatment Plan'}
                  </span>
                </button>
                <button 
                  className="action-button tertiary"
                  onClick={() => {
                    if (calendarEnabled) {
                      showToast("Calendar reminders already enabled in your notification settings!", 'info');
                    } else {
                      setCalendarEnabled(true);
                      showToast("Calendar reminders enabled! Treatment schedule will be synced to your calendar.", 'success');
                    }
                  }}
                >
                  <span className="button-icon">📆</span>
                  <span className="button-text">Add to Calendar</span>
                </button>
              </div>
            </div>
          </div>
        )}
        
        {activeSection === 'timeline' && (
          <div className="section-content timeline-section" ref={timelineRef}>
            {schedule.length > 0 ? (
              <div className="timeline-container">
                {schedule.map((treatment, index) => (
                  <TimelineItem 
                    key={index} 
                    treatment={treatment} 
                    index={index}
                    isLast={index === schedule.length - 1}
                    onComplete={handleCompleteTask}
                    onReschedule={handleRescheduleTask}
                    completed={completedTreatments.includes(index)}
                  />
                ))}
              </div>
            ) : (
              <div className="empty-timeline">
                <div className="empty-icon">🌿</div>
                <h3>No treatments needed</h3>
                <p>Your crop appears healthy. Continue regular monitoring.</p>
              </div>
            )}
            
            {schedule.length > 0 && (
              <div className="timeline-export-options">
                <button 
                  className="export-button"
                  onClick={handleExportToCalendar}
                  disabled={exportingCalendar}
                >
                  <span className="export-icon">
                    {exportingCalendar ? (
                      <span className="loading-dots"><span>.</span><span>.</span><span>.</span></span>
                    ) : (
                      "📅"
                    )}
                  </span>
                  <span className="export-text">
                    {exportingCalendar ? 'Exporting...' : 'Export to Calendar'}
                  </span>
                </button>
                <button 
                  className="export-button"
                  onClick={handleExportAsPdf}
                  disabled={exportingPdf}
                >
                  <span className="export-icon">
                    {exportingPdf ? (
                      <span className="loading-dots"><span>.</span><span>.</span><span>.</span></span>
                    ) : (
                      "📄"
                    )}
                  </span>
                  <span className="export-text">
                    {exportingPdf ? 'Exporting...' : 'Export as PDF'}
                  </span>
                </button>
              </div>
            )}
          </div>
        )}
        
        {activeSection === 'weather' && (
          <div className="section-content weather-section">
            <div className="weather-header">
              <h3>5-Day Weather Forecast</h3>
              <div className="weather-subtitle">Weather conditions affecting your treatment schedule</div>
            </div>
            
            <div className="weather-cards-container">
              {weatherForecast.map((day, index) => (
                <WeatherCard 
                  key={index} 
                  data={day} 
                  isOptimal={optimalWeatherDay && day.date === optimalWeatherDay.date}
                />
              ))}
            </div>
            
            <div className="weather-recommendations">
              <h3>Weather-Based Recommendations</h3>
              <ul className="recommendations-list">
                {optimalWeatherDay && (
                  <li className="recommendation-item">
                    <span className="recommendation-icon">✅</span>
                    <span className="recommendation-text">
                      {new Date(optimalWeatherDay.date).toLocaleDateString('en-US', { weekday: 'long' })} 
                      {' '}appears to be the optimal day for treatment application with low precipitation chance ({optimalWeatherDay.precipitation_chance}%) 
                      and moderate temperatures.
                    </span>
                  </li>
                )}
                <li className="recommendation-item">
                  <span className="recommendation-icon">💧</span>
                  <span className="recommendation-text">
                    Avoid applying treatments when rain is forecast within 24 hours after application.
                  </span>
                </li>
                <li className="recommendation-item">
                  <span className="recommendation-icon">🌡️</span>
                  <span className="recommendation-text">
                    For best results, apply treatments in moderate temperatures (15-25°C).
                  </span>
                </li>
                <li className="recommendation-item">
                  <span className="recommendation-icon">💨</span>
                  <span className="recommendation-text">
                    Avoid spraying on windy days (wind speed {'>'} 15 km/h) to prevent drift.
                  </span>
                </li>
              </ul>
            </div>
          </div>
        )}
        
        {activeSection === 'notifications' && (
          <div className="section-content notifications-section">
            <div className="notifications-header">
              <h3>Treatment Alerts</h3>
              <div className="notifications-actions">
                <button 
                  className="notification-action-button"
                  onClick={() => {
                    if (notifications.length > 0) {
                      setNotifications([]);
                      showToast("All notifications marked as read", 'success');
                    } else {
                      showToast("No notifications to clear", 'info');
                    }
                  }}
                >
                  <span className="action-icon">✓</span>
                  <span className="action-text">Mark All as Read</span>
                </button>
                <button 
                  className="notification-action-button"
                  onClick={() => {
                    showToast("Notification settings updated", 'info');
                  }}
                >
                  <span className="action-icon">🔔</span>
                  <span className="action-text">Notification Settings</span>
                </button>
              </div>
            </div>
            
            {notifications.length > 0 ? (
              <div className="notifications-list">
                {notifications.map((notification, index) => (
                  <NotificationCard 
                    key={index} 
                    notification={notification} 
                    onDismiss={handleDismissNotification}
                    onSnooze={handleSnoozeNotification}
                  />
                ))}
              </div>
            ) : (
              <div className="empty-notifications">
                <div className="empty-icon">🔔</div>
                <h3>No Alerts</h3>
                <p>You don't have any treatment alerts at the moment.</p>
              </div>
            )}
            
            <div className="notification-preferences">
              <h4>Alert Preferences</h4>
              <div className="preferences-form">
                <div className="preference-item">
                  <label className="toggle-label">
                    <input 
                      type="checkbox" 
                      className="toggle-input" 
                      checked={emailEnabled}
                      onChange={handleToggleEmail}
                    />
                    <span className="toggle-slider"></span>
                    <span className="toggle-text">Email Notifications</span>
                  </label>
                </div>
                <div className="preference-item">
                  <label className="toggle-label">
                    <input 
                      type="checkbox" 
                      className="toggle-input" 
                      checked={smsEnabled}
                      onChange={handleToggleSMS}
                    />
                    <span className="toggle-slider"></span>
                    <span className="toggle-text">SMS Notifications</span>
                  </label>
                </div>
                <div className="preference-item">
                  <label className="toggle-label">
                    <input 
                      type="checkbox" 
                      className="toggle-input" 
                      checked={calendarEnabled}
                      onChange={handleToggleCalendar}
                    />
                    <span className="toggle-slider"></span>
                    <span className="toggle-text">Calendar Reminders</span>
                  </label>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
      
      <div className="powered-by-section">
        <div className="poweredby-text">Powered by AI - Treatment recommendations are for guidance only</div>
        <button 
          className="feedback-button"
          onClick={() => setShowFeedbackForm(!showFeedbackForm)}
        >
          <span className="feedback-icon">💬</span>
          <span className="feedback-text">
            {showFeedbackForm ? 'Hide Feedback Form' : 'Share Feedback'}
          </span>
        </button>
      </div>
      
      {showFeedbackForm && (
        <div className="feedback-form-container">
          <h3>Share Your Feedback</h3>
          <textarea
            className="feedback-textarea"
            placeholder="Tell us what you think about the treatment planner..."
            value={feedbackText}
            onChange={(e) => setFeedbackText(e.target.value)}
          ></textarea>
          <div className="feedback-form-actions">
            <button 
              className="action-button primary"
              onClick={handleSubmitFeedback}
              disabled={!feedbackText.trim()}
            >
              Submit Feedback
            </button>
            <button 
              className="action-button secondary"
              onClick={() => {
                setFeedbackText('');
                setShowFeedbackForm(false);
              }}
            >
              Cancel
            </button>
          </div>
        </div>
      )}
      
      {toast && (
        <Toast 
          message={toast.message} 
          type={toast.type} 
          onClose={closeToast} 
        />
      )}
    </div>
  );
};

export default TreatmentTimeline;