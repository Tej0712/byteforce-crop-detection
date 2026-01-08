import os
import torch
import torch.nn as nn
import torch.optim as optim
import torchvision.models as models
from loadData import load_data  # Changed from Model.loadData
import time
import json
import argparse
import logging
from tqdm import tqdm
import matplotlib.pyplot as plt

# Set up logging
logging.basicConfig(level=logging.INFO, 
                    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Define all models we want to train
MODELS = {
    "resnet18": {
        "model": models.resnet18,
        "batch_size": 64
    },
    "mobilenet": {
        "model": models.mobilenet_v2,
        "batch_size": 64 
    },
    "efficientnet": {
        "model": models.efficientnet_b0,
        "batch_size": 32  # EfficientNet may require smaller batch size
    },
    "shufflenet": {
        "model": models.shufflenet_v2_x1_0,
        "batch_size": 128  # ShuffleNet is very efficient
    },
    "mobilenetv3": {
        "model": models.mobilenet_v3_small,
        "batch_size": 128  # MobileNetV3 is very efficient
    }
}

def get_model(model_name, num_classes):
    """Initialize a model with pre-trained weights and proper output layer."""
    if model_name not in MODELS:
        raise ValueError(f"Model {model_name} not supported. Choose from: {list(MODELS.keys())}")
    
    # Get model initialization function
    model_fn = MODELS[model_name]["model"]
    
    # Initialize with pre-trained weights
    try:
        model = model_fn(weights="IMAGENET1K_V1")
        logger.info(f"Initialized {model_name} with ImageNet weights")
    except:
        model = model_fn(pretrained=True)
        logger.info(f"Initialized {model_name} with pretrained=True fallback")
    
    # Replace final classification layer
    if model_name == "resnet18":
        model.fc = nn.Linear(model.fc.in_features, num_classes)
    elif "mobilenet" in model_name:
        if hasattr(model, "classifier"):
            if isinstance(model.classifier, nn.Sequential):
                in_features = model.classifier[-1].in_features
                model.classifier[-1] = nn.Linear(in_features, num_classes)
            else:
                in_features = model.classifier.in_features
                model.classifier = nn.Linear(in_features, num_classes)
    elif "efficientnet" in model_name:
        model.classifier[1] = nn.Linear(model.classifier[1].in_features, num_classes)
    elif "shufflenet" in model_name:
        model.fc = nn.Linear(model.fc.in_features, num_classes)
    else:
        raise ValueError(f"Model adaptation for {model_name} not implemented")
    
    return model

def train_model(model_name, epochs=10, learning_rate=0.001, save_dir=None, data_dir=None, resume=False):
    """Train a model and save it."""
    # Set device
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    logger.info(f"Using device: {device}")
    
    # Set batch size based on model
    batch_size = MODELS[model_name]["batch_size"]
    logger.info(f"Using batch size: {batch_size}")
    
    # Determine data directory
    if data_dir is None:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        data_dir = os.path.abspath(os.path.join(script_dir, "../../Data/processed"))
    
    # Determine save directory
    if save_dir is None:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        save_dir = os.path.join(script_dir, "models")
    
    # Create save directory if it doesn't exist
    os.makedirs(save_dir, exist_ok=True)
    
    # Load data
    train_loader, val_loader, num_classes, class_names = load_data(data_dir, batch_size)
    
    # Initialize model
    model = get_model(model_name, num_classes)
    model = model.to(device)
    
    # Save class mapping
    class_mapping = {i: name for i, name in enumerate(class_names)}
    class_file = os.path.join(save_dir, f"{model_name}_classes.json")
    with open(class_file, 'w') as f:
        json.dump(class_mapping, f, indent=4)
    logger.info(f"Saved class mapping to {class_file}")
    
    # Loss function and optimizer
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=learning_rate)
    scheduler = optim.lr_scheduler.ReduceLROnPlateau(
        optimizer, mode='min', factor=0.1, patience=5, verbose=True
    )
    
    # Training history
    history = {
        'train_loss': [],
        'val_loss': [],
        'val_accuracy': []
    }
    
    # Check if we're resuming training and load checkpoint if available
    start_epoch = 0
    model_path = os.path.join(save_dir, f"{model_name}.pth")
    checkpoint_path = os.path.join(save_dir, f"{model_name}_checkpoint.pth")
    
    if resume and os.path.exists(checkpoint_path):
        try:
            logger.info(f"Loading checkpoint from {checkpoint_path}")
            checkpoint = torch.load(checkpoint_path, map_location=device)
            model.load_state_dict(checkpoint['model_state_dict'])
            optimizer.load_state_dict(checkpoint['optimizer_state_dict'])
            scheduler.load_state_dict(checkpoint['scheduler_state_dict'])
            start_epoch = checkpoint['epoch'] + 1
            history = checkpoint['history']
            logger.info(f"Resuming from epoch {start_epoch}")
        except Exception as e:
            logger.error(f"Error loading checkpoint: {e}")
            logger.info("Starting training from beginning")
            start_epoch = 0
    
    # Training loop
    start_time = time.time()
    best_val_loss = float('inf')
    
    for epoch in range(start_epoch, epochs):
        # Training phase
        model.train()
        train_loss = 0.0
        
        # Progress bar for training
        train_pbar = tqdm(train_loader, desc=f"Epoch {epoch+1}/{epochs} [Train]")
        
        for images, labels in train_pbar:
            images, labels = images.to(device), labels.to(device)
            
            # Zero gradients
            optimizer.zero_grad()
            
            # Forward pass
            outputs = model(images)
            loss = criterion(outputs, labels)
            
            # Backward pass and optimize
            loss.backward()
            optimizer.step()
            
            # Update statistics
            train_loss += loss.item() * images.size(0)
            train_pbar.set_postfix({"loss": loss.item()})
        
        # Calculate average training loss
        train_loss = train_loss / len(train_loader.dataset)
        
        # Validation phase
        model.eval()
        val_loss = 0.0
        correct = 0
        total = 0
        
        # Progress bar for validation
        val_pbar = tqdm(val_loader, desc=f"Epoch {epoch+1}/{epochs} [Val]")
        
        with torch.no_grad():
            for images, labels in val_pbar:
                images, labels = images.to(device), labels.to(device)
                
                # Forward pass
                outputs = model(images)
                loss = criterion(outputs, labels)
                
                # Update statistics
                val_loss += loss.item() * images.size(0)
                _, predicted = torch.max(outputs, 1)
                total += labels.size(0)
                correct += (predicted == labels).sum().item()
                
                val_pbar.set_postfix({"loss": loss.item()})
        
        # Calculate average validation loss and accuracy
        val_loss = val_loss / len(val_loader.dataset)
        val_accuracy = 100.0 * correct / total
        
        # Update learning rate
        scheduler.step(val_loss)
        
        # Update history
        history['train_loss'].append(train_loss)
        history['val_loss'].append(val_loss)
        history['val_accuracy'].append(val_accuracy)
        
        # Print epoch summary
        logger.info(f"Epoch {epoch+1}/{epochs}: "
                   f"Train Loss: {train_loss:.4f}, "
                   f"Val Loss: {val_loss:.4f}, "
                   f"Val Accuracy: {val_accuracy:.2f}%")
        
        # Save checkpoint after each epoch
        torch.save({
            'epoch': epoch,
            'model_state_dict': model.state_dict(),
            'optimizer_state_dict': optimizer.state_dict(),
            'scheduler_state_dict': scheduler.state_dict(),
            'history': history
        }, checkpoint_path)
        
        # Save best model
        if val_loss < best_val_loss:
            best_val_loss = val_loss
            torch.save(model.state_dict(), model_path)
            logger.info(f"Model improved! Saved to {model_path}")
    
    # Calculate training time
    training_time = time.time() - start_time
    logger.info(f"Training completed in {training_time/60:.2f} minutes")
    
    # Plot and save training history
    plot_history(history, model_name, save_dir)
    
    return model, history

def plot_history(history, model_name, save_dir):
    """Plot training history."""
    plt.figure(figsize=(12, 5))
    
    # Plot loss
    plt.subplot(1, 2, 1)
    plt.plot(history['train_loss'], label='Train Loss')
    plt.plot(history['val_loss'], label='Val Loss')
    plt.title(f'{model_name} - Loss')
    plt.xlabel('Epoch')
    plt.ylabel('Loss')
    plt.legend()
    
    # Plot accuracy
    plt.subplot(1, 2, 2)
    plt.plot(history['val_accuracy'], label='Val Accuracy')
    plt.title(f'{model_name} - Accuracy')
    plt.xlabel('Epoch')
    plt.ylabel('Accuracy (%)')
    plt.legend()
    
    # Save plot
    plt.tight_layout()
    plot_path = os.path.join(save_dir, f"{model_name}_history.png")
    plt.savefig(plot_path)
    plt.close()
    logger.info(f"Training history plot saved to {plot_path}")

def train_all_models(epochs=10, learning_rate=0.001, save_dir=None, data_dir=None, models=None, resume=False):
    """Train all specified models sequentially."""
    if models is None:
        models = list(MODELS.keys())
    
    results = {}
    
    for model_name in models:
        logger.info(f"===== Training {model_name} =====")
        _, history = train_model(model_name, epochs, learning_rate, save_dir, data_dir, resume)
        
        # Store final metrics
        results[model_name] = {
            'final_train_loss': history['train_loss'][-1],
            'final_val_loss': history['val_loss'][-1],
            'final_val_accuracy': history['val_accuracy'][-1]
        }
    
    # Log summary of results
    logger.info("===== Training Summary =====")
    for model_name, metrics in results.items():
        logger.info(f"{model_name}: "
                   f"Val Loss: {metrics['final_val_loss']:.4f}, "
                   f"Val Accuracy: {metrics['final_val_accuracy']:.2f}%")
    
    return results

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train crop disease detection models")
    parser.add_argument("--model", type=str, default="all", 
                        choices=["all"] + list(MODELS.keys()),
                        help="Model to train (default: all models)")
    parser.add_argument("--epochs", type=int, default=10,
                        help="Number of training epochs")
    parser.add_argument("--lr", type=float, default=0.001,
                        help="Learning rate")
    parser.add_argument("--resume", action="store_true",
                        help="Resume training from checkpoint if available")
    
    args = parser.parse_args()
    
    # Setup directories
    script_dir = os.path.dirname(os.path.abspath(__file__))
    save_dir = os.path.join(script_dir, "models")
    data_dir = os.path.abspath(os.path.join(script_dir, "../../Data/processed"))
    
    # Train models
    if args.model == "all":
        train_all_models(args.epochs, args.lr, save_dir, data_dir, resume=args.resume)
    else:
        train_model(args.model, args.epochs, args.lr, save_dir, data_dir, resume=args.resume)