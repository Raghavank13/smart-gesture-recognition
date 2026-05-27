import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense, Dropout
import os
import cv2
import numpy as np
from sklearn.model_selection import train_test_split

DATASET_DIR = "dataset"

def get_classes():
    if not os.path.exists(DATASET_DIR):
        return []
    classes = [d for d in os.listdir(DATASET_DIR)
               if os.path.isdir(os.path.join(DATASET_DIR, d))]
    return sorted(classes)

def load_dataset():
    classes = get_classes()
    X = []
    y = []
    
    if not classes:
        return np.empty((0, 64, 64, 3), dtype="float32"), np.empty((0,), dtype="int32"), []

    print(f"Found classes: {classes}")
    for class_idx, class_name in enumerate(classes):
        class_dir = os.path.join(DATASET_DIR, class_name)
        img_names = [f for f in os.listdir(class_dir) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
        print(f"Loading {len(img_names)} images from class '{class_name}'...")
        for img_name in img_names:
            img_path = os.path.join(class_dir, img_name)
            try:
                img = cv2.imread(img_path)
                if img is not None:
                    img = cv2.resize(img, (64, 64))
                    X.append(img)
                    y.append(class_idx)
            except Exception as e:
                print(f"Error loading {img_path}: {e}")
                    
    X = np.array(X, dtype="float32") / 255.0
    y = np.array(y, dtype="int32")
    return X, y, classes

class StreamlitProgressCallback(tf.keras.callbacks.Callback):
    def __init__(self, epochs, progress_callback=None):
        super().__init__()
        self.epochs = epochs
        self.progress_callback = progress_callback

    def on_epoch_end(self, epoch, logs=None):
        if self.progress_callback:
            logs = logs or {}
            self.progress_callback(
                epoch + 1,
                self.epochs,
                float(logs.get('accuracy', 0)),
                float(logs.get('loss', 0)),
                float(logs.get('val_accuracy', 0)),
                float(logs.get('val_loss', 0))
            )

def train_gesture_model(epochs=15, batch_size=32, progress_callback=None):
    X, y, classes = load_dataset()
    if len(classes) < 2:
        raise ValueError("At least 2 classes are required in dataset/ directory to train the model.")
    if len(X) == 0:
        raise ValueError("Dataset is empty. Capture some gesture classes and images first.")

    # Split dataset into train and validation sets
    X_train, X_val, y_train, y_val = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    print(f"Dataset split completed. Train: {len(X_train)} samples, Validation: {len(X_val)} samples.")
    print("Creating CNN model architecture...")

    model = Sequential([
        tf.keras.Input(shape=(64, 64, 3)),
        Conv2D(32, (3, 3), activation='relu'),
        MaxPooling2D(2, 2),

        Conv2D(64, (3, 3), activation='relu'),
        MaxPooling2D(2, 2),

        Conv2D(128, (3, 3), activation='relu'),
        MaxPooling2D(2, 2),

        Flatten(),

        Dense(256, activation='relu'),
        Dropout(0.5),

        Dense(128, activation='relu'),
        Dropout(0.3),

        Dense(len(classes), activation='softmax')
    ])

    model.compile(
        optimizer='adam',
        loss='sparse_categorical_crossentropy',
        metrics=['accuracy']
    )

    model.summary()

    callbacks = []
    if progress_callback:
        callbacks.append(StreamlitProgressCallback(epochs, progress_callback))

    # Early stopping callback to prevent overfitting and restore best weights
    early_stop = tf.keras.callbacks.EarlyStopping(
        monitor='val_loss',
        patience=5,
        restore_best_weights=True
    )
    callbacks.append(early_stop)

    print("Starting training...")
    history = model.fit(
        X_train, y_train,
        validation_data=(X_val, y_val),
        epochs=epochs,
        batch_size=batch_size,
        callbacks=callbacks,
        verbose=1
    )

    model_path = 'gesture_model.keras'
    model.save(model_path)
    print(f"\nModel successfully saved to {os.path.abspath(model_path)}")
    return history, classes

if __name__ == "__main__":
    try:
        train_gesture_model(epochs=15, batch_size=32)
    except Exception as e:
        print(f"Error occurred during training: {e}")