import React from "react";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, PieChart, Pie, Cell, Legend } from "recharts";
import "../styles/AnalysisResults.css";

const COLORS = ["#0088FE", "#00C49F", "#FFBB28", "#FF8042"];

const AnalysisResults = ({ result }) => {
  if (!result) {
    return <p>No analysis data available.</p>;
  }

  const { disease, confidence, description, allPredictions, treatmentDetails } = result;

  const barData = allPredictions.map((pred) => ({
    name: pred.class_name,
    confidence: parseFloat(pred.probability) * 100,
  }));

  const pieData = allPredictions.map((pred) => ({
    name: pred.class_name,
    value: parseFloat(pred.probability) * 100,
  }));

  return (
    <div className="analysis-results-container">
      <h2>Analysis Results</h2>

      <div className="disease-info">
        <h3>Disease: {disease}</h3>
        <p><strong>Confidence:</strong> {Math.round(confidence * 100)}%</p>
        <p>{description}</p>
      </div>

      <div className="charts-container">
        <div className="chart-wrapper">
          <h3>Prediction Confidence</h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={barData} layout="vertical">
              <XAxis type="number" domain={[0, 100]} />
              <YAxis type="category" dataKey="name" width={100} />
              <Tooltip />
              <Bar dataKey="confidence" fill="#0088FE" />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="chart-wrapper">
          <h3>Probability Distribution</h3>
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie data={pieData} dataKey="value" nameKey="name" outerRadius={100} label>
                {pieData.map((_, index) => (
                  <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                ))}
              </Pie>
              <Tooltip />
              <Legend />
            </PieChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="treatment-info">
        <h3>Treatment & Prevention</h3>
        <p><strong>Treatment:</strong> {treatmentDetails.treatment}</p>
        <p><strong>Prevention:</strong></p>
        <ul>
          {treatmentDetails.prevention.length > 0 ? (
            treatmentDetails.prevention.map((step, index) => <li key={index}>{step}</li>)
          ) : (
            <li>No specific prevention methods available.</li>
          )}
        </ul>
      </div>
    </div>
  );
};

export default AnalysisResults;