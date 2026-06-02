"""
Quick Setup Guide - Get Started in 5 Minutes
"""

SETUP_GUIDE = """

╔════════════════════════════════════════════════════════════════════════════╗
║                      QUICK SETUP GUIDE - 5 MINUTES                        ║
║     AI-Powered Threat Detection Pipeline | Cybersecurity Internship       ║
╚════════════════════════════════════════════════════════════════════════════╝


STEP 1: Verify Python Installation (30 seconds)
═══════════════════════════════════════════════════════════════════════════════

Open PowerShell and run:
  python --version

Should show: Python 3.11+ 

If not installed:
  - Download from https://www.python.org/downloads/
  - Install with "Add Python to PATH" checked


STEP 2: Install Dependencies (2 minutes)
═══════════════════════════════════════════════════════════════════════════════

Navigate to project directory:
  cd "c:\\Users\\Jiya\\ai threat"

Install all packages:
  pip install -r requirements.txt

Verify installation:
  python -c "import pandas, numpy, sklearn, shap; print('✓ All packages installed')"


STEP 3: Dataset Already Integrated! ✅ (30 seconds)
═══════════════════════════════════════════════════════════════════════════════

Your CICIDS2017 dataset is already integrated!

Location: 
  c:\\Users\\Jiya\\ai threat\\Intrusion-Detection-CICIDS2017-main\\MachineLearningCVE\\

Available datasets:
  ✓ Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv (DEFAULT)
  ✓ Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv
  ✓ Friday-WorkingHours-Morning.pcap_ISCX.csv
  ✓ Monday-WorkingHours.pcap_ISCX.csv
  ✓ Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv

Explore datasets:
  python dataset_explorer.py

The pipeline automatically detects and uses the Friday DDoS dataset.
No download needed! ✅


STEP 4: Validate Setup (1 minute)
═══════════════════════════════════════════════════════════════════════════════

Run validation test:
  python test_pipeline.py

Expected output:
  ✅ PASS dependency check
  ✅ PASS dataset check
  ✅ PASS module imports
  ...
  🎉 ALL TESTS PASSED!


STEP 5: Run Full Pipeline (< 15 minutes)
═══════════════════════════════════════════════════════════════════════════════

Execute complete pipeline:
  python main.py

Watch output:
  ================================================================================
  AI-POWERED THREAT DETECTION PIPELINE - STARTING
  ================================================================================
  
  PHASE 1: DATA INGESTION AND INSPECTION
  ...
  PIPELINE EXECUTION COMPLETED SUCCESSFULLY


═══════════════════════════════════════════════════════════════════════════════
✅ SETUP COMPLETE!

What to do next:

1. Review outputs in these directories:
   • results/ - All plots and visualizations
   • models/ - Trained IsolationForest model
   • alerts/ - Generated security alerts
   • reports/ - Analysis reports

2. Check main outputs:
   • results/01_anomaly_score_distribution.png - Anomaly distribution
   • results/shap_feature_importance.csv - Top features
   • alerts/alerts_summary.csv - Alert summary
   • threat_detection.log - Execution log

3. Run individual modules (examples):
   
   # Just load data
   python -c "from data_loader import DataLoader; 
              loader = DataLoader(); 
              data = loader.load_dataset(); 
              loader.inspect_dataset()"
   
   # Just train model
   python -c "from model import AnomalyDetector; 
              # ... [see main.py for example]"

4. For Week 6 deliverables:
   • Run: python siem_integration.py (generates SIEM proposal template)
   • Edit: SIEM_Integration_Proposal.txt (add company details)
   • Prepare presentation slides
   • Document lessons learned


═══════════════════════════════════════════════════════════════════════════════
🆘 TROUBLESHOOTING

Issue: "ModuleNotFoundError: No module named 'pandas'"
Solution: pip install pandas numpy scikit-learn matplotlib seaborn shap

Issue: "FileNotFoundError: Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv"
Solution: Download from https://www.unb.ca/cic/datasets/ids-2017.html
          Place in c:\\Users\\Jiya\\ai threat\\

Issue: "MemoryError: Unable to allocate large array"
Solution: 
  - Reduce dataset size in main.py:
    data = loader.load_dataset(nrows=50000)  # Load 50k rows instead of all
  - Or reduce SHAP_N_SAMPLES in config.py to 50

Issue: SHAP analysis fails
Solution: 
  - SHAP may fail on first run - it's computing background data
  - Try running twice
  - Or install: pip install --only-binary :all: shap

Issue: Slow execution
Solution:
  - Use smaller dataset (see MemoryError above)
  - Run on machine with 8+ GB RAM
  - Close other applications


═══════════════════════════════════════════════════════════════════════════════
📊 PROJECT STRUCTURE

c:\\Users\\Jiya\\ai threat\\
├── main.py ........................... Run this first
├── config.py ......................... Tune hyperparameters here
├── requirements.txt .................. Dependencies list
├── test_pipeline.py .................. Validate setup
│
├── 📁 modules/
│   ├── data_loader.py ............... Load & inspect dataset
│   ├── preprocessor.py .............. Clean & normalize data
│   ├── feature_engineer.py .......... Create derived features
│   ├── model.py ..................... Train IsolationForest
│   ├── alerts.py .................... Generate alerts
│   ├── explainability.py ............ SHAP analysis
│   └── visualization.py ............. Create plots
│
├── 📁 outputs/
│   ├── results/ ..................... Plots & visualizations
│   ├── models/ ...................... Saved models
│   ├── alerts/ ...................... Alert files
│   └── reports/ ..................... Final reports
│
└── 📄 documentation/
    ├── README.md .................... Full documentation
    └── siem_integration.py .......... SIEM proposal template


═══════════════════════════════════════════════════════════════════════════════
📝 IMPORTANT FILES

config.py
  ├─ MODEL_CONTAMINATION = 0.05 ........ Contamination parameter (tune this!)
  ├─ ALERT_THRESHOLD_ANOMALY_SCORE ... Alert threshold
  └─ SHAP_N_SAMPLES ................... SHAP background size

data_loader.py
  └─ DataLoader.load_dataset() ........ Load CSV file
  └─ DataLoader.inspect_dataset() .... Analyze data

preprocessor.py
  └─ Preprocessor.preprocess() ....... Full preprocessing pipeline

model.py
  ├─ AnomalyDetector.train_isolation_forest() ... Train model
  ├─ AnomalyDetector.predict_anomalies() ....... Get predictions
  └─ AnomalyDetector.evaluate_model() ......... Get metrics

alerts.py
  └─ AlertGenerator.generate_alerts() . Create alerts


═══════════════════════════════════════════════════════════════════════════════
🎯 QUICK COMMANDS

# Run everything
python main.py

# Validate setup
python test_pipeline.py

# Load and inspect data
python -c "from data_loader import DataLoader; DataLoader().load_dataset(); DataLoader().inspect_dataset()"

# Generate SIEM proposal
python siem_integration.py

# Check logs
type threat_detection.log

# List output files
dir results\\
dir models\\
dir alerts\\

# Explore datasets
python dataset_explorer.py

# Load specific dataset
python dataset_explorer.py list
python dataset_explorer.py compare


═══════════════════════════════════════════════════════════════════════════════
✨ FEATURES CHECKLIST

Week 5 Deliverables (D-4):
  ✅ Data ingestion & inspection
  ✅ Preprocessing (null/duplicate removal, encoding, normalization)
  ✅ Feature engineering (5 derived features)
  ✅ IsolationForest model training
  ✅ Model evaluation (precision, recall, F1, confusion matrix)
  ✅ Anomaly score distribution plotting
  ✅ Z-score baseline comparison
  ✅ GitHub repository (private)

Week 6 Deliverables (D-5):
  ✅ Alert generation (severity levels, explanations)
  ✅ SHAP explainability (top 3 features, summary plots)
  ✅ SIEM integration writeup (template provided)
  ⬜ Final presentation (15 min slides + live demo)
  ⬜ Final report (15+ pages, all sections)


═══════════════════════════════════════════════════════════════════════════════
🔗 USEFUL LINKS

Dataset:
  • CICIDS 2017: https://www.unb.ca/cic/datasets/ids-2017.html
  • NSL-KDD: https://www.unb.ca/cic/datasets/nsl-kdd.html
  • Kaggle Datasets: https://www.kaggle.com/search?q=cybersecurity

Documentation:
  • Scikit-learn IsolationForest: https://scikit-learn.org/stable/modules/ensemble.html#isolation-forest
  • SHAP Documentation: https://shap.readthedocs.io/
  • Pandas Documentation: https://pandas.pydata.org/docs/

Learning Resources:
  • Anomaly Detection Basics: https://www.visioneeritsecurity.com/glossary/anomaly-detection
  • AI Threat Detection: https://www.oligo.security/academy/ai-threat-detection-how-it-works-6-real-world-applications
  • Cybersecurity Concepts: https://www.youtube.com/watch?v=Y6v8tzxaMMA


═══════════════════════════════════════════════════════════════════════════════
📞 SUPPORT

If you encounter issues:

1. Check threat_detection.log for detailed error messages
2. Run test_pipeline.py to validate components
3. Review README.md for comprehensive documentation
4. Check troubleshooting section above
5. Contact your internship manager with:
   - Error message from log file
   - Steps to reproduce
   - Your environment (Python version, OS, RAM)


═══════════════════════════════════════════════════════════════════════════════
🚀 YOU'RE READY!

First-time users:
  1. Run: pip install -r requirements.txt
  2. Download dataset
  3. Run: python test_pipeline.py
  4. Run: python main.py
  5. Review results in results/ directory

You now have a complete AI-powered threat detection pipeline ready for 
submission and demonstration! 🎉

Good luck with your internship! 💪
"""

if __name__ == "__main__":
    print(SETUP_GUIDE)
    
    # Optionally save to file
    with open("SETUP_GUIDE.txt", "w") as f:
        f.write(SETUP_GUIDE)
    print("\n✓ Setup guide saved to SETUP_GUIDE.txt")
