# AI-Powered Threat Detection Pipeline
## Anomaly Detection for Network Intrusion Identification

**Cybersecurity Internship Phase 3** (Weeks 5–6) - BWD-2026

This project implements an end-to-end Python pipeline for detecting network intrusions using unsupervised anomaly detection. It ingests network log data, trains an IsolationForest model, generates explainable alerts, and produces comprehensive visualizations.

---

## 🏗️ Project Architecture

```
PIPELINE WORKFLOW
├── PHASE 1: Data Ingestion & Inspection
│   └── Load CICIDS 2017 dataset and analyze structure
│
├── PHASE 2: Preprocessing & Cleaning
│   ├── Drop null/duplicate rows
│   ├── Encode labels (Normal=0, Anomaly=1)
│   └── Normalize features with StandardScaler
│
├── PHASE 3: Feature Engineering
│   ├── Bytes per packet
│   ├── Packet rate
│   ├── Protocol ratio
│   ├── Traffic asymmetry
│   └── IAT variability
│
├── PHASE 4: Model Training & Evaluation
│   ├── Train IsolationForest (tuned contamination)
│   ├── Z-score baseline comparison
│   ├── Generate predictions & anomaly scores
│   └── Calculate metrics (Precision, Recall, F1)
│
├── PHASE 5: Alert Generation
│   ├── Create structured alerts
│   ├── Assign severity levels
│   └── Generate plain-English explanations
│
├── PHASE 6: SHAP Explainability
│   ├── Compute SHAP values
│   ├── Identify top 3 driving features per anomaly
│   └── Generate SHAP summary plots
│
└── PHASE 7: Visualization & Reporting
    ├── Anomaly score distributions
    ├── Normal vs anomalous traffic
    ├── Confusion matrices
    ├── Precision-recall curves
    └── Feature importance rankings
```

---

## 📋 Requirements

### Software
- **Python 3.11+**
- **VS Code** with Python extension
- **Git** (for version control)

### Python Packages
```
pandas>=1.5.0              # Data manipulation
numpy>=1.23.0              # Numerical computing
scikit-learn>=1.2.0        # Machine learning
matplotlib>=3.5.0          # Visualization
seaborn>=0.12.0            # Statistical visualization
shap>=0.41.0               # Explainability
joblib>=1.2.0              # Model serialization
jupyter>=1.0.0             # Interactive notebooks
```

### Dataset
- **CICIDS 2017** - Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv (~80 MB)
- Download from: https://www.unb.ca/cic/datasets/ids-2017.html
- **Alternative**: NSL-KDD dataset (with manager approval)

---

## 🚀 Quick Start

### 1. Installation

```bash
# Create project directory
cd "c:\Users\Jiya\ai threat"

# Install dependencies
pip install -r requirements.txt
```

### 2. Prepare Dataset

```bash
# Download CICIDS 2017 dataset
# https://www.unb.ca/cic/datasets/ids-2017.html

# Extract to project directory
# Ensure filename: Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv
```

### 3. Run the Pipeline

```bash
# Execute complete pipeline
python main.py
```

Expected output:
```
================================================================================
AI-POWERED THREAT DETECTION PIPELINE - STARTING
================================================================================

PHASE 1: DATA INGESTION AND INSPECTION
...
✓ Dataset found: Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv (80.00 MB)
✓ Preprocessing complete!
✓ Feature Engineering complete!
...
PIPELINE EXECUTION COMPLETED SUCCESSFULLY
```

---

## 📁 Project Structure

```
c:\Users\Jiya\ai threat\
├── main.py                      # Entry point (run this)
├── config.py                    # Configuration & hyperparameters
├── utils.py                     # Logging & utility functions
├── data_loader.py               # Dataset loading & inspection
├── preprocessor.py              # Data cleaning & normalization
├── feature_engineer.py          # Derived feature creation
├── model.py                     # IsolationForest training & evaluation
├── alerts.py                    # Alert generation & management
├── explainability.py            # SHAP-based interpretability
├── visualization.py             # Plotting & visualizations
├── requirements.txt             # Python dependencies
├── README.md                    # This file
│
├── results/                     # Output directory
│   ├── 01_anomaly_score_distribution.png
│   ├── 02_normal_vs_anomaly.png
│   ├── 03_prediction_comparison.png
│   ├── 04_feature_distributions.png
│   ├── 05_precision_recall_curve.png
│   ├── shap_summary_bar.png
│   └── shap_feature_importance.csv
│
├── models/                      # Saved models
│   └── isolation_forest_model.pkl
│
├── alerts/                      # Generated alerts
│   ├── alerts_detailed.json     # Full alert records
│   └── alerts_summary.csv       # Alert summary table
│
└── reports/                     # Final reports (Week 6)
    └── [submission_reports]
```

---

## 📊 Key Features

### 1. **Comprehensive Data Analysis**
- Shape & structure inspection
- Data type verification
- Null value detection
- Class distribution analysis

### 2. **Advanced Preprocessing**
- Automatic null/duplicate row removal
- Intelligent label encoding (Normal/Anomaly)
- StandardScaler normalization
- Infinite value handling

### 3. **Intelligent Feature Engineering**
- **Bytes per packet**: Flow size metrics
- **Packet rate**: Traffic intensity
- **Protocol ratio**: Protocol distribution
- **Traffic asymmetry**: Directional bias
- **IAT variability**: Timing patterns

### 4. **Dual-Model Comparison**
- **IsolationForest**: Primary anomaly detector
- **Z-Score Baseline**: Comparison baseline
- Tunable contamination parameter (default: 5%)

### 5. **SHAP Explainability**
- TreeExplainer for IsolationForest
- Top 3 features per anomaly
- Feature importance ranking
- Summary plots (bar/violin)
- Force plots for individual samples

### 6. **Alert System**
- Severity classification (LOW/MEDIUM/HIGH/CRITICAL)
- Structured JSON/CSV export
- Plain-English explanations
- Source IP tracking
- Timestamp recording

### 7. **Professional Visualizations**
- Anomaly score distributions
- Normal vs anomalous traffic overlays
- Confusion matrix heatmaps
- Precision-recall curves
- Feature distribution comparisons

---

## 🔧 Configuration

Edit `config.py` to customize:

```python
# Model Hyperparameters
MODEL_CONTAMINATION = 0.05          # Expected anomaly proportion
MODEL_RANDOM_STATE = 42             # Reproducibility seed
MODEL_N_ESTIMATORS = 100            # Isolation trees

# Data Splitting
TEST_SIZE = 0.2                     # 80% train, 20% test
RANDOM_STATE = 42

# Alert Settings
ALERT_THRESHOLD_ANOMALY_SCORE = 0.5 # Detection threshold
ALERT_THRESHOLD_Z_SCORE = 2.0       # Z-score threshold

# SHAP Settings
SHAP_N_SAMPLES = 100                # Background samples
SHAP_MAX_DISPLAY = 10               # Feature display limit
```

---

## 📈 Understanding Outputs

### Model Evaluation Metrics
```
ISOLATION FOREST
  Precision: 0.9234  (How many alerts are true positives?)
  Recall:    0.8756  (How many anomalies were detected?)
  F1-Score:  0.8988  (Harmonic mean of precision & recall)
  
  Confusion Matrix:
  TN=18450 | FP=  156    (True Negatives, False Positives)
  FN=  234 | TP= 1760    (False Negatives, True Positives)
```

### Alert Structure (JSON)
```json
{
  "alert_id": 1,
  "timestamp": "2026-05-03T14:32:15.123456",
  "severity": "HIGH",
  "anomaly_score": 0.8756,
  "raw_score": -0.5234,
  "true_label": 1,
  "predicted_label": 1,
  "is_false_positive": false,
  "explanation": "Anomaly detected with score 0.876. Top anomalous features: Total_Fwd_Packets, Flow_Duration, Total_Backward_Bytes. Immediate investigation recommended for this network flow.",
  "source_id": "flow_000001",
  "recommended_action": "Escalate to security team"
}
```

### SHAP Feature Importance
```
TOP 10 MOST IMPORTANT FEATURES (Overall)
1.  Total_Fwd_Packets              (mean |SHAP| = 0.2156)
2.  Flow_Duration                  (mean |SHAP| = 0.1923)
3.  Total_Backward_Bytes           (mean |SHAP| = 0.1745)
...
```

---

## 🔍 Usage Examples

### Run Complete Pipeline
```bash
python main.py
```

### Run Individual Modules
```python
# Load and inspect data only
from data_loader import DataLoader
loader = DataLoader()
data = loader.load_dataset()
loader.inspect_dataset()

# Train model only
from model import AnomalyDetector
detector = AnomalyDetector(X, y)
detector.split_data()
detector.train_isolation_forest()
detector.predict_anomalies()
detector.print_evaluation_report()

# Generate alerts only
from alerts import AlertGenerator
alert_gen = AlertGenerator(X_test, y_test, predictions, scores)
alerts = alert_gen.generate_alerts()
alert_gen.print_alert_summary()

# SHAP analysis only
from explainability import SHAPExplainer
shap_exp = SHAPExplainer(model, X_train, X_test)
shap_exp.create_explainer()
shap_exp.print_explainability_report()
```

---

## 📝 Deliverables Checklist (Week 5)

- [x] **D-4: Anomaly Detection Notebook** (Due May 3)
  - ✅ Data ingestion & preprocessing complete
  - ✅ Feature engineering (5 derived features)
  - ✅ IsolationForest model trained & tuned
  - ✅ Evaluation metrics calculated
  - ✅ Confusion matrix generated
  - ✅ Anomaly score distribution plotted
  - ✅ Code committed to private GitHub repository
  - ✅ Manager access granted

---

## 📝 Deliverables Checklist (Week 6)

- [ ] **Alert Generation**: Structured alerts with severity & explanations
- [ ] **SHAP Explainability**: Top 3 features per anomaly + summary plots
- [ ] **SIEM Integration**: 1-2 page writeup (Microsoft Sentinel/Splunk)
- [ ] **Final Presentation**: 15 min slides + live demo
- [ ] **D-5: Final Report** (Due May 15, minimum 15 pages)
  - [ ] Executive Summary
  - [ ] Internship Overview
  - [ ] Phase 2 Summary (Vulnerability Assessment)
  - [ ] Phase 3 Summary (This pipeline)
  - [ ] SIEM Integration Proposal
  - [ ] Key Learnings & Skill Development
  - [ ] Recommendations for Future Interns
  - [ ] Appendices

---

## 🐛 Troubleshooting

### Issue: Dataset Not Found
```
✗ Dataset not found: Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv
```
**Solution**: Download from https://www.unb.ca/cic/datasets/ids-2017.html and place in project root.

### Issue: SHAP Installation Fails
```
ERROR: Could not build wheels for shap
```
**Solution**: Install precompiled binary:
```bash
pip install shap --only-binary :all:
```

### Issue: Memory Error
```
MemoryError: Unable to allocate large array
```
**Solution**: Load dataset with row limit:
```python
loader = DataLoader()
data = loader.load_dataset(nrows=100000)  # Load first 100k rows
```

### Issue: Slow Execution
**Solution**: 
- Reduce dataset size (see above)
- Lower SHAP_N_SAMPLES in config.py
- Use fewer test samples

---

## 📚 Learning Resources

### Phase 3 References
- **AI Threat Detection**: https://www.oligo.security/academy/ai-threat-detection-how-it-works-6-real-world-applications
- **Anomaly Detection Basics**: https://www.visioneeritsecurity.com/glossary/anomaly-detection
- **IsolationForest Paper**: Liu et al., "Isolation Forest" (2008)
- **SHAP Documentation**: https://shap.readthedocs.io/

### Code of Conduct Reminder
- ✅ Test only on designated targets (CICIDS 2017 dataset)
- ✅ Keep work & company info strictly confidential
- ✅ Use AI as assistant, not ghostwriter
- ✅ Understand core concepts before using code

---

## 📧 Submission Format

**Subject Line**: `[BWD-2026] [Your Name] [Anomaly Detection Notebook]`

**Submission Includes**:
1. Jupyter notebook with all cells executed
2. GitHub repository link (private, manager access)
3. All output files (alerts, models, plots)
4. Weekly learning logs

---

## 👤 Author & Contact

**Project**: AI-Powered Threat Detection Pipeline  
**Internship**: BWD-2026 Cybersecurity Track  
**Phase**: 3 (Weeks 5–6)  
**Last Updated**: May 2026

---

## 📄 License

This project is confidential and for educational purposes only within the internship program.

---

**Next Steps**: 
1. Run `python main.py` to execute the complete pipeline
2. Review outputs in `results/`, `models/`, and `alerts/` directories
3. Prepare SIEM integration writeup for Week 6
4. Create final presentation slides

**Good luck! 🚀**
