"""
Data Loading and Inspection Module
Handles CICIDS 2017 dataset loading and exploratory analysis
"""

import pandas as pd
import numpy as np
from utils import get_logger, check_dataset_exists, timestamp_now
from config import DATASET_PATH, DATASET_FOLDER, AVAILABLE_DATASETS

logger = get_logger(__name__)

class DataLoader:
    """Load and inspect network intrusion datasets"""
    
    def __init__(self, filepath=DATASET_PATH):
        self.filepath = filepath
        self.data = None
        self.logger = get_logger(__name__)
    
    @staticmethod
    def list_available_datasets():
        """List all available datasets in the dataset folder"""
        import os
        dataset_dir = DATASET_FOLDER
        
        print("\n" + "="*80)
        print("AVAILABLE DATASETS")
        print("="*80)
        
        if os.path.exists(dataset_dir):
            datasets = []
            for filename in os.listdir(dataset_dir):
                if filename.endswith('.csv'):
                    filepath = os.path.join(dataset_dir, filename)
                    size_mb = os.path.getsize(filepath) / (1024 * 1024)
                    datasets.append((filename, size_mb))
                    print(f"  • {filename:50s} ({size_mb:8.2f} MB)")
            
            print(f"\nTotal: {len(datasets)} datasets found")
            return datasets
        else:
            print(f"Dataset folder not found: {dataset_dir}")
            return []
    
    @staticmethod
    def get_dataset_path(dataset_name):
        """Get full path to a specific dataset"""
        import os
        filepath = os.path.join(DATASET_FOLDER, dataset_name)
        if os.path.exists(filepath):
            return filepath
        else:
            raise FileNotFoundError(f"Dataset not found: {filepath}")
    
    def load_dataset(self, nrows=None):
        """
        Load the CICIDS 2017 dataset
        
        Args:
            nrows: Number of rows to load (None = all)
        
        Returns:
            pd.DataFrame: Loaded dataset
        """
        if not check_dataset_exists(self.filepath):
            raise FileNotFoundError(f"Dataset not found: {self.filepath}")
        
        try:
            self.logger.info(f"Loading dataset: {self.filepath}")
            self.data = pd.read_csv(self.filepath, nrows=nrows)
            self.logger.info(f"Dataset loaded successfully")
            return self.data
        except Exception as e:
            self.logger.error(f"Error loading dataset: {str(e)}")
            raise
    
    def inspect_dataset(self):
        """Perform comprehensive dataset inspection"""
        if self.data is None:
            raise ValueError("Dataset not loaded. Call load_dataset() first.")
        
        print("\n" + "="*80)
        print("DATASET INSPECTION REPORT")
        print("="*80)
        
        # Basic Info
        print(f"\n📊 DATASET SHAPE: {self.data.shape}")
        print(f"   Rows: {self.data.shape[0]}")
        print(f"   Columns: {self.data.shape[1]}")
        
        # Data Types
        print(f"\n📋 DATA TYPES:")
        print(self.data.dtypes.value_counts())
        
        # Null Values
        print(f"\n❌ NULL VALUES:")
        null_counts = self.data.isnull().sum()
        if null_counts.sum() == 0:
            print("   No null values found!")
        else:
            print(null_counts[null_counts > 0])
        
        # Class Distribution
        print(f"\n🎯 CLASS DISTRIBUTION (Label column):")
        if 'Label' in self.data.columns:
            label_counts = self.data['Label'].value_counts()
            print(label_counts)
            print(f"\n   Class Distribution (%):")
            print((label_counts / len(self.data) * 100).round(2))
        else:
            # Try alternative label column names
            label_cols = [col for col in self.data.columns if 'label' in col.lower()]
            if label_cols:
                print(f"   Found label column: {label_cols[0]}")
                print(self.data[label_cols[0]].value_counts())
        
        # Statistical Summary
        print(f"\n📈 NUMERICAL FEATURES SUMMARY:")
        print(self.data.describe().T[['count', 'mean', 'std', 'min', 'max']])
        
        # Duplicate Rows
        print(f"\n🔄 DUPLICATE ROWS: {self.data.duplicated().sum()}")
        
        # First Few Rows
        print(f"\n👀 FIRST 5 ROWS:")
        print(self.data.head())
        
        # Column Names
        print(f"\n📝 ALL COLUMNS ({len(self.data.columns)}):")
        for i, col in enumerate(self.data.columns, 1):
            print(f"   {i:2d}. {col}")
        
        print("\n" + "="*80)
        
        return {
            'shape': self.data.shape,
            'null_counts': self.data.isnull().sum().sum(),
            'duplicates': self.data.duplicated().sum(),
            'data_types': self.data.dtypes.to_dict(),
            'timestamp': timestamp_now()
        }
    
    def get_feature_columns(self):
        """Get list of numerical feature columns (excluding Label/Class)"""
        exclude_cols = {'Label', 'label', ' Label', 'Class', 'class'}
        numerical_cols = self.data.select_dtypes(include=['int64', 'float64']).columns.tolist()
        return [col for col in numerical_cols if col not in exclude_cols]
    
    def get_label_column(self):
        """Get the label/class column name"""
        for col in self.data.columns:
            if 'label' in col.lower() or 'class' in col.lower():
                return col
        return None
    
    def get_unique_classes(self):
        """Get unique class labels"""
        label_col = self.get_label_column()
        if label_col:
            return self.data[label_col].unique()
        return None

if __name__ == "__main__":
    # Example usage
    
    # List available datasets
    DataLoader.list_available_datasets()
    
    # Load default dataset (Friday DDoS)
    loader = DataLoader()
    data = loader.load_dataset()
    loader.inspect_dataset()
    
    # To load a different dataset:
    # loader = DataLoader(filepath=DataLoader.get_dataset_path("Monday-WorkingHours.pcap_ISCX.csv"))
    # data = loader.load_dataset()
    # loader.inspect_dataset()
