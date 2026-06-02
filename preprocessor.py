"""
Data Preprocessing Module
Handles data cleaning, encoding, and normalization
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder
from utils import get_logger
from config import SCALER_TYPE

logger = get_logger(__name__)

class Preprocessor:
    """Data preprocessing and cleaning"""
    
    def __init__(self, data):
        self.data = data.copy()
        self.scaler = None
        self.label_encoder = None
        self.feature_cols = None
        self.label_col = None
        self.logger = get_logger(__name__)
    
    def identify_columns(self):
        """Identify feature and label columns"""
        # Find label column
        for col in self.data.columns:
            if 'label' in col.lower() or 'class' in col.lower():
                self.label_col = col
                break
        
        # Get numerical features (excluding label)
        numerical_cols = self.data.select_dtypes(include=['int64', 'float64']).columns.tolist()
        self.feature_cols = [col for col in numerical_cols if col != self.label_col]
        
        # If no numeric columns found, try to convert object columns
        if not self.feature_cols:
            self.logger.warning("No numeric columns found, attempting conversion")
            for col in self.data.columns:
                if col != self.label_col:
                    try:
                        self.data[col] = pd.to_numeric(self.data[col], errors='coerce')
                        if self.data[col].notna().sum() > 0:
                            self.feature_cols.append(col)
                    except:
                        pass
        
        self.logger.info(f"Identified {len(self.feature_cols)} feature columns")
        self.logger.info(f"Label column: {self.label_col}")
        
        return self.feature_cols, self.label_col
    
    def drop_null_rows(self):
        """Drop rows with null values"""
        initial_rows = len(self.data)
        self.data = self.data.dropna()
        dropped = initial_rows - len(self.data)
        self.logger.info(f"Dropped {dropped} rows with null values ({dropped/initial_rows*100:.2f}%)")
        return self.data
    
    def drop_duplicates(self):
        """Drop duplicate rows"""
        initial_rows = len(self.data)
        self.data = self.data.drop_duplicates()
        dropped = initial_rows - len(self.data)
        self.logger.info(f"Dropped {dropped} duplicate rows ({dropped/initial_rows*100:.2f}%)")
        return self.data
    
    def handle_infinite_values(self):
        """Replace infinite values with NaN, then handle"""
        self.data = self.data.replace([np.inf, -np.inf], np.nan)
        self.data = self.data.fillna(self.data.mean())
        self.logger.info("Handled infinite values")
        return self.data
    
    def encode_labels(self):
        """
        Encode label column to binary classes (0=Normal, 1=Anomaly)
        Assumes 'Benign' or 'BENIGN' = Normal, others = Anomaly
        """
        if self.label_col is None:
            self.identify_columns()
        
        # Create binary encoding: Normal=0, Anomaly=1
        normal_labels = {'Benign', 'BENIGN', 'Normal', 'NORMAL', 'benign', 'normal'}
        self.data[self.label_col + '_encoded'] = self.data[self.label_col].apply(
            lambda x: 0 if x in normal_labels else 1
        )
        
        # Count distribution
        class_dist = self.data[self.label_col + '_encoded'].value_counts()
        self.logger.info(f"Label encoding: Normal={class_dist.get(0, 0)}, Anomaly={class_dist.get(1, 0)}")
        
        return self.data
    
    def normalize_features(self):
        """
        Normalize all numerical features using StandardScaler
        StandardScaler: (x - mean) / std
        """
        if self.feature_cols is None:
            self.identify_columns()
        
        # Filter to ONLY numeric columns, exclude any label columns
        numeric_cols = []
        for col in self.feature_cols:
            try:
                if self.data[col].dtype in ['int64', 'float64', 'int32', 'float32']:
                    numeric_cols.append(col)
            except:
                pass
        
        # Double-check - only keep columns that are truly numeric
        numeric_cols = [col for col in self.data.columns 
                       if col not in [self.label_col, self.label_col + '_encoded']
                       and 'label' not in col.lower() 
                       and 'class' not in col.lower()
                       and self.data[col].dtype in ['int64', 'float64', 'int32', 'float32']]
        
        if numeric_cols:
            self.logger.info(f"Normalizing {len(numeric_cols)} numeric columns")
            self.scaler = StandardScaler()
            self.data[numeric_cols] = self.scaler.fit_transform(self.data[numeric_cols])
            self.logger.info(f"Normalized {len(numeric_cols)} numeric features using StandardScaler")
        else:
            self.logger.warning("No numeric columns found to normalize")
        
        return self.data
    
    def preprocess(self):
        """
        Execute full preprocessing pipeline
        
        Steps:
        1. Identify columns
        2. Drop null rows
        3. Drop duplicates
        4. Handle infinite values
        5. Encode labels
        6. Normalize features
        """
        print("\n" + "="*80)
        print("PREPROCESSING PIPELINE")
        print("="*80)
        
        print("\n[1/6] Identifying columns...")
        self.identify_columns()
        
        print("[2/6] Dropping null rows...")
        self.drop_null_rows()
        
        print("[3/6] Dropping duplicates...")
        self.drop_duplicates()
        
        print("[4/6] Handling infinite values...")
        self.handle_infinite_values()
        
        print("[5/6] Encoding labels...")
        self.encode_labels()
        
        print("[6/6] Normalizing features...")
        try:
            self.normalize_features()
        except Exception as e:
            self.logger.warning(f"Normalization issue: {str(e)}")
            # Try to fix it by only using truly numeric columns
            numeric_only = self.data.select_dtypes(include=['int64', 'float64']).columns.tolist()
            numeric_only = [col for col in numeric_only if 'label' not in col.lower() and 'class' not in col.lower()]
            if numeric_only:
                self.scaler = StandardScaler()
                self.data[numeric_only] = self.scaler.fit_transform(self.data[numeric_only])
                self.feature_cols = numeric_only
                self.logger.info(f"Normalized {len(numeric_only)} numeric features after fix")
        
        print("\n✓ Preprocessing complete!")
        print(f"  Final shape: {self.data.shape}")
        print("="*80)
        
        return self.data
    
    def get_processed_data(self):
        """Get the preprocessed dataset"""
        return self.data
    
    def get_features_and_labels(self):
        """Get features and labels separately"""
        X = self.data[self.feature_cols]
        y = self.data[self.label_col + '_encoded']
        return X, y

if __name__ == "__main__":
    # Example usage (requires data_loader.py)
    from data_loader import DataLoader
    
    loader = DataLoader()
    data = loader.load_dataset()
    
    preprocessor = Preprocessor(data)
    processed_data = preprocessor.preprocess()
    X, y = preprocessor.get_features_and_labels()
    
    print(f"\nFinal Features shape: {X.shape}")
    print(f"Final Labels shape: {y.shape}")
