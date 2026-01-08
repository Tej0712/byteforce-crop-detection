import os
import numpy as np
import tensorflow as tf
from tensorflow.keras.applications import EfficientNetB3
from tensorflow.keras.applications.efficientnet import preprocess_input
from tensorflow.keras.models import Model
from tensorflow.keras.layers import Dense, AveragePooling2D, Dropout, Flatten, Input, BatchNormalization
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.preprocessing.image import img_to_array
from tensorflow.keras.utils import to_categorical
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint
import matplotlib.pyplot as plt
from PIL import Image
import json
import logging

# Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Paths
MODEL_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(MODEL_DIR, "SoyabeanLeafDiseaseDataAndModel", "SoybeanData")
MODEL_PATH = os.path.join(MODEL_DIR, "SoyabeanLeafDiseaseDataAndModel", "soybean_disease_model.h5")
HISTORY_PATH = os.path.join(MODEL_DIR, "SoyabeanLeafDiseaseDataAndModel", "history.json")
ACCURACY_PNG = os.path.join(MODEL_DIR, "SoyabeanLeafDiseaseDataAndModel", "accuracy.png")
LOSS_PNG = os.path.join(MODEL_DIR, "SoyabeanLeafDiseaseDataAndModel", "loss.png")
CLASS_NAMES_JSON = os.path.join(MODEL_DIR, "SoyabeanLeafDiseaseDataAndModel", "class_names.json")

# Get classes
class_names = [d for d in os.listdir(DATA_DIR) if os.path.isdir(os.path.join(DATA_DIR, d))]
print(f"Found classes: {class_names}")

# Load images
data, labels = [], []
for category in class_names:
    category_path = os.path.join(DATA_DIR, category)
    print(f"Processing {category}...")
    for img_name in os.listdir(category_path):
        try:
            img_path = os.path.join(category_path, img_name)
            img = Image.open(img_path).convert("RGB").resize((300, 300))
            img_array = img_to_array(img)
            img_array = preprocess_input(img_array)
            data.append(img_array)
            labels.append(category)
        except Exception as e:
            logger.error(f"Error processing {img_path}: {e}")

# Prepare arrays
lb = LabelEncoder()
labels = lb.fit_transform(labels)
labels = to_categorical(labels)
data = np.array(data, dtype="float32")
labels = np.array(labels)

# Save class mapping
class_mapping = {i: name for i, name in enumerate(lb.classes_)}
with open(CLASS_NAMES_JSON, 'w') as f:
    json.dump(class_mapping, f, indent=2)

# Split data
(trainX, testX, trainY, testY) = train_test_split(data, labels, test_size=0.20, random_state=42)

# Data augmentation
aug = ImageDataGenerator(
    rotation_range=30,
    width_shift_range=0.3,
    height_shift_range=0.3,
    shear_range=0.2,
    zoom_range=0.3,
    brightness_range=[0.8, 1.2],
    horizontal_flip=True,
    vertical_flip=True,
    fill_mode='nearest'
)

# Build model
baseModel = EfficientNetB3(weights="imagenet", include_top=False, input_tensor=Input(shape=(300, 300, 3)))
for layer in baseModel.layers:
    layer.trainable = False

topModel = baseModel.output
topModel = AveragePooling2D(pool_size=(7, 7))(topModel)
topModel = Flatten(name="flatten")(topModel)
topModel = Dense(128, activation="relu")(topModel)
topModel = BatchNormalization()(topModel)
topModel = Dropout(0.5)(topModel)
topModel = Dense(len(class_names), activation="softmax")(topModel)

model = Model(inputs=baseModel.input, outputs=topModel)

# Compile
lr_schedule = tf.keras.optimizers.schedules.ExponentialDecay(
    initial_learning_rate=0.01,
    decay_steps=10000,
    decay_rate=0.9
)
opt = Adam(learning_rate=lr_schedule)
model.compile(loss="categorical_crossentropy", optimizer=opt, metrics=["accuracy"])

# Callbacks
callbacks = [
    EarlyStopping(monitor="val_loss", patience=5, restore_best_weights=True),
    ModelCheckpoint(MODEL_PATH, save_best_only=True, monitor="val_accuracy", mode="max")
]

# Train
EPOCHS = 50
BS = 8
print("Training base model...")
H = model.fit(
    aug.flow(trainX, trainY, batch_size=BS),
    validation_data=(testX, testY),
    validation_steps=len(testX) // BS,
    epochs=EPOCHS,
    callbacks=callbacks
)

# Fine-tune last 20 layers
for layer in baseModel.layers[-20:]:
    layer.trainable = True

model.compile(optimizer=Adam(learning_rate=1e-5), loss="categorical_crossentropy", metrics=["accuracy"])
print("Fine-tuning model...")
H_finetune = model.fit(
    aug.flow(trainX, trainY, batch_size=BS),
    validation_data=(testX, testY),
    validation_steps=len(testX) // BS,
    epochs=10
)

# Combine history
for key in H.history.keys():
    H.history[key].extend(H_finetune.history[key])

# Save model
print(f"Saving model to {MODEL_PATH}")
model.save(MODEL_PATH)

# Save history
with open(HISTORY_PATH, 'w') as f:
    json.dump({k: [float(x) for x in v] for k, v in H.history.items()}, f)

# Plot Accuracy
plt.figure(figsize=(8, 6))
plt.plot(H.history["accuracy"], label="Train Accuracy", marker='o', c='blue')
plt.plot(H.history["val_accuracy"], label="Validation Accuracy", marker='o', c='red')
plt.title("Training and Validation Accuracy")
plt.xlabel("Epoch")
plt.ylabel("Accuracy")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.savefig(ACCURACY_PNG)

# Plot Loss
plt.figure(figsize=(8, 6))
plt.plot(H.history["loss"], label="Train Loss", marker='o', c='green')
plt.plot(H.history["val_loss"], label="Validation Loss", marker='o', c='black')
plt.title("Training and Validation Loss")
plt.xlabel("Epoch")
plt.ylabel("Loss")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.savefig(LOSS_PNG)

print("✅ Training complete. Model, history, and plots saved successfully.")