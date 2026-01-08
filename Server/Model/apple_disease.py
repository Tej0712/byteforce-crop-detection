import os
import numpy as np
import tensorflow as tf
import json
from tensorflow.keras.applications import MobileNet
from tensorflow.keras.models import Model, load_model
from tensorflow.keras.layers import Dense, GlobalAveragePooling2D
from tensorflow.keras.preprocessing.image import load_img, img_to_array
from PIL import Image
import cv2
import logging
tf.config.run_functions_eagerly(True)
# Set up logging
logging.basicConfig(level=logging.INFO, 
                    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class AppleDiseasePredictor:
    """Class to handle Apple disease detection using a MobileNet model."""
    
    def __init__(self, model_path=None):
        """Initialize the predictor with a pre-trained model."""
        self.model = None
        self.class_names = ['Apple_cedar_rust', 'Apple_black_rot', 'Apple_scab']
        
        # If no model path is provided, use a default path
        if model_path is None:
            script_dir = os.path.dirname(os.path.abspath(__file__))
            model_path = os.path.join(script_dir, "AppleOnlyDataAndModel", "apple_disease_model.h5")
        
        self.model_path = model_path
        self._load_model()

    def _load_model(self):
        """Load the pre-trained model."""
        try:
            if os.path.exists(self.model_path):
                logger.info(f"Loading Apple disease model from {self.model_path}")
                self.model = load_model(self.model_path, compile=False)
                self.model.compile(
                    optimizer=tf.keras.optimizers.Adam(),
                    loss='categorical_crossentropy',
                    metrics=['accuracy']
                )
                logger.info("Model loaded successfully")
            else:
                logger.warning(f"Model file not found: {self.model_path}")
                logger.info("Creating a new model")
                self._create_model()
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            logger.info("Creating a new model instead")
            self._create_model()
            
    def _create_model(self):
        """Create a new MobileNet model for Apple disease detection."""
        logger.info("Creating new MobileNet model for Apple disease detection")
        
        # Create a base model from MobileNet
        base_model = MobileNet(weights='imagenet', include_top=False, input_shape=(224, 224, 3))
        
        # Add custom layers
        x = base_model.output
        x = GlobalAveragePooling2D()(x)
        x = Dense(1024, activation='relu')(x)
        predictions = Dense(len(self.class_names), activation='softmax')(x)
        
        # Create the model
        self.model = Model(inputs=base_model.input, outputs=predictions)
        
        # Freeze the base model layers
        for layer in base_model.layers:
            layer.trainable = False
        
        # Compile the model
        self.model.compile(
            optimizer='adam',
            loss='categorical_crossentropy',
            metrics=['accuracy']
        )
        
        logger.info("New model created successfully")
    
    def preprocess_image(self, image_path=None, image_data=None):
        """
        Preprocess an image for prediction.
        
        Args:
            image_path (str, optional): Path to the image file
            image_data (bytes, optional): Raw image data
            
        Returns:
            numpy.ndarray: Preprocessed image as a numpy array
        """
        try:
            if image_path:
                img = cv2.imread(image_path)
                img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            elif image_data:
                nparr = np.frombuffer(image_data, np.uint8)
                img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            else:
                raise ValueError("Either image_path or image_data must be provided")
            
            # Resize to 224x224 (MobileNet input size)
            img = cv2.resize(img, (224, 224))
            
            # Convert to float and normalize to [0, 1]
            img = img.astype('float32') / 255.0
            
            # Add batch dimension
            img = np.expand_dims(img, axis=0)
            
            return img
        
        except Exception as e:
            logger.error(f"Error preprocessing image: {e}")
            raise
    
    def predict(self, image_path=None, image_data=None, top_k=3):
        """
        Predict the disease from an image.
        
        Args:
            image_path (str, optional): Path to the image file
            image_data (bytes, optional): Raw image data
            top_k (int): Number of top predictions to return
            
        Returns:
            list: List of prediction dictionaries with class names and probabilities
        """
        try:
            # Ensure model is loaded
            if self.model is None:
                self._load_model()
                if self.model is None:
                    raise ValueError("Model could not be loaded")
            
            # Preprocess the image
            preprocessed_img = self.preprocess_image(image_path, image_data)
            
            # Make prediction
            predictions = self.model.predict(preprocessed_img)
            
            # Get the indices of the top-k predictions
            topk_indices = np.argsort(predictions[0])[-top_k:][::-1]
            
            # Create prediction results
            results = []
            for i, idx in enumerate(topk_indices):
                results.append({
                    "rank": i + 1,
                    "class_id": int(idx),
                    "class_name": self.class_names[idx],
                    "probability": float(predictions[0][idx]),
                    "confidence": f"{float(predictions[0][idx]) * 100:.2f}%"
                })
            
            return results
        
        except Exception as e:
            logger.error(f"Error during prediction: {e}")
            raise
    
    def train_model(self, data_path, epochs=10, batch_size=32, save_path=None):
        """
        Train the model on the provided dataset.
        
        Args:
            data_path (str): Path to the dataset directory
            epochs (int): Number of training epochs
            batch_size (int): Batch size for training
            save_path (str, optional): Path to save the trained model
            
        Returns:
            dict: Training history
        """
        from tensorflow.keras.preprocessing.image import ImageDataGenerator
        
        logger.info(f"Training model on data from {data_path}")
        
        # Create data generators
        train_datagen = ImageDataGenerator(
            rescale=1./255,
            shear_range=0.2,
            zoom_range=0.2,
            horizontal_flip=True,
            validation_split=0.2
        )
        
        train_generator = train_datagen.flow_from_directory(
            data_path,
            target_size=(224, 224),
            batch_size=batch_size,
            class_mode='categorical',
            subset='training'
        )
        
        validation_generator = train_datagen.flow_from_directory(
            data_path,
            target_size=(224, 224),
            batch_size=batch_size,
            class_mode='categorical',
            subset='validation'
        )
        
        # Train the model
        history = self.model.fit(
            train_generator,
            epochs=epochs,
            validation_data=validation_generator,
            verbose=1
        )
        
        # Save the model if a path is provided
        if save_path:
            self.model.save(save_path)
            logger.info(f"Model saved to {save_path}")
        elif self.model_path:
            self.model.save(self.model_path)
            logger.info(f"Model saved to {self.model_path}")
        
        return history.history
    
    def get_treatment_recommendation(self, disease_name):
        """
        Get treatment recommendations for the detected disease.
        
        Args:
            disease_name (str): Name of the detected disease
            
        Returns:
            dict: Treatment and prevention recommendations
        """
        treatments = {
            "Apple_cedar_rust": {
                "treatment": "Apply fungicide containing myclobutanil, propiconazole, or thiophanate-methyl when the leaves start to emerge in spring.",
                "prevention": [
                    "Remove nearby cedar trees, which are alternate hosts",
                    "Plant disease-resistant apple varieties",
                    "Clean up fallen leaves and fruit",
                    "Apply fungicide as a preventive measure"
                ]
            },
            "Apple_black_rot": {
                "treatment": "Prune out diseased branches and remove mummified fruit. Apply fungicides like captan or myclobutanil during the growing season.",
                "prevention": [
                    "Remove cankers and mummified fruit",
                    "Prune and destroy dead wood",
                    "Maintain tree vigor with proper nutrition",
                    "Apply protective fungicides"
                ]
            },
            "Apple_scab": {
                "treatment": "Apply fungicides containing captan, myclobutanil, or thiophanate-methyl at 7-14 day intervals during rainy periods.",
                "prevention": [
                    "Plant scab-resistant varieties",
                    "Rake and destroy fallen leaves",
                    "Improve air circulation by proper pruning",
                    "Apply preventive fungicides on a schedule"
                ]
            },
            "Healthy": {
                "treatment": "No treatment needed. Continue regular care practices.",
                "prevention": [
                    "Regular monitoring for early disease detection",
                    "Proper irrigation and nutrition",
                    "Seasonal pruning to maintain air circulation",
                    "Use of disease-resistant varieties"
                ]
            }
        }
        
        # Check for exact match
        if disease_name in treatments:
            return treatments[disease_name]
        
        # Check for partial matches
        for key, value in treatments.items():
            if key.lower() in disease_name.lower() or disease_name.lower() in key.lower():
                return value
        
        # Default treatment for unknown diseases
        return {
            "treatment": "Consult with a local agricultural extension service for specific treatment recommendations.",
            "prevention": [
                "Regular monitoring for early disease detection",
                "Maintain tree vigor with proper nutrition and watering",
                "Improve air circulation through proper pruning",
                "Practice good sanitation by removing fallen leaves and fruit"
            ]
        }

# Function to train the model if needed
def train_apple_disease_model():
    """Train the Apple disease model on the dataset."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.join(script_dir, "AppleOnlyDataAndModel", "AppleData")
    model_path = os.path.join(script_dir, "AppleOnlyDataAndModel", "apple_disease_model.h5")
    
    predictor = AppleDiseasePredictor(model_path)
    predictor.train_model(data_path, epochs=20, save_path=model_path)
    
    return model_path

# Function to make a prediction with the model
def predict_apple_disease(image_path=None, image_data=None, top_k=3):
    """
    Predict Apple disease from an image.
    
    Args:
        image_path (str, optional): Path to the image file
        image_data (bytes, optional): Raw image data
        top_k (int): Number of top predictions to return
        
    Returns:
        dict: Prediction results
    """
    script_dir = os.path.dirname(os.path.abspath(__file__))
    model_path = os.path.join(script_dir, "AppleOnlyDataAndModel", "apple_disease_model.h5")
    
    predictor = AppleDiseasePredictor(model_path)
    
    # Check if model exists, if not, train it
    if not os.path.exists(model_path):
        logger.info("Model not found. Training a new model...")
        train_apple_disease_model()
        predictor = AppleDiseasePredictor(model_path)
    
    # Make prediction
    predictions = predictor.predict(image_path, image_data, top_k)
    
    # Get treatment recommendations for the top prediction
    top_disease = predictions[0]["class_name"]
    treatment = predictor.get_treatment_recommendation(top_disease)
    
    # Prepare result
    result = {
        "predictions": predictions,
        "treatment": treatment
    }
    
    if image_path:
        result["filename"] = os.path.basename(image_path)
    
    return result

# Main function for testing
if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        # If an image path is provided, make a prediction
        image_path = sys.argv[1]
        result = predict_apple_disease(image_path=image_path)
        print(json.dumps(result, indent=2))
    else:
        # If no image path is provided, train the model
        model_path = train_apple_disease_model()
        print(f"Model trained and saved to {model_path}")