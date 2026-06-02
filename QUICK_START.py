"""
QUICK START - Integrated CICIDS2017 Dataset
Ready to use immediately - No downloads needed!
"""

print("""
╔════════════════════════════════════════════════════════════════════════════╗
║              DATASET INTEGRATION - QUICK START GUIDE                       ║
║              AI-Powered Threat Detection Pipeline (June 2026)              ║
╚════════════════════════════════════════════════════════════════════════════╝

STATUS: ✓ INTEGRATED AND READY TO USE

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

DATASET LOCATION:
  c:\\Users\\Jiya\\ai threat\\Intrusion-Detection-CICIDS2017-main\\MachineLearningCVE\\

AVAILABLE DATASETS (5 files - 450+ MB total):
  1. Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv (73.55 MB) [DEFAULT]
  2. Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv (73.34 MB)
  3. Friday-WorkingHours-Morning.pcap_ISCX.csv (55.62 MB)
  4. Monday-WorkingHours.pcap_ISCX.csv (168.73 MB)
  5. Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv (79.25 MB)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

OPTION 1: RUN COMPLETE PIPELINE (Recommended)
═══════════════════════════════════════════════════════════════════════════════

  cd "c:\\Users\\Jiya\\ai threat"
  python main.py

What it does:
  ✓ Detects all 5 integrated datasets automatically
  ✓ Loads default Friday DDoS dataset
  ✓ Runs complete anomaly detection pipeline
  ✓ Generates 6+ visualizations
  ✓ Creates structured alerts
  ✓ Performs SHAP analysis
  ✓ Outputs all results

Expected runtime: 10-15 minutes
Output locations:
  results/ - Visualizations and plots
  models/ - Trained IsolationForest model
  alerts/ - Generated security alerts
  threat_detection.log - Execution log

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

OPTION 2: EXPLORE DATASETS FIRST
═══════════════════════════════════════════════════════════════════════════════

  cd "c:\\Users\\Jiya\\ai threat"
  python dataset_explorer.py

Interactive menu:
  1. List all datasets (with sizes and stats)
  2. Load & analyze specific dataset
  3. Quick preview of dataset
  4. Compare all 5 datasets side-by-side
  5. Load default dataset for pipeline
  6. Exit

Command-line shortcuts:
  python dataset_explorer.py list      # List all datasets
  python dataset_explorer.py compare   # Compare dataset statistics
  python dataset_explorer.py preview "Monday-WorkingHours.pcap_ISCX.csv"
  python dataset_explorer.py load "Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv"

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

OPTION 3: VALIDATE SETUP BEFORE RUNNING
═══════════════════════════════════════════════════════════════════════════════

  cd "c:\\Users\\Jiya\\ai threat"
  python test_pipeline.py

Checks:
  ✓ All dependencies installed
  ✓ Datasets accessible
  ✓ Output directories created
  ✓ All modules import correctly
  ✓ Data can be loaded
  ✓ Preprocessing works
  ✓ Feature engineering works
  ✓ Model training works
  ✓ Alert generation works
  ✓ Visualizations can be created

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

ADVANCED: USE DIFFERENT DATASETS
═══════════════════════════════════════════════════════════════════════════════

Modify config.py to use different dataset:

  # Current (default):
  DATASET_PATH = r"Intrusion-Detection-CICIDS2017-main\\MachineLearningCVE\\Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv"

  # Option 1: Port Scan dataset
  DATASET_PATH = r"Intrusion-Detection-CICIDS2017-main\\MachineLearningCVE\\Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv"

  # Option 2: Monday benign traffic
  DATASET_PATH = r"Intrusion-Detection-CICIDS2017-main\\MachineLearningCVE\\Monday-WorkingHours.pcap_ISCX.csv"

Then run: python main.py

Or programmatically in Python:
  from data_loader import DataLoader
  loader = DataLoader(filepath=DataLoader.get_dataset_path("Monday-WorkingHours.pcap_ISCX.csv"))
  data = loader.load_dataset()

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

DATASET FEATURES
═══════════════════════════════════════════════════════════════════════════════

All datasets contain:
  • 78 network flow features (TCP/UDP characteristics)
  • Flow duration, packet counts, byte totals
  • Protocol information (TCP, UDP, ICMP)
  • Port information (source, destination)
  • Timing statistics (inter-arrival times)
  • Binary label (Normal vs Attack)

Example features:
  - Total Forward Packets
  - Total Backward Packets
  - Total Forward Bytes
  - Total Backward Bytes
  - Flow Duration
  - Fwd IAT Mean (Inter-Arrival Time)
  - ... and 71 more

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

WEEK 5 DELIVERABLE CHECKLIST
═══════════════════════════════════════════════════════════════════════════════

For D-4 (Anomaly Detection Notebook) due May 3:
  [x] Dataset integrated - No download needed!
  [x] Data loading & inspection
  [x] Preprocessing (null removal, encoding, normalization)
  [x] Feature engineering (5 derived features)
  [x] IsolationForest model training
  [x] Model evaluation (metrics, confusion matrix)
  [x] Z-score baseline comparison
  [x] Anomaly score distribution
  [ ] Commit to GitHub
  [ ] Share with manager

Next step: python main.py

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

WEEK 6 DELIVERABLE CHECKLIST
═══════════════════════════════════════════════════════════════════════════════

For D-5 (Final Report) due May 15:
  [x] Alert generation (severity, explanations)
  [x] SHAP explainability (top features, plots)
  [x] SIEM integration proposal template
  [ ] Final presentation (15 min slides + demo)
  [ ] Final report (15+ pages)
  [ ] All appendices

Bonus:
  [ ] Test other datasets (Port Scan, Infiltration, etc.)
  [ ] Compare detection results across attack types
  [ ] Ensemble analysis

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

TROUBLESHOOTING
═══════════════════════════════════════════════════════════════════════════════

Q: "Dataset not found" error
A: Verify folder exists:
   dir "Intrusion-Detection-CICIDS2017-main\\MachineLearningCVE"

Q: "ModuleNotFoundError: No module named pandas"
A: Install dependencies:
   pip install -r requirements.txt

Q: Unicode/emoji characters causing errors
A: Run with UTF-8 encoding:
   python -c "import sys; sys.stdout.reconfigure(encoding='utf-8')" && python main.py

Q: Out of memory during training
A: Load smaller dataset or subset:
   loader = DataLoader()
   data = loader.load_dataset(nrows=50000)

Q: Process taking too long
A: Try smaller dataset:
   - Use Friday-WorkingHours-Morning.pcap_ISCX.csv (55 MB)
   - Or reduce SHAP_N_SAMPLES in config.py

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

READY TO START? Run this now:
═══════════════════════════════════════════════════════════════════════════════

  cd "c:\\Users\\Jiya\\ai threat"
  python main.py

Or explore first:
  python dataset_explorer.py

Or validate setup:
  python test_pipeline.py

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Good luck! You have everything you need. 💪

For detailed documentation, see:
  • README.md - Full technical documentation
  • DATASET_INTEGRATION.md - Dataset integration details
  • SETUP_GUIDE.py - Complete setup instructions
  • config.py - All configuration options
  
Contact your internship manager with any questions.

""")
