import os
import json
import numpy as np
import matplotlib.pyplot as plt
import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.models import Model
from tensorflow.keras.layers import Dense, GlobalAveragePooling2D, Dropout
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.callbacks import ModelCheckpoint, EarlyStopping, ReduceLROnPlateau

# Set parameters
IMG_SIZE = 224
BATCH_SIZE = 32
EPOCHS = 15
DATASET_PATH = 'CassavaData'
OUTPUT_PATH = '.'

# Create data generators with augmentation
train_datagen = ImageDataGenerator(
    rescale=1./255,
    rotation_range=20,
    width_shift_range=0.2,
    height_shift_range=0.2,
    shear_range=0.2,
    zoom_range=0.2,
    horizontal_flip=True,
    fill_mode='nearest',
    validation_split=0.2
)

print("Creating training data generator...")
train_generator = train_datagen.flow_from_directory(
    DATASET_PATH,
    target_size=(IMG_SIZE, IMG_SIZE),
    batch_size=BATCH_SIZE,
    class_mode='categorical',
    subset='training'
)

print("Creating validation data generator...")
validation_generator = train_datagen.flow_from_directory(
    DATASET_PATH,
    target_size=(IMG_SIZE, IMG_SIZE),
    batch_size=BATCH_SIZE,
    class_mode='categorical',
    subset='validation'
)

# Save the class indices mapping
class_indices = train_generator.class_indices
class_names = {v: k for k, v in class_indices.items()}
print("Class indices:", class_indices)

with open(os.path.join(OUTPUT_PATH, 'class_indices.json'), 'w') as f:
    json.dump(class_names, f, indent=4)
    print(f"Saved class indices to: {os.path.join(OUTPUT_PATH, 'class_indices.json')}")

# Create model
print("Creating model...")
base_model = MobileNetV2(
    weights='imagenet', 
    include_top=False, 
    input_shape=(IMG_SIZE, IMG_SIZE, 3)
)

# Add classification head
x = base_model.output
x = GlobalAveragePooling2D()(x)
x = Dense(512, activation='relu')(x)
x = Dropout(0.5)(x)
predictions = Dense(len(class_names), activation='softmax')(x)

model = Model(inputs=base_model.input, outputs=predictions)

# Freeze base model layers
for layer in base_model.layers:
    layer.trainable = False

# Compile model
model.compile(
    optimizer=Adam(learning_rate=0.001),
    loss='categorical_crossentropy',
    metrics=['accuracy']
)

# Print model summary
model.summary()

# Callbacks for better training
callbacks = [
    ModelCheckpoint(
        os.path.join(OUTPUT_PATH, 'cassava_disease_model.h5'), 
        save_best_only=True, 
        monitor='val_accuracy'
    ),
    EarlyStopping(
        patience=5, 
        monitor='val_loss', 
        restore_best_weights=True
    ),
    ReduceLROnPlateau(
        factor=0.1, 
        patience=3, 
        min_lr=0.00001
    )
]

# Train the model
print("Starting model training...")
history = model.fit(
    train_generator,
    steps_per_epoch=train_generator.samples // BATCH_SIZE,
    epochs=EPOCHS,
    validation_data=validation_generator,
    validation_steps=validation_generator.samples // BATCH_SIZE,
    callbacks=callbacks
)

# Save training history
history_dict = {
    'accuracy': [float(x) for x in history.history['accuracy']],
    'val_accuracy': [float(x) for x in history.history['val_accuracy']],
    'loss': [float(x) for x in history.history['loss']],
    'val_loss': [float(x) for x in history.history['val_loss']]
}

with open(os.path.join(OUTPUT_PATH, 'history.json'), 'w') as f:
    json.dump(history_dict, f, indent=4)
    print(f"Saved training history to: {os.path.join(OUTPUT_PATH, 'history.json')}")

# Create and save plots
print("Creating plots...")
plt.figure(figsize=(12, 5))
plt.subplot(1, 2, 1)
plt.plot(history.history['accuracy'])
plt.plot(history.history['val_accuracy'])
plt.title('Model Accuracy')
plt.ylabel('Accuracy')
plt.xlabel('Epoch')
plt.legend(['Train', 'Validation'], loc='lower right')

plt.subplot(1, 2, 2)
plt.plot(history.history['loss'])
plt.plot(history.history['val_loss'])
plt.title('Model Loss')
plt.ylabel('Loss')
plt.xlabel('Epoch')
plt.legend(['Train', 'Validation'], loc='upper right')
plt.tight_layout()

plt.savefig(os.path.join(OUTPUT_PATH, 'accuracy_loss.png'))
plt.close()

# Save separate plots as in your example
plt.figure(figsize=(10, 6))
plt.plot(history.history['accuracy'])
plt.plot(history.history['val_accuracy'])
plt.title('Model Accuracy')
plt.ylabel('Accuracy')
plt.xlabel('Epoch')
plt.legend(['Train', 'Validation'], loc='lower right')
plt.savefig(os.path.join(OUTPUT_PATH, 'accuracy.png'))
plt.close()

plt.figure(figsize=(10, 6))
plt.plot(history.history['loss'])
plt.plot(history.history['val_loss'])
plt.title('Model Loss')
plt.ylabel('Loss')
plt.xlabel('Epoch')
plt.legend(['Train', 'Validation'], loc='upper right')
plt.savefig(os.path.join(OUTPUT_PATH, 'loss.png'))
plt.close()

print("Model training and visualization completed!")

# Optional: Fine-tune the model
print("Fine-tuning the model...")
for layer in model.layers[-30:]:  # Make the last 30 layers trainable
    layer.trainable = True

# Recompile with lower learning rate
model.compile(
    optimizer=Adam(learning_rate=0.0001),  # Lower learning rate for fine-tuning
    loss='categorical_crossentropy',
    metrics=['accuracy']
)

# Fine-tune
fine_tune_history = model.fit(
    train_generator,
    steps_per_epoch=train_generator.samples // BATCH_SIZE,
    epochs=10,  # Train for a few more epochs
    validation_data=validation_generator,
    validation_steps=validation_generator.samples // BATCH_SIZE,
    callbacks=callbacks
)

# Save the final model
model.save(os.path.join(OUTPUT_PATH, 'cassava_disease_model_fine_tuned.h5'))
print(f"Saved fine-tuned model to: {os.path.join(OUTPUT_PATH, 'cassava_disease_model_fine_tuned.h5')}")

# Update history.json with fine-tuning results
with open(os.path.join(OUTPUT_PATH, 'history.json'), 'r') as f:
    history_data = json.load(f)

# Append fine-tuning data
history_data['fine_tune_accuracy'] = [float(x) for x in fine_tune_history.history['accuracy']]
history_data['fine_tune_val_accuracy'] = [float(x) for x in fine_tune_history.history['val_accuracy']]
history_data['fine_tune_loss'] = [float(x) for x in fine_tune_history.history['loss']]
history_data['fine_tune_val_loss'] = [float(x) for x in fine_tune_history.history['val_loss']]

with open(os.path.join(OUTPUT_PATH, 'history.json'), 'w') as f:
    json.dump(history_data, f, indent=4)
    print(f"Updated training history with fine-tuning results")

print("Fine-tuning completed!")