# ByteForce
Pi515 Contest

# Crop Disease Detection System

A machine learning application designed to detect crop diseases from images, built by ByteForce.

## Project Structure

```
ByteForce/
├── Data/               # Training and processed data
├── Server/             # Backend API
│   ├── Model/          # ML model training and evaluation
│   ├── app/            # FastAPI application
│   ├── requirements.txt
├── frontend/           # React frontend
    ├── public/
    ├── src/            # React source code
    ├── package.json
```

## Setup Instructions

### Backend Setup

1. Navigate to the Server directory:
   ```
   cd Server
   ```

2. Create and activate a virtual environment (optional but recommended):
   ```
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

4. Start the FastAPI server:
   ```
   cd app
   uvicorn main:app --reload
   ```
   The API will be available at http://localhost:8000

### Frontend Setup

1. Navigate to the frontend directory:
   ```
   cd frontend
   ```

2. Install dependencies:
   ```
   npm install
   ```

3. Start the development server:
   ```
   npm start
   ```
   The application will be available at http://localhost:3000

## API Endpoints

- `GET /` - Root endpoint, returns a status message
- `POST /api/predict` - Upload an image and get disease prediction

## Features

- **Crop Disease Detection**: Upload images of crop leaves to detect diseases
- **Treatment Recommendations**: Get treatment suggestions for identified diseases
- **User-friendly Interface**: Easy-to-use web interface for farmers

## Technology Stack

- **Frontend**: React.js
- **Backend**: FastAPI (Python)
- **Machine Learning**: PyTorch, TensorFlow
- **Image Processing**: OpenCV, Pillow

## Model Information

The application uses ResNet18 architecture trained on various plant disease datasets including:
- PlantVillage Dataset (87,000 images)
- ISU Puccinia sorghi Dataset
- Sorghum Disease Dataset

## Troubleshooting

### Backend Issues

- Make sure you're using Python 3.8+ 
- Check if the model file exists at the specified path
- Verify that port 8000 is not being used by another application

### Frontend Issues

- Ensure Node.js is version 14+ 
- Check that the API URL in the frontend code matches your backend URL
- Clear browser cache if you encounter UI issues

## Contributors

- Abhay
- Neha
- Srika
- Umesh
- Meghasyam


source venv/bin/activate
