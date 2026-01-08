import os
import torch
import torch.nn as nn
import torchvision.models as models
from loadData import load_data  # Direct import, no Model prefix
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import json
import logging
import argparse
from tqdm import tqdm
from train import MODELS, get_model  # Direct import, no Model prefix

# Set up logging
logging.basicConfig(level=logging.INFO, 
                    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def load_trained_model(model_name, num_classes, model_path):
    """Load a trained model from disk."""
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    
    # Initialize model architecture
    model = get_model(model_name, num_classes)
    model = model.to(device)
    
    # Load weights
    try:
        model.load_state_dict(torch.load(model_path, map_location=device))
        logger.info(f"Successfully loaded model from {model_path}")
        return model, device
    except Exception as e:
        logger.error(f"Failed to load model from {model_path}: {e}")
        raise

def evaluate_model(model_name, data_dir=None, models_dir=None, batch_size=None, plot=True):
    """Evaluate a trained model and return metrics."""
    # Determine directories
    if models_dir is None:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        models_dir = os.path.join(script_dir, "models")
    
    if data_dir is None:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        data_dir = os.path.abspath(os.path.join(script_dir, "../../Data/processed"))
    
    # Determine model path
    model_path = os.path.join(models_dir, f"{model_name}.pth")
    if not os.path.exists(model_path):
        logger.error(f"Model file not found: {model_path}")
        return None
    
    # Set batch size if not provided
    if batch_size is None and model_name in MODELS:
        batch_size = MODELS[model_name]["batch_size"]
    elif batch_size is None:
        batch_size = 32
    
    # Load data
    _, val_loader, num_classes, class_names = load_data(data_dir, batch_size)
    
    # Load model
    model, device = load_trained_model(model_name, num_classes, model_path)
    model.eval()
    
    # Run evaluation
    y_true = []
    y_pred = []
    y_scores = []
    
    logger.info(f"Evaluating {model_name}...")
    with torch.no_grad():
        for images, labels in tqdm(val_loader, desc="Evaluating"):
            images, labels = images.to(device), labels.to(device)
            outputs = model(images)
            probabilities = torch.nn.functional.softmax(outputs, dim=1)
            
            _, predictions = torch.max(outputs, 1)
            
            y_true.extend(labels.cpu().numpy())
            y_pred.extend(predictions.cpu().numpy())
            y_scores.extend(probabilities.cpu().numpy())
    
    # Calculate metrics
    accuracy = accuracy_score(y_true, y_pred)
    precision = precision_score(y_true, y_pred, average='weighted', zero_division=0)
    recall = recall_score(y_true, y_pred, average='weighted', zero_division=0)
    f1 = f1_score(y_true, y_pred, average='weighted', zero_division=0)
    
    # Calculate per-class metrics
    class_precision = precision_score(y_true, y_pred, average=None, zero_division=0)
    class_recall = recall_score(y_true, y_pred, average=None, zero_division=0)
    class_f1 = f1_score(y_true, y_pred, average=None, zero_division=0)
    
    # Find worst-performing classes
    worst_class_indices = np.argsort(class_f1)[:5]
    worst_classes = [class_names[i] for i in worst_class_indices]
    
    # Compute confusion matrix
    cm = confusion_matrix(y_true, y_pred)
    
    # Log results
    logger.info(f"--- {model_name} Evaluation Results ---")
    logger.info(f"Accuracy: {accuracy:.4f}")
    logger.info(f"Precision: {precision:.4f}")
    logger.info(f"Recall: {recall:.4f}")
    logger.info(f"F1 Score: {f1:.4f}")
    logger.info(f"Worst performing classes: {worst_classes}")
    
    # Save metrics to file
    metrics = {
        'accuracy': float(accuracy),
        'precision': float(precision),
        'recall': float(recall),
        'f1': float(f1),
        'class_metrics': {
            'class_names': class_names,
            'precision': class_precision.tolist(),
            'recall': class_recall.tolist(),
            'f1': class_f1.tolist(),
        },
        'worst_classes': worst_classes
    }
    
    metrics_file = os.path.join(models_dir, f"{model_name}_metrics.json")
    with open(metrics_file, 'w') as f:
        json.dump(metrics, f, indent=4)
    logger.info(f"Metrics saved to {metrics_file}")
    
    # Plot confusion matrix if requested
    if plot:
        # Plot confusion matrix for the worst classes
        plot_class_confusion_matrix(cm, class_names, worst_class_indices, model_name, models_dir)
        # Plot overall metrics
        plot_metrics_summary(model_name, accuracy, precision, recall, f1, models_dir)
    
    return metrics

def plot_class_confusion_matrix(cm, class_names, focus_indices, model_name, save_dir):
    """Plot confusion matrix focused on problematic classes."""
    # Get a subset of the confusion matrix for the most problematic classes
    indices = sorted(focus_indices)
    subset_cm = cm[np.ix_(indices, indices)]
    subset_names = [class_names[i] for i in indices]
    
    plt.figure(figsize=(10, 8))
    sns.heatmap(subset_cm, annot=True, fmt='d', cmap='Blues',
                xticklabels=subset_names, yticklabels=subset_names)
    plt.xlabel('Predicted')
    plt.ylabel('True')
    plt.title(f'{model_name} - Confusion Matrix (Worst Classes)')
    plt.tight_layout()
    
    # Save the plot
    plot_path = os.path.join(save_dir, f"{model_name}_confusion_matrix.png")
    plt.savefig(plot_path)
    plt.close()
    logger.info(f"Confusion matrix plot saved to {plot_path}")

def plot_metrics_summary(model_name, accuracy, precision, recall, f1, save_dir):
    """Plot summary metrics."""
    metrics = [accuracy, precision, recall, f1]
    labels = ['Accuracy', 'Precision', 'Recall', 'F1 Score']
    
    plt.figure(figsize=(10, 6))
    bars = plt.bar(labels, metrics, color=['blue', 'green', 'orange', 'red'])
    
    # Add values on top of bars
    for bar in bars:
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                 f'{height:.4f}', ha='center', va='bottom')
    
    plt.ylim(0, 1.1)
    plt.title(f'{model_name} - Evaluation Metrics')
    plt.tight_layout()
    
    # Save the plot
    plot_path = os.path.join(save_dir, f"{model_name}_metrics_summary.png")
    plt.savefig(plot_path)
    plt.close()
    logger.info(f"Metrics summary plot saved to {plot_path}")

def evaluate_all_models(data_dir=None, models_dir=None, batch_size=None, plot=True):
    """Evaluate all trained models."""
    # Determine model directory
    if models_dir is None:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        models_dir = os.path.join(script_dir, "models")
    
    # Find all model files
    model_files = [f[:-4] for f in os.listdir(models_dir) if f.endswith('.pth') and not f.endswith('_checkpoint.pth')]
    
    if not model_files:
        logger.warning(f"No model files found in {models_dir}")
        return None
    
    # Evaluate each model
    results = {}
    for model_name in model_files:
        try:
            metrics = evaluate_model(model_name, data_dir, models_dir, batch_size, plot)
            if metrics:
                results[model_name] = metrics
        except Exception as e:
            logger.error(f"Error evaluating {model_name}: {e}")
    
    # Log summary
    logger.info("\n===== Evaluation Summary =====")
    for model_name, metrics in results.items():
        logger.info(f"{model_name}: Accuracy={metrics['accuracy']:.4f}, F1={metrics['f1']:.4f}")
    
    return results

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Evaluate crop disease detection models")
    parser.add_argument("--model", type=str, default="all", 
                        help="Model to evaluate (default: all models)")
    parser.add_argument("--no-plot", action="store_true", 
                        help="Disable plotting")
    
    args = parser.parse_args()
    
    # Setup directories
    script_dir = os.path.dirname(os.path.abspath(__file__))
    models_dir = os.path.join(script_dir, "models")
    data_dir = os.path.abspath(os.path.join(script_dir, "../../Data/processed"))
    
    # Evaluate models
    if args.model == "all":
        evaluate_all_models(data_dir, models_dir, plot=not args.no_plot)
    else:
        evaluate_model(args.model, data_dir, models_dir, plot=not args.no_plot)