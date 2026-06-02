"""
Visualization Module
Creates comprehensive visualizations for anomaly detection analysis
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from utils import get_logger
from config import PLOT_DPI, PLOT_FIGSIZE, PLOT_STYLE

logger = get_logger(__name__)

class Visualizer:
    """Create visualizations for anomaly detection"""
    
    def __init__(self, X_test, y_test, predictions, anomaly_scores):
        """
        Initialize visualizer
        
        Args:
            X_test: Test features
            y_test: True labels
            predictions: Model predictions
            anomaly_scores: Anomaly scores
        """
        self.X_test = X_test
        self.y_test = y_test
        self.predictions = predictions
        self.anomaly_scores = anomaly_scores
        self.logger = get_logger(__name__)
        
        # Set style
        try:
            sns.set_style(PLOT_STYLE)
        except:
            sns.set_style("darkgrid")
    
    def plot_anomaly_score_distribution(self, save_path=None):
        """
        Plot distribution of anomaly scores
        
        Args:
            save_path: Path to save figure
        
        Returns:
            Figure object
        """
        fig, ax = plt.subplots(figsize=PLOT_FIGSIZE)
        
        # Plot histogram
        ax.hist(self.anomaly_scores, bins=50, color='skyblue', edgecolor='black', alpha=0.7)
        ax.axvline(self.anomaly_scores.mean(), color='red', linestyle='--', linewidth=2, label='Mean')
        ax.axvline(np.median(self.anomaly_scores), color='green', linestyle='--', linewidth=2, label='Median')
        
        ax.set_xlabel('Anomaly Score', fontsize=11, fontweight='bold')
        ax.set_ylabel('Frequency', fontsize=11, fontweight='bold')
        ax.set_title('Distribution of Anomaly Scores', fontsize=13, fontweight='bold')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=PLOT_DPI, bbox_inches='tight')
            self.logger.info(f"Anomaly score distribution plot saved to {save_path}")
        
        return fig
    
    def plot_normal_vs_anomaly(self, save_path=None):
        """
        Plot comparison of normal vs anomalous traffic anomaly scores
        
        Args:
            save_path: Path to save figure
        
        Returns:
            Figure object
        """
        fig, ax = plt.subplots(figsize=PLOT_FIGSIZE)
        
        normal_scores = self.anomaly_scores[self.y_test == 0]
        anomaly_scores = self.anomaly_scores[self.y_test == 1]
        
        ax.hist(normal_scores, bins=50, alpha=0.6, label=f'Normal (n={len(normal_scores)})', color='green')
        ax.hist(anomaly_scores, bins=50, alpha=0.6, label=f'Anomaly (n={len(anomaly_scores)})', color='red')
        
        ax.set_xlabel('Anomaly Score', fontsize=11, fontweight='bold')
        ax.set_ylabel('Frequency', fontsize=11, fontweight='bold')
        ax.set_title('Anomaly Scores: Normal vs Anomalous Traffic', fontsize=13, fontweight='bold')
        ax.legend(fontsize=10)
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=PLOT_DPI, bbox_inches='tight')
            self.logger.info(f"Normal vs anomaly plot saved to {save_path}")
        
        return fig
    
    def plot_confusion_matrix(self, cm, save_path=None):
        """
        Plot confusion matrix heatmap
        
        Args:
            cm: Confusion matrix
            save_path: Path to save figure
        
        Returns:
            Figure object
        """
        fig, ax = plt.subplots(figsize=(8, 6))
        
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', cbar=True, ax=ax,
                    xticklabels=['Normal', 'Anomaly'],
                    yticklabels=['Normal', 'Anomaly'])
        
        ax.set_ylabel('True Label', fontsize=11, fontweight='bold')
        ax.set_xlabel('Predicted Label', fontsize=11, fontweight='bold')
        ax.set_title('Confusion Matrix', fontsize=13, fontweight='bold')
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=PLOT_DPI, bbox_inches='tight')
            self.logger.info(f"Confusion matrix plot saved to {save_path}")
        
        return fig
    
    def plot_roc_curve_data(self, save_path=None):
        """
        Plot ROC-like curve showing precision-recall tradeoff
        
        Args:
            save_path: Path to save figure
        
        Returns:
            Figure object
        """
        from sklearn.metrics import precision_recall_curve
        
        precision, recall, thresholds = precision_recall_curve(self.y_test, self.anomaly_scores)
        
        fig, ax = plt.subplots(figsize=PLOT_FIGSIZE)
        
        ax.plot(recall, precision, color='blue', lw=2, marker='o', markersize=4)
        ax.fill_between(recall, precision, alpha=0.2)
        
        ax.set_xlabel('Recall', fontsize=11, fontweight='bold')
        ax.set_ylabel('Precision', fontsize=11, fontweight='bold')
        ax.set_title('Precision-Recall Curve', fontsize=13, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.set_xlim([0, 1])
        ax.set_ylim([0, 1])
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=PLOT_DPI, bbox_inches='tight')
            self.logger.info(f"Precision-recall curve saved to {save_path}")
        
        return fig
    
    def plot_feature_distributions(self, top_n_features=5, save_path=None):
        """
        Plot distributions of top features
        
        Args:
            top_n_features: Number of top features to plot
            save_path: Path to save figure
        
        Returns:
            Figure object
        """
        # Select top features (by variance)
        feature_vars = self.X_test.var().nlargest(top_n_features)
        top_features = feature_vars.index.tolist()
        
        fig, axes = plt.subplots(top_n_features, 1, figsize=(12, 3*top_n_features))
        
        if top_n_features == 1:
            axes = [axes]
        
        for idx, (ax, feature) in enumerate(zip(axes, top_features)):
            normal_vals = self.X_test.loc[self.y_test == 0, feature]
            anomaly_vals = self.X_test.loc[self.y_test == 1, feature]
            
            ax.hist(normal_vals, bins=30, alpha=0.6, label='Normal', color='green')
            ax.hist(anomaly_vals, bins=30, alpha=0.6, label='Anomaly', color='red')
            
            ax.set_xlabel('Value', fontsize=10)
            ax.set_ylabel('Frequency', fontsize=10)
            ax.set_title(f'Distribution of {feature}', fontsize=11, fontweight='bold')
            ax.legend()
            ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=PLOT_DPI, bbox_inches='tight')
            self.logger.info(f"Feature distributions plot saved to {save_path}")
        
        return fig
    
    def plot_prediction_comparison(self, save_path=None):
        """
        Plot comparison of predictions vs true labels
        
        Args:
            save_path: Path to save figure
        
        Returns:
            Figure object
        """
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
        
        # True label distribution
        true_counts = pd.Series(self.y_test).value_counts()
        ax1.bar(['Normal', 'Anomaly'], [true_counts.get(0, 0), true_counts.get(1, 0)], color=['green', 'red'], alpha=0.7)
        ax1.set_ylabel('Count', fontsize=11, fontweight='bold')
        ax1.set_title('True Label Distribution', fontsize=12, fontweight='bold')
        ax1.grid(True, alpha=0.3, axis='y')
        
        # Prediction distribution
        pred_counts = pd.Series(self.predictions).value_counts()
        ax2.bar(['Normal', 'Anomaly'], [pred_counts.get(0, 0), pred_counts.get(1, 0)], color=['green', 'red'], alpha=0.7)
        ax2.set_ylabel('Count', fontsize=11, fontweight='bold')
        ax2.set_title('Predicted Label Distribution', fontsize=12, fontweight='bold')
        ax2.grid(True, alpha=0.3, axis='y')
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=PLOT_DPI, bbox_inches='tight')
            self.logger.info(f"Prediction comparison plot saved to {save_path}")
        
        return fig
    
    def create_comprehensive_report(self, output_dir='results/'):
        """
        Create all visualizations and save to files
        
        Args:
            output_dir: Directory to save plots
        
        Returns:
            Dictionary with all plot paths
        """
        import os
        os.makedirs(output_dir, exist_ok=True)
        
        plots = {}
        
        print("\n📊 Creating visualizations...")
        
        print("   Creating anomaly score distribution...")
        plots['anomaly_distribution'] = f"{output_dir}01_anomaly_score_distribution.png"
        self.plot_anomaly_score_distribution(plots['anomaly_distribution'])
        
        print("   Creating normal vs anomaly comparison...")
        plots['normal_vs_anomaly'] = f"{output_dir}02_normal_vs_anomaly.png"
        self.plot_normal_vs_anomaly(plots['normal_vs_anomaly'])
        
        print("   Creating prediction comparison...")
        plots['prediction_comparison'] = f"{output_dir}03_prediction_comparison.png"
        self.plot_prediction_comparison(plots['prediction_comparison'])
        
        print("   Creating feature distributions...")
        plots['feature_distributions'] = f"{output_dir}04_feature_distributions.png"
        self.plot_feature_distributions(plots['feature_distributions'])
        
        print("   Creating precision-recall curve...")
        plots['pr_curve'] = f"{output_dir}05_precision_recall_curve.png"
        self.plot_roc_curve_data(plots['pr_curve'])
        
        print("✓ All visualizations created!")
        
        return plots

if __name__ == "__main__":
    print("This module creates visualizations for anomaly detection")
    print("Import and use with model predictions from model.py")
