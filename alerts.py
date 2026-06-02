"""
Alert Generation Module
Generates structured alerts for anomalies with explanations
"""

import pandas as pd
import json
from datetime import datetime
from utils import get_logger, save_json, timestamp_now
from config import ALERT_THRESHOLD_ANOMALY_SCORE

logger = get_logger(__name__)

class AlertGenerator:
    """Generate and manage structured alerts"""
    
    def __init__(self, X_test, y_test, predictions, anomaly_scores):
        """
        Initialize alert generator
        
        Args:
            X_test: Test features
            y_test: True labels
            predictions: Model predictions (binary: 0=normal, 1=anomaly)
            anomaly_scores: Raw anomaly scores
        """
        self.X_test = X_test
        self.y_test = y_test
        self.predictions = predictions
        self.anomaly_scores = anomaly_scores
        self.alerts = []
        self.logger = get_logger(__name__)
    
    def get_severity_level(self, anomaly_score, threshold=ALERT_THRESHOLD_ANOMALY_SCORE):
        """
        Determine severity level based on anomaly score
        
        Args:
            anomaly_score: Normalized anomaly score (0-1)
            threshold: Detection threshold
        
        Returns:
            String severity level (LOW, MEDIUM, HIGH, CRITICAL)
        """
        if anomaly_score < 0.3:
            return "LOW"
        elif anomaly_score < 0.6:
            return "MEDIUM"
        elif anomaly_score < 0.85:
            return "HIGH"
        else:
            return "CRITICAL"
    
    def normalize_score(self, score, min_val, max_val):
        """Normalize score to 0-1 range"""
        if max_val == min_val:
            return 0.5
        return max(0, min(1, (score - min_val) / (max_val - min_val)))
    
    def generate_explanation(self, sample_idx, top_n=3):
        """
        Generate plain English explanation for anomaly
        
        Args:
            sample_idx: Index of the sample
            top_n: Number of top features to include
        
        Returns:
            String explanation
        """
        # Get top contributing features (simplified)
        sample = self.X_test.iloc[sample_idx]
        
        # Find features with highest absolute values (normalized)
        feature_values = sample.abs().nlargest(top_n)
        
        explanation = f"Anomaly detected with score {self.anomaly_scores[sample_idx]:.3f}. "
        explanation += f"Top anomalous features: {', '.join(feature_values.index.tolist())}. "
        explanation += "Immediate investigation recommended for this network flow."
        
        return explanation
    
    def generate_alerts(self, include_false_positives=False):
        """
        Generate alerts for all detected anomalies
        
        Args:
            include_false_positives: Include misclassified normal samples
        
        Returns:
            List of alert dictionaries
        """
        self.alerts = []
        min_score = self.anomaly_scores.min()
        max_score = self.anomaly_scores.max()
        
        for idx in range(len(self.X_test)):
            prediction = self.predictions[idx]
            true_label = self.y_test.iloc[idx]
            raw_score = self.anomaly_scores[idx]
            
            # Normalize score
            normalized_score = self.normalize_score(raw_score, min_score, max_score)
            
            # Decide whether to generate alert
            is_anomaly = (prediction == 1)
            is_fp = (prediction == 1) and (true_label == 0)  # False positive
            
            if is_anomaly and (not is_fp or include_false_positives):
                severity = self.get_severity_level(normalized_score)
                explanation = self.generate_explanation(idx)
                
                alert = {
                    'alert_id': len(self.alerts) + 1,
                    'timestamp': timestamp_now(),
                    'severity': severity,
                    'anomaly_score': round(normalized_score, 4),
                    'raw_score': round(raw_score, 4),
                    'true_label': int(true_label),
                    'predicted_label': int(prediction),
                    'is_false_positive': bool(is_fp),
                    'explanation': explanation,
                    'features_count': len(self.X_test.columns),
                    'alert_type': 'INTRUSION_DETECTED',
                    'source_id': f"flow_{idx:06d}",
                    'recommended_action': self.get_recommended_action(severity)
                }
                
                self.alerts.append(alert)
        
        self.logger.info(f"Generated {len(self.alerts)} alerts")
        return self.alerts
    
    def get_recommended_action(self, severity):
        """Get recommended action based on severity"""
        actions = {
            'LOW': 'Log and monitor',
            'MEDIUM': 'Flag for review',
            'HIGH': 'Escalate to security team',
            'CRITICAL': 'Immediate response required - potential breach'
        }
        return actions.get(severity, 'Unknown')
    
    def save_alerts_to_json(self, filename='alerts.json'):
        """Save alerts to JSON file"""
        if not self.alerts:
            self.logger.warning("No alerts to save")
            return None
        
        filepath = save_json(self.alerts, filename)
        self.logger.info(f"Alerts saved to {filepath}")
        return filepath
    
    def save_alerts_to_csv(self, filename='alerts.csv'):
        """Save alerts to CSV file"""
        if not self.alerts:
            self.logger.warning("No alerts to save")
            return None
        
        df_alerts = pd.DataFrame(self.alerts)
        filepath = f"alerts/{filename}"
        df_alerts.to_csv(filepath, index=False)
        self.logger.info(f"Alerts saved to {filepath}")
        return filepath
    
    def get_alert_summary(self):
        """Get summary statistics about alerts"""
        if not self.alerts:
            return {}
        
        df_alerts = pd.DataFrame(self.alerts)
        
        summary = {
            'total_alerts': len(self.alerts),
            'by_severity': df_alerts['severity'].value_counts().to_dict(),
            'false_positives': df_alerts['is_false_positive'].sum(),
            'true_positives': len(df_alerts[df_alerts['is_false_positive'] == False]),
            'avg_anomaly_score': df_alerts['anomaly_score'].mean(),
            'max_anomaly_score': df_alerts['anomaly_score'].max(),
            'timestamp': timestamp_now()
        }
        
        return summary
    
    def print_alert_summary(self):
        """Print alert summary report"""
        summary = self.get_alert_summary()
        
        if not summary:
            print("No alerts to summarize")
            return
        
        print("\n" + "="*80)
        print("ALERT SUMMARY REPORT")
        print("="*80)
        print(f"\n📢 TOTAL ALERTS: {summary['total_alerts']}")
        
        print(f"\n🚨 SEVERITY DISTRIBUTION:")
        for severity, count in summary['by_severity'].items():
            print(f"   {severity:8s}: {count:4d}")
        
        print(f"\n📊 ACCURACY METRICS:")
        print(f"   True Positives:  {summary['true_positives']}")
        print(f"   False Positives: {summary['false_positives']}")
        
        print(f"\n📈 ANOMALY SCORES:")
        print(f"   Average: {summary['avg_anomaly_score']:.4f}")
        print(f"   Maximum: {summary['max_anomaly_score']:.4f}")
        
        print("\n" + "="*80)
        
        return summary
    
    def get_top_alerts(self, n=10):
        """Get top N alerts by severity and score"""
        if not self.alerts:
            return []
        
        df_alerts = pd.DataFrame(self.alerts)
        
        # Sort by severity (descending) and anomaly_score (descending)
        severity_order = {'CRITICAL': 4, 'HIGH': 3, 'MEDIUM': 2, 'LOW': 1}
        df_alerts['severity_rank'] = df_alerts['severity'].map(severity_order)
        df_alerts = df_alerts.sort_values(['severity_rank', 'anomaly_score'], ascending=False)
        
        return df_alerts.head(n).to_dict('records')

if __name__ == "__main__":
    # Example usage
    print("This module generates alerts from model predictions")
    print("Import and use with model predictions from model.py")
