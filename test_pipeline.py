"""
Testing & Validation Script
Validates all pipeline components before production deployment
"""

import os
import sys
import importlib

def check_dependencies():
    """Verify all required packages are installed"""
    print("\n" + "="*80)
    print("DEPENDENCY CHECK")
    print("="*80)
    
    required_packages = {
        'pandas': 'pandas',
        'numpy': 'numpy',
        'sklearn': 'scikit-learn',
        'matplotlib': 'matplotlib',
        'seaborn': 'seaborn',
        'shap': 'shap',
        'joblib': 'joblib'
    }
    
    missing = []
    
    for import_name, package_name in required_packages.items():
        try:
            importlib.import_module(import_name)
            print(f"✓ {package_name:20s} - Installed")
        except ImportError:
            print(f"✗ {package_name:20s} - MISSING")
            missing.append(package_name)
    
    if missing:
        print(f"\n❌ Missing packages: {', '.join(missing)}")
        print("\nInstall with:")
        print(f"  pip install {' '.join(missing)}")
        return False
    
    print("\n✅ All dependencies installed!")
    return True

def check_dataset():
    """Verify dataset file exists"""
    print("\n" + "="*80)
    print("DATASET CHECK")
    print("="*80)
    
    from config import DATASET_PATH
    
    if os.path.exists(DATASET_PATH):
        size_mb = os.path.getsize(DATASET_PATH) / (1024 * 1024)
        print(f"✓ Dataset found: {DATASET_PATH}")
        print(f"  Size: {size_mb:.2f} MB")
        
        if size_mb > 50:
            print(f"  ✅ Dataset is large enough for training")
        else:
            print(f"  ⚠ Dataset may be too small (expected >50 MB)")
        
        return True
    else:
        print(f"✗ Dataset not found: {DATASET_PATH}")
        print("\nDownload from: https://www.unb.ca/cic/datasets/ids-2017.html")
        return False

def check_directories():
    """Verify output directories exist"""
    print("\n" + "="*80)
    print("DIRECTORY CHECK")
    print("="*80)
    
    dirs = ['results', 'models', 'alerts', 'reports']
    
    for dir_name in dirs:
        os.makedirs(dir_name, exist_ok=True)
        print(f"✓ Directory ready: {dir_name}/")
    
    print("\n✅ All directories ready!")
    return True

def check_module_imports():
    """Test importing all pipeline modules"""
    print("\n" + "="*80)
    print("MODULE IMPORT CHECK")
    print("="*80)
    
    modules = [
        'config',
        'utils',
        'data_loader',
        'preprocessor',
        'feature_engineer',
        'model',
        'alerts',
        'explainability',
        'visualization'
    ]
    
    failed = []
    
    for module_name in modules:
        try:
            importlib.import_module(module_name)
            print(f"✓ {module_name:20s} - OK")
        except Exception as e:
            print(f"✗ {module_name:20s} - ERROR: {str(e)[:50]}")
            failed.append((module_name, str(e)))
    
    if failed:
        print(f"\n❌ {len(failed)} module(s) failed to import")
        return False
    
    print("\n✅ All modules import successfully!")
    return True

def test_data_loading():
    """Test dataset loading and inspection"""
    print("\n" + "="*80)
    print("DATA LOADING TEST")
    print("="*80)
    
    try:
        from data_loader import DataLoader
        
        print("Loading dataset (first 10,000 rows for testing)...")
        loader = DataLoader()
        data = loader.load_dataset(nrows=10000)
        
        print(f"✓ Dataset loaded: {data.shape}")
        print(f"  Rows: {data.shape[0]}")
        print(f"  Columns: {data.shape[1]}")
        
        # Check for basic required columns
        label_cols = [col for col in data.columns if 'label' in col.lower()]
        if label_cols:
            print(f"✓ Label column found: {label_cols[0]}")
        
        numerical_cols = data.select_dtypes(include=['int64', 'float64']).columns
        print(f"✓ Numerical features: {len(numerical_cols)}")
        
        print("\n✅ Data loading test passed!")
        return True, data
    
    except Exception as e:
        print(f"\n❌ Data loading test failed: {str(e)}")
        return False, None

def test_preprocessing(data):
    """Test data preprocessing pipeline"""
    print("\n" + "="*80)
    print("PREPROCESSING TEST")
    print("="*80)
    
    try:
        from preprocessor import Preprocessor
        
        print("Running preprocessing pipeline...")
        preprocessor = Preprocessor(data)
        
        # Identify columns
        print("  Identifying columns...")
        preprocessor.identify_columns()
        
        # Drop nulls
        print("  Dropping null rows...")
        preprocessor.drop_null_rows()
        
        # Encode labels
        print("  Encoding labels...")
        preprocessor.encode_labels()
        
        # Normalize features
        print("  Normalizing features...")
        preprocessor.normalize_features()
        
        processed_data = preprocessor.get_processed_data()
        print(f"✓ Preprocessing complete: {processed_data.shape}")
        
        print("\n✅ Preprocessing test passed!")
        return True, processed_data, preprocessor
    
    except Exception as e:
        print(f"\n❌ Preprocessing test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False, None, None

def test_feature_engineering(data, preprocessor):
    """Test feature engineering"""
    print("\n" + "="*80)
    print("FEATURE ENGINEERING TEST")
    print("="*80)
    
    try:
        from feature_engineer import FeatureEngineer
        
        print("Running feature engineering...")
        engineer = FeatureEngineer(data)
        engineered_data = engineer.engineer_features()
        
        derived = engineer.get_derived_features()
        print(f"✓ {len(derived)} derived features created: {', '.join(derived[:3])}...")
        print(f"✓ Final feature count: {len(engineered_data.columns)}")
        
        print("\n✅ Feature engineering test passed!")
        return True, engineered_data, engineer
    
    except Exception as e:
        print(f"\n❌ Feature engineering test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False, None, None

def test_model_training(X, y):
    """Test model training and evaluation"""
    print("\n" + "="*80)
    print("MODEL TRAINING TEST")
    print("="*80)
    
    try:
        from model import AnomalyDetector
        
        print(f"Training IsolationForest on {X.shape[0]} samples...")
        detector = AnomalyDetector(X, y)
        
        # Split data
        print("  Splitting data...")
        detector.split_data()
        
        # Train model
        print("  Training IsolationForest...")
        detector.train_isolation_forest()
        
        # Make predictions
        print("  Making predictions...")
        detector.predict_anomalies()
        
        # Z-score baseline
        print("  Computing Z-score baseline...")
        detector.z_score_baseline()
        
        # Evaluate
        print("  Evaluating model...")
        metrics_if, metrics_z = detector.evaluate_model()
        
        print(f"✓ IsolationForest F1-Score: {metrics_if['f1']:.4f}")
        print(f"✓ Z-Score F1-Score: {metrics_z['f1']:.4f}")
        
        print("\n✅ Model training test passed!")
        return True, detector
    
    except Exception as e:
        print(f"\n❌ Model training test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False, None

def test_alert_generation(detector):
    """Test alert generation"""
    print("\n" + "="*80)
    print("ALERT GENERATION TEST")
    print("="*80)
    
    try:
        from alerts import AlertGenerator
        
        print("Generating alerts...")
        alert_gen = AlertGenerator(
            detector.X_test,
            detector.y_test,
            detector.predictions_binary,
            detector.anomaly_scores
        )
        
        # Generate alerts
        alerts = alert_gen.generate_alerts()
        print(f"✓ Alerts generated: {len(alerts)}")
        
        # Print summary
        summary = alert_gen.get_alert_summary()
        print(f"✓ Alert summary:")
        for severity, count in summary['by_severity'].items():
            print(f"    {severity}: {count}")
        
        print("\n✅ Alert generation test passed!")
        return True
    
    except Exception as e:
        print(f"\n❌ Alert generation test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_visualization(detector):
    """Test visualization creation"""
    print("\n" + "="*80)
    print("VISUALIZATION TEST")
    print("="*80)
    
    try:
        from visualization import Visualizer
        import matplotlib.pyplot as plt
        plt.ioff()  # Turn off interactive mode
        
        print("Creating visualizations...")
        visualizer = Visualizer(
            detector.X_test,
            detector.y_test,
            detector.predictions_binary,
            detector.anomaly_scores
        )
        
        # Create plots
        print("  Creating anomaly distribution plot...")
        fig1 = visualizer.plot_anomaly_score_distribution()
        plt.close(fig1)
        
        print("  Creating normal vs anomaly plot...")
        fig2 = visualizer.plot_normal_vs_anomaly()
        plt.close(fig2)
        
        print("  Creating prediction comparison plot...")
        fig3 = visualizer.plot_prediction_comparison()
        plt.close(fig3)
        
        print("✓ All visualizations created successfully")
        
        print("\n✅ Visualization test passed!")
        return True
    
    except Exception as e:
        print(f"\n❌ Visualization test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def run_all_tests():
    """Execute all validation tests"""
    print("\n" + "="*80)
    print("COMPREHENSIVE PIPELINE VALIDATION")
    print("="*80)
    print("\nThis test suite validates all components before production deployment")
    print("Duration: ~10-15 minutes (depending on dataset size)")
    
    results = {
        'dependencies': False,
        'dataset': False,
        'directories': False,
        'modules': False,
        'data_loading': False,
        'preprocessing': False,
        'feature_engineering': False,
        'model_training': False,
        'alert_generation': False,
        'visualization': False
    }
    
    # Run tests
    results['dependencies'] = check_dependencies()
    
    if not results['dependencies']:
        print("\n❌ Cannot proceed without dependencies!")
        return results
    
    results['dataset'] = check_dataset()
    results['directories'] = check_directories()
    results['modules'] = check_module_imports()
    
    if not results['dataset']:
        print("\n❌ Cannot proceed without dataset!")
        return results
    
    # Data pipeline tests
    success, data = test_data_loading()
    results['data_loading'] = success
    
    if success and data is not None:
        success, processed_data, preprocessor = test_preprocessing(data)
        results['preprocessing'] = success
        
        if success and processed_data is not None:
            success, engineered_data, engineer = test_feature_engineering(processed_data, preprocessor)
            results['feature_engineering'] = success
            
            if success and engineered_data is not None:
                # Extract features and labels
                label_col = preprocessor.label_col + '_encoded'
                feature_cols = [col for col in engineered_data.columns if col != label_col]
                X = engineered_data[feature_cols]
                y = engineered_data[label_col]
                
                success, detector = test_model_training(X, y)
                results['model_training'] = success
                
                if success and detector is not None:
                    results['alert_generation'] = test_alert_generation(detector)
                    results['visualization'] = test_visualization(detector)
    
    # Print summary
    print("\n" + "="*80)
    print("TEST RESULTS SUMMARY")
    print("="*80)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status:10s} {test_name.replace('_', ' ').title():40s}")
    
    print("\n" + "="*80)
    print(f"OVERALL: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 ALL TESTS PASSED! Pipeline is ready for production deployment.")
        return results
    else:
        print(f"\n⚠ {total - passed} test(s) failed. Review errors above.")
        return results

if __name__ == "__main__":
    results = run_all_tests()
    
    # Exit with appropriate code
    if all(results.values()):
        sys.exit(0)
    else:
        sys.exit(1)
