"""
SHAP Explainability Module
Provides model interpretability using SHAP (SHapley Additive exPlanations)
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import shap
from utils import get_logger
from config import SHAP_N_SAMPLES, SHAP_MAX_DISPLAY

logger = get_logger(__name__)

class SHAPExplainer:
    """SHAP-based model explainability"""
    
    def __init__(self, model, X_train, X_test, feature_names=None):
        """
        Initialize SHAP explainer
        
        Args:
            model: Trained IsolationForest model
            X_train: Training features (for background)
            X_test: Test features
            feature_names: List of feature names
        """
        self.model = model
        self.X_train = X_train
        self.X_test = X_test
        self.feature_names = feature_names or X_test.columns.tolist()
        self.explainer = None
        self.shap_values = None
        self.logger = get_logger(__name__)
    
    def create_explainer(self):
        """
        Create SHAP TreeExplainer
        
        Note: IsolationForest is an ensemble method that SHAP can interpret
        """
        try:
            self.logger.info("Creating SHAP explainer for IsolationForest...")
            
            # Use a sample of training data as background
            background = shap.sample(self.X_train, SHAP_N_SAMPLES)
            
            # Create TreeExplainer
            self.explainer = shap.TreeExplainer(
                self.model,
                data=background,
                feature_perturbation="interventional"
            )
            
            self.logger.info("SHAP explainer created successfully")
            return self.explainer
        
        except Exception as e:
            self.logger.error(f"Error creating SHAP explainer: {str(e)}")
            raise
    
    def compute_shap_values(self):
        """
        Compute SHAP values for test samples
        
        Returns:
            SHAP values
        """
        if self.explainer is None:
            self.create_explainer()
        
        try:
            self.logger.info(f"Computing SHAP values for {len(self.X_test)} samples...")
            self.shap_values = self.explainer.shap_values(self.X_test)
            self.logger.info("SHAP values computed successfully")
            return self.shap_values
        
        except Exception as e:
            self.logger.error(f"Error computing SHAP values: {str(e)}")
            raise
    
    def get_top_features(self, sample_idx, n=3):
        """
        Get top N features contributing to prediction for a specific sample
        
        Args:
            sample_idx: Index of sample
            n: Number of top features
        
        Returns:
            DataFrame with top features and their SHAP values
        """
        if self.shap_values is None:
            self.compute_shap_values()
        
        # Get SHAP values for this sample
        sample_shap = self.shap_values[sample_idx]
        
        # Get absolute SHAP values and sort
        feature_importance = pd.DataFrame({
            'feature': self.feature_names,
            'shap_value': sample_shap,
            'abs_shap_value': np.abs(sample_shap)
        }).sort_values('abs_shap_value', ascending=False)
        
        return feature_importance.head(n)
    
    def plot_summary(self, plot_type='bar', max_display=SHAP_MAX_DISPLAY, save_path=None):
        """
        Create SHAP summary plot
        
        Args:
            plot_type: 'bar' (default) or 'violin'
            max_display: Maximum features to display
            save_path: Path to save figure
        
        Returns:
            Figure object
        """
        if self.shap_values is None:
            self.compute_shap_values()
        
        try:
            plt.figure(figsize=(12, 8))
            
            if plot_type == 'bar':
                shap.summary_plot(
                    self.shap_values,
                    self.X_test,
                    feature_names=self.feature_names,
                    plot_type='bar',
                    max_display=max_display,
                    show=False
                )
                title = "SHAP Summary Plot (Bar) - Mean Absolute SHAP Values"
            else:
                shap.summary_plot(
                    self.shap_values,
                    self.X_test,
                    feature_names=self.feature_names,
                    plot_type='violin',
                    max_display=max_display,
                    show=False
                )
                title = "SHAP Summary Plot (Violin) - Feature Impact Distribution"
            
            plt.title(title, fontsize=14, fontweight='bold')
            plt.tight_layout()
            
            if save_path:
                plt.savefig(save_path, dpi=100, bbox_inches='tight')
                self.logger.info(f"Plot saved to {save_path}")
            
            return plt.gcf()
        
        except Exception as e:
            self.logger.error(f"Error creating summary plot: {str(e)}")
            raise
    
    def plot_force(self, sample_idx, save_path=None):
        """
        Create SHAP force plot for a specific sample
        
        Args:
            sample_idx: Index of sample
            save_path: Path to save figure
        
        Returns:
            Force plot figure
        """
        if self.shap_values is None:
            self.compute_shap_values()
        
        try:
            # Create force plot
            force_plot = shap.force_plot(
                self.explainer.expected_value,
                self.shap_values[sample_idx],
                self.X_test.iloc[sample_idx],
                feature_names=self.feature_names,
                matplotlib=True,
                show=False
            )
            
            plt.title(f"SHAP Force Plot - Sample {sample_idx}", fontsize=12, fontweight='bold')
            
            if save_path:
                plt.savefig(save_path, dpi=100, bbox_inches='tight')
                self.logger.info(f"Force plot saved to {save_path}")
            
            return force_plot
        
        except Exception as e:
            self.logger.error(f"Error creating force plot: {str(e)}")
            raise
    
    def plot_dependence(self, feature_idx, save_path=None):
        """
        Create SHAP dependence plot for a feature
        
        Args:
            feature_idx: Index or name of feature
            save_path: Path to save figure
        
        Returns:
            Dependence plot figure
        """
        if self.shap_values is None:
            self.compute_shap_values()
        
        try:
            plt.figure(figsize=(10, 6))
            
            shap.dependence_plot(
                feature_idx,
                self.shap_values,
                self.X_test,
                feature_names=self.feature_names,
                show=False
            )
            
            if save_path:
                plt.savefig(save_path, dpi=100, bbox_inches='tight')
                self.logger.info(f"Dependence plot saved to {save_path}")
            
            return plt.gcf()
        
        except Exception as e:
            self.logger.error(f"Error creating dependence plot: {str(e)}")
            raise
    
    def get_feature_importance_ranking(self, top_n=10):
        """
        Get overall feature importance ranking across all samples
        
        Args:
            top_n: Number of top features to return
        
        Returns:
            DataFrame with feature importance ranking
        """
        if self.shap_values is None:
            self.compute_shap_values()
        
        # Calculate mean absolute SHAP values
        mean_abs_shap = np.abs(self.shap_values).mean(axis=0)
        
        importance_df = pd.DataFrame({
            'feature': self.feature_names,
            'mean_abs_shap': mean_abs_shap
        }).sort_values('mean_abs_shap', ascending=False)
        
        return importance_df.head(top_n)
    
    def print_explainability_report(self, anomaly_indices=None, top_n_features=3):
        """
        Print comprehensive explainability report
        
        Args:
            anomaly_indices: Indices of anomalies (None = use top anomalies)
            top_n_features: Number of top features per anomaly
        """
        if self.shap_values is None:
            self.compute_shap_values()
        
        print("\n" + "="*80)
        print("SHAP EXPLAINABILITY REPORT")
        print("="*80)
        
        # Feature Importance Ranking
        print("\n🎯 TOP 10 MOST IMPORTANT FEATURES (Overall)")
        importance = self.get_feature_importance_ranking(top_n=10)
        for idx, (_, row) in enumerate(importance.iterrows(), 1):
            print(f"   {idx:2d}. {row['feature']:30s} (mean |SHAP| = {row['mean_abs_shap']:.4f})")
        
        # Top anomalies explanation
        if anomaly_indices is None:
            # Get top 5 samples with highest absolute SHAP value sums
            anomaly_scores = np.abs(self.shap_values).sum(axis=1)
            anomaly_indices = np.argsort(anomaly_scores)[-5:]
        
        print(f"\n🔍 TOP CONTRIBUTING FEATURES FOR ANOMALIES")
        for idx, sample_idx in enumerate(anomaly_indices[:5], 1):
            top_features = self.get_top_features(sample_idx, n=top_n_features)
            print(f"\n   Anomaly {idx} (Sample {sample_idx}):")
            for _, feature in top_features.iterrows():
                print(f"      • {feature['feature']:30s}: {feature['shap_value']:+.4f}")
        
        print("\n" + "="*80)

if __name__ == "__main__":
    print("This module provides SHAP-based explainability")
    print("Import and use with trained model from model.py")
