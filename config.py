"""
Configuration module for AI-Powered Threat Detection Pipeline
Stores all constants and hyperparameters
"""

# Dataset Configuration
DATASET_FOLDER = r"Intrusion-Detection-CICIDS2017-main\MachineLearningCVE"
DATASET_PATH = r"Intrusion-Detection-CICIDS2017-main\MachineLearningCVE\Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv"
ALTERNATIVE_DATASET = "NSL-KDD"
DATASET_URL = "https://www.unb.ca/cic/datasets/ids-2017.html"

# Available datasets in folder (can be used for ensemble analysis)
AVAILABLE_DATASETS = [
    "Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv",
    "Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv",
    "Friday-WorkingHours-Morning.pcap_ISCX.csv",
    "Monday-WorkingHours.pcap_ISCX.csv",
    "Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv"
]

# Model Configuration
MODEL_CONTAMINATION = 0.05  # Assume 5% anomalies (tunable)
MODEL_RANDOM_STATE = 42
MODEL_N_ESTIMATORS = 100

# Preprocessing Configuration
TEST_SIZE = 0.2
RANDOM_STATE = 42
SCALER_TYPE = "StandardScaler"

# Feature Engineering
DERIVED_FEATURES = [
    "bytes_per_packet",
    "packet_rate",
    "protocol_ratio"
]

# Alert Configuration
ALERT_THRESHOLD_ANOMALY_SCORE = 0.5
ALERT_THRESHOLD_Z_SCORE = 2.0

# SHAP Configuration
SHAP_N_SAMPLES = 100
SHAP_MAX_DISPLAY = 10

# Visualization Configuration
PLOT_DPI = 100
PLOT_FIGSIZE = (12, 6)
PLOT_STYLE = "seaborn-v0_8-darkgrid"

# Logging Configuration
LOG_LEVEL = "INFO"
LOG_FILE = "threat_detection.log"

# Output Directory
OUTPUT_DIR = "results/"
MODEL_DIR = "models/"
ALERTS_DIR = "alerts/"
REPORTS_DIR = "reports/"
