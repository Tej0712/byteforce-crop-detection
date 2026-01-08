import io
import csv
from datetime import datetime

class CSVExporter:
    def __init__(self):
        pass
        
    def export_prediction_data(self, prediction_data, historical_data=None):
        """
        Export prediction results to CSV format
        
        Args:
            prediction_data (dict): Current prediction results
            historical_data (list, optional): List of previous predictions
            
        Returns:
            bytes: CSV file as bytes
        """
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write header
        writer.writerow([
            'Timestamp', 
            'Crop Type', 
            'Disease Name', 
            'Confidence (%)', 
            'Image Filename',
            'Location',
            'Treatment Recommended'
        ])
        
        # Write current prediction data
        timestamp = prediction_data.get('timestamp', datetime.now().isoformat())
        writer.writerow([
            timestamp,
            prediction_data.get('crop_type', 'N/A'),
            prediction_data.get('disease_name', 'N/A'),
            f"{prediction_data.get('confidence', 0):.2f}",
            prediction_data.get('filename', 'N/A'),
            prediction_data.get('location', 'N/A'),
            prediction_data.get('treatment', 'N/A')
        ])
        
        # Add historical data if provided
        if historical_data:
            for entry in historical_data:
                timestamp = entry.get('timestamp', '')
                writer.writerow([
                    timestamp,
                    entry.get('crop_type', 'N/A'),
                    entry.get('disease_name', 'N/A'),
                    f"{entry.get('confidence', 0):.2f}",
                    entry.get('filename', 'N/A'),
                    entry.get('location', 'N/A'),
                    entry.get('treatment', 'N/A')
                ])
                
        # Convert to bytes
        output_str = output.getvalue()
        output.close()
        
        return output_str.encode('utf-8')
        
    def export_treatment_schedule(self, treatments):
        """
        Export treatment schedule to CSV format
        
        Args:
            treatments (list): List of treatment recommendations with timing
            
        Returns:
            bytes: CSV file as bytes
        """
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write header
        writer.writerow([
            'Disease', 
            'Treatment', 
            'Application Method',
            'Start Date',
            'End Date',
            'Frequency',
            'Notes'
        ])
        
        # Write treatment data
        for treatment in treatments:
            writer.writerow([
                treatment.get('disease', 'N/A'),
                treatment.get('name', 'N/A'),
                treatment.get('application', 'N/A'),
                treatment.get('start_date', 'N/A'),
                treatment.get('end_date', 'N/A'),
                treatment.get('frequency', 'N/A'),
                treatment.get('notes', '')
            ])
                
        # Convert to bytes
        output_str = output.getvalue()
        output.close()
        
        return output_str.encode('utf-8')