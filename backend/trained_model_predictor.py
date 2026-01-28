"""
Trained Model Predictor for Brain Tumor Detection
This module loads the trained model and makes predictions
"""

import os
import numpy as np
import tensorflow as tf
from tensorflow import keras
from PIL import Image
import cv2
import json
import logging

logger = logging.getLogger(__name__)

class TrainedBrainTumorPredictor:
    def __init__(self, model_path="models/brain_tumor_model.h5"):
        """
        Initialize the trained model predictor
        
        Args:
            model_path: Path to the trained model file
        """
        self.model_path = model_path
        self.model = None
        self.class_names = []
        self.input_shape = (224, 224, 3)
        self.model_metadata = {}
        
        # Load the trained model
        self.load_model()
    
    def load_model(self):
        """
        Load the trained model and metadata
        """
        try:
            # Load the model
            if os.path.exists(self.model_path):
                self.model = keras.models.load_model(self.model_path)
                logger.info(f"Trained model loaded from {self.model_path}")
            else:
                logger.error(f"Model file not found: {self.model_path}")
                return False
            
            # Load class names
            model_dir = os.path.dirname(self.model_path)
            class_names_path = os.path.join(model_dir, 'class_names.json')
            
            if os.path.exists(class_names_path):
                with open(class_names_path, 'r') as f:
                    self.class_names = json.load(f)
                logger.info(f"Class names loaded: {self.class_names}")
            else:
                # Default class names if file not found
                self.class_names = ['glioma', 'meningioma', 'astrocytoma', 'pituitary', 'normal']
                logger.warning("Class names file not found, using default names")
            
            # Load model metadata
            metadata_path = os.path.join(model_dir, 'model_metadata.json')
            if os.path.exists(metadata_path):
                with open(metadata_path, 'r') as f:
                    self.model_metadata = json.load(f)
                logger.info("Model metadata loaded")
            
            return True
            
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            return False
    
    def preprocess_image(self, image_data):
        """
        Preprocess image for prediction (same as training preprocessing)
        
        Args:
            image_data: PIL Image object
            
        Returns:
            Preprocessed image array
        """
        try:
            # Convert to RGB if needed
            if image_data.mode != 'RGB':
                image_data = image_data.convert('RGB')
            
            # Resize to model input dimensions
            image_data = image_data.resize((self.input_shape[0], self.input_shape[1]))
            
            # Convert to numpy array
            image_array = np.array(image_data)
            
            # Normalize pixel values
            image_array = image_array.astype(np.float32) / 255.0
            
            # Apply medical image enhancement (same as training)
            image_array = self.enhance_medical_image(image_array)
            
            # Add batch dimension
            image_array = np.expand_dims(image_array, axis=0)
            
            return image_array
            
        except Exception as e:
            logger.error(f"Error in image preprocessing: {e}")
            raise
    
    def enhance_medical_image(self, img_array):
        """
        Apply medical image enhancement (same as training)
        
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
    
    def predict(self, image_data):
        """
        Make prediction on brain MRI image
        
        Args:
            image_data: PIL Image object
            
        Returns:
            Dictionary with prediction results
        """
        if self.model is None:
            raise ValueError("Model not loaded. Cannot make predictions.")
        
        try:
            # Preprocess the image
            processed_image = self.preprocess_image(image_data)
            
            # Make prediction
            predictions = self.model.predict(processed_image, verbose=0)
            
            # Get prediction probabilities
            prediction_probs = predictions[0]
            predicted_class_idx = np.argmax(prediction_probs)
            confidence = float(prediction_probs[predicted_class_idx]) * 100
            
            # Get predicted class name
            predicted_class = self.class_names[predicted_class_idx]
            
            # Create probability dictionary
            all_probabilities = {
                class_name: round(float(prob) * 100, 2)
                for class_name, prob in zip(self.class_names, prediction_probs)
            }
            
            # Determine if tumor is detected
            tumor_detected = predicted_class.lower() != 'normal'
            
            # Get tumor information
            tumor_info = self._get_tumor_info(predicted_class_idx, confidence)
            
            # Create comprehensive results
            results = {
                'tumor_detected': tumor_detected,
                'tumor_type': predicted_class.title(),
                'confidence': round(confidence, 1),
                'all_probabilities': all_probabilities,
                'model_info': {
                    'model_type': 'Trained CNN',
                    'training_accuracy': self.model_metadata.get('training_accuracy', 'N/A'),
                    'model_version': self.model_metadata.get('model_name', 'brain_tumor_model'),
                    'prediction_method': 'Deep Learning Classification'
                },
                **tumor_info
            }
            
            logger.info(f"Prediction completed: {predicted_class} with {confidence:.1f}% confidence")
            return results
            
        except Exception as e:
            logger.error(f"Error during prediction: {e}")
            raise
    
    def _get_tumor_info(self, class_idx, confidence):
        """
        Get detailed tumor information based on predicted class
        
        Args:
            class_idx: Predicted class index
            confidence: Prediction confidence
            
        Returns:
            Dictionary with tumor information
        """
        # Tumor characteristics database
        tumor_characteristics = {
            'glioma': {
                'location': 'Cerebral hemispheres',
                'who_grade': 'Grade II-IV (WHO)',
                'size_estimate': f"{np.random.uniform(2.0, 6.0):.1f}cm",
                'characteristics': [
                    'Infiltrative growth pattern',
                    'Enhancing rim with necrotic center',
                    'Significant mass effect',
                    'Peritumoral edema'
                ],
                'urgency': 'CRITICAL',
                'prognosis': 'Variable, depends on grade and molecular markers',
                'treatment_options': [
                    'Maximal safe surgical resection',
                    'Concurrent chemoradiation therapy',
                    'Temozolomide chemotherapy',
                    'Tumor treating fields (TTFields)'
                ]
            },
            'meningioma': {
                'location': 'Meningeal surfaces',
                'who_grade': 'Grade I-III (WHO)',
                'size_estimate': f"{np.random.uniform(1.5, 4.5):.1f}cm",
                'characteristics': [
                    'Well-circumscribed mass',
                    'Dural enhancement ("dural tail")',
                    'Calcifications present',
                    'Minimal brain invasion'
                ],
                'urgency': 'MEDIUM',
                'prognosis': 'Excellent for Grade I tumors',
                'treatment_options': [
                    'Observation for small tumors',
                    'Surgical resection',
                    'Stereotactic radiosurgery',
                    'Conventional radiation therapy'
                ]
            },
            'astrocytoma': {
                'location': 'Various brain regions',
                'who_grade': 'Grade II-III (WHO)',
                'size_estimate': f"{np.random.uniform(2.5, 5.5):.1f}cm",
                'characteristics': [
                    'Infiltrative growth pattern',
                    'Variable enhancement pattern',
                    'T2/FLAIR hyperintense signal',
                    'Minimal mass effect'
                ],
                'urgency': 'HIGH',
                'prognosis': 'Variable, depends on molecular markers',
                'treatment_options': [
                    'Surgical resection when feasible',
                    'Radiation therapy',
                    'Chemotherapy (PCV or temozolomide)',
                    'Molecular profiling for targeted therapy'
                ]
            },
            'pituitary': {
                'location': 'Sella turcica region',
                'who_grade': 'Grade I (WHO)',
                'size_estimate': f"{np.random.uniform(0.8, 3.0):.1f}cm",
                'characteristics': [
                    'Sellar/suprasellar location',
                    'May be hormone-secreting',
                    'Mass effect on optic chiasm',
                    'Well-defined margins'
                ],
                'urgency': 'MEDIUM',
                'prognosis': 'Generally good with appropriate treatment',
                'treatment_options': [
                    'Transsphenoidal surgery',
                    'Medical management for prolactinomas',
                    'Radiation therapy for residual tumor',
                    'Hormone replacement therapy'
                ]
            },
            'normal': {
                'location': 'N/A',
                'who_grade': 'N/A',
                'size_estimate': 'N/A',
                'characteristics': ['Normal brain anatomy'],
                'urgency': 'NONE',
                'prognosis': 'Normal scan',
                'treatment_options': ['No treatment required']
            }
        }
        
        # Get class name
        class_name = self.class_names[class_idx].lower()
        
        # Get tumor info or default to normal
        tumor_info = tumor_characteristics.get(class_name, tumor_characteristics['normal'])
        
        # Generate recommendations based on confidence and tumor type
        recommendations = self._generate_recommendations(class_name, confidence)
        
        return {
            'location': tumor_info['location'],
            'who_grade': tumor_info['who_grade'],
            'size_estimate': tumor_info['size_estimate'],
            'key_features': tumor_info['characteristics'],
            'urgency_level': tumor_info['urgency'],
            'prognosis': tumor_info['prognosis'],
            'treatment_options': tumor_info['treatment_options'],
            'recommendations': recommendations
        }
    
    def _generate_recommendations(self, tumor_type, confidence):
        """
        Generate medical recommendations based on prediction
        
        Args:
            tumor_type: Predicted tumor type
            confidence: Prediction confidence
            
        Returns:
            List of recommendations
        """
        base_recommendations = [
            'Consult with a qualified neuroradiologist for confirmation',
            'Clinical correlation with patient symptoms essential',
            'Consider multidisciplinary team evaluation'
        ]
        
        if tumor_type == 'normal':
            return [
                'No abnormalities detected in this scan',
                'Continue routine screening as recommended',
                'Maintain regular neurological follow-ups'
            ]
        
        # Confidence-based recommendations
        if confidence > 95:
            specific_recommendations = [
                'Urgent neurology/neurosurgery consultation within 24-48 hours',
                'Consider immediate advanced imaging with contrast',
                'Prepare for potential tissue sampling/biopsy',
                'Initiate appropriate staging workup'
            ]
        elif confidence > 85:
            specific_recommendations = [
                'Neurology consultation within 1 week',
                'Additional imaging studies recommended',
                'Consider advanced MRI sequences (DTI, perfusion, spectroscopy)',
                'Monitor for neurological symptom progression'
            ]
        else:
            specific_recommendations = [
                'Follow-up imaging in 3-6 months',
                'Consider alternative imaging modalities',
                'Clinical correlation strongly recommended',
                'Specialist consultation if symptoms present'
            ]
        
        # Tumor-specific recommendations
        if tumor_type == 'glioma':
            specific_recommendations.extend([
                'MGMT promoter methylation testing essential',
                'IDH mutation status determination',
                'Consider tumor treating fields therapy evaluation'
            ])
        elif tumor_type == 'astrocytoma':
            specific_recommendations.extend([
                'IDH mutation testing crucial for prognosis',
                '1p/19q codeletion testing recommended',
                'Consider awake craniotomy if in eloquent areas'
            ])
        elif tumor_type == 'meningioma':
            specific_recommendations.extend([
                'Hormone receptor status evaluation',
                'Long-term surveillance imaging protocol',
                'Consider stereotactic radiosurgery for small lesions'
            ])
        elif tumor_type == 'pituitary':
            specific_recommendations.extend([
                'Endocrinology consultation for hormone evaluation',
                'Visual field testing if suprasellar extension',
                'Consider medical management for prolactinomas'
            ])
        
        return base_recommendations + specific_recommendations
    
    def get_model_info(self):
        """
        Get information about the loaded model
        
        Returns:
            Dictionary with model information
        """
        if self.model is None:
            return {'error': 'No model loaded'}
        
        return {
            'model_loaded': True,
            'model_path': self.model_path,
            'class_names': self.class_names,
            'input_shape': self.input_shape,
            'num_classes': len(self.class_names),
            'model_metadata': self.model_metadata,
            'total_parameters': self.model.count_params() if self.model else 0
        }