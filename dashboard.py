"""
================================================================================
AI-POWERED THREAT DETECTION DASHBOARD
================================================================================
Comprehensive web-based dashboard for visualizing all threat detection outputs
Displays: Alerts, Metrics, Feature Importance, Anomaly Analysis, SHAP Insights
================================================================================
"""

import os
import json
import pandas as pd
import numpy as np
from datetime import datetime
from pathlib import Path
import base64
import io
import traceback

# Flask imports
from flask import Flask, render_template_string, jsonify, request
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.backends.backend_agg import FigureCanvasAgg as FigureCanvas

# Project imports
from config import *
from utils import setup_logging, load_model
from data_loader import DataLoader
from alerts import AlertGenerator
import logging

# Initialize Flask app
app = Flask(__name__)
app.config['JSON_SORT_KEYS'] = False

# Setup logging
logger = setup_logging()

# Global data store
dashboard_data = {
    'alerts': [],
    'metrics': {},
    'features': [],
    'dataset_stats': {},
    'model_info': {},
    'visualizations': {}
}

def load_dashboard_data():
    """Load all available data for the dashboard"""
    global dashboard_data
    
    try:
        # Load alerts
        alerts_file = os.path.join('alerts', 'alerts_detailed.json')
        if os.path.exists(alerts_file):
            with open(alerts_file, 'r') as f:
                dashboard_data['alerts'] = json.load(f)
        
        # Load metrics from log if available
        metrics_file = os.path.join('results', 'metrics.json')
        if os.path.exists(metrics_file):
            with open(metrics_file, 'r') as f:
                dashboard_data['metrics'] = json.load(f)
        
        # Load feature importance
        features_file = os.path.join('results', 'shap_feature_importance.csv')
        if os.path.exists(features_file):
            features_df = pd.read_csv(features_file)
            dashboard_data['features'] = features_df.to_dict('records')[:10]
        
        # Load dataset stats
        stats_file = os.path.join('results', 'dataset_statistics.json')
        if os.path.exists(stats_file):
            with open(stats_file, 'r') as f:
                dashboard_data['dataset_stats'] = json.load(f)
        
        logger.info("Dashboard data loaded successfully")
        return True
    except Exception as e:
        logger.error(f"Error loading dashboard data: {str(e)}")
        return False

def generate_base64_image(fig):
    """Convert matplotlib figure to base64 string for embedding in HTML"""
    img = io.BytesIO()
    fig.savefig(img, format='png', bbox_inches='tight', dpi=80)
    img.seek(0)
    plt.close(fig)
    return base64.b64encode(img.getvalue()).decode()

def get_anomaly_score_chart():
    """Generate anomaly score distribution chart"""
    try:
        # Try to load predictions from results
        pred_file = os.path.join('results', 'predictions.json')
        if not os.path.exists(pred_file):
            return None
        
        with open(pred_file, 'r') as f:
            preds = json.load(f)
        
        scores = [p.get('anomaly_score', 0) for p in preds if isinstance(p, dict)]
        
        fig, ax = plt.subplots(figsize=(10, 5))
        ax.hist(scores, bins=50, alpha=0.7, color='steelblue', edgecolor='black')
        ax.axvline(np.mean(scores), color='red', linestyle='--', linewidth=2, label=f'Mean: {np.mean(scores):.2f}')
        ax.axvline(np.median(scores), color='green', linestyle='--', linewidth=2, label=f'Median: {np.median(scores):.2f}')
        ax.set_xlabel('Anomaly Score', fontsize=11, fontweight='bold')
        ax.set_ylabel('Frequency', fontsize=11, fontweight='bold')
        ax.set_title('Anomaly Score Distribution', fontsize=13, fontweight='bold')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        return generate_base64_image(fig)
    except Exception as e:
        logger.warning(f"Could not generate anomaly score chart: {str(e)}")
        return None

def get_alert_severity_chart():
    """Generate alert severity distribution chart"""
    try:
        if not dashboard_data['alerts']:
            return None
        
        severities = {}
        for alert in dashboard_data['alerts']:
            severity = alert.get('severity', 'UNKNOWN')
            severities[severity] = severities.get(severity, 0) + 1
        
        fig, ax = plt.subplots(figsize=(8, 5))
        colors = {'CRITICAL': '#d32f2f', 'HIGH': '#f57c00', 'MEDIUM': '#fbc02d', 'LOW': '#388e3c'}
        color_list = [colors.get(s, '#666666') for s in severities.keys()]
        
        bars = ax.bar(severities.keys(), severities.values(), color=color_list, edgecolor='black', alpha=0.8)
        ax.set_ylabel('Count', fontsize=11, fontweight='bold')
        ax.set_title('Alert Severity Distribution', fontsize=13, fontweight='bold')
        ax.grid(True, alpha=0.3, axis='y')
        
        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{int(height)}', ha='center', va='bottom', fontweight='bold')
        
        return generate_base64_image(fig)
    except Exception as e:
        logger.warning(f"Could not generate alert severity chart: {str(e)}")
        return None

def get_feature_importance_chart():
    """Generate feature importance chart"""
    try:
        if not dashboard_data['features']:
            return None
        
        features_df = pd.DataFrame(dashboard_data['features'])
        if features_df.empty:
            return None
        
        features_df = features_df.head(10)
        
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.barh(features_df['Feature'].astype(str), features_df['Importance'].astype(float), 
                color='steelblue', edgecolor='black', alpha=0.8)
        ax.set_xlabel('SHAP Mean |Value|', fontsize=11, fontweight='bold')
        ax.set_title('Top 10 Most Important Features', fontsize=13, fontweight='bold')
        ax.grid(True, alpha=0.3, axis='x')
        plt.tight_layout()
        
        return generate_base64_image(fig)
    except Exception as e:
        logger.warning(f"Could not generate feature importance chart: {str(e)}")
        return None

def get_model_performance_chart():
    """Generate model performance metrics chart"""
    try:
        metrics = dashboard_data.get('metrics', {})
        if not metrics or 'iso_forest' not in metrics:
            return None
        
        iso_metrics = metrics['iso_forest']
        metrics_names = ['Precision', 'Recall', 'F1-Score']
        metrics_values = [
            iso_metrics.get('precision', 0),
            iso_metrics.get('recall', 0),
            iso_metrics.get('f1_score', 0)
        ]
        
        fig, ax = plt.subplots(figsize=(8, 5))
        bars = ax.bar(metrics_names, metrics_values, color=['#4caf50', '#2196f3', '#ff9800'], 
                     edgecolor='black', alpha=0.8)
        ax.set_ylim(0, 1)
        ax.set_ylabel('Score', fontsize=11, fontweight='bold')
        ax.set_title('Model Performance Metrics', fontsize=13, fontweight='bold')
        ax.grid(True, alpha=0.3, axis='y')
        
        # Add value labels
        for bar, val in zip(bars, metrics_values):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{val:.2f}', ha='center', va='bottom', fontweight='bold')
        
        return generate_base64_image(fig)
    except Exception as e:
        logger.warning(f"Could not generate model performance chart: {str(e)}")
        return None

# ============================================================================
# ROUTES
# ============================================================================

@app.route('/')
def dashboard():
    """Main dashboard page"""
    try:
        # Get summary stats
        total_alerts = len(dashboard_data['alerts'])
        critical_alerts = sum(1 for a in dashboard_data['alerts'] if a.get('severity') == 'CRITICAL')
        high_alerts = sum(1 for a in dashboard_data['alerts'] if a.get('severity') == 'HIGH')
        
        # Get model metrics
        metrics = dashboard_data.get('metrics', {}).get('iso_forest', {})
        precision = metrics.get('precision', 0)
        recall = metrics.get('recall', 0)
        f1_score = metrics.get('f1_score', 0)
        
        # Get dataset stats
        dataset_stats = dashboard_data.get('dataset_stats', {})
        total_records = dataset_stats.get('total_records', 0)
        anomalies_detected = dataset_stats.get('anomalies_detected', 0)
        
        # Generate charts
        anomaly_chart = get_anomaly_score_chart()
        severity_chart = get_alert_severity_chart()
        feature_chart = get_feature_importance_chart()
        performance_chart = get_model_performance_chart()
        
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Threat Detection Dashboard</title>
            <style>
                * {{ margin: 0; padding: 0; box-sizing: border-box; }}
                
                body {{
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    min-height: 100vh;
                    padding: 20px;
                }}
                
                .container {{
                    max-width: 1400px;
                    margin: 0 auto;
                }}
                
                header {{
                    background: rgba(255, 255, 255, 0.95);
                    padding: 20px 30px;
                    border-radius: 10px;
                    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
                    margin-bottom: 30px;
                    border-left: 5px solid #d32f2f;
                }}
                
                h1 {{
                    color: #333;
                    font-size: 28px;
                    margin-bottom: 10px;
                }}
                
                .subtitle {{
                    color: #666;
                    font-size: 14px;
                }}
                
                .timestamp {{
                    color: #999;
                    font-size: 12px;
                    margin-top: 10px;
                }}
                
                .nav {{
                    display: flex;
                    gap: 15px;
                    margin-top: 15px;
                    flex-wrap: wrap;
                }}
                
                .nav a {{
                    display: inline-block;
                    padding: 8px 16px;
                    background: #667eea;
                    color: white;
                    text-decoration: none;
                    border-radius: 5px;
                    font-size: 13px;
                    transition: all 0.3s;
                }}
                
                .nav a:hover {{
                    background: #764ba2;
                    transform: translateY(-2px);
                }}
                
                .metrics-grid {{
                    display: grid;
                    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
                    gap: 20px;
                    margin-bottom: 30px;
                }}
                
                .metric-card {{
                    background: rgba(255, 255, 255, 0.95);
                    padding: 20px;
                    border-radius: 10px;
                    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
                    border-left: 4px solid;
                    transition: transform 0.3s, box-shadow 0.3s;
                }}
                
                .metric-card:hover {{
                    transform: translateY(-5px);
                    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.15);
                }}
                
                .metric-card.critical {{ border-left-color: #d32f2f; }}
                .metric-card.high {{ border-left-color: #f57c00; }}
                .metric-card.info {{ border-left-color: #2196f3; }}
                .metric-card.success {{ border-left-color: #4caf50; }}
                
                .metric-label {{
                    color: #666;
                    font-size: 13px;
                    margin-bottom: 8px;
                    text-transform: uppercase;
                    font-weight: 600;
                }}
                
                .metric-value {{
                    color: #333;
                    font-size: 32px;
                    font-weight: bold;
                }}
                
                .metric-subtext {{
                    color: #999;
                    font-size: 12px;
                    margin-top: 8px;
                }}
                
                .charts-grid {{
                    display: grid;
                    grid-template-columns: repeat(auto-fit, minmax(500px, 1fr));
                    gap: 20px;
                    margin-bottom: 30px;
                }}
                
                .chart-container {{
                    background: rgba(255, 255, 255, 0.95);
                    padding: 20px;
                    border-radius: 10px;
                    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
                }}
                
                .chart-container img {{
                    width: 100%;
                    height: auto;
                    border-radius: 5px;
                }}
                
                .alerts-section {{
                    background: rgba(255, 255, 255, 0.95);
                    padding: 20px;
                    border-radius: 10px;
                    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
                }}
                
                .section-title {{
                    font-size: 18px;
                    font-weight: bold;
                    color: #333;
                    margin-bottom: 15px;
                    border-bottom: 2px solid #667eea;
                    padding-bottom: 10px;
                }}
                
                .alert-item {{
                    display: flex;
                    align-items: center;
                    padding: 12px;
                    margin-bottom: 10px;
                    background: #f5f5f5;
                    border-radius: 5px;
                    border-left: 4px solid;
                    transition: all 0.3s;
                }}
                
                .alert-item:hover {{
                    background: #efefef;
                    transform: translateX(5px);
                }}
                
                .alert-item.critical {{ border-left-color: #d32f2f; }}
                .alert-item.high {{ border-left-color: #f57c00; }}
                .alert-item.medium {{ border-left-color: #fbc02d; }}
                .alert-item.low {{ border-left-color: #4caf50; }}
                
                .alert-badge {{
                    display: inline-block;
                    padding: 4px 12px;
                    border-radius: 20px;
                    font-size: 11px;
                    font-weight: bold;
                    color: white;
                    margin-right: 12px;
                    min-width: 80px;
                    text-align: center;
                }}
                
                .alert-badge.critical {{ background: #d32f2f; }}
                .alert-badge.high {{ background: #f57c00; }}
                .alert-badge.medium {{ background: #fbc02d; color: #333; }}
                .alert-badge.low {{ background: #4caf50; }}
                
                .alert-content {{
                    flex: 1;
                }}
                
                .alert-title {{
                    font-weight: bold;
                    color: #333;
                    margin-bottom: 4px;
                }}
                
                .alert-description {{
                    color: #666;
                    font-size: 13px;
                    margin-bottom: 4px;
                }}
                
                .alert-timestamp {{
                    color: #999;
                    font-size: 11px;
                }}
                
                .alert-score {{
                    background: #e0e0e0;
                    padding: 8px 12px;
                    border-radius: 5px;
                    font-weight: bold;
                    color: #333;
                    min-width: 80px;
                    text-align: center;
                }}
                
                .no-data {{
                    text-align: center;
                    padding: 40px 20px;
                    color: #999;
                }}
                
                footer {{
                    text-align: center;
                    color: rgba(255, 255, 255, 0.7);
                    margin-top: 30px;
                    padding: 20px;
                    font-size: 12px;
                }}
                
                @media (max-width: 768px) {{
                    .metrics-grid {{ grid-template-columns: 1fr; }}
                    .charts-grid {{ grid-template-columns: 1fr; }}
                    h1 {{ font-size: 22px; }}
                    .metric-value {{ font-size: 24px; }}
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <header>
                    <h1>⚠️ AI-Powered Threat Detection Dashboard</h1>
                    <p class="subtitle">Cybersecurity Anomaly Detection System - Real-time Alert Monitoring</p>
                    <div class="timestamp">Updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</div>
                    <div class="nav">
                        <a href="/">Dashboard</a>
                        <a href="/alerts">View All Alerts</a>
                        <a href="/metrics">Detailed Metrics</a>
                        <a href="/features">Feature Analysis</a>
                        <a href="/api/status">API Status</a>
                    </div>
                </header>
                
                <div class="metrics-grid">
                    <div class="metric-card critical">
                        <div class="metric-label">Critical Alerts</div>
                        <div class="metric-value">{critical_alerts}</div>
                        <div class="metric-subtext">Highest severity incidents</div>
                    </div>
                    
                    <div class="metric-card high">
                        <div class="metric-label">High Alerts</div>
                        <div class="metric-value">{high_alerts}</div>
                        <div class="metric-subtext">Significant threats</div>
                    </div>
                    
                    <div class="metric-card info">
                        <div class="metric-label">Total Alerts</div>
                        <div class="metric-value">{total_alerts}</div>
                        <div class="metric-subtext">Generated alerts</div>
                    </div>
                    
                    <div class="metric-card success">
                        <div class="metric-label">Model Accuracy (F1)</div>
                        <div class="metric-value">{f1_score:.2%}</div>
                        <div class="metric-subtext">IsolationForest performance</div>
                    </div>
                    
                    <div class="metric-card info">
                        <div class="metric-label">Precision</div>
                        <div class="metric-value">{precision:.2%}</div>
                        <div class="metric-subtext">True positive rate</div>
                    </div>
                    
                    <div class="metric-card info">
                        <div class="metric-label">Recall</div>
                        <div class="metric-value">{recall:.2%}</div>
                        <div class="metric-subtext">Detection rate</div>
                    </div>
                    
                    <div class="metric-card info">
                        <div class="metric-label">Records Analyzed</div>
                        <div class="metric-value">{total_records:,}</div>
                        <div class="metric-subtext">Network flows</div>
                    </div>
                    
                    <div class="metric-card high">
                        <div class="metric-label">Anomalies Found</div>
                        <div class="metric-value">{anomalies_detected:,}</div>
                        <div class="metric-subtext">Suspicious flows</div>
                    </div>
                </div>
                
                <div class="charts-grid">
                    {'<div class="chart-container"><img src="data:image/png;base64,' + anomaly_chart + '" alt="Anomaly Score Distribution"></div>' if anomaly_chart else ''}
                    {'<div class="chart-container"><img src="data:image/png;base64,' + severity_chart + '" alt="Alert Severity"></div>' if severity_chart else ''}
                    {'<div class="chart-container"><img src="data:image/png;base64,' + performance_chart + '" alt="Model Performance"></div>' if performance_chart else ''}
                    {'<div class="chart-container"><img src="data:image/png;base64,' + feature_chart + '" alt="Feature Importance"></div>' if feature_chart else ''}
                </div>
                
                <div class="alerts-section">
                    <div class="section-title">Recent Critical Alerts</div>
                    {''.join([f'''
                    <div class="alert-item {a.get('severity', 'low').lower()}">
                        <span class="alert-badge {a.get('severity', 'low').lower()}">{a.get('severity', 'UNKNOWN')}</span>
                        <div class="alert-content">
                            <div class="alert-title">Alert #{a.get('alert_id', 'N/A')}</div>
                            <div class="alert-description">{a.get('explanation', 'No explanation available')[:100]}...</div>
                            <div class="alert-timestamp">{a.get('timestamp', 'Unknown time')}</div>
                        </div>
                        <div class="alert-score">{a.get('anomaly_score', 0):.3f}</div>
                    </div>
                    ''' for a in dashboard_data['alerts'][:5]]) if dashboard_data['alerts'] else '<div class="no-data">No alerts generated yet. Run the pipeline to generate alerts.</div>'}
                </div>
                
                <footer>
                    <p>AI-Powered Threat Detection System | Cybersecurity Internship Project BWD-2026</p>
                    <p>Dataset: CICIDS2017 | Model: IsolationForest | Framework: Flask</p>
                </footer>
            </div>
        </body>
        </html>
        """
        return html
    except Exception as e:
        logger.error(f"Error rendering dashboard: {str(e)}\n{traceback.format_exc()}")
        return f"<h1>Error Loading Dashboard</h1><p>{str(e)}</p>"

@app.route('/alerts')
def alerts_page():
    """Detailed alerts page"""
    try:
        alerts_html = ""
        if dashboard_data['alerts']:
            for alert in dashboard_data['alerts']:
                severity_class = alert.get('severity', 'LOW').lower()
                alerts_html += f"""
                <div class="alert-item {severity_class}">
                    <span class="alert-badge {severity_class}">{alert.get('severity', 'UNKNOWN')}</span>
                    <div class="alert-content">
                        <div class="alert-title">Alert #{alert.get('alert_id', 'N/A')}</div>
                        <div class="alert-description"><strong>Explanation:</strong> {alert.get('explanation', 'N/A')}</div>
                        <div class="alert-description"><strong>Recommendation:</strong> {alert.get('recommended_action', 'N/A')}</div>
                        <div class="alert-timestamp">Time: {alert.get('timestamp', 'Unknown')} | Score: {alert.get('anomaly_score', 0):.4f}</div>
                    </div>
                </div>
                """
        else:
            alerts_html = '<div class="no-data">No alerts available yet.</div>'
        
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <title>All Alerts - Dashboard</title>
            <style>
                * {{ margin: 0; padding: 0; box-sizing: border-box; }}
                body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: #f5f5f5; padding: 20px; }}
                .container {{ max-width: 1000px; margin: 0 auto; }}
                header {{ background: white; padding: 20px; border-radius: 5px; margin-bottom: 20px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
                h1 {{ color: #333; }}
                .back-link {{ color: #667eea; text-decoration: none; margin-top: 10px; }}
                .alerts-section {{ background: white; padding: 20px; border-radius: 5px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
                .alert-item {{ display: flex; padding: 15px; margin-bottom: 15px; background: #f9f9f9; border-radius: 5px; border-left: 4px solid; }}
                .alert-item.critical {{ border-left-color: #d32f2f; }}
                .alert-item.high {{ border-left-color: #f57c00; }}
                .alert-item.medium {{ border-left-color: #fbc02d; }}
                .alert-item.low {{ border-left-color: #4caf50; }}
                .alert-badge {{ display: inline-block; padding: 5px 15px; border-radius: 20px; font-size: 11px; font-weight: bold; color: white; margin-right: 15px; min-width: 90px; text-align: center; }}
                .alert-badge.critical {{ background: #d32f2f; }}
                .alert-badge.high {{ background: #f57c00; }}
                .alert-badge.medium {{ background: #fbc02d; color: #333; }}
                .alert-badge.low {{ background: #4caf50; }}
                .alert-content {{ flex: 1; }}
                .alert-title {{ font-weight: bold; color: #333; margin-bottom: 5px; }}
                .alert-description {{ color: #666; font-size: 13px; margin-bottom: 5px; line-height: 1.4; }}
                .alert-timestamp {{ color: #999; font-size: 12px; }}
                .no-data {{ text-align: center; padding: 40px 20px; color: #999; }}
            </style>
        </head>
        <body>
            <div class="container">
                <header>
                    <h1>Security Alerts - Detailed View</h1>
                    <p style="color: #666; margin-top: 10px;">Total Alerts: {len(dashboard_data['alerts'])}</p>
                    <a href="/" class="back-link">← Back to Dashboard</a>
                </header>
                <div class="alerts-section">
                    {alerts_html}
                </div>
            </div>
        </body>
        </html>
        """
        return html
    except Exception as e:
        return f"<h1>Error</h1><p>{str(e)}</p>"

@app.route('/metrics')
def metrics_page():
    """Detailed metrics page"""
    try:
        metrics = dashboard_data.get('metrics', {})
        iso_metrics = metrics.get('iso_forest', {})
        zscore_metrics = metrics.get('z_score', {})
        
        metrics_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <title>Metrics - Dashboard</title>
            <style>
                * {{ margin: 0; padding: 0; box-sizing: border-box; }}
                body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: #f5f5f5; padding: 20px; }}
                .container {{ max-width: 1000px; margin: 0 auto; }}
                header {{ background: white; padding: 20px; border-radius: 5px; margin-bottom: 20px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
                h1 {{ color: #333; }}
                .back-link {{ color: #667eea; text-decoration: none; margin-top: 10px; }}
                .metrics-section {{ background: white; padding: 20px; border-radius: 5px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); margin-bottom: 20px; }}
                .section-title {{ font-size: 16px; font-weight: bold; color: #333; margin-bottom: 15px; border-bottom: 2px solid #667eea; padding-bottom: 10px; }}
                .metrics-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; }}
                .metric {{ background: #f9f9f9; padding: 15px; border-radius: 5px; border-left: 3px solid #667eea; }}
                .metric-name {{ color: #666; font-size: 13px; margin-bottom: 8px; text-transform: uppercase; }}
                .metric-value {{ font-size: 24px; font-weight: bold; color: #333; }}
            </style>
        </head>
        <body>
            <div class="container">
                <header>
                    <h1>Detailed Performance Metrics</h1>
                    <a href="/" class="back-link">← Back to Dashboard</a>
                </header>
                
                <div class="metrics-section">
                    <div class="section-title">IsolationForest Model Performance</div>
                    <div class="metrics-grid">
                        <div class="metric">
                            <div class="metric-name">Precision</div>
                            <div class="metric-value">{iso_metrics.get('precision', 0):.4f}</div>
                        </div>
                        <div class="metric">
                            <div class="metric-name">Recall</div>
                            <div class="metric-value">{iso_metrics.get('recall', 0):.4f}</div>
                        </div>
                        <div class="metric">
                            <div class="metric-name">F1-Score</div>
                            <div class="metric-value">{iso_metrics.get('f1_score', 0):.4f}</div>
                        </div>
                        <div class="metric">
                            <div class="metric-name">Accuracy</div>
                            <div class="metric-value">{iso_metrics.get('accuracy', 0):.4f}</div>
                        </div>
                    </div>
                </div>
                
                <div class="metrics-section">
                    <div class="section-title">Confusion Matrix (IsolationForest)</div>
                    <div class="metrics-grid">
                        <div class="metric">
                            <div class="metric-name">True Positives</div>
                            <div class="metric-value">{iso_metrics.get('true_positives', 0)}</div>
                        </div>
                        <div class="metric">
                            <div class="metric-name">True Negatives</div>
                            <div class="metric-value">{iso_metrics.get('true_negatives', 0)}</div>
                        </div>
                        <div class="metric">
                            <div class="metric-name">False Positives</div>
                            <div class="metric-value">{iso_metrics.get('false_positives', 0)}</div>
                        </div>
                        <div class="metric">
                            <div class="metric-name">False Negatives</div>
                            <div class="metric-value">{iso_metrics.get('false_negatives', 0)}</div>
                        </div>
                    </div>
                </div>
                
                <div class="metrics-section">
                    <div class="section-title">Z-Score Baseline Comparison</div>
                    <div class="metrics-grid">
                        <div class="metric">
                            <div class="metric-name">Precision</div>
                            <div class="metric-value">{zscore_metrics.get('precision', 0):.4f}</div>
                        </div>
                        <div class="metric">
                            <div class="metric-name">Recall</div>
                            <div class="metric-value">{zscore_metrics.get('recall', 0):.4f}</div>
                        </div>
                        <div class="metric">
                            <div class="metric-name">F1-Score</div>
                            <div class="metric-value">{zscore_metrics.get('f1_score', 0):.4f}</div>
                        </div>
                    </div>
                </div>
            </div>
        </body>
        </html>
        """
        return metrics_html
    except Exception as e:
        return f"<h1>Error</h1><p>{str(e)}</p>"

@app.route('/features')
def features_page():
    """Feature importance page"""
    try:
        features_html = ""
        if dashboard_data['features']:
            for idx, feature in enumerate(dashboard_data['features'], 1):
                features_html += f"""
                <tr>
                    <td style="padding: 10px; border-bottom: 1px solid #ddd;">{idx}</td>
                    <td style="padding: 10px; border-bottom: 1px solid #ddd;"><strong>{feature.get('Feature', 'N/A')}</strong></td>
                    <td style="padding: 10px; border-bottom: 1px solid #ddd;">{feature.get('Importance', 0):.6f}</td>
                </tr>
                """
        else:
            features_html = '<tr><td colspan="3" style="padding: 20px; text-align: center; color: #999;">No feature data available</td></tr>'
        
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <title>Features - Dashboard</title>
            <style>
                * {{ margin: 0; padding: 0; box-sizing: border-box; }}
                body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: #f5f5f5; padding: 20px; }}
                .container {{ max-width: 1000px; margin: 0 auto; }}
                header {{ background: white; padding: 20px; border-radius: 5px; margin-bottom: 20px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
                h1 {{ color: #333; }}
                .back-link {{ color: #667eea; text-decoration: none; margin-top: 10px; }}
                .features-section {{ background: white; padding: 20px; border-radius: 5px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
                table {{ width: 100%; border-collapse: collapse; }}
                th {{ background: #667eea; color: white; padding: 12px; text-align: left; font-weight: bold; }}
                td {{ padding: 10px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <header>
                    <h1>Top Features by SHAP Importance</h1>
                    <p style="color: #666; margin-top: 10px;">Mean absolute SHAP values</p>
                    <a href="/" class="back-link">← Back to Dashboard</a>
                </header>
                <div class="features-section">
                    <table>
                        <thead>
                            <tr>
                                <th style="width: 50px;">Rank</th>
                                <th>Feature Name</th>
                                <th style="width: 150px;">Importance Score</th>
                            </tr>
                        </thead>
                        <tbody>
                            {features_html}
                        </tbody>
                    </table>
                </div>
            </div>
        </body>
        </html>
        """
        return html
    except Exception as e:
        return f"<h1>Error</h1><p>{str(e)}</p>"

@app.route('/api/status')
def api_status():
    """API status endpoint"""
    return jsonify({
        'status': 'running',
        'timestamp': datetime.now().isoformat(),
        'alerts_count': len(dashboard_data['alerts']),
        'metrics_available': bool(dashboard_data['metrics']),
        'features_available': bool(dashboard_data['features']),
        'dataset_stats_available': bool(dashboard_data['dataset_stats'])
    })

# ============================================================================
# MAIN
# ============================================================================

if __name__ == '__main__':
    print("\n" + "="*80)
    print("LOADING THREAT DETECTION DASHBOARD")
    print("="*80)
    
    # Load all data
    print("[INFO] Loading dashboard data from results...")
    load_dashboard_data()
    
    print("[OK] Dashboard ready!")
    print("\n" + "="*80)
    print("DASHBOARD READY FOR ACCESS")
    print("="*80)
    print(f"[URL] http://127.0.0.1:5000")
    print(f"[TIME] {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("\nPress Ctrl+C to stop the server")
    print("="*80 + "\n")
    
    # Run Flask app
    try:
        app.run(debug=False, host='127.0.0.1', port=5000)
    except Exception as e:
        print(f"[ERROR] Dashboard failed to start: {str(e)}")
        logger.error(f"Dashboard error: {str(e)}\n{traceback.format_exc()}")
