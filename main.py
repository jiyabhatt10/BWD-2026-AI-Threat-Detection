"""
Main Entry Point - AI-Powered Threat Detection Pipeline
Orchestrates the complete anomaly detection workflow
"""

import sys
import os
import warnings
warnings.filterwarnings('ignore')

from data_loader import DataLoader
from preprocessor import Preprocessor
from feature_engineer import FeatureEngineer
from model import AnomalyDetector
from alerts import AlertGenerator
from explainability import SHAPExplainer
from visualization import Visualizer
from utils import setup_logging, create_directories, get_logger

def main():
    """
    Main execution function
    Orchestrates the complete pipeline
    """
    
    # Setup
    setup_logging()
    logger = get_logger(__name__)
    create_directories()
    
    logger.info("="*80)
    logger.info("AI-POWERED THREAT DETECTION PIPELINE - STARTING")
    logger.info("="*80)
    
    try:
        # ========================================================================
        # PRE-FLIGHT: SHOW AVAILABLE DATASETS
        # ========================================================================
        print("\n" + "="*80)
        print("DATASET INTEGRATION CHECK")
        print("="*80)
        
        available = DataLoader.list_available_datasets()
        if not available:
            print("\n⚠ No datasets found!")
            print("Dataset folder: Intrusion-Detection-CICIDS2017-main/MachineLearningCVE/")
            return
        
        # ========================================================================
        # PHASE 1: DATA INGESTION AND INSPECTION
        # ========================================================================
        print("\n" + "="*80)
        print("PHASE 1: DATA INGESTION AND INSPECTION")
        print("="*80)
        
        loader = DataLoader()
        data = loader.load_dataset()
        inspection_report = loader.inspect_dataset()
        
        # ========================================================================
        # PHASE 2: PREPROCESSING
        # ========================================================================
        print("\n" + "="*80)
        print("PHASE 2: DATA PREPROCESSING")
        print("="*80)
        
        preprocessor = Preprocessor(data)
        processed_data = preprocessor.preprocess()
        
        # ========================================================================
        # PHASE 3: FEATURE ENGINEERING
        # ========================================================================
        print("\n" + "="*80)
        print("PHASE 3: FEATURE ENGINEERING")
        print("="*80)
        
        engineer = FeatureEngineer(processed_data)
        engineered_data = engineer.engineer_features()
        
        # Extract features and labels
        label_col = preprocessor.label_col + '_encoded'
        # Filter to include only numeric columns as features (exclude label columns)
        feature_cols = [col for col in engineered_data.columns 
                       if col != label_col 
                       and 'label' not in col.lower() 
                       and 'class' not in col.lower()
                       and engineered_data[col].dtype in ['int64', 'float64']]
        X = engineered_data[feature_cols].fillna(0)
        y = engineered_data[label_col]
        
        print(f"\n✓ Final dataset shape: {X.shape}")
        print(f"  Features: {len(feature_cols)}")
        print(f"  Derived features: {len(engineer.get_derived_features())}")
        
        # ========================================================================
        # PHASE 4: MODEL TRAINING AND EVALUATION
        # ========================================================================
        print("\n" + "="*80)
        print("PHASE 4: MODEL TRAINING AND EVALUATION")
        print("="*80)
        
        detector = AnomalyDetector(X, y)
        detector.split_data()
        detector.train_isolation_forest()
        detector.predict_anomalies()
        detector.z_score_baseline()
        metrics_if, metrics_z = detector.print_evaluation_report()
        
        # Save model
        model_path = detector.save_model_to_disk()
        logger.info(f"Model saved to {model_path}")
        
        # ========================================================================
        # PHASE 5: ALERT GENERATION
        # ========================================================================
        print("\n" + "="*80)
        print("PHASE 5: ALERT GENERATION")
        print("="*80)
        
        alert_gen = AlertGenerator(
            detector.X_test,
            detector.y_test,
            detector.predictions_binary,
            detector.anomaly_scores
        )
        
        alerts = alert_gen.generate_alerts(include_false_positives=False)
        alert_summary = alert_gen.print_alert_summary()
        
        # Save alerts
        alert_gen.save_alerts_to_json('alerts_detailed.json')
        alert_gen.save_alerts_to_csv('alerts_summary.csv')
        
        # Get top alerts
        top_alerts = alert_gen.get_top_alerts(n=10)
        print(f"\n📌 TOP 10 ALERTS:")
        for idx, alert in enumerate(top_alerts, 1):
            print(f"   {idx}. [Severity: {alert['severity']}] Score: {alert['anomaly_score']:.3f} - {alert['explanation'][:60]}...")
        
        # ========================================================================
        # PHASE 6: SHAP EXPLAINABILITY ANALYSIS
        # ========================================================================
        print("\n" + "="*80)
        print("PHASE 6: SHAP EXPLAINABILITY ANALYSIS")
        print("="*80)
        
        try:
            shap_explainer = SHAPExplainer(
                detector.model,
                detector.X_train,
                detector.X_test,
                feature_names=feature_cols
            )
            
            shap_explainer.create_explainer()
            shap_values = shap_explainer.compute_shap_values()
            
            # Print explainability report
            shap_explainer.print_explainability_report(top_n_features=3)
            
            # Create plots
            print("\n   Creating SHAP plots...")
            shap_explainer.plot_summary(plot_type='bar', save_path='results/shap_summary_bar.png')
            print("   ✓ SHAP summary plot (bar) created")
            
            # Save top features to file
            importance = shap_explainer.get_feature_importance_ranking(top_n=10)
            importance.to_csv('results/shap_feature_importance.csv', index=False)
            print("   ✓ Feature importance ranking saved")
            
        except Exception as e:
            logger.warning(f"SHAP analysis skipped: {str(e)}")
            print(f"   ⚠ SHAP analysis skipped: {str(e)}")
        
        # ========================================================================
        # PHASE 7: VISUALIZATION
        # ========================================================================
        print("\n" + "="*80)
        print("PHASE 7: VISUALIZATION AND REPORTING")
        print("="*80)
        
        visualizer = Visualizer(
            detector.X_test,
            detector.y_test,
            detector.predictions_binary,
            detector.anomaly_scores
        )
        
        plots = visualizer.create_comprehensive_report('results/')
        
        # ========================================================================
        # FINAL SUMMARY
        # ========================================================================
        print("\n" + "="*80)
        print("PIPELINE EXECUTION COMPLETED SUCCESSFULLY")
        print("="*80)
        
        print("\n📊 SUMMARY STATISTICS:")
        print(f"   Total samples: {len(X)}")
        print(f"   Training samples: {len(detector.X_train)}")
        print(f"   Test samples: {len(detector.X_test)}")
        print(f"   Anomalies detected: {alert_summary['total_alerts']}")
        print(f"   IsolationForest F1-Score: {metrics_if['f1']:.4f}")
        print(f"   Z-Score Baseline F1-Score: {metrics_z['f1']:.4f}")
        
        print("\n📁 OUTPUT FILES:")
        print(f"   Model: {model_path}")
        print(f"   Alerts: alerts/alerts_detailed.json, alerts/alerts_summary.csv")
        print(f"   Plots: results/01_*.png, results/02_*.png, etc.")
        print(f"   SHAP Analysis: results/shap_summary_bar.png, results/shap_feature_importance.csv")
        
        print("\n✅ All deliverables ready for Week 5 submission!")
        print("   Next: Prepare final presentation and SIEM integration writeup for Week 6")
        print("\n" + "="*80)
        
        logger.info("Pipeline execution completed successfully")
        
    except Exception as e:
        logger.error(f"Pipeline execution failed: {str(e)}", exc_info=True)
        print(f"\n❌ ERROR: {str(e)}")
        print("   Check threat_detection.log for details")
        sys.exit(1)

if __name__ == "__main__":
    main()
