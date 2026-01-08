import os
import numpy as np
import tensorflow as tf
import json
import logging
import cv2
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing.image import img_to_array

# Set up logging
logging.basicConfig(level=logging.INFO, 
                    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class CornDiseasePredictor:
    """Class to handle Corn disease detection using a CNN model."""
    
    def __init__(self, model_path=None):
        """Initialize the predictor with a pre-trained model."""
        self.model = None
        self.class_names = [
            'Cercospora_Leaf_Spot', 
            'Common_Rust', 
            'Healthy', 
            'Northern_Leaf_Blight'
        ]
        
        if model_path is None:
            script_dir = os.path.dirname(os.path.abspath(__file__))
            model_path = os.path.join(script_dir, "CornDataAndModel", "corn_leaf_disease_model.h5")
        
        self.model_path = model_path
        self._load_model()
    
    def _load_model(self):
        """Load the pre-trained model."""
        try:
            if os.path.exists(self.model_path):
                logger.info(f"Loading Corn disease model from {self.model_path}")
                self.model = load_model(self.model_path)
                logger.info("Model loaded successfully")
            else:
                raise FileNotFoundError(f"Model file not found: {self.model_path}")
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            raise

    def preprocess_image(self, image_path=None, image_data=None):
        """Preprocess an image for prediction."""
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
            
            img = cv2.resize(img, (224, 224))
            img = img.astype('float32') / 255.0
            img = np.expand_dims(img, axis=0)
            
            return img
        
        except Exception as e:
            logger.error(f"Error preprocessing image: {e}")
            raise

    def predict(self, image_path=None, image_data=None, top_k=3):
        """Predict the disease from an image."""
        try:
            if self.model is None:
                self._load_model()
            
            preprocessed_img = self.preprocess_image(image_path, image_data)
            predictions = self.model.predict(preprocessed_img)
            topk_indices = np.argsort(predictions[0])[-top_k:][::-1]
            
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

def predict_corn_disease(image_path=None, image_data=None, top_k=3):
    """Predict corn disease given image path or image data."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    model_path = os.path.join(script_dir, "CornDataAndModel", "corn_leaf_disease_model.h5")
    
    predictor = CornDiseasePredictor(model_path)
    return predictor.predict(image_path=image_path, image_data=image_data, top_k=top_k)

# Main for standalone testing
if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        image_path = sys.argv[1]
        result = predict_corn_disease(image_path=image_path)
        print(json.dumps(result, indent=2))
    else:
        print("Provide an image path as an argument.")

import os
import numpy as np
import tensorflow as tf
import logging
import cv2

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class CornDiseasePredictor:
    """Class to handle Corn disease detection using a quantized TFLite model."""

    def __init__(self, model_path=None):
        """Initialize the predictor with a TFLite model."""
        self.interpreter = None
        self.input_details = None
        self.output_details = None
        self.class_names = ['Cercospora_leaf_spot', 'Common_rust', 'Northern_Leaf_Blight', 'Healthy']

        if model_path is None:
            script_dir = os.path.dirname(os.path.abspath(__file__))
            model_path = os.path.join(script_dir, "CornDataAndModel", "corn_leaf_disease_model_quantized.tflite")

        self.model_path = model_path
        self._load_model()

    def _load_model(self):
        """Load the TFLite model."""
        try:
            if os.path.exists(self.model_path):
                logger.info(f"Loading Corn disease model from {self.model_path}")
                self.interpreter = tf.lite.Interpreter(model_path=self.model_path)
                self.interpreter.allocate_tensors()
                self.input_details = self.interpreter.get_input_details()
                self.output_details = self.interpreter.get_output_details()
                logger.info("Model loaded successfully")
            else:
                raise FileNotFoundError(f"Model file not found: {self.model_path}")
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            raise

    def preprocess_image(self, image_path=None, image_data=None):
        """Preprocess the input image for the TFLite model."""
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

            # Resize to 224x224
            img = cv2.resize(img, (224, 224))

            # Normalize
            img = img.astype(np.float32) / 255.0

            # Add batch dimension
            img = np.expand_dims(img, axis=0)

            return img
        except Exception as e:
            logger.error(f"Error preprocessing image: {e}")
            raise

    def predict(self, image_path=None, image_data=None, top_k=3):
        """Predict the corn disease."""
        try:
            if self.interpreter is None:
                self._load_model()

            preprocessed_img = self.preprocess_image(image_path, image_data)

            self.interpreter.set_tensor(self.input_details[0]['index'], preprocessed_img)
            self.interpreter.invoke()
            output_data = self.interpreter.get_tensor(self.output_details[0]['index'])[0]

            topk_indices = np.argsort(output_data)[-top_k:][::-1]

            results = []
            for i, idx in enumerate(topk_indices):
                results.append({
                    "rank": i + 1,
                    "class_id": int(idx),
                    "class_name": self.class_names[idx],
                    "probability": float(output_data[idx]),
                    "confidence": f"{float(output_data[idx]) * 100:.2f}%"
                })

            return results
        except Exception as e:
            logger.error(f"Error during prediction: {e}")
            raise

# Function to make a prediction with the model
def predict_corn_disease(image_path=None, image_data=None, top_k=3):
    """Predict Corn disease from an image."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    model_path = os.path.join(script_dir, "CornDataAndModel", "corn_leaf_disease_model_quantized.tflite")

    predictor = CornDiseasePredictor(model_path)
    predictions = predictor.predict(image_path=image_path, image_data=image_data, top_k=top_k)

    return {
        "predictions": predictions
    }

# Main for testing
if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        image_path = sys.argv[1]
        result = predict_corn_disease(image_path=image_path)
        import json
        print(json.dumps(result, indent=2))
