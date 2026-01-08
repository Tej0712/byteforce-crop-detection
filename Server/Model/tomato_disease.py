import os
import numpy as np
import tensorflow as tf
import json
from tensorflow.keras import layers, models
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.preprocessing.image import img_to_array
from PIL import Image
import logging
import cv2
import matplotlib.pyplot as plt
import io

# Set up logging
logging.basicConfig(level=logging.INFO, 
                    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class TomatoDiseasePredictor:
    """Class to handle Tomato disease detection using a CNN model."""
    
    def __init__(self, model_path=None):
        """Initialize the predictor with a pre-trained model."""
        self.model = None
        self.inference_model = None
        self.image_size = 224  # MobileNetV2 default input size
        
        # Full list of 10 classes based on your training logs
        self.class_names = [
            'Tomato_Bacterial_spot',
            'Tomato_Early_blight',
            'Tomato_Late_blight',
            'Tomato_Leaf_Mold',
            'Tomato_Septoria_leaf_spot',
            'Tomato_Spider_mites_Two_spotted_spider_mite',
            'Tomato__Target_Spot',
            'Tomato__Tomato_YellowLeaf__Curl_Virus',
            'Tomato__Tomato_mosaic_virus',
            'Tomato_healthy'
        ]
        
        # Store formatted class names for display
        self.display_names = [self.format_class_name(name) for name in self.class_names]
        
        # Create a mapping between display names and original names
        self.display_to_original = dict(zip(self.display_names, self.class_names))
        
        # If no model path is provided, use a default path
        if model_path is None:
            script_dir = os.path.dirname(os.path.abspath(__file__))
            model_path = os.path.join(script_dir, "TomatoDiseaseDataAndModel", "tomato_disease_model.h5")
        
        self.model_path = model_path
        self._load_model()
    
    def _load_model(self):
        """Load the pre-trained model."""
        try:
            if os.path.exists(self.model_path):
                logger.info(f"Loading Tomato disease model from {self.model_path}")
                # Load the model without compiling it first
                self.model = tf.keras.models.load_model(self.model_path, compile=False)
                # Compile the model with appropriate settings
                self.model.compile(
                    optimizer='adam',
                    loss='sparse_categorical_crossentropy',
                    metrics=['accuracy']
                )
                logger.info("Model loaded successfully")
                
                # Verify if the model output matches our class count
                if hasattr(self.model, 'output_shape'):
                    output_shape = self.model.output_shape
                    num_classes = output_shape[-1]
                    logger.info(f"Model has {num_classes} output classes, we have {len(self.class_names)} class names")
                    
                    # Adjust class names if needed
                    if num_classes != len(self.class_names):
                        logger.warning(f"Model output count ({num_classes}) doesn't match class names ({len(self.class_names)})")
                
                # Important: Create the inference model directly from the loaded model
                # This avoids weight copying issues
                self.inference_model = self.model
                
            else:
                logger.warning(f"Model file not found: {self.model_path}")
                logger.info("Creating a new model")
                self._create_model()
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            logger.info("Creating a new model instead")
            self._create_model()
    
    def _create_model(self):
        """Create a new model for Tomato disease detection using MobileNetV2."""
        logger.info("Creating new MobileNetV2 model for Tomato disease detection")
        
        # Create a base model from MobileNetV2 with pre-trained weights
        base_model = MobileNetV2(
            input_shape=(self.image_size, self.image_size, 3),
            include_top=False,
            weights='imagenet'
        )
        
        # Freeze the base model layers
        for layer in base_model.layers:
            layer.trainable = False
        
        # Add custom classification layers
        model = tf.keras.Sequential([
            # Input preprocessing
            tf.keras.layers.InputLayer(input_shape=(self.image_size, self.image_size, 3)),
            tf.keras.layers.Rescaling(1./127.5, offset=-1),  # Normalize to [-1, 1]
            
            # Base model
            base_model,
            
            # Classification head
            tf.keras.layers.GlobalAveragePooling2D(),
            tf.keras.layers.Dropout(0.2),
            tf.keras.layers.Dense(128, activation='relu'),
            tf.keras.layers.Dropout(0.2),
            tf.keras.layers.Dense(len(self.class_names), activation='softmax')
        ])
        
        # Compile the model
        model.compile(
            optimizer=tf.keras.optimizers.Adam(learning_rate=0.001),
            loss=tf.keras.losses.SparseCategoricalCrossentropy(),
            metrics=['accuracy']
        )
        
        # Set the model
        self.model = model
        
        # For inference, we use the same model
        self.inference_model = self.model
        
        logger.info("New model created successfully")
    
    def format_class_name(self, class_name):
        """Format class name for better display"""
        # Replace underscores with spaces
        name = class_name.replace('_', ' ')
        # Handle special formatting cases
        name = name.replace('Tomato ', '')
        name = name.replace('  ', ' ')
        name = name.replace('Two spotted spider mite', 'Two-spotted Spider Mite')
        name = name.replace('YellowLeaf  Curl Virus', 'Yellow Leaf Curl Virus')
        # Capitalize each word
        return ' '.join(word.capitalize() for word in name.split())
    
    def preprocess_image(self, image_path=None, image_data=None):
        """
        Preprocess an image for prediction.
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
            
            # Resize to model input size
            img = cv2.resize(img, (self.image_size, self.image_size))
            
            # Return as numpy array, preprocessing will be handled by the model's input layer
            img = np.array(img, dtype=np.float32)
            
            # Add batch dimension
            img = np.expand_dims(img, axis=0)
            
            return img
        
        except Exception as e:
            logger.error(f"Error preprocessing image: {e}")
            raise
    
    def predict(self, image_path=None, image_data=None, top_k=3):
        """
        Predict the disease from an image.
        """
        try:
            # Ensure model is loaded
            if self.inference_model is None:
                if self.model is None:
                    self._load_model()
                
                # Use the training model for inference if inference model is not available
                self.inference_model = self.model
                
            if self.inference_model is None:
                raise ValueError("Model could not be loaded")
            
            # Preprocess the image
            preprocessed_img = self.preprocess_image(image_path, image_data)
            
            # Make prediction
            predictions = self.inference_model.predict(preprocessed_img, verbose=0)
            
            # Log prediction distribution for debugging
            logger.info(f"Raw prediction values: {predictions[0]}")
            logger.info(f"Max prediction value: {np.max(predictions[0])}")
            logger.info(f"Prediction class: {np.argmax(predictions[0])}")
            
            # Get the indices of the top-k predictions
            topk_indices = np.argsort(predictions[0])[-top_k:][::-1]
            
            # Create prediction results
            results = []
            for i, idx in enumerate(topk_indices):
                if idx < len(self.class_names):
                    # Format the class name for better display
                    display_name = self.format_class_name(self.class_names[idx])
                    
                    results.append({
                        "rank": i + 1,
                        "class_id": int(idx),
                        "class_name": display_name,
                        "probability": float(predictions[0][idx]),
                        "confidence": f"{float(predictions[0][idx]) * 100:.2f}%"
                    })
                else:
                    logger.warning(f"Invalid class index: {idx}, max valid index: {len(self.class_names)-1}")
            
            return results
        
        except Exception as e:
            logger.error(f"Error during prediction: {e}")
            raise
    
    def train_model(self, data_dir, epochs=30, batch_size=32, save_path=None):
        """
        Train the model on the provided dataset.
        """
        logger.info(f"Training model on data from {data_dir}")
        
        # Create dataset from directory
        train_ds = tf.keras.preprocessing.image_dataset_from_directory(
            data_dir,
            validation_split=0.2,
            subset="training",
            seed=123,
            image_size=(self.image_size, self.image_size),
            batch_size=batch_size
        )
        
        val_ds = tf.keras.preprocessing.image_dataset_from_directory(
            data_dir,
            validation_split=0.2,
            subset="validation",
            seed=123,
            image_size=(self.image_size, self.image_size),
            batch_size=batch_size
        )
        
        # Get the class names from the dataset and update our list
        self.class_names = train_ds.class_names
        self.display_names = [self.format_class_name(name) for name in self.class_names]
        self.display_to_original = dict(zip(self.display_names, self.class_names))
        logger.info(f"Classes found: {self.class_names}")
        
        # Count samples per class to calculate class weights
        class_counts = {}
        for images, labels in train_ds:
            for label in labels:
                label_idx = label.numpy()
                class_name = self.class_names[label_idx]
                if class_name not in class_counts:
                    class_counts[class_name] = 0
                class_counts[class_name] += 1
                
        logger.info(f"Class distribution: {class_counts}")
        
        # Calculate class weights to handle imbalance
        total_samples = sum(class_counts.values())
        num_classes = len(class_counts)
        class_weights = {}
        
        for i, class_name in enumerate(self.class_names):
            count = class_counts.get(class_name, 0)
            # Avoid division by zero
            if count > 0:
                # Formula: inverse of frequency, normalized
                weight = (total_samples / (num_classes * count))
                class_weights[i] = weight
            else:
                class_weights[i] = 1.0
        
        logger.info(f"Class weights: {class_weights}")
        
        # Check for class imbalance
        min_samples = min(class_counts.values())
        max_samples = max(class_counts.values())
        if max_samples > min_samples * 3:  # If any class has 3x more samples than another
            logger.warning(f"Significant class imbalance detected: min={min_samples}, max={max_samples}")
            logger.info("Using class weights to balance training")
        
        # Optimize the dataset for performance
        AUTOTUNE = tf.data.AUTOTUNE
        train_ds = train_ds.cache().shuffle(1000).prefetch(buffer_size=AUTOTUNE)
        val_ds = val_ds.cache().prefetch(buffer_size=AUTOTUNE)
        
        # Data augmentation layer
        data_augmentation = tf.keras.Sequential([
            layers.RandomFlip("horizontal_and_vertical"),
            layers.RandomRotation(0.2),
            layers.RandomZoom(0.2),
            layers.RandomContrast(0.2),
        ])
        
        # Create new model with correct number of classes
        if self.model is None:
            self._create_model()
        
        # Apply data augmentation only during training
        # Create a model that includes the augmentation layers
        inputs = tf.keras.Input(shape=(self.image_size, self.image_size, 3))
        x = data_augmentation(inputs)
        x = self.model(x)
        model_with_augmentation = tf.keras.Model(inputs, x)
        
        # Copy the compilation settings
        model_with_augmentation.compile(
            optimizer=self.model.optimizer,
            loss=self.model.loss,
            metrics=self.model.metrics
        )
        
        # Setup callbacks for early stopping and model checkpointing
        early_stopping = tf.keras.callbacks.EarlyStopping(
            monitor='val_accuracy',
            patience=7,
            restore_best_weights=True
        )
        
        model_dir = os.path.dirname(self.model_path)
        checkpoint_path = os.path.join(model_dir, "model_checkpoint.h5")
        checkpoint = tf.keras.callbacks.ModelCheckpoint(
            checkpoint_path,
            monitor='val_accuracy',
            save_best_only=True,
            save_weights_only=False,
            verbose=1
        )
        
        # Reduce learning rate when plateau is reached
        reduce_lr = tf.keras.callbacks.ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.2,
            patience=3,
            min_lr=0.00001
        )
        
        # Train the model with augmentation for training data
        history = model_with_augmentation.fit(
            train_ds,
            validation_data=val_ds,
            epochs=epochs,
            callbacks=[early_stopping, checkpoint, reduce_lr],
            class_weight=class_weights,
            verbose=1
        )
        
        # Copy the best weights to the base model
        self.model.set_weights(model_with_augmentation.get_weights())
        
        # For inference, we use the base model without augmentation
        self.inference_model = self.model
        
        # Evaluate the model
        logger.info("Evaluating model on validation data...")
        results = self.model.evaluate(val_ds, verbose=1)
        logger.info(f"Validation accuracy: {results[1]:.4f}")
        
        # Save the model 
        if save_path:
            self.model.save(save_path)
            logger.info(f"Model saved to {save_path}")
        elif self.model_path:
            self.model.save(self.model_path)
            logger.info(f"Model saved to {self.model_path}")
        
        # Save accuracy and loss plots
        if hasattr(history, 'history'):
            # Create directory for plots if it doesn't exist
            model_dir = os.path.dirname(self.model_path)
            os.makedirs(model_dir, exist_ok=True)
            
            # Plot accuracy
            plt.figure(figsize=(12, 5))
            plt.subplot(1, 2, 1)
            plt.plot(history.history['accuracy'], label='Training Accuracy')
            plt.plot(history.history['val_accuracy'], label='Validation Accuracy')
            plt.legend(loc='lower right')
            plt.title('Training and Validation Accuracy')
            
            # Plot loss
            plt.subplot(1, 2, 2)
            plt.plot(history.history['loss'], label='Training Loss')
            plt.plot(history.history['val_loss'], label='Validation Loss')
            plt.legend(loc='upper right')
            plt.title('Training and Validation Loss')
            
            # Save the figure
            plt.savefig(os.path.join(model_dir, 'training_plots.png'))
            plt.close()
            
            # Save history as JSON
            with open(os.path.join(model_dir, 'history.json'), 'w') as f:
                json.dump({k: [float(val) for val in v] for k, v in history.history.items()}, f)
        
        return history.history if hasattr(history, 'history') else None
    
    def get_treatment_recommendation(self, disease_name):
        """
        Get treatment recommendations for the detected disease.
        """
        # Clean up disease name for matching
        clean_name = disease_name.lower()
        
        treatments = {
            "healthy": {
                "treatment": "No treatment needed. Continue regular care practices.",
                "prevention": [
                    "Regular monitoring for early disease detection",
                    "Proper irrigation and nutrition",
                    "Crop rotation",
                    "Use of disease-resistant varieties",
                    "Proper spacing for good air circulation"
                ]
            },
            "bacterial spot": {
                "treatment": "Apply copper-based bactericides every 7-10 days when symptoms first appear. Remove and destroy infected plants to prevent spread.",
                "prevention": [
                    "Use disease-free seeds and transplants",
                    "Avoid overhead irrigation and working in fields when plants are wet",
                    "Practice crop rotation with non-solanaceous crops",
                    "Plant resistant varieties when available",
                    "Maintain proper plant spacing for good air circulation"
                ]
            },
            "early blight": {
                "treatment": "Apply fungicides containing chlorothalonil, mancozeb, or copper at first sign of disease. Remove lower infected leaves carefully.",
                "prevention": [
                    "Rotate crops every 2-3 years",
                    "Space plants for good air circulation",
                    "Use mulch to prevent soil-splash",
                    "Water at base of plants to avoid wetting foliage",
                    "Remove garden debris at end of season"
                ]
            },
            "late blight": {
                "treatment": "Apply fungicides containing chlorothalonil, mancozeb, or copper hydroxide immediately when symptoms are detected. In severe cases, remove and destroy entire plants.",
                "prevention": [
                    "Plant resistant varieties",
                    "Avoid overhead irrigation",
                    "Space plants for good air circulation",
                    "Remove volunteer tomato and potato plants",
                    "Apply preventative fungicide before disease appears in high-risk conditions"
                ]
            },
            "leaf mold": {
                "treatment": "Apply fungicides containing chlorothalonil, mancozeb, or copper compounds when symptoms first appear. Improve greenhouse ventilation if growing indoors.",
                "prevention": [
                    "Use resistant varieties when available",
                    "Improve air circulation between plants",
                    "Avoid wetting leaves when watering",
                    "Maintain relative humidity below 85%",
                    "Remove and destroy infected plant debris"
                ]
            },
            "septoria leaf spot": {
                "treatment": "Apply fungicides containing chlorothalonil, copper, or mancozeb at first sign of disease. Remove and destroy infected leaves.",
                "prevention": [
                    "Rotate crops every 2-3 years",
                    "Avoid overhead watering",
                    "Space plants for good air circulation",
                    "Remove all debris at the end of the growing season",
                    "Mulch around plants to prevent soil splash"
                ]
            },
            "spider mite": {
                "treatment": "Apply insecticidal soap or neem oil to control mites. For severe infestations, use miticide specifically labeled for spider mites.",
                "prevention": [
                    "Regularly spray plants with water to discourage mite establishment",
                    "Increase humidity around plants",
                    "Introduce predatory mites or insects",
                    "Remove heavily infested plants",
                    "Keep plants well-watered to reduce stress"
                ]
            },
            "target spot": {
                "treatment": "Apply fungicides containing chlorothalonil, mancozeb, or copper compounds when symptoms first appear. Prune lower branches to improve air circulation.",
                "prevention": [
                    "Maintain adequate plant spacing",
                    "Prune to improve air circulation",
                    "Avoid overhead irrigation",
                    "Remove and destroy infected plant debris",
                    "Rotate crops annually"
                ]
            },
            "yellow leaf curl virus": {
                "treatment": "There is no cure once plants are infected. Remove and destroy infected plants to prevent spread to healthy plants.",
                "prevention": [
                    "Use virus-resistant varieties",
                    "Control whitefly vectors with appropriate insecticides",
                    "Use reflective mulches to repel whiteflies",
                    "Plant early to avoid peak whitefly season",
                    "Use floating row covers to protect young plants"
                ]
            },
            "mosaic virus": {
                "treatment": "There is no cure for viral infections. Remove and destroy infected plants to prevent spread.",
                "prevention": [
                    "Use virus-free certified seeds and transplants",
                    "Control insect vectors such as aphids",
                    "Wash hands and disinfect tools after handling plants",
                    "Avoid working in the garden when plants are wet",
                    "Remove weeds that can serve as virus hosts"
                ]
            }
        }
        
        # Find matching treatment
        for key, value in treatments.items():
            if key in clean_name:
                return value
        
        # Default treatment for unknown diseases
        return {
            "treatment": "Consult with a local agricultural extension service for specific treatment recommendations.",
            "prevention": [
                "Regular monitoring for early disease detection",
                "Maintain plant vigor with proper nutrition and watering",
                "Practice crop rotation",
                "Remove and destroy infected plant material",
                "Use disease-resistant varieties when available"
            ]
        }

# Function to train the model if needed
def train_tomato_disease_model():
    """Train the Tomato disease model on the dataset."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.join(script_dir, "TomatoDiseaseDataAndModel", "TomatoData")
    model_path = os.path.join(script_dir, "TomatoDiseaseDataAndModel", "tomato_disease_model.h5")
    
    predictor = TomatoDiseasePredictor(model_path)
    predictor.train_model(data_path, epochs=30, batch_size=32, save_path=model_path)
    
    return model_path

# Function to make a prediction with the model
def predict_tomato_disease(image_path=None, image_data=None, top_k=3):
    """
    Predict Tomato disease from an image.
    """
    script_dir = os.path.dirname(os.path.abspath(__file__))
    model_path = os.path.join(script_dir, "TomatoDiseaseDataAndModel", "tomato_disease_model.h5")
    
    try:
        predictor = TomatoDiseasePredictor(model_path)
        
        # Make prediction
        predictions = predictor.predict(image_path, image_data, top_k)
        
        # Safeguard against empty predictions
        if not predictions:
            return {
                "error": "Could not generate predictions",
                "recommendations": "Please try with a clearer image of a tomato plant."
            }
        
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
        
    except Exception as e:
        logger.error(f"Error during tomato disease prediction: {e}")
        return {
            "error": f"Prediction failed: {str(e)}",
            "recommendations": "Please try with a different image of a tomato plant."
        }

# Main function for testing
if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        # If an image path is provided, make a prediction
        image_path = sys.argv[1]
        result = predict_tomato_disease(image_path=image_path)
        print(json.dumps(result, indent=2))
    else:
        # If no image path is provided, train the model
        model_path = train_tomato_disease_model()
        print(f"Model trained and saved to {model_path}")