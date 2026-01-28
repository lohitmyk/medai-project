"""
Brain Tumor Detection Model Training System
This module handles dataset preparation, model training, and evaluation
"""

import os
import numpy as np
import pandas as pd
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers, models
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
import matplotlib.pyplot as plt
import seaborn as sns
from PIL import Image
import cv2
import json
import pickle
from datetime import datetime
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BrainTumorTrainer:
    def __init__(self, dataset_path, model_save_path="models/"):
        """
        Initialize the Brain Tumor Training System
        
        Args:
            dataset_path: Path to the dataset directory
            model_save_path: Directory to save trained models
        """
        self.dataset_path = dataset_path
        self.model_save_path = model_save_path
        self.model = None
        self.history = None
        self.class_names = []
        self.input_shape = (224, 224, 3)
        
        # Create directories
        os.makedirs(model_save_path, exist_ok=True)
        os.makedirs("training_logs", exist_ok=True)
        
        # Training parameters
        self.batch_size = 32
        self.epochs = 50
        self.learning_rate = 0.001
        self.validation_split = 0.2
        self.test_split = 0.1
        
        logger.info("Brain Tumor Trainer initialized")
    
    def load_dataset(self):
        """
        Load and prepare the dataset
        Expected structure:
        dataset/
        ├── glioma/
        ├── meningioma/
        ├── astrocytoma/
        ├── pituitary/
        └── normal/
        """
        logger.info("Loading dataset...")
        
        # Get class names from directory structure
        self.class_names = sorted([d for d in os.listdir(self.dataset_path) 
                                 if os.path.isdir(os.path.join(self.dataset_path, d))])
        
        logger.info(f"Found classes: {self.class_names}")
        
        images = []
        labels = []
        
        for class_idx, class_name in enumerate(self.class_names):
            class_path = os.path.join(self.dataset_path, class_name)
            
            for img_file in os.listdir(class_path):
                if img_file.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.tiff')):
                    img_path = os.path.join(class_path, img_file)
                    
                    try:
                        # Load and preprocess image
                        img = self.preprocess_image(img_path)
                        if img is not None:
                            images.append(img)
                            labels.append(class_idx)
                    except Exception as e:
                        logger.warning(f"Error loading {img_path}: {e}")
        
        # Convert to numpy arrays
        X = np.array(images)
        y = np.array(labels)
        
        # Convert labels to categorical
        y_categorical = keras.utils.to_categorical(y, num_classes=len(self.class_names))
        
        logger.info(f"Dataset loaded: {X.shape[0]} images, {len(self.class_names)} classes")
        logger.info(f"Image shape: {X.shape[1:]}")
        
        return X, y_categorical
    
    def preprocess_image(self, img_path):
        """
        Preprocess individual image for training
        
        Args:
            img_path: Path to image file
            
        Returns:
            Preprocessed image array
        """
        try:
            # Load image
            img = Image.open(img_path)
            
            # Convert to RGB if needed
            if img.mode != 'RGB':
                img = img.convert('RGB')
            
            # Resize to target size
            img = img.resize((self.input_shape[0], self.input_shape[1]))
            
            # Convert to numpy array
            img_array = np.array(img)
            
            # Normalize pixel values
            img_array = img_array.astype(np.float32) / 255.0
            
            # Apply medical image enhancement
            img_array = self.enhance_medical_image(img_array)
            
            return img_array
            
        except Exception as e:
            logger.error(f"Error preprocessing image {img_path}: {e}")
            return None
    
    def enhance_medical_image(self, img_array):
        """
        Apply medical image enhancement techniques
        
        Args:
            img_array: Input image array
            
        Returns:
            Enhanced image array
        """
        # Convert to uint8 for OpenCV operations
        img_uint8 = (img_array * 255).astype(np.uint8)
        
        # Apply CLAHE (Contrast Limited Adaptive Histogram Equalization)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        
        # Apply to each channel
        for i in range(3):
            img_uint8[:, :, i] = clahe.apply(img_uint8[:, :, i])
        
        # Convert back to float32 and normalize
        enhanced_img = img_uint8.astype(np.float32) / 255.0
        
        return enhanced_img
    
    def build_model(self):
        """
        Build the CNN architecture for brain tumor classification
        """
        logger.info("Building CNN model...")
        
        model = models.Sequential([
            # Input layer
            layers.Input(shape=self.input_shape),
            
            # First Convolutional Block
            layers.Conv2D(32, (3, 3), activation='relu', padding='same'),
            layers.BatchNormalization(),
            layers.Conv2D(32, (3, 3), activation='relu', padding='same'),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.25),
            
            # Second Convolutional Block
            layers.Conv2D(64, (3, 3), activation='relu', padding='same'),
            layers.BatchNormalization(),
            layers.Conv2D(64, (3, 3), activation='relu', padding='same'),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.25),
            
            # Third Convolutional Block
            layers.Conv2D(128, (3, 3), activation='relu', padding='same'),
            layers.BatchNormalization(),
            layers.Conv2D(128, (3, 3), activation='relu', padding='same'),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.25),
            
            # Fourth Convolutional Block
            layers.Conv2D(256, (3, 3), activation='relu', padding='same'),
            layers.BatchNormalization(),
            layers.Conv2D(256, (3, 3), activation='relu', padding='same'),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.25),
            
            # Fifth Convolutional Block
            layers.Conv2D(512, (3, 3), activation='relu', padding='same'),
            layers.BatchNormalization(),
            layers.GlobalAveragePooling2D(),
            
            # Dense Layers
            layers.Dense(512, activation='relu'),
            layers.BatchNormalization(),
            layers.Dropout(0.5),
            
            layers.Dense(256, activation='relu'),
            layers.BatchNormalization(),
            layers.Dropout(0.5),
            
            layers.Dense(128, activation='relu'),
            layers.BatchNormalization(),
            layers.Dropout(0.3),
            
            # Output Layer
            layers.Dense(len(self.class_names), activation='softmax')
        ])
        
        # Compile the model
        model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=self.learning_rate),
            loss='categorical_crossentropy',
            metrics=['accuracy', 'precision', 'recall']
        )
        
        self.model = model
        
        logger.info("Model architecture:")
        model.summary()
        
        return model
    
    def prepare_data_generators(self, X_train, y_train, X_val, y_val):
        """
        Prepare data generators with augmentation
        """
        # Data augmentation for training
        train_datagen = ImageDataGenerator(
            rotation_range=20,
            width_shift_range=0.2,
            height_shift_range=0.2,
            horizontal_flip=True,
            zoom_range=0.2,
            shear_range=0.2,
            brightness_range=[0.8, 1.2],
            fill_mode='nearest'
        )
        
        # No augmentation for validation
        val_datagen = ImageDataGenerator()
        
        # Create generators
        train_generator = train_datagen.flow(
            X_train, y_train,
            batch_size=self.batch_size,
            shuffle=True
        )
        
        val_generator = val_datagen.flow(
            X_val, y_val,
            batch_size=self.batch_size,
            shuffle=False
        )
        
        return train_generator, val_generator
    
    def train_model(self, X, y):
        """
        Train the brain tumor detection model
        
        Args:
            X: Image data
            y: Labels (categorical)
        """
        logger.info("Starting model training...")
        
        # Split data
        X_temp, X_test, y_temp, y_test = train_test_split(
            X, y, test_size=self.test_split, random_state=42, stratify=y
        )
        
        X_train, X_val, y_train, y_val = train_test_split(
            X_temp, y_temp, test_size=self.validation_split/(1-self.test_split), 
            random_state=42, stratify=y_temp
        )
        
        logger.info(f"Training set: {X_train.shape[0]} samples")
        logger.info(f"Validation set: {X_val.shape[0]} samples")
        logger.info(f"Test set: {X_test.shape[0]} samples")
        
        # Build model if not already built
        if self.model is None:
            self.build_model()
        
        # Prepare data generators
        train_generator, val_generator = self.prepare_data_generators(
            X_train, y_train, X_val, y_val
        )
        
        # Callbacks
        callbacks = [
            keras.callbacks.EarlyStopping(
                monitor='val_loss',
                patience=10,
                restore_best_weights=True,
                verbose=1
            ),
            keras.callbacks.ReduceLROnPlateau(
                monitor='val_loss',
                factor=0.2,
                patience=5,
                min_lr=0.0001,
                verbose=1
            ),
            keras.callbacks.ModelCheckpoint(
                os.path.join(self.model_save_path, 'best_model.h5'),
                monitor='val_accuracy',
                save_best_only=True,
                verbose=1
            ),
            keras.callbacks.CSVLogger(
                'training_logs/training_log.csv',
                append=True
            )
        ]
        
        # Train the model
        self.history = self.model.fit(
            train_generator,
            steps_per_epoch=len(X_train) // self.batch_size,
            epochs=self.epochs,
            validation_data=val_generator,
            validation_steps=len(X_val) // self.batch_size,
            callbacks=callbacks,
            verbose=1
        )
        
        # Evaluate on test set
        test_loss, test_accuracy, test_precision, test_recall = self.model.evaluate(
            X_test, y_test, verbose=0
        )
        
        logger.info(f"Test Results:")
        logger.info(f"Test Accuracy: {test_accuracy:.4f}")
        logger.info(f"Test Precision: {test_precision:.4f}")
        logger.info(f"Test Recall: {test_recall:.4f}")
        
        # Save test data for later evaluation
        np.save(os.path.join(self.model_save_path, 'X_test.npy'), X_test)
        np.save(os.path.join(self.model_save_path, 'y_test.npy'), y_test)
        
        return self.history
    
    def evaluate_model(self, X_test=None, y_test=None):
        """
        Comprehensive model evaluation
        """
        if X_test is None or y_test is None:
            # Load saved test data
            X_test = np.load(os.path.join(self.model_save_path, 'X_test.npy'))
            y_test = np.load(os.path.join(self.model_save_path, 'y_test.npy'))
        
        # Get predictions
        y_pred = self.model.predict(X_test)
        y_pred_classes = np.argmax(y_pred, axis=1)
        y_true_classes = np.argmax(y_test, axis=1)
        
        # Classification report
        report = classification_report(
            y_true_classes, y_pred_classes,
            target_names=self.class_names,
            output_dict=True
        )
        
        # Confusion matrix
        cm = confusion_matrix(y_true_classes, y_pred_classes)
        
        # Plot confusion matrix
        plt.figure(figsize=(10, 8))
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                   xticklabels=self.class_names,
                   yticklabels=self.class_names)
        plt.title('Confusion Matrix')
        plt.ylabel('True Label')
        plt.xlabel('Predicted Label')
        plt.tight_layout()
        plt.savefig(os.path.join(self.model_save_path, 'confusion_matrix.png'))
        plt.close()
        
        # Plot training history
        if self.history:
            self.plot_training_history()
        
        # Save evaluation results
        evaluation_results = {
            'classification_report': report,
            'confusion_matrix': cm.tolist(),
            'class_names': self.class_names,
            'test_accuracy': report['accuracy'],
            'timestamp': datetime.now().isoformat()
        }
        
        with open(os.path.join(self.model_save_path, 'evaluation_results.json'), 'w') as f:
            json.dump(evaluation_results, f, indent=2)
        
        logger.info("Model evaluation completed")
        return evaluation_results
    
    def plot_training_history(self):
        """
        Plot training history
        """
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        
        # Accuracy
        axes[0, 0].plot(self.history.history['accuracy'], label='Training Accuracy')
        axes[0, 0].plot(self.history.history['val_accuracy'], label='Validation Accuracy')
        axes[0, 0].set_title('Model Accuracy')
        axes[0, 0].set_xlabel('Epoch')
        axes[0, 0].set_ylabel('Accuracy')
        axes[0, 0].legend()
        
        # Loss
        axes[0, 1].plot(self.history.history['loss'], label='Training Loss')
        axes[0, 1].plot(self.history.history['val_loss'], label='Validation Loss')
        axes[0, 1].set_title('Model Loss')
        axes[0, 1].set_xlabel('Epoch')
        axes[0, 1].set_ylabel('Loss')
        axes[0, 1].legend()
        
        # Precision
        axes[1, 0].plot(self.history.history['precision'], label='Training Precision')
        axes[1, 0].plot(self.history.history['val_precision'], label='Validation Precision')
        axes[1, 0].set_title('Model Precision')
        axes[1, 0].set_xlabel('Epoch')
        axes[1, 0].set_ylabel('Precision')
        axes[1, 0].legend()
        
        # Recall
        axes[1, 1].plot(self.history.history['recall'], label='Training Recall')
        axes[1, 1].plot(self.history.history['val_recall'], label='Validation Recall')
        axes[1, 1].set_title('Model Recall')
        axes[1, 1].set_xlabel('Epoch')
        axes[1, 1].set_ylabel('Recall')
        axes[1, 1].legend()
        
        plt.tight_layout()
        plt.savefig(os.path.join(self.model_save_path, 'training_history.png'))
        plt.close()
    
    def save_model(self, model_name="brain_tumor_model"):
        """
        Save the trained model and metadata
        """
        if self.model is None:
            logger.error("No model to save")
            return
        
        # Save model
        model_path = os.path.join(self.model_save_path, f"{model_name}.h5")
        self.model.save(model_path)
        
        # Save class names
        with open(os.path.join(self.model_save_path, 'class_names.json'), 'w') as f:
            json.dump(self.class_names, f)
        
        # Save model metadata
        metadata = {
            'model_name': model_name,
            'input_shape': self.input_shape,
            'num_classes': len(self.class_names),
            'class_names': self.class_names,
            'training_params': {
                'batch_size': self.batch_size,
                'epochs': self.epochs,
                'learning_rate': self.learning_rate
            },
            'timestamp': datetime.now().isoformat()
        }
        
        with open(os.path.join(self.model_save_path, 'model_metadata.json'), 'w') as f:
            json.dump(metadata, f, indent=2)
        
        logger.info(f"Model saved to {model_path}")
    
    def load_trained_model(self, model_path=None):
        """
        Load a previously trained model
        """
        if model_path is None:
            model_path = os.path.join(self.model_save_path, 'brain_tumor_model.h5')
        
        if os.path.exists(model_path):
            self.model = keras.models.load_model(model_path)
            
            # Load class names
            class_names_path = os.path.join(self.model_save_path, 'class_names.json')
            if os.path.exists(class_names_path):
                with open(class_names_path, 'r') as f:
                    self.class_names = json.load(f)
            
            logger.info(f"Model loaded from {model_path}")
            return True
        else:
            logger.error(f"Model file not found: {model_path}")
            return False

def main():
    """
    Main training function
    """
    # Initialize trainer
    trainer = BrainTumorTrainer(dataset_path="dataset/")
    
    # Load dataset
    X, y = trainer.load_dataset()
    
    # Train model
    history = trainer.train_model(X, y)
    
    # Evaluate model
    evaluation_results = trainer.evaluate_model()
    
    # Save model
    trainer.save_model()
    
    print("Training completed successfully!")
    print(f"Final test accuracy: {evaluation_results['test_accuracy']:.4f}")

if __name__ == "__main__":
    main()