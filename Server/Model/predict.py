import os
import torch
import torch.nn as nn
import torchvision.models as models
import torchvision.transforms as transforms
from PIL import Image
import json
import logging
import numpy as np
import argparse
from train import MODELS, get_model  # Direct import, no Model prefix

# Set up logging
logging.basicConfig(level=logging.INFO, 
                    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class EnsemblePredictor:
    """Predictor that uses multiple models for ensemble prediction."""
    
    def __init__(self, models_dir=None, device=None):
        """Initialize the ensemble predictor."""
        # Set device
        if device is None:
            self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        else:
            self.device = device
        
        logger.info(f"Using device: {self.device}")
        
        # Set models directory
        if models_dir is None:
            script_dir = os.path.dirname(os.path.abspath(__file__))
            self.models_dir = os.path.join(script_dir, "models")
        else:
            self.models_dir = models_dir
        
        # Initialize models dictionary
        self.models = {}
        self.class_names = {}
        self.num_classes = {}
        
        # Load available models
        self._load_models()
        
        # Set up preprocessing
        self.transform = transforms.Compose([
            transforms.Resize(256),
            transforms.CenterCrop(224),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
        ])
    
    def _load_models(self):
        """Load all available trained models."""
        # Find all model files
        model_files = [f for f in os.listdir(self.models_dir) 
                      if f.endswith(('.pth', '.pt')) and not f.endswith('_checkpoint.pth')]
        
        # First load standard models to ensure we have class mappings
        for model_file in model_files:
            if model_file.endswith('.pth'):
                model_name = model_file.split('.')[0]
                
                # Skip files that don't match our standard models 
                if not any(std_model in model_name for std_model in MODELS.keys()):
                    continue
                
                # Look for class mapping file
                class_file = os.path.join(self.models_dir, f"{model_name}_classes.json")
                if not os.path.exists(class_file):
                    logger.warning(f"Class mapping file not found for {model_name}, skipping model")
                    continue
                
                # Load class names
                with open(class_file, 'r') as f:
                    class_mapping = json.load(f)
                    # Convert string keys to integers if necessary
                    if all(k.isdigit() for k in class_mapping.keys()):
                        class_mapping = {int(k): v for k, v in class_mapping.items()}
                    
                    # Sort by class index
                    class_names = [class_mapping[i] for i in range(len(class_mapping))]
                    self.class_names[model_name] = class_names
                    self.num_classes[model_name] = len(class_names)
                
                # Initialize model
                try:
                    if model_name in MODELS:
                        model = get_model(model_name, self.num_classes[model_name])
                        model_path = os.path.join(self.models_dir, model_file)
                        model.load_state_dict(torch.load(model_path, map_location=self.device))
                        model = model.to(self.device)
                        model.eval()
                        self.models[model_name] = model
                        logger.info(f"Loaded model: {model_name} with {self.num_classes[model_name]} classes")
                    else:
                        logger.warning(f"Model {model_name} not recognized, skipping")
                except Exception as e:
                    logger.error(f"Error loading model {model_name}: {e}")
        
        # Now attempt to load other models (like best_model.pt and last_model.pt)
        # We'll need a reference class mapping
        reference_class_names = None
        reference_num_classes = None
        
        # Find a reference model to get class names
        for model_name in self.class_names:
            reference_class_names = self.class_names[model_name]
            reference_num_classes = self.num_classes[model_name]
            break  # Use the first available class mapping
        
        if reference_class_names is None:
            logger.warning("No reference class mapping found, can't load additional models")
            return
        
        # Now load non-standard models
        for model_file in model_files:
            model_name = model_file.split('.')[0]
            
            # Skip if model was already loaded
            if model_name in self.models:
                continue
            
            # Try different approaches to load the model
            try:
                model_path = os.path.join(self.models_dir, model_file)
                
                # First try: Load as a complete model
                try:
                    model = torch.load(model_path, map_location=self.device)
                    
                    # Check if it's a complete model
                    if not isinstance(model, dict) and not isinstance(model, OrderedDict):
                        model.eval()
                        self.models[model_name] = model
                        self.class_names[model_name] = reference_class_names
                        self.num_classes[model_name] = reference_num_classes
                        logger.info(f"Loaded complete model: {model_name} with {self.num_classes[model_name]} classes")
                        continue  # Successfully loaded
                except Exception as e:
                    logger.debug(f"Could not load {model_name} as a complete model: {e}")
                
                # Second try: Load as a state dict for a base architecture
                for base_model in MODELS:
                    try:
                        model = get_model(base_model, reference_num_classes)
                        state_dict = torch.load(model_path, map_location=self.device)
                        model.load_state_dict(state_dict)
                        model = model.to(self.device)
                        model.eval()
                        self.models[model_name] = model
                        self.class_names[model_name] = reference_class_names
                        self.num_classes[model_name] = reference_num_classes
                        logger.info(f"Loaded {model_name} as a {base_model} model with {reference_num_classes} classes")
                        break  # Successfully loaded with this architecture
                    except Exception as e:
                        continue  # Try next architecture
                
                # If model was loaded with any method, continue to the next file
                if model_name in self.models:
                    continue
                
                # If we reached here, all attempts failed
                logger.warning(f"Could not load model {model_name} with any method")
                
            except Exception as e:
                logger.error(f"Error loading model {model_name}: {e}")
        
        logger.info(f"Loaded {len(self.models)} models for ensemble prediction")
        logger.info(f"Available models: {list(self.models.keys())}")
    
    def preprocess_image(self, image_path):
        """Preprocess an image for prediction."""
        try:
            image = Image.open(image_path).convert('RGB')
            return self.transform(image).unsqueeze(0).to(self.device)
        except Exception as e:
            logger.error(f"Error preprocessing image: {e}")
            raise
    
    def predict_single_model(self, model_name, image_tensor, top_k=3):
        """Make prediction using a single model."""
        if model_name not in self.models:
            logger.error(f"Model {model_name} not loaded")
            return None
        
        model = self.models[model_name]
        class_names = self.class_names[model_name]
        
        with torch.no_grad():
            outputs = model(image_tensor)
            probabilities = torch.nn.functional.softmax(outputs, dim=1)[0]
            
            # Get top-k predictions
            topk_probs, topk_indices = torch.topk(probabilities, min(top_k, len(class_names)))
            
            # Convert to lists
            topk_probs = topk_probs.cpu().numpy().tolist()
            topk_indices = topk_indices.cpu().numpy().tolist()
            
            # Create prediction results
            predictions = []
            for i, (prob, idx) in enumerate(zip(topk_probs, topk_indices)):
                predictions.append({
                    "rank": i + 1,
                    "class_id": idx,
                    "class_name": class_names[idx],
                    "probability": prob,
                    "confidence": f"{prob * 100:.2f}%"
                })
            
            return predictions
    
    def predict_ensemble(self, image_path, top_k=3, ensemble_method="averaging"):
        """Make prediction using ensemble of models."""
        # Preprocess image
        image_tensor = self.preprocess_image(image_path)
        
        # Check if we have models
        if not self.models:
            logger.error("No models loaded for prediction")
            return {"error": "No models loaded for prediction"}
        
        # Get predictions from each model
        all_predictions = {}
        for model_name in self.models:
            all_predictions[model_name] = self.predict_single_model(model_name, image_tensor, top_k)
        
        # Use specified ensemble method
        if ensemble_method == "averaging":
            ensemble_result = self._ensemble_by_averaging(all_predictions)
        elif ensemble_method == "voting":
            ensemble_result = self._ensemble_by_voting(all_predictions)
        else:
            logger.warning(f"Unknown ensemble method: {ensemble_method}, falling back to averaging")
            ensemble_result = self._ensemble_by_averaging(all_predictions)
        
        # Create final result
        result = {
            "filename": os.path.basename(image_path),
            "ensemble_prediction": ensemble_result,
            "individual_predictions": all_predictions
        }
        
        return result
    
    def _ensemble_by_averaging(self, all_predictions):
        """Combine predictions by averaging probabilities."""
        # Create a dictionary to store all class probabilities
        class_probs = {}
        
        # For each model's predictions
        for model_name, predictions in all_predictions.items():
            # For each class prediction
            for pred in predictions:
                class_name = pred["class_name"]
                prob = pred["probability"]
                
                if class_name not in class_probs:
                    class_probs[class_name] = []
                
                class_probs[class_name].append(prob)
        
        # Calculate average probability for each class
        avg_probs = {}
        for class_name, probs in class_probs.items():
            avg_probs[class_name] = sum(probs) / len(probs)
        
        # Sort by probability
        sorted_classes = sorted(avg_probs.items(), key=lambda x: x[1], reverse=True)
        
        # Create ensemble predictions
        ensemble_predictions = []
        for i, (class_name, prob) in enumerate(sorted_classes[:5]):  # Return top 5 ensemble predictions
            ensemble_predictions.append({
                "rank": i + 1,
                "class_name": class_name,
                "probability": prob,
                "confidence": f"{prob * 100:.2f}%"
            })
        
        return ensemble_predictions
    
    def _ensemble_by_voting(self, all_predictions):
        """Combine predictions by majority voting."""
        # Create a dictionary to store votes for each class
        class_votes = {}
        
        # For each model's predictions
        for model_name, predictions in all_predictions.items():
            # Only consider the top prediction from each model
            top_pred = predictions[0]
            class_name = top_pred["class_name"]
            prob = top_pred["probability"]
            
            if class_name not in class_votes:
                class_votes[class_name] = {"votes": 0, "total_prob": 0}
            
            class_votes[class_name]["votes"] += 1
            class_votes[class_name]["total_prob"] += prob
        
        # Sort by votes, then by average probability
        sorted_classes = sorted(
            class_votes.items(),
            key=lambda x: (x[1]["votes"], x[1]["total_prob"] / x[1]["votes"]),
            reverse=True
        )
        
        # Create ensemble predictions
        ensemble_predictions = []
        for i, (class_name, vote_info) in enumerate(sorted_classes[:5]):  # Return top 5 ensemble predictions
            avg_prob = vote_info["total_prob"] / vote_info["votes"]
            ensemble_predictions.append({
                "rank": i + 1,
                "class_name": class_name,
                "votes": vote_info["votes"],
                "probability": avg_prob,
                "confidence": f"{avg_prob * 100:.2f}%"
            })
        
        return ensemble_predictions

def predict_image(image_path, model_name=None, top_k=3, ensemble=True, ensemble_method="averaging"):
    """
    Predict crop disease from an image.
    
    Args:
        image_path: Path to the image
        model_name: Name of the model to use (if ensemble=False)
        top_k: Number of top predictions to return
        ensemble: Whether to use ensemble prediction
        ensemble_method: Method for ensemble ("averaging" or "voting")
    
    Returns:
        Dictionary with prediction results
    """
    script_dir = os.path.dirname(os.path.abspath(__file__))
    models_dir = os.path.join(script_dir, "models")
    
    predictor = EnsemblePredictor(models_dir)
    
    if ensemble:
        return predictor.predict_ensemble(image_path, top_k, ensemble_method)
    else:
        if not model_name:
            # If no model specified but ensemble=False, use the first available model
            if predictor.models:
                model_name = list(predictor.models.keys())[0]
            else:
                return {"error": "No models available for prediction"}
        
        if model_name not in predictor.models:
            return {"error": f"Model {model_name} not found or not loaded"}
        
        # Preprocess image
        image_tensor = predictor.preprocess_image(image_path)
        
        # Make prediction
        predictions = predictor.predict_single_model(model_name, image_tensor, top_k)
        
        return {
            "filename": os.path.basename(image_path),
            "model_used": model_name,
            "predictions": predictions
        }

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Predict crop disease from an image")
    parser.add_argument("--image", type=str, required=True, help="Path to the image")
    parser.add_argument("--model", type=str, default=None, help="Model to use (default: ensemble)")
    parser.add_argument("--top_k", type=int, default=3, help="Number of top predictions to return")
    parser.add_argument("--no-ensemble", action="store_true", help="Disable ensemble prediction")
    parser.add_argument("--ensemble-method", type=str, default="averaging", 
                       choices=["averaging", "voting"], help="Ensemble method")
    
    args = parser.parse_args()
    
    result = predict_image(
        args.image, 
        args.model, 
        args.top_k, 
        not args.no_ensemble, 
        args.ensemble_method
    )
    
    print(json.dumps(result, indent=2))