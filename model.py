"""
Model Training and Evaluation Module
Implements IsolationForest and Z-score baseline
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.metrics import confusion_matrix, precision_score, recall_score, f1_score, classification_report
from sklearn.model_selection import train_test_split
from utils import get_logger, save_model
from config import MODEL_CONTAMINATION, MODEL_RANDOM_STATE, MODEL_N_ESTIMATORS, TEST_SIZE

logger = get_logger(__name__)

class AnomalyDetector:
    """Train and evaluate anomaly detection models"""
    
    def __init__(self, X, y):
        """
        Initialize with features and labels
        
        Args:
            X: Feature matrix (pandas DataFrame)
            y: Label vector (pandas Series)
        """
        self.X = X
        self.y = y
        self.X_train = None
        self.X_test = None
        self.y_train = None
        self.y_test = None
        self.model = None
        self.z_score_baseline = None
        self.anomaly_scores = None
        self.predictions = None
        self.logger = get_logger(__name__)
    
    def split_data(self, test_size=TEST_SIZE, random_state=MODEL_RANDOM_STATE):
        """Split data into train/test sets"""
        self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
            self.X, self.y, test_size=test_size, random_state=random_state, stratify=self.y
        )
        self.logger.info(
            f"Data split: Train={len(self.X_train)}, Test={len(self.X_test)}"
        )
        return self.X_train, self.X_test, self.y_train, self.y_test
    
    def train_isolation_forest(self, contamination=MODEL_CONTAMINATION):
        """
        Train IsolationForest model
        
        Args:
            contamination: Expected proportion of anomalies (0.0-1.0)
        
        Returns:
            Trained IsolationForest model
        """
        self.logger.info(f"Training IsolationForest (contamination={contamination})...")
        
        self.model = IsolationForest(
            contamination=contamination,
            random_state=MODEL_RANDOM_STATE,
            n_estimators=MODEL_N_ESTIMATORS,
            n_jobs=-1  # Use all cores
        )
        
        self.model.fit(self.X_train)
        self.logger.info("IsolationForest training complete")
        
        return self.model
    
    def predict_anomalies(self):
        """
        Make predictions on test set
        
        Returns:
            predictions: -1 for anomalies, 1 for normal
            anomaly_scores: Raw anomaly scores
        """
        # Get anomaly scores (lower = more anomalous)
        self.anomaly_scores = -self.model.score_samples(self.X_test)
        
        # Get predictions (-1 = anomaly, 1 = normal)
        predictions_raw = self.model.predict(self.X_test)
        self.predictions = predictions_raw
        
        # Convert to binary (1 = anomaly, 0 = normal)
        self.predictions_binary = (predictions_raw == -1).astype(int)
        
        self.logger.info(
            f"Predictions made: {(self.predictions == -1).sum()} anomalies detected"
        )
        
        return self.predictions, self.anomaly_scores
    
    def z_score_baseline(self, threshold=2.0):
        """
        Implement Z-score baseline for comparison
        
        Args:
            threshold: Z-score threshold for anomaly detection
        
        Returns:
            Binary predictions (1=anomaly, 0=normal)
        """
        # Calculate Z-scores for each feature
        z_scores = np.abs((self.X_test - self.X_train.mean()) / (self.X_train.std() + 1e-6))
        
        # Flag samples where any feature exceeds threshold
        self.z_score_baseline = (z_scores.max(axis=1) > threshold).astype(int)
        
        self.logger.info(
            f"Z-score baseline: {self.z_score_baseline.sum()} anomalies detected"
        )
        
        return self.z_score_baseline
    
    def evaluate_model(self):
        """
        Evaluate IsolationForest model performance
        
        Returns:
            Dictionary with evaluation metrics
        """
        # Generate predictions if not already done
        if self.predictions is None:
            self.predict_anomalies()
        
        # Create confusion matrices
        cm_if = confusion_matrix(self.y_test, self.predictions_binary)
        cm_z = confusion_matrix(self.y_test, self.z_score_baseline)
        
        # Calculate metrics for IsolationForest
        metrics_if = {
            'model': 'IsolationForest',
            'precision': precision_score(self.y_test, self.predictions_binary, zero_division=0),
            'recall': recall_score(self.y_test, self.predictions_binary, zero_division=0),
            'f1': f1_score(self.y_test, self.predictions_binary, zero_division=0),
            'confusion_matrix': cm_if
        }
        
        # Calculate metrics for Z-score baseline
        metrics_z = {
            'model': 'Z-Score Baseline',
            'precision': precision_score(self.y_test, self.z_score_baseline, zero_division=0),
            'recall': recall_score(self.y_test, self.z_score_baseline, zero_division=0),
            'f1': f1_score(self.y_test, self.z_score_baseline, zero_division=0),
            'confusion_matrix': cm_z
        }
        
        return metrics_if, metrics_z
    
    def print_evaluation_report(self):
        """Print comprehensive evaluation report"""
        metrics_if, metrics_z = self.evaluate_model()
        
        print("\n" + "="*80)
        print("MODEL EVALUATION REPORT")
        print("="*80)
        
        # IsolationForest Results
        print("\n📊 ISOLATION FOREST")
        print(f"   Precision: {metrics_if['precision']:.4f}")
        print(f"   Recall:    {metrics_if['recall']:.4f}")
        print(f"   F1-Score:  {metrics_if['f1']:.4f}")
        print(f"\n   Confusion Matrix:")
        tn, fp, fn, tp = metrics_if['confusion_matrix'].ravel()
        print(f"   TN={tn:6d} | FP={fp:6d}")
        print(f"   FN={fn:6d} | TP={tp:6d}")
        
        # Z-Score Baseline Results
        print("\n📊 Z-SCORE BASELINE")
        print(f"   Precision: {metrics_z['precision']:.4f}")
        print(f"   Recall:    {metrics_z['recall']:.4f}")
        print(f"   F1-Score:  {metrics_z['f1']:.4f}")
        print(f"\n   Confusion Matrix:")
        tn, fp, fn, tp = metrics_z['confusion_matrix'].ravel()
        print(f"   TN={tn:6d} | FP={fp:6d}")
        print(f"   FN={fn:6d} | TP={tp:6d}")
        
        # Comparison
        print("\n🔍 COMPARISON")
        print(f"   IsolationForest F1: {metrics_if['f1']:.4f}")
        print(f"   Z-Score F1:        {metrics_z['f1']:.4f}")
        print(f"   Improvement:       {(metrics_if['f1'] - metrics_z['f1']):.4f}")
        
        print("\n" + "="*80)
        
        return metrics_if, metrics_z
    
    def save_model_to_disk(self, filename="isolation_forest_model.pkl"):
        """Save trained model to disk"""
        if self.model is None:
            raise ValueError("Model not trained yet")
        save_model(self.model, filename)
        return filename
    
    def get_anomaly_scores(self):
        """Get anomaly scores for test set"""
        return self.anomaly_scores
    
    def get_predictions(self):
        """Get binary predictions for test set"""
        return self.predictions_binary

if __name__ == "__main__":
    # Example usage
    from data_loader import DataLoader
    from preprocessor import Preprocessor
    from feature_engineer import FeatureEngineer
    
    print("Loading data...")
    loader = DataLoader()
    data = loader.load_dataset()
    
    print("Preprocessing...")
    preprocessor = Preprocessor(data)
    preprocessor.preprocess()
    X, y = preprocessor.get_features_and_labels()
    
    print("Feature engineering...")
    engineer = FeatureEngineer(preprocessor.get_processed_data())
    engineer.engineer_features()
    engineered_data = engineer.get_engineered_data()
    
    # Extract features and labels from engineered data
    label_col = preprocessor.label_col + '_encoded'
    feature_cols = [col for col in engineered_data.columns if col != label_col]
    X_engineered = engineered_data[feature_cols]
    y_engineered = engineered_data[label_col]
    
    print("Training model...")
    detector = AnomalyDetector(X_engineered, y_engineered)
    detector.split_data()
    detector.train_isolation_forest()
    detector.predict_anomalies()
    detector.z_score_baseline()
    detector.print_evaluation_report()
