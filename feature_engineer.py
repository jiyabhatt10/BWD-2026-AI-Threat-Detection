"""
Feature Engineering Module
Creates derived features for anomaly detection
"""

import pandas as pd
import numpy as np
from utils import get_logger, safe_divide

logger = get_logger(__name__)

class FeatureEngineer:
    """Create and manage derived features"""
    
    def __init__(self, data):
        self.data = data.copy()
        self.derived_features = []
        self.logger = get_logger(__name__)
    
    def create_bytes_per_packet_feature(self):
        """
        Feature 1: Bytes Per Packet
        Derived from: Total Forward Bytes / Total Forward Packets
        Represents the average size of packets in forward direction
        """
        try:
            # Try multiple column name variations
            forward_bytes_col = None
            forward_packets_col = None
            
            for col in self.data.columns:
                col_lower = col.lower().strip()
                if 'total forward bytes' in col_lower or 'total fwd bytes' in col_lower:
                    forward_bytes_col = col
                if 'total forward packets' in col_lower or 'total fwd packets' in col_lower:
                    forward_packets_col = col
            
            if forward_bytes_col and forward_packets_col:
                self.data['bytes_per_packet'] = self.data[forward_bytes_col] / (
                    self.data[forward_packets_col] + 1e-6
                )
                self.data['bytes_per_packet'].replace([np.inf, -np.inf], 0, inplace=True)
                self.derived_features.append('bytes_per_packet')
                self.logger.info("Created feature: bytes_per_packet")
                return True
        except Exception as e:
            self.logger.warning(f"Could not create bytes_per_packet: {str(e)}")
        return False
    
    def create_packet_rate_feature(self):
        """
        Feature 2: Packet Rate
        Derived from: Total Packets / Flow Duration (packets per second)
        Represents the intensity of network traffic
        """
        try:
            # Try multiple column name variations
            total_packets_col = None
            duration_col = None
            
            for col in self.data.columns:
                col_lower = col.lower().strip()
                if ('total packets' in col_lower or 'totlen' in col_lower) and 'fwd' not in col_lower and 'bwd' not in col_lower:
                    total_packets_col = col
                if 'flow duration' in col_lower or 'duration' in col_lower:
                    duration_col = col
            
            if total_packets_col and duration_col:
                self.data['packet_rate'] = self.data[total_packets_col] / (
                    self.data[duration_col] + 1e-6
                )
                self.data['packet_rate'].replace([np.inf, -np.inf], 0, inplace=True)
                self.derived_features.append('packet_rate')
                self.logger.info("Created feature: packet_rate")
                return True
        except Exception as e:
            self.logger.warning(f"Could not create packet_rate: {str(e)}")
        return False
    
    def create_protocol_ratio_feature(self):
        """
        Feature 3: Protocol Ratio
        Derived from: Ratio of TCP/UDP packets
        Represents protocol distribution in traffic
        """
        try:
            # Try multiple column name variations
            protocol_col = None
            
            for col in self.data.columns:
                col_lower = col.lower().strip()
                if 'protocol' in col_lower:
                    protocol_col = col
            
            if protocol_col:
                # Create binary indicator for TCP (protocol 6)
                self.data['protocol_ratio'] = (self.data[protocol_col] == 6).astype(int)
                self.derived_features.append('protocol_ratio')
                self.logger.info("Created feature: protocol_ratio")
                return True
        except Exception as e:
            self.logger.warning(f"Could not create protocol_ratio: {str(e)}")
        return False
    
    def create_flow_statistics_features(self):
        """
        Feature 4: Forward/Backward Ratio
        Represents asymmetry in network traffic
        """
        try:
            fwd_bytes_col = None
            bwd_bytes_col = None
            
            for col in self.data.columns:
                col_lower = col.lower().strip()
                if 'total forward bytes' in col_lower or 'total fwd bytes' in col_lower:
                    fwd_bytes_col = col
                if 'total backward bytes' in col_lower or 'total bwd bytes' in col_lower:
                    bwd_bytes_col = col
            
            if fwd_bytes_col and bwd_bytes_col:
                self.data['traffic_asymmetry'] = (
                    self.data[fwd_bytes_col] / (self.data[bwd_bytes_col] + 1e-6)
                )
                self.data['traffic_asymmetry'].replace([np.inf, -np.inf], 0, inplace=True)
                self.derived_features.append('traffic_asymmetry')
                self.logger.info("Created feature: traffic_asymmetry")
                return True
        except Exception as e:
            self.logger.warning(f"Could not create traffic_asymmetry: {str(e)}")
        return False
    
    def create_inter_arrival_time_feature(self):
        """
        Feature 5: Inter-Arrival Time Statistics
        Represents timing patterns in traffic
        """
        try:
            fwd_iat_col = None
            
            for col in self.data.columns:
                col_lower = col.lower().strip()
                if 'fwd iat' in col_lower and 'std' in col_lower:
                    fwd_iat_col = col
            
            if fwd_iat_col:
                self.data['iat_variability'] = self.data[fwd_iat_col]
                self.derived_features.append('iat_variability')
                self.logger.info("Created feature: iat_variability")
                return True
        except Exception as e:
            self.logger.warning(f"Could not create iat_variability: {str(e)}")
        return False
    
    def engineer_features(self):
        """
        Execute full feature engineering pipeline
        Creates multiple derived features
        """
        print("\n" + "="*80)
        print("FEATURE ENGINEERING PIPELINE")
        print("="*80)
        
        # First, ensure all columns are numeric except label columns
        # Convert any non-numeric columns to numeric if possible
        for col in self.data.columns:
            if 'label' not in col.lower() and 'class' not in col.lower():
                try:
                    if self.data[col].dtype == 'object':
                        self.data[col] = pd.to_numeric(self.data[col], errors='coerce')
                        self.data[col] = self.data[col].fillna(self.data[col].mean())
                except:
                    pass
        
        features_created = []
        
        print("\n[1/5] Creating bytes_per_packet...")
        if self.create_bytes_per_packet_feature():
            features_created.append('bytes_per_packet')
        
        print("[2/5] Creating packet_rate...")
        if self.create_packet_rate_feature():
            features_created.append('packet_rate')
        
        print("[3/5] Creating protocol_ratio...")
        if self.create_protocol_ratio_feature():
            features_created.append('protocol_ratio')
        
        print("[4/5] Creating traffic_asymmetry...")
        if self.create_flow_statistics_features():
            features_created.append('traffic_asymmetry')
        
        print("[5/5] Creating iat_variability...")
        if self.create_inter_arrival_time_feature():
            features_created.append('iat_variability')
        
        print(f"\n✓ Feature Engineering complete!")
        print(f"  Derived features created: {len(features_created)}")
        print(f"  Features: {', '.join(features_created)}")
        print(f"  Total features now: {len(self.data.columns)}")
        print("="*80)
        
        return self.data
    
    def get_derived_features(self):
        """Get list of derived feature names"""
        return self.derived_features
    
    def get_engineered_data(self):
        """Get the data with engineered features"""
        return self.data

if __name__ == "__main__":
    # Example usage
    from data_loader import DataLoader
    from preprocessor import Preprocessor
    
    loader = DataLoader()
    data = loader.load_dataset()
    
    preprocessor = Preprocessor(data)
    preprocessor.preprocess()
    data = preprocessor.get_processed_data()
    
    engineer = FeatureEngineer(data)
    engineered_data = engineer.engineer_features()
    
    print(f"\nEngineered data shape: {engineered_data.shape}")
    print(f"Derived features: {engineer.get_derived_features()}")
