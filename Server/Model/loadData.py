import os
import torch
import torchvision.transforms as transforms
from torchvision import datasets
from torch.utils.data import DataLoader
import logging

logging.basicConfig(level=logging.INFO, 
                    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def load_data(data_dir, batch_size=32):
    """
    Load and merge data from all datasets in the specified directory.
    
    Args:
        data_dir: Root directory containing multiple processed datasets
        batch_size: Batch size for data loaders

    Returns:
        train_loader: DataLoader for combined training data
        val_loader: DataLoader for combined validation data
        num_classes: Total number of unique classes
        class_names: List of class names
    """
    from torchvision.datasets import ImageFolder
    from torch.utils.data import ConcatDataset

    train_transform = transforms.Compose([
        transforms.RandomResizedCrop(224),
        transforms.RandomHorizontalFlip(),
        transforms.RandomRotation(20),
        transforms.ColorJitter(brightness=0.1, contrast=0.1, saturation=0.1, hue=0.1),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])

    val_transform = transforms.Compose([
        transforms.Resize(256),
        transforms.CenterCrop(224),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])

    # All dataset folders
    dataset_dirs = [d for d in os.listdir(data_dir) if os.path.isdir(os.path.join(data_dir, d))]
    logger.info(f"Found datasets: {dataset_dirs}")

    all_train_datasets = []
    all_val_datasets = []
    class_names_set = set()

    for dataset_name in dataset_dirs:
        train_path = os.path.join(data_dir, dataset_name, "processed_train")
        val_path = os.path.join(data_dir, dataset_name, "processed_valid")

        if not os.path.exists(train_path) or not os.path.exists(val_path):
            logger.warning(f"Skipping dataset {dataset_name} due to missing paths.")
            continue

        train_dataset = ImageFolder(train_path, transform=train_transform)
        val_dataset = ImageFolder(val_path, transform=val_transform)

        logger.info(f"Loaded {dataset_name} with {len(train_dataset)} train and {len(val_dataset)} val samples.")
        
        class_names_set.update(train_dataset.classes)
        all_train_datasets.append(train_dataset)
        all_val_datasets.append(val_dataset)

    if not all_train_datasets or not all_val_datasets:
        raise RuntimeError("No datasets were loaded successfully.")

    # Combine datasets
    combined_train = ConcatDataset(all_train_datasets)
    combined_val = ConcatDataset(all_val_datasets)

    # Create loaders
    train_loader = DataLoader(combined_train, batch_size=batch_size, shuffle=True, num_workers=4, pin_memory=True)
    val_loader = DataLoader(combined_val, batch_size=batch_size, shuffle=False, num_workers=4, pin_memory=True)

    class_names = sorted(list(class_names_set))
    logger.info(f"Total unique classes across all datasets: {len(class_names)}")
    
    return train_loader, val_loader, len(class_names), class_names