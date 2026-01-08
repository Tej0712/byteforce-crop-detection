import os
import json
import numpy as np
import tensorflow as tf
import cv2
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing.image import img_to_array

def load_cassava_model(model_path='cassava_disease_model.h5'):
    """Load the trained cassava disease model."""
    model = load_model(model_path)
    return model

def load_class_mapping(mapping_path='class_names.json'):
    """Load class mapping from JSON file."""
    with open(mapping_path, 'r') as f:
        class_mapping = json.load(f)
    return class_mapping

def preprocess_image(image_path, target_size=(224, 224)):
    """Preprocess an image for prediction."""
    # Load image
    img = cv2.imread(image_path)
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    
    # Resize
    img = cv2.resize(img, target_size)
    
    # Normalize
    img = img.astype('float32') / 255.0
    
    # Expand dimensions for batch
    img = np.expand_dims(img, axis=0)
    
    return img

def predict_disease(image_path, model=None, class_mapping=None):
    """Predict cassava disease from an image."""
    # Load model and class mapping if not provided
    if model is None:
        model = load_cassava_model()
    
    if class_mapping is None:
        class_mapping = load_class_mapping()
    
    # Preprocess image
    img = preprocess_image(image_path)
    
    # Predict
    predictions = model.predict(img)
    
    # Get class with highest probability
    class_idx = np.argmax(predictions[0])
    probability = float(predictions[0][class_idx])
    
    # Map to disease name
    for folder, metadata in class_mapping.items():
        if metadata['id'] == str(class_idx):
            disease_name = metadata['name']
            break
    else:
        disease_name = f"Unknown (Class {class_idx})"
    
    return {
        'disease': disease_name,
        'probability': probability,
        'all_probabilities': {
            class_mapping[folder]['name']: float(predictions[0][int(class_mapping[folder]['id'])]) 
            for folder in class_mapping
        }
    }

def visualize_prediction(image_path, result):
    """Visualize prediction on the image."""
    # Load image
    img = cv2.imread(image_path)
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    
    # Add prediction text
    disease = result['disease']
    probability = result['probability']
    text = f"{disease}: {probability:.2f}"
    
    # Create a copy of the image with text overlay
    img_with_text = img.copy()
    
    # Get image dimensions
    height, width, _ = img.shape
    
    # Create a semi-transparent overlay for text background
    overlay = img.copy()
    cv2.rectangle(overlay, (0, height - 40), (width, height), (0, 0, 0), -1)
    
    # Add text
    cv2.putText(overlay, text, (10, height - 10), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    
    # Blend the overlay with the original image
    alpha = 0.7
    img_with_text = cv2.addWeighted(overlay, alpha, img, 1 - alpha, 0)
    
    return img_with_text