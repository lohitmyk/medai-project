"""
Dataset Utilities for Brain Tumor Detection
Helper functions for dataset preparation and management
"""

import os
import shutil
import numpy as np
from PIL import Image
import matplotlib.pyplot as plt
import seaborn as sns
from collections import Counter
import json

class DatasetManager:
    def __init__(self, dataset_path):
        """
        Initialize dataset manager
        
        Args:
            dataset_path: Path to the dataset directory
        """
        self.dataset_path = dataset_path
        self.class_names = []
        self.dataset_info = {}
    
    def analyze_dataset(self):
        """
        Analyze the dataset structure and provide statistics
        
        Returns:
            Dictionary with dataset analysis
        """
        if not os.path.exists(self.dataset_path):
            return {'error': f'Dataset path {self.dataset_path} does not exist'}
        
        # Get class directories
        self.class_names = sorted([d for d in os.listdir(self.dataset_path) 
                                 if os.path.isdir(os.path.join(self.dataset_path, d))])
        
        analysis = {
            'dataset_path': self.dataset_path,
            'num_classes': len(self.class_names),
            'class_names': self.class_names,
            'class_distribution': {},
            'total_images': 0,
            'image_formats': Counter(),
            'image_sizes': [],
            'recommendations': []
        }
        
        # Analyze each class
        for class_name in self.class_names:
            class_path = os.path.join(self.dataset_path, class_name)
            
            # Count images in this class
            image_files = [f for f in os.listdir(class_path) 
                          if f.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.tiff'))]
            
            analysis['class_distribution'][class_name] = len(image_files)
            analysis['total_images'] += len(image_files)
            
            # Analyze image formats and sizes (sample)
            for i, img_file in enumerate(image_files[:10]):  # Sample first 10 images
                img_path = os.path.join(class_path, img_file)
                try:
                    with Image.open(img_path) as img:
                        analysis['image_formats'][img.format] += 1
                        analysis['image_sizes'].append(img.size)
                except Exception as e:
                    print(f"Error analyzing {img_path}: {e}")
        
        # Generate recommendations
        analysis['recommendations'] = self._generate_recommendations(analysis)
        
        return analysis
    
    def _generate_recommendations(self, analysis):
        """
        Generate recommendations based on dataset analysis
        """
        recommendations = []
        
        # Check class balance
        class_counts = list(analysis['class_distribution'].values())
        if len(class_counts) > 1:
            min_count = min(class_counts)
            max_count = max(class_counts)
            imbalance_ratio = max_count / min_count if min_count > 0 else float('inf')
            
            if imbalance_ratio > 3:
                recommendations.append(
                    f"Dataset is imbalanced (ratio: {imbalance_ratio:.1f}). "
                    "Consider data augmentation or class weighting."
                )
        
        # Check total dataset size
        if analysis['total_images'] < 1000:
            recommendations.append(
                "Small dataset detected. Consider data augmentation to improve model performance."
            )
        elif analysis['total_images'] > 10000:
            recommendations.append(
                "Large dataset detected. Training may take significant time. Consider using GPU acceleration."
            )
        
        # Check image sizes
        if analysis['image_sizes']:
            unique_sizes = set(analysis['image_sizes'])
            if len(unique_sizes) > 1:
                recommendations.append(
                    "Images have different sizes. They will be resized to 224x224 during preprocessing."
                )
        
        return recommendations
    
    def visualize_dataset(self, save_path="dataset_analysis.png"):
        """
        Create visualizations of the dataset
        """
        analysis = self.analyze_dataset()
        
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        
        # Class distribution bar plot
        classes = list(analysis['class_distribution'].keys())
        counts = list(analysis['class_distribution'].values())
        
        axes[0, 0].bar(classes, counts, color='skyblue')
        axes[0, 0].set_title('Class Distribution')
        axes[0, 0].set_xlabel('Class')
        axes[0, 0].set_ylabel('Number of Images')
        axes[0, 0].tick_params(axis='x', rotation=45)
        
        # Class distribution pie chart
        axes[0, 1].pie(counts, labels=classes, autopct='%1.1f%%', startangle=90)
        axes[0, 1].set_title('Class Distribution (Percentage)')
        
        # Image format distribution
        if analysis['image_formats']:
            formats = list(analysis['image_formats'].keys())
            format_counts = list(analysis['image_formats'].values())
            
            axes[1, 0].bar(formats, format_counts, color='lightgreen')
            axes[1, 0].set_title('Image Format Distribution')
            axes[1, 0].set_xlabel('Format')
            axes[1, 0].set_ylabel('Count')
        
        # Dataset summary text
        summary_text = f"""
        Dataset Summary:
        
        Total Images: {analysis['total_images']}
        Number of Classes: {analysis['num_classes']}
        Classes: {', '.join(classes)}
        
        Recommendations:
        {chr(10).join(['• ' + rec for rec in analysis['recommendations']])}
        """
        
        axes[1, 1].text(0.1, 0.5, summary_text, transform=axes[1, 1].transAxes,
                        fontsize=10, verticalalignment='center',
                        bbox=dict(boxstyle="round,pad=0.3", facecolor="lightgray"))
        axes[1, 1].set_xlim(0, 1)
        axes[1, 1].set_ylim(0, 1)
        axes[1, 1].axis('off')
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"Dataset visualization saved to {save_path}")
        return analysis
    
    def prepare_dataset_structure(self, source_path, target_path):
        """
        Prepare dataset in the required structure
        
        Expected structure:
        target_path/
        ├── glioma/
        ├── meningioma/
        ├── astrocytoma/
        ├── pituitary/
        └── normal/
        """
        os.makedirs(target_path, exist_ok=True)
        
        # Create class directories
        class_dirs = ['glioma', 'meningioma', 'astrocytoma', 'pituitary', 'normal']
        
        for class_dir in class_dirs:
            os.makedirs(os.path.join(target_path, class_dir), exist_ok=True)
        
        print(f"Dataset structure created at {target_path}")
        print("Please organize your images into the appropriate class folders:")
        for class_dir in class_dirs:
            print(f"  - {os.path.join(target_path, class_dir)}")
    
    def validate_dataset(self):
        """
        Validate dataset for training
        
        Returns:
            Dictionary with validation results
        """
        validation = {
            'is_valid': True,
            'errors': [],
            'warnings': [],
            'summary': {}
        }
        
        # Check if dataset path exists
        if not os.path.exists(self.dataset_path):
            validation['is_valid'] = False
            validation['errors'].append(f"Dataset path does not exist: {self.dataset_path}")
            return validation
        
        # Analyze dataset
        analysis = self.analyze_dataset()
        validation['summary'] = analysis
        
        # Check minimum requirements
        if analysis['total_images'] < 100:
            validation['warnings'].append(
                f"Very small dataset ({analysis['total_images']} images). "
                "Consider collecting more data for better performance."
            )
        
        if analysis['num_classes'] < 2:
            validation['is_valid'] = False
            validation['errors'].append("Need at least 2 classes for classification.")
        
        # Check class distribution
        class_counts = list(analysis['class_distribution'].values())
        if any(count < 10 for count in class_counts):
            validation['warnings'].append(
                "Some classes have very few images (<10). Consider data augmentation."
            )
        
        return validation

def create_sample_dataset_info():
    """
    Create sample dataset information for users
    """
    sample_info = {
        "dataset_structure": {
            "description": "Organize your brain tumor dataset in the following structure:",
            "structure": {
                "dataset/": {
                    "glioma/": "Images of glioma tumors",
                    "meningioma/": "Images of meningioma tumors", 
                    "astrocytoma/": "Images of astrocytoma tumors",
                    "pituitary/": "Images of pituitary tumors",
                    "normal/": "Images of normal brain scans"
                }
            }
        },
        "image_requirements": {
            "formats": ["JPEG", "PNG", "BMP", "TIFF"],
            "recommended_size": "At least 224x224 pixels",
            "color_mode": "RGB or Grayscale (will be converted to RGB)",
            "file_naming": "Any valid filename"
        },
        "dataset_recommendations": {
            "minimum_images_per_class": 50,
            "recommended_images_per_class": 200,
            "total_minimum": 250,
            "total_recommended": 1000,
            "balance": "Try to have similar number of images in each class"
        },
        "data_sources": [
            "Medical imaging databases",
            "Hospital PACS systems", 
            "Public datasets (with proper licensing)",
            "Research collaborations"
        ]
    }
    
    with open('dataset_requirements.json', 'w') as f:
        json.dump(sample_info, f, indent=2)
    
    print("Dataset requirements saved to 'dataset_requirements.json'")
    return sample_info

if __name__ == "__main__":
    # Create sample dataset info
    create_sample_dataset_info()
    
    # Example usage
    dataset_path = "dataset/"
    if os.path.exists(dataset_path):
        manager = DatasetManager(dataset_path)
        analysis = manager.visualize_dataset()
        validation = manager.validate_dataset()
        
        print("\nDataset Analysis:")
        print(f"Total images: {analysis['total_images']}")
        print(f"Classes: {analysis['class_names']}")
        print(f"Class distribution: {analysis['class_distribution']}")
        
        print(f"\nDataset validation: {'PASSED' if validation['is_valid'] else 'FAILED'}")
        if validation['errors']:
            print("Errors:", validation['errors'])
        if validation['warnings']:
            print("Warnings:", validation['warnings'])
    else:
        print(f"Dataset path '{dataset_path}' not found.")
        print("Please create the dataset directory and organize your images.")