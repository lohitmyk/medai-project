"""
Brain Tumor Detection Model
This file contains the implementation for training a brain tumor detection model.
In a production environment, you would train this model on a large dataset of brain MRI scans.
"""

import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers, models
import numpy as np
import os
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
import matplotlib.pyplot as plt

class BrainTumorCNN:
    def __init__(self, input_shape=(224, 224, 3), num_classes=5):
        """
        Initialize the Brain Tumor CNN model
        
        Args:
            input_shape: Shape of input images (height, width, channels)
            num_classes: Number of tumor classes to classify
        """
        self.input_shape = input_shape
        self.num_classes = num_classes
        self.model = None
        self.history = None
        
        # Tumor classes
        self.class_names = [
            'Glioma',
            'Meningioma',
            'Astrocytoma', 
            'Pituitary Tumor',
            'Normal'
        ]
    
    def build_model(self):
        """Build the CNN architecture for brain tumor classification"""
        model = models.Sequential([
            # First Convolutional Block
            layers.Conv2D(32, (3, 3), activation='relu', input_shape=self.input_shape),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.25),
            
            # Second Convolutional Block
            layers.Conv2D(64, (3, 3), activation='relu'),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.25),
            
            # Third Convolutional Block
            layers.Conv2D(128, (3, 3), activation='relu'),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.25),
            
            # Fourth Convolutional Block
            layers.Conv2D(256, (3, 3), activation='relu'),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.25),
            
            # Global Average Pooling
            layers.GlobalAveragePooling2D(),
            
            # Dense Layers
            layers.Dense(512, activation='relu'),
            layers.BatchNormalization(),
            layers.Dropout(0.5),
            
            layers.Dense(256, activation='relu'),
            layers.BatchNormalization(),
            layers.Dropout(0.5),
            
            # Output Layer
            layers.Dense(self.num_classes, activation='softmax')
        ])
        
        # Compile the model
        model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=0.001),
            loss='categorical_crossentropy',
            metrics=['accuracy', 'precision', 'recall']
        )
        
        self.model = model
        return model
    
    def train_model(self, X_train, y_train, X_val, y_val, epochs=50, batch_size=32):
        """
        Train the model on the provided data
        
        Args:
            X_train: Training images
            y_train: Training labels (one-hot encoded)
            X_val: Validation images  
            y_val: Validation labels (one-hot encoded)
            epochs: Number of training epochs
            batch_size: Batch size for training
        """
        if self.model is None:
            self.build_model()
        
        # Callbacks for training
        callbacks = [
            keras.callbacks.EarlyStopping(
                monitor='val_loss',
                patience=10,
                restore_best_weights=True
            ),
            keras.callbacks.ReduceLROnPlateau(
                monitor='val_loss',
                factor=0.2,
                patience=5,
                min_lr=0.0001
            ),
            keras.callbacks.ModelCheckpoint(
                'best_brain_tumor_model.h5',
                monitor='val_accuracy',
                save_best_only=True,
                verbose=1
            )
        ]
        
        # Data augmentation
        datagen = keras.preprocessing.image.ImageDataGenerator(
            rotation_range=20,
            width_shift_range=0.2,
            height_shift_range=0.2,
            horizontal_flip=True,
            zoom_range=0.2,
            shear_range=0.2,
            fill_mode='nearest'
        )
        
        # Train the model
        self.history = self.model.fit(
            datagen.flow(X_train, y_train, batch_size=batch_size),
            steps_per_epoch=len(X_train) // batch_size,
            epochs=epochs,
            validation_data=(X_val, y_val),
            callbacks=callbacks,
            verbose=1
        )
        
        return self.history
    
    def evaluate_model(self, X_test, y_test):
        """Evaluate the model on test data"""
        if self.model is None:
            raise ValueError("Model must be trained before evaluation")
        
        # Get predictions
        y_pred = self.model.predict(X_test)
        y_pred_classes = np.argmax(y_pred, axis=1)
        y_true_classes = np.argmax(y_test, axis=1)
        
        # Calculate metrics
        test_loss, test_accuracy, test_precision, test_recall = self.model.evaluate(X_test, y_test, verbose=0)
        
        # Classification report
        report = classification_report(
            y_true_classes, 
            y_pred_classes, 
            target_names=self.class_names,
            output_dict=True
        )
        
        # Confusion matrix
        cm = confusion_matrix(y_true_classes, y_pred_classes)
        
        return {
            'test_accuracy': test_accuracy,
            'test_precision': test_precision,
            'test_recall': test_recall,
            'test_loss': test_loss,
            'classification_report': report,
            'confusion_matrix': cm
        }
    
    def predict_tumor(self, image_array):
        """
        Predict tumor type for a single image
        
        Args:
            image_array: Preprocessed image array (224, 224, 3)
            
        Returns:
            Dictionary with prediction results
        """
        if self.model is None:
            raise ValueError("Model must be loaded before prediction")
        
        # Ensure image has batch dimension
        if len(image_array.shape) == 3:
            image_array = np.expand_dims(image_array, axis=0)
        
        # Get prediction
        predictions = self.model.predict(image_array, verbose=0)
        predicted_class = np.argmax(predictions[0])
        confidence = float(predictions[0][predicted_class]) * 100
        
        # Determine tumor characteristics based on class
        tumor_info = self._get_tumor_info(predicted_class, confidence)
        
        return {
            'tumor_detected': predicted_class != 4,  # 4 is 'Normal' class
            'tumor_type': self.class_names[predicted_class],
            'confidence': round(confidence, 1),
            'all_probabilities': {
                class_name: round(float(prob) * 100, 1) 
                for class_name, prob in zip(self.class_names, predictions[0])
            },
            **tumor_info
        }
    
    def _get_tumor_info(self, class_idx, confidence):
        """Get additional tumor information based on predicted class"""
        tumor_characteristics = {
            0: {  # Glioma
                'location': 'Cerebral hemispheres',
                'who_grade': 'Grade II-IV (WHO)',
                'characteristics': ['Infiltrative growth', 'Enhancing rim', 'Necrotic center'],
                'urgency': 'HIGH'
            },
            1: {  # Meningioma
                'location': 'Meningeal surfaces',
                'who_grade': 'Grade I-III (WHO)',
                'characteristics': ['Well-circumscribed', 'Dural enhancement', 'Calcifications'],
                'urgency': 'MEDIUM'
            },
            2: {  # Astrocytoma
                'location': 'Various brain regions',
                'who_grade': 'Grade II-III (WHO)',
                'characteristics': ['Infiltrative pattern', 'Variable enhancement', 'T2 hyperintense'],
                'urgency': 'HIGH'
            },
            3: {  # Pituitary Tumor
                'location': 'Sella turcica region',
                'who_grade': 'Grade I (WHO)',
                'characteristics': ['Sellar/suprasellar', 'Hormone secreting', 'Mass effect'],
                'urgency': 'MEDIUM'
            },
            4: {  # Normal
                'location': 'N/A',
                'who_grade': 'N/A',
                'characteristics': ['Normal brain structure'],
                'urgency': 'NONE'
            }
        }
        
        base_info = tumor_characteristics.get(class_idx, tumor_characteristics[4])
        
        # Generate recommendations based on tumor type and confidence
        recommendations = self._generate_recommendations(class_idx, confidence)
        
        return {
            'location': base_info['location'],
            'who_grade': base_info['who_grade'],
            'key_features': base_info['characteristics'],
            'urgency_level': base_info['urgency'],
            'recommendations': recommendations
        }
    
    def _generate_recommendations(self, class_idx, confidence):
        """Generate medical recommendations based on prediction"""
        base_recommendations = [
            'Consult with a qualified radiologist for confirmation',
            'Clinical correlation recommended',
            'Follow institutional protocols for further evaluation'
        ]
        
        if class_idx == 4:  # Normal
            return [
                'No abnormalities detected in this scan',
                'Continue routine screening as recommended by physician',
                'Maintain regular health checkups'
            ]
        
        # High confidence tumor predictions
        if confidence > 90:
            base_recommendations.extend([
                'Immediate neurology/neurosurgery consultation recommended',
                'Consider additional imaging with contrast if not already performed',
                'Multidisciplinary team evaluation advised'
            ])
        elif confidence > 70:
            base_recommendations.extend([
                'Further imaging studies may be warranted',
                'Consider correlation with clinical symptoms',
                'Specialist consultation recommended'
            ])
        else:
            base_recommendations.extend([
                'Additional imaging or alternative imaging modalities suggested',
                'Clinical follow-up recommended',
                'Consider repeat imaging if clinically indicated'
            ])
        
        return base_recommendations
    
    def save_model(self, filepath):
        """Save the trained model"""
        if self.model is None:
            raise ValueError("No model to save")
        
        self.model.save(filepath)
        print(f"Model saved to {filepath}")
    
    def load_model(self, filepath):
        """Load a pre-trained model"""
        if os.path.exists(filepath):
            self.model = keras.models.load_model(filepath)
            print(f"Model loaded from {filepath}")
        else:
            raise FileNotFoundError(f"Model file {filepath} not found")

# Example usage and training script
if __name__ == "__main__":
    # Initialize the model
    brain_tumor_model = BrainTumorCNN()
    
    # Build the model architecture
    model = brain_tumor_model.build_model()
    
    print("Brain Tumor Detection Model Architecture:")
    model.summary()
    
    # Note: In a real implementation, you would load your dataset here
    # and train the model with actual MRI scan data
    print("\nTo train this model, you need:")
    print("1. A dataset of brain MRI scans")
    print("2. Proper data preprocessing and augmentation")
    print("3. Sufficient computational resources (GPU recommended)")
    print("4. Validation and testing datasets")
    
    # Example of how to train (with dummy data):
    # X_train, y_train = load_training_data()
    # X_val, y_val = load_validation_data() 
    # history = brain_tumor_model.train_model(X_train, y_train, X_val, y_val)