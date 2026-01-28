# Brain Tumor Detection Model Training Guide

This guide explains how to train your own brain tumor detection model using your dataset.

## Overview

The MediLink platform now supports training custom CNN models for brain tumor detection. The system uses deep learning with TensorFlow/Keras to create highly accurate models.

## Dataset Preparation

### 1. Dataset Structure

Organize your dataset in the following structure:

```
dataset/
├── glioma/          # Glioma tumor images
├── meningioma/      # Meningioma tumor images  
├── astrocytoma/     # Astrocytoma tumor images
├── pituitary/       # Pituitary tumor images
└── normal/          # Normal brain scan images
```

### 2. Image Requirements

- **Formats**: JPEG, PNG, BMP, TIFF
- **Size**: At least 224x224 pixels (will be resized automatically)
- **Color**: RGB or Grayscale (converted to RGB during preprocessing)
- **Quantity**: Minimum 50 images per class, recommended 200+ per class

### 3. Dataset Quality Guidelines

- Use high-quality MRI brain scans
- Ensure proper medical annotation/labeling
- Balance the number of images across classes
- Remove corrupted or unclear images
- Consider data augmentation for small datasets

## Training Process

### 1. Install Dependencies

```bash
pip install tensorflow opencv-python pillow matplotlib seaborn scikit-learn pandas
```

### 2. Prepare Your Dataset

```bash
# Create dataset structure
python -c "from backend.dataset_utils import DatasetManager; DatasetManager('dataset/').prepare_dataset_structure('', 'dataset/')"

# Analyze your dataset
python backend/dataset_utils.py
```

### 3. Validate Dataset

```bash
python backend/train_model.py --dataset dataset/ --validate_only
```

### 4. Train the Model

```bash
# Basic training
python backend/train_model.py --dataset dataset/

# Advanced training with custom parameters
python backend/train_model.py \
    --dataset dataset/ \
    --epochs 100 \
    --batch_size 16 \
    --learning_rate 0.0001 \
    --model_name my_brain_tumor_model
```

### 5. Training Parameters

- `--dataset`: Path to your dataset directory
- `--epochs`: Number of training epochs (default: 50)
- `--batch_size`: Batch size for training (default: 32)
- `--learning_rate`: Learning rate for optimizer (default: 0.001)
- `--model_name`: Name for the saved model (default: brain_tumor_model)

## Model Architecture

The CNN architecture includes:

- **Input**: 224x224x3 RGB images
- **Convolutional Blocks**: 5 blocks with increasing filters (32→512)
- **Regularization**: Batch normalization and dropout
- **Global Average Pooling**: Reduces overfitting
- **Dense Layers**: 3 fully connected layers with dropout
- **Output**: Softmax classification for 5 classes

### Key Features

- **Data Augmentation**: Rotation, shifting, flipping, zooming
- **Medical Image Enhancement**: CLAHE for contrast improvement
- **Early Stopping**: Prevents overfitting
- **Learning Rate Scheduling**: Adaptive learning rate reduction
- **Model Checkpointing**: Saves best model during training

## Training Output

After training, you'll get:

```
models/
├── brain_tumor_model.h5          # Trained model
├── class_names.json              # Class labels
├── model_metadata.json           # Model information
├── evaluation_results.json       # Performance metrics
├── confusion_matrix.png          # Confusion matrix plot
├── training_history.png          # Training curves
└── X_test.npy, y_test.npy       # Test data
```

## Model Performance

The system provides comprehensive evaluation:

- **Accuracy**: Overall classification accuracy
- **Precision/Recall**: Per-class performance
- **Confusion Matrix**: Detailed classification results
- **Training Curves**: Loss and accuracy over epochs

### Expected Performance

With a good dataset (1000+ images), expect:
- **Training Accuracy**: 95-99%
- **Validation Accuracy**: 90-95%
- **Test Accuracy**: 85-95%

## Using the Trained Model

### 1. Update the Application

```bash
python backend/update_app_with_trained_model.py
```

### 2. Restart the Server

```bash
cd backend
python app.py
```

The application will automatically use your trained model for predictions.

## Model Architecture Details

### Preprocessing Pipeline

1. **Image Loading**: PIL/OpenCV for robust image handling
2. **Resizing**: Standardize to 224x224 pixels
3. **Normalization**: Scale pixel values to [0,1]
4. **Enhancement**: CLAHE for medical image contrast
5. **Augmentation**: Real-time data augmentation during training

### CNN Architecture

```python
Input (224, 224, 3)
    ↓
Conv2D(32) → BatchNorm → Conv2D(32) → MaxPool → Dropout(0.25)
    ↓
Conv2D(64) → BatchNorm → Conv2D(64) → MaxPool → Dropout(0.25)
    ↓
Conv2D(128) → BatchNorm → Conv2D(128) → MaxPool → Dropout(0.25)
    ↓
Conv2D(256) → BatchNorm → Conv2D(256) → MaxPool → Dropout(0.25)
    ↓
Conv2D(512) → BatchNorm → GlobalAvgPool
    ↓
Dense(512) → BatchNorm → Dropout(0.5)
    ↓
Dense(256) → BatchNorm → Dropout(0.5)
    ↓
Dense(128) → BatchNorm → Dropout(0.3)
    ↓
Dense(5) → Softmax
```

### Training Strategy

- **Optimizer**: Adam with adaptive learning rate
- **Loss Function**: Categorical crossentropy
- **Metrics**: Accuracy, precision, recall
- **Validation Split**: 20% of training data
- **Test Split**: 10% of total data
- **Early Stopping**: Patience of 10 epochs
- **Learning Rate Reduction**: Factor 0.2, patience 5 epochs

## Troubleshooting

### Common Issues

1. **Out of Memory**: Reduce batch size
2. **Low Accuracy**: Increase dataset size or epochs
3. **Overfitting**: Increase dropout or reduce model complexity
4. **Slow Training**: Use GPU acceleration

### Performance Tips

- Use GPU for faster training
- Increase dataset size for better performance
- Balance classes to avoid bias
- Use data augmentation for small datasets
- Monitor training curves for overfitting

## Advanced Usage

### Custom Model Architecture

Modify `backend/model_trainer.py` to customize:
- Layer sizes and types
- Activation functions
- Regularization techniques
- Loss functions

### Transfer Learning

Use pre-trained models as base:
```python
base_model = tf.keras.applications.ResNet50(
    weights='imagenet',
    include_top=False,
    input_shape=(224, 224, 3)
)
```

### Hyperparameter Tuning

Use tools like Keras Tuner for optimization:
- Learning rate
- Batch size
- Architecture parameters
- Regularization strength

## Medical Considerations

### Important Notes

- This is a research/educational tool
- Always validate with medical professionals
- Consider regulatory requirements for clinical use
- Ensure proper data privacy and security
- Document model performance and limitations

### Clinical Integration

For clinical use, consider:
- FDA/CE marking requirements
- DICOM integration
- HL7 FHIR compatibility
- Audit trails and logging
- Performance monitoring

## Support

For issues or questions:
1. Check the training logs in `training.log`
2. Review dataset validation results
3. Examine model performance metrics
4. Consider dataset quality and size

The training system is designed to be robust and provide detailed feedback throughout the process.