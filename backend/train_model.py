"""
Training Script for Brain Tumor Detection Model
Run this script to train the model on your dataset
"""

import os
import sys
import argparse
from model_trainer import BrainTumorTrainer
from dataset_utils import DatasetManager
import logging

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('training.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

def main():
    parser = argparse.ArgumentParser(description='Train Brain Tumor Detection Model')
    parser.add_argument('--dataset', type=str, default='dataset/', 
                       help='Path to dataset directory')
    parser.add_argument('--epochs', type=int, default=50,
                       help='Number of training epochs')
    parser.add_argument('--batch_size', type=int, default=32,
                       help='Batch size for training')
    parser.add_argument('--learning_rate', type=float, default=0.001,
                       help='Learning rate for optimizer')
    parser.add_argument('--model_name', type=str, default='brain_tumor_model',
                       help='Name for saved model')
    parser.add_argument('--validate_only', action='store_true',
                       help='Only validate dataset without training')
    
    args = parser.parse_args()
    
    logger.info("Starting Brain Tumor Detection Model Training")
    logger.info(f"Dataset path: {args.dataset}")
    logger.info(f"Training parameters: epochs={args.epochs}, batch_size={args.batch_size}, lr={args.learning_rate}")
    
    # Validate dataset first
    logger.info("Validating dataset...")
    dataset_manager = DatasetManager(args.dataset)
    validation = dataset_manager.validate_dataset()
    
    if not validation['is_valid']:
        logger.error("Dataset validation failed!")
        for error in validation['errors']:
            logger.error(f"  - {error}")
        return
    
    if validation['warnings']:
        logger.warning("Dataset validation warnings:")
        for warning in validation['warnings']:
            logger.warning(f"  - {warning}")
    
    # Create dataset visualization
    logger.info("Creating dataset visualization...")
    analysis = dataset_manager.visualize_dataset("training_dataset_analysis.png")
    
    if args.validate_only:
        logger.info("Dataset validation completed. Exiting (validate_only=True)")
        return
    
    # Initialize trainer
    trainer = BrainTumorTrainer(
        dataset_path=args.dataset,
        model_save_path="models/"
    )
    
    # Set training parameters
    trainer.epochs = args.epochs
    trainer.batch_size = args.batch_size
    trainer.learning_rate = args.learning_rate
    
    try:
        # Load dataset
        logger.info("Loading dataset...")
        X, y = trainer.load_dataset()
        
        if X.shape[0] == 0:
            logger.error("No images found in dataset!")
            return
        
        logger.info(f"Dataset loaded successfully: {X.shape[0]} images")
        
        # Train model
        logger.info("Starting model training...")
        history = trainer.train_model(X, y)
        
        # Evaluate model
        logger.info("Evaluating model...")
        evaluation_results = trainer.evaluate_model()
        
        # Save model
        logger.info("Saving model...")
        trainer.save_model(args.model_name)
        
        # Print final results
        logger.info("Training completed successfully!")
        logger.info(f"Final test accuracy: {evaluation_results['test_accuracy']:.4f}")
        logger.info(f"Model saved as: models/{args.model_name}.h5")
        
        # Print class-wise performance
        logger.info("\nClass-wise Performance:")
        for class_name in trainer.class_names:
            if class_name in evaluation_results['classification_report']:
                class_report = evaluation_results['classification_report'][class_name]
                logger.info(f"  {class_name}: Precision={class_report['precision']:.3f}, "
                          f"Recall={class_report['recall']:.3f}, F1={class_report['f1-score']:.3f}")
        
    except Exception as e:
        logger.error(f"Training failed with error: {e}")
        raise

if __name__ == "__main__":
    main()