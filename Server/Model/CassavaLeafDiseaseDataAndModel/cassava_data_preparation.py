import os
import json
import shutil
import pandas as pd

# Define paths
raw_data_dir = 'raw_data'
train_images_dir = os.path.join(raw_data_dir, 'train_images')
dest_dir = 'CassavaData'

# Create CassavaData directory if it doesn't exist
os.makedirs(dest_dir, exist_ok=True)

# Load disease mapping
with open(os.path.join(raw_data_dir, 'label_num_to_disease_map.json'), 'r') as f:
    label_map = json.load(f)
    print("Disease classes:", label_map)

# Create disease folders
disease_folders = {
    '0': 'cbb',      # Cassava Bacterial Blight
    '1': 'cbsd',     # Cassava Brown Streak Disease
    '2': 'cgm',      # Cassava Green Mottle
    '3': 'cmd',      # Cassava Mosaic Disease
    '4': 'healthy'   # Healthy
}

# Create disease folders if they don't exist
for folder in disease_folders.values():
    folder_path = os.path.join(dest_dir, folder)
    os.makedirs(folder_path, exist_ok=True)
    print(f"Created directory: {folder_path}")

# Load training data
train_df = pd.read_csv(os.path.join(raw_data_dir, 'train.csv'))
print(f"Found {len(train_df)} images in training data")

# Copy images to their respective disease folders
count = 0
for idx, row in train_df.iterrows():
    img_id = row['image_id']
    label = str(row['label'])
    
    # Source and destination paths
    src_path = os.path.join(train_images_dir, img_id)
    dst_folder = disease_folders[label]
    dst_path = os.path.join(dest_dir, dst_folder, img_id)
    
    # Copy the file if it doesn't already exist
    if os.path.exists(src_path) and not os.path.exists(dst_path):
        shutil.copy(src_path, dst_path)
        count += 1
    
    # Print progress occasionally
    if idx % 500 == 0:
        print(f"Processed {idx}/{len(train_df)} images")

print(f"Copied {count} new images to disease folders")

# Print class distribution
for label, folder in disease_folders.items():
    folder_path = os.path.join(dest_dir, folder)
    num_files = len(os.listdir(folder_path))
    disease_name = label_map[label]
    print(f"{folder} ({disease_name}): {num_files} images")

# Save the disease mapping for later use
disease_mapping = {
    folder: {"id": label, "name": label_map[label]} 
    for label, folder in disease_folders.items()
}

with open(os.path.join('class_names.json'), 'w') as f:
    json.dump(disease_mapping, f, indent=4)
    print(f"Saved class mapping to: {os.path.join('class_names.json')}")

print("Dataset organization completed!")