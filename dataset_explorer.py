"""
Dataset Explorer - Interactive tool for CICIDS2017 integrated dataset
Helps select and analyze different datasets
"""

import os
import pandas as pd
from data_loader import DataLoader
from config import DATASET_FOLDER

def explore_datasets():
    """Interactively explore available datasets"""
    
    print("\n" + "="*80)
    print("🔍 CICIDS2017 INTEGRATED DATASET EXPLORER")
    print("="*80)
    
    # List available datasets
    datasets = DataLoader.list_available_datasets()
    
    if not datasets:
        print("\n❌ No datasets found!")
        return
    
    print("\n" + "-"*80)
    print("SELECT A DATASET")
    print("-"*80)
    
    for idx, (filename, size) in enumerate(datasets, 1):
        print(f"\n{idx}. {filename}")
        print(f"   Size: {size:.2f} MB")
        
        # Show quick stats
        try:
            filepath = os.path.join(DATASET_FOLDER, filename)
            df = pd.read_csv(filepath, nrows=5)  # Read just first 5 rows for stats
            print(f"   Columns: {len(df.columns)}")
            
            # Load full to count rows (only for size estimation)
            full_file_size = os.path.getsize(filepath)
            est_rows = (full_file_size / (5 * df.memory_usage(deep=True).sum())) * 5
            print(f"   Est. Rows: {est_rows:,.0f}")
        except Exception as e:
            print(f"   Error reading file: {str(e)[:50]}")
    
    print("\n" + "-"*80)
    
    # Interactive selection
    choice = input(f"\nEnter dataset number (1-{len(datasets)}) [default: 1]: ").strip()
    
    try:
        choice_idx = int(choice) - 1 if choice else 0
        if 0 <= choice_idx < len(datasets):
            selected = datasets[choice_idx][0]
            return selected
        else:
            print("Invalid choice, using default (1)")
            return datasets[0][0]
    except ValueError:
        print("Invalid input, using default (1)")
        return datasets[0][0]

def load_and_analyze(dataset_name):
    """Load selected dataset and show analysis"""
    
    print("\n" + "="*80)
    print(f"📊 ANALYZING: {dataset_name}")
    print("="*80)
    
    try:
        filepath = DataLoader.get_dataset_path(dataset_name)
        
        # Load with progress indication
        print(f"\n⏳ Loading {dataset_name}...")
        print("   This may take a moment for large files...\n")
        
        loader = DataLoader(filepath=filepath)
        data = loader.load_dataset()
        
        # Run inspection
        loader.inspect_dataset()
        
        return data
    
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        return None

def quick_preview(dataset_name, nrows=10):
    """Show quick preview of dataset"""
    
    try:
        filepath = DataLoader.get_dataset_path(dataset_name)
        df = pd.read_csv(filepath, nrows=nrows)
        
        print("\n" + "="*80)
        print(f"PREVIEW: {dataset_name} (first {nrows} rows)")
        print("="*80)
        
        print(f"\nShape: {len(df)} rows × {len(df.columns)} columns")
        print(f"\nColumns ({len(df.columns)}):")
        for i, col in enumerate(df.columns, 1):
            print(f"  {i:2d}. {col}")
        
        print(f"\nFirst few rows:")
        print(df.head(3).to_string())
        
        return df
    
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return None

def compare_datasets():
    """Compare statistics across all datasets"""
    
    print("\n" + "="*80)
    print("📈 DATASET COMPARISON")
    print("="*80)
    
    datasets = DataLoader.list_available_datasets()
    
    if not datasets:
        return
    
    print("\nLoading dataset information...")
    
    comparison_data = []
    
    for filename, size in datasets:
        try:
            filepath = os.path.join(DATASET_FOLDER, filename)
            
            # Read just first 1000 rows to estimate
            df_sample = pd.read_csv(filepath, nrows=1000)
            
            # Estimate total rows
            file_size_bytes = os.path.getsize(filepath)
            sample_size_bytes = df_sample.memory_usage(deep=True).sum()
            estimated_rows = int((file_size_bytes / sample_size_bytes) * 1000)
            
            # Count classes if label exists
            label_cols = [col for col in df_sample.columns if 'label' in col.lower()]
            if label_cols:
                classes = df_sample[label_cols[0]].nunique()
            else:
                classes = 0
            
            comparison_data.append({
                'Dataset': filename,
                'Size (MB)': f"{size:.2f}",
                'Est. Rows': f"{estimated_rows:,}",
                'Columns': len(df_sample.columns),
                'Classes': classes
            })
        
        except Exception as e:
            comparison_data.append({
                'Dataset': filename,
                'Size (MB)': f"{size:.2f}",
                'Est. Rows': 'Error',
                'Columns': 'Error',
                'Classes': 'Error'
            })
    
    # Display comparison
    comparison_df = pd.DataFrame(comparison_data)
    print("\n" + comparison_df.to_string(index=False))
    
    print("\n✓ Dataset comparison complete!")

def main_menu():
    """Interactive menu system"""
    
    while True:
        print("\n" + "="*80)
        print("CICIDS2017 DATASET EXPLORER - MAIN MENU")
        print("="*80)
        print("\n1. List available datasets")
        print("2. Load and analyze a dataset")
        print("3. Quick preview of a dataset")
        print("4. Compare all datasets")
        print("5. Load default dataset for pipeline (Friday DDoS)")
        print("6. Exit")
        
        choice = input("\nSelect option (1-6): ").strip()
        
        if choice == '1':
            DataLoader.list_available_datasets()
        
        elif choice == '2':
            selected = explore_datasets()
            if selected:
                load_and_analyze(selected)
        
        elif choice == '3':
            selected = explore_datasets()
            if selected:
                quick_preview(selected)
        
        elif choice == '4':
            compare_datasets()
        
        elif choice == '5':
            print("\nLoading default dataset (Friday-WorkingHours-Afternoon-DDos)...")
            load_and_analyze("Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv")
            print("\n✓ Ready to run: python main.py")
        
        elif choice == '6':
            print("\nGoodbye! 👋")
            break
        
        else:
            print("Invalid choice, please try again.")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == 'list':
            DataLoader.list_available_datasets()
        
        elif command == 'compare':
            compare_datasets()
        
        elif command == 'preview':
            if len(sys.argv) > 2:
                quick_preview(sys.argv[2])
            else:
                print("Usage: python dataset_explorer.py preview <dataset_name>")
        
        elif command == 'load':
            if len(sys.argv) > 2:
                load_and_analyze(sys.argv[2])
            else:
                print("Usage: python dataset_explorer.py load <dataset_name>")
        
        else:
            print(f"Unknown command: {command}")
            print("\nUsage:")
            print("  python dataset_explorer.py list       # List datasets")
            print("  python dataset_explorer.py compare    # Compare datasets")
            print("  python dataset_explorer.py preview <name>  # Preview dataset")
            print("  python dataset_explorer.py load <name>     # Load & analyze")
            print("  python dataset_explorer.py              # Interactive menu")
    
    else:
        # Run interactive menu
        main_menu()
