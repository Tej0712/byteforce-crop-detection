import os
import numpy as np
import tensorflow as tf
import json
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing.image import img_to_array
from tensorflow.keras.applications.efficientnet import preprocess_input
from PIL import Image
import io
import logging

# Set up logging
logging.basicConfig(level=logging.INFO, 
                    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class SoybeanDiseasePredictor:
    """Class to handle Soybean disease detection using a pre-trained model."""
    
    def __init__(self, model_path=None):
        if model_path is None:
            script_dir = os.path.dirname(os.path.abspath(__file__))
            model_path = os.path.join(script_dir, "SoyabeanLeafDiseaseDataAndModel", "soybean_disease_model.h5")
        
        self.model_path = model_path
        self.model = None
        self.class_names = []

        self._load_class_names()
        self._load_model()
    
    def _load_class_names(self):
        script_dir = os.path.dirname(os.path.abspath(__file__))
        class_names_path = os.path.join(script_dir, "SoyabeanLeafDiseaseDataAndModel", "class_names.json")
        try:
            with open(class_names_path, 'r') as f:
                class_mapping = json.load(f)
                class_mapping = {int(k): v for k, v in class_mapping.items()}
                self.class_names = [class_mapping[i] for i in sorted(class_mapping)]
                logger.info(f"Loaded class names: {self.class_names}")
        except Exception as e:
            logger.error(f"Error loading class names: {e}")
            raise

    def _load_model(self):
        try:
            if os.path.exists(self.model_path):
                logger.info(f"Loading trained model from {self.model_path}")
                self.model = load_model(self.model_path)
            else:
                raise FileNotFoundError(f"Trained model not found at {self.model_path}")
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            raise

    def preprocess_image(self, image_path=None, image_data=None):
        try:
            if image_path:
                img = Image.open(image_path)
            elif image_data:
                img = Image.open(io.BytesIO(image_data))
            else:
                raise ValueError("Either image_path or image_data must be provided")

            img = img.convert("RGB")
            img = img.resize((300, 300))  # Match training input
            img_array = img_to_array(img)
            img_array = preprocess_input(img_array)
            img_array = np.expand_dims(img_array, axis=0)
            return img_array
        except Exception as e:
            logger.error(f"Error preprocessing image: {e}")
            raise

    def predict(self, image_path=None, image_data=None, top_k=3):
        try:
            img = self.preprocess_image(image_path, image_data)
            predictions = self.model.predict(img)[0]
            topk_indices = np.argsort(predictions)[-top_k:][::-1]

            results = []
            for i, idx in enumerate(topk_indices):
                results.append({
                    "rank": i + 1,
                    "class_id": int(idx),
                    "class_name": self.class_names[idx],
                    "probability": float(predictions[idx]),
                    "confidence": f"{float(predictions[idx]) * 100:.2f}%"
                })
            return results
        except Exception as e:
            logger.error(f"Error during prediction: {e}")
            raise
    def get_treatment_recommendation(self, disease_name):
        """
        Get treatment recommendations for the detected disease.
        """
        treatments = {
            "Healthy": {
                "treatment": "No treatment needed. Continue regular care practices.",
                "prevention": [
                    "Regular monitoring for early disease detection",
                    "Proper irrigation and nutrition",
                    "Crop rotation",
                    "Use of disease-resistant varieties"
                ]
            },
            "Healty": {  # Account for typo in dataset
                "treatment": "No treatment needed. Continue regular care practices.",
                "prevention": [
                    "Regular monitoring for early disease detection",
                    "Proper irrigation and nutrition",
                    "Crop rotation",
                    "Use of disease-resistant varieties"
                ]
            },
            "Yellow Mosaic": {
                "treatment": "There is no direct cure for viral diseases like Yellow Mosaic. Remove and destroy infected plants to prevent spread. Apply insecticides to control whitefly vectors.",
                "prevention": [
                    "Use certified disease-free seeds",
                    "Plant resistant varieties",
                    "Control whitefly populations with appropriate insecticides",
                    "Maintain proper plant spacing for good air circulation",
                    "Implement weed control measures as weeds can harbor the virus"
                ]
            },
            "Sudden Death Syndrome": {
                "treatment": "No effective in-season treatments exist. Management is primarily preventative. Once symptoms appear, focus on preventing spread and planning for next season.",
                "prevention": [
                    "Plant resistant varieties",
                    "Improve soil drainage",
                    "Practice crop rotation with non-host crops",
                    "Plant in well-drained soils with good fertility",
                    "Avoid compacted soils and early planting in cool, wet soils"
                ]
            },
            "Bacterial Pustule": {
                "treatment": "Apply copper-based bactericides early in the infection cycle. In severe cases, certain antibiotics may be recommended by agricultural specialists.",
                "prevention": [
                    "Use resistant cultivars",
                    "Practice crop rotation",
                    "Plow under crop residue after harvest",
                    "Use pathogen-free seed",
                    "Maintain proper plant spacing"
                ]
            },
            "Rust": {
                "treatment": "Apply appropriate fungicides like triazoles or strobilurins when symptoms first appear. Timing is critical for effective control.",
                "prevention": [
                    "Plant resistant varieties",
                    "Early planting to avoid peak rust season",
                    "Scout fields regularly",
                    "Preventative fungicide applications in high-risk areas",
                    "Eliminate volunteer soybeans and alternative hosts"
                ]
            },
            "Frogeye Leaf Spot": {
                "treatment": "Apply appropriate fungicides such as strobilurins, triazoles, or a mixture of both when symptoms first appear.",
                "prevention": [
                    "Plant resistant varieties",
                    "Rotate crops with non-host crops",
                    "Improve field drainage",
                    "Apply foliar fungicides preventively in areas with history of the disease",
                    "Incorporate crop residue to promote decomposition"
                ]
            },
            "Target Leaf Spot": {
                "treatment": "Apply fungicides containing chlorothalonil, azoxystrobin, or other strobilurins when symptoms first appear.",
                "prevention": [
                    "Plant disease-resistant varieties",
                    "Crop rotation with non-host crops",
                    "Proper field sanitation",
                    "Prevent extended periods of leaf wetness",
                    "Proper plant spacing for good air circulation"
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
                "Maintain plant vigor with proper nutrition and watering",
                "Practice crop rotation",
                "Remove and destroy infected plant material",
                "Use disease-resistant varieties when available"
            ]
        }

# Function to predict with the model
def predict_soybean_disease(image_path=None, image_data=None, top_k=3):
    script_dir = os.path.dirname(os.path.abspath(__file__))
    model_path = os.path.join(script_dir, "SoyabeanLeafDiseaseDataAndModel", "soybean_disease_model.h5")
    
    if not os.path.exists(model_path):
        raise FileNotFoundError("Trained model not found. Please run train_soybean_model.py first.")

    predictor = SoybeanDiseasePredictor(model_path)
    predictions = predictor.predict(image_path=image_path, image_data=image_data, top_k=top_k)

    top_disease = predictions[0]["class_name"] if predictions else "Unknown"
    treatment = predictor.get_treatment_recommendation(top_disease)

    result = {
        "predictions": predictions,
        "treatment": treatment
    }

    if image_path:
        result["filename"] = os.path.basename(image_path)

    return result


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        image_path = sys.argv[1]
        result = predict_soybean_disease(image_path=image_path)
        print(json.dumps(result, indent=2))
    else:
        print("Usage: python soybean_disease.py <image_path>")