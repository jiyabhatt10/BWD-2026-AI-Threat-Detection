"""
SIEM Integration Proposal - Week 6 Deliverable Template
Integration with Microsoft Sentinel and Splunk
"""

SIEM_INTEGRATION_PROPOSAL = """

================================================================================
SIEM INTEGRATION PROPOSAL
AI-Powered Threat Detection Pipeline
Cybersecurity Internship - Phase 3 (Week 6)
================================================================================

1. INTRODUCTION & OBJECTIVES
================================================================================

This proposal outlines the technical integration strategy for deploying the 
AI-Powered Threat Detection Pipeline within enterprise Security Information 
and Event Management (SIEM) systems. The pipeline's anomaly detection model 
and alert generation system are designed to enhance threat visibility and 
response capabilities in real-time monitoring environments.

Key Objectives:
- Seamless integration with Microsoft Sentinel and Splunk platforms
- Real-time anomaly detection on network flow data
- Structured alert escalation based on severity levels
- Automated incident response workflows
- Centralized log correlation and forensics


2. ARCHITECTURE & DATA FLOW
================================================================================

┌─────────────────────────────────────────────────────────────────────────┐
│                    NETWORK INTRUSION DATA SOURCES                      │
│  (Firewalls, IDS/IPS, Network Sensors, Packet Captures)                │
└──────────────────────────────┬──────────────────────────────────────────┘
                               │
                               ▼
        ┌──────────────────────────────────────────┐
        │  Data Collection & Parsing Layer         │
        │  • Log aggregation                       │
        │  • Format standardization (CEF/JSON)     │
        │  • Initial filtering & deduplication     │
        └──────────┬───────────────────────────────┘
                   │
                   ▼
        ┌──────────────────────────────────────────┐
        │  AI-Powered Detection Engine             │
        │  • Preprocessing & normalization         │
        │  • Feature engineering                   │
        │  • IsolationForest model inference       │
        │  • Anomaly score calculation             │
        └──────────┬───────────────────────────────┘
                   │
                   ▼
        ┌──────────────────────────────────────────┐
        │  Alert Generation & Enrichment           │
        │  • Severity classification               │
        │  • SHAP explainability                   │
        │  • Contextual enrichment                 │
        │  • Alert formatting (JSON/CEF)           │
        └──────────┬───────────────────────────────┘
                   │
         ┌─────────┴─────────┐
         │                   │
         ▼                   ▼
    MICROSOFT SENTINEL      SPLUNK
    • Analytics Engine      • Search & Reports
    • Incidents             • Dashboards
    • Automated Response    • Alert Routing
    • SOAR Integration      • Custom Workflows


3. INTEGRATION WITH MICROSOFT SENTINEL
================================================================================

3.1 DATA CONNECTORS

The pipeline integrates with Sentinel through custom data connectors:

a) Log Analytics Agent Connector
   - Collects network logs from source endpoints
   - Sends to Log Analytics workspace
   - Format: CEF (Common Event Format) / Syslog

b) Direct REST API Integration
   - Python client pushes alerts via REST API
   - Endpoint: https://<workspace-id>.ods.opinsights.azure.com/api/logs
   - Authentication: Shared Key authorization

c) Azure Event Hub Connector
   - High-throughput alert streaming
   - Recommended for >10,000 alerts/day
   - Namespace: <custom-namespace>.servicebus.windows.net

3.2 ALERT FORMAT FOR SENTINEL

Analytics Rule Query (KQL - Kusto Query Language):

```kusto
let anomaly_alerts = externaldata(
    alert_id: int,
    timestamp: datetime,
    severity: string,
    anomaly_score: real,
    explanation: string,
    source_id: string,
    recommended_action: string
)
[@"https://<storage-account>.blob.core.windows.net/alerts/alerts.csv"]
with (format="csv", ignoreFirstRecord=True);

anomaly_alerts
| where severity in ("HIGH", "CRITICAL")
| where anomaly_score > 0.75
| summarize AlertCount = count() by severity, recommended_action
| render columnchart
```

3.3 INCIDENT CREATION & ESCALATION

Automation Rule Configuration:

1. Trigger: Alert severity = "CRITICAL"
2. Action: Create Incident with priority "High"
3. Auto-enrichment:
   - Add SHAP feature explanations as comments
   - Tag: "NetworkIntrusion", "AI_Detection"
   - Assign to: SOC Lead on-call

4. OSINT Enrichment:
   - IP reputation lookup (AbuseIPDB API)
   - Domain reputation (URLhaus)
   - Threat intelligence correlation (MISP)

3.4 SOAR INTEGRATION (Azure Logic Apps)

Automated Response Workflow:

```
1. Alert received (severity >= HIGH)
   │
   ├─ Collect flow details (source IP, destination IP, port, protocol)
   │
   ├─ Query threat intelligence
   │  ├─ Is source IP known malicious? (AlienVault OTX)
   │  ├─ Is destination a C&C server? (Shodan API)
   │  └─ Any related indicators of compromise (IOCs)?
   │
   ├─ Decision: Block or Investigate?
   │  ├─ If HIGH confidence malicious:
   │  │  └─ AUTO-BLOCK: Add to firewall blocklist
   │  │     (Palo Alto Networks, Cisco ASA via API)
   │  │
   │  └─ If MEDIUM confidence suspicious:
   │     └─ CREATE INVESTIGATION: Assign to analyst
   │        • Capture full flow capture (PCAP)
   │        • Perform reverse DNS lookups
   │        • Query network telemetry (NetFlow/sFlow)
   │
   └─ Send notification
      ├─ Slack/Teams message to SOC channel
      ├─ Email to incident commander
      └─ Create ticket in ServiceNow
```


4. INTEGRATION WITH SPLUNK
================================================================================

4.1 DATA INPUT CONFIGURATION

Splunk inputs.conf for Pipeline Alert Stream:

```ini
[http://anomaly_detection_alerts]
disabled = 0
port = 8088
token = <splunk-hec-token>
source = anomaly_detection_pipeline
sourcetype = ai:anomaly:alert
index = security_alerts
event_interval = 1
connection_timeout = 20
read_timeout = 300
```

4.2 ALERT FORMAT FOR SPLUNK

Sample JSON Event (Splunk HTTP Event Collector format):

```json
{
  "time": 1683129135.123,
  "source": "anomaly_detection_pipeline",
  "sourcetype": "ai:anomaly:alert",
  "event": {
    "alert_id": 1,
    "timestamp": "2026-05-03T14:32:15Z",
    "severity": "HIGH",
    "anomaly_score": 0.8756,
    "raw_score": -0.5234,
    "true_label": 1,
    "explanation": "Anomaly detected. Top features: Total_Fwd_Packets, Flow_Duration",
    "source_id": "flow_000001",
    "recommended_action": "Escalate to security team",
    "features": {
      "total_fwd_packets": 1234,
      "flow_duration": 5600,
      "total_backward_bytes": 45678,
      "protocol": 6,
      "source_ip": "192.168.1.100",
      "destination_ip": "10.0.0.50"
    }
  }
}
```

4.3 SPLUNK SEARCHES & DASHBOARDS

a) Detection Dashboard - SPL Query:

```
sourcetype="ai:anomaly:alert"
| stats count as AlertCount, avg(anomaly_score) as AvgScore by severity
| rename AlertCount as "Alert Count", AvgScore as "Avg Anomaly Score"
```

b) Top Anomalous Flows - SPL Query:

```
sourcetype="ai:anomaly:alert"
| top limit=10 source_id by anomaly_score
| fields source_id, anomaly_score, explanation, recommended_action
```

c) Severity Distribution - SPL Visualization:

```
sourcetype="ai:anomaly:alert"
| stats count by severity
| viz type=pie
```

4.4 ALERT ROUTING & ESCALATION

Splunk Alert Trigger Settings:

```
Condition: 
- anomaly_score > 0.8 
- severity in (HIGH, CRITICAL)
- result count > 0

Actions:
1. Send Email
   - To: soc-team@company.com
   - Subject: [ALERT] Network Intrusion Detected - Score: $anomaly_score$
   
2. Create ServiceNow Incident
   - Priority: 2 (High)
   - Assignment Group: SOC Team
   - Description: $explanation$

3. Post to Slack
   - Channel: #security-alerts
   - Message: "🚨 INTRUSION ALERT [Score: $anomaly_score$] - $recommended_action$"

4. Webhook Integration (Custom API)
   - URL: https://api.company.com/incidents/create
   - Method: POST
   - Payload: {alert_id, severity, anomaly_score, explanation, recommended_action}
```


5. CEF (COMMON EVENT FORMAT) SPECIFICATION
================================================================================

All alerts are formatted in CEF for universal compatibility:

```
CEF:0|SecurityAI|ThreatDetection|1.0|1000|NetworkIntrusion|<severity>|
src=<source_ip> 
dst=<destination_ip> 
spt=<source_port> 
dpt=<destination_port> 
proto=<protocol> 
act=<action>
anomaly_score=<score>
explanation=<explanation>
top_features=<feature1:value1,feature2:value2>
```

Example CEF Message:

```
CEF:0|SecurityAI|ThreatDetection|1.0|1000|NetworkIntrusion|8|
src=192.168.1.100 dst=10.0.0.50 spt=49152 dpt=445 proto=tcp 
act=Escalate 
anomaly_score=0.876
explanation=Suspicious SMB traffic with unusual packet patterns
top_features=Total_Fwd_Packets:1234,Flow_Duration:5600,Total_Backward_Bytes:45678
```


6. AUTOMATED RESPONSE PLAYBOOKS
================================================================================

Playbook 1: HIGH Severity Alert Response

```
1. Alert Triggered (anomaly_score > 0.75, severity = HIGH)
   │
   ├─ Capture Full Packet Capture (PCAP)
   │  └─ tcpdump -i <interface> -w flow_<flow_id>.pcap
   │
   ├─ Query Network Telemetry
   │  ├─ Full NetFlow records for conversation
   │  ├─ DNS resolution history
   │  └─ Firewall rule logs
   │
   ├─ Perform Threat Intelligence Check
   │  ├─ IP reputation (AbuseIPDB, Shodan)
   │  ├─ Domain reputation (VirusTotal)
   │  └─ Known IOC correlation
   │
   ├─ Decision Point: Confidence Level?
   │  │
   │  ├─ HIGH (>0.95): Auto-block source IP
   │  │  └─ Add to firewall blocklist (immediate)
   │  │     Add to WAF blacklist (15 min delay)
   │  │
   │  ├─ MEDIUM (0.7-0.95): Escalate to analyst
   │  │  └─ Create investigation ticket
   │  │     Increase monitoring sensitivity
   │  │     Prepare incident response team
   │  │
   │  └─ LOW (<0.7): Log and monitor
   │     └─ Add to watchlist
   │        Continue standard monitoring
   │
   └─ Notify & Document
      ├─ Send Slack alert to SOC channel
      ├─ Email incident commander
      ├─ Create ticket in ITSM system
      └─ Attach evidence (PCAP, logs, analysis)
```

Playbook 2: CRITICAL Severity Alert Response

```
1. Immediate Actions
   ├─ Page on-call Security Manager
   ├─ Engage Incident Commander
   └─ Activate Incident Response Team

2. Containment
   ├─ Isolate affected endpoint (optional, based on risk)
   ├─ Block source/destination IPs at perimeter
   ├─ Enable enhanced logging on affected systems
   └─ Preserve forensic evidence

3. Investigation
   ├─ Full system forensics (volatile memory dump)
   ├─ Analyze PCAP for payload/exploits
   ├─ Check for lateral movement indicators
   ├─ Query DNS/proxy logs for C&C communication
   └─ Search for related alerts in past 7 days

4. Communication
   ├─ Notify affected system owners
   ├─ Brief executive leadership
   ├─ Prepare external communication if needed
   └─ Document timeline for post-incident review

5. Recovery
   ├─ Patch/harden affected systems
   ├─ Update firewall rules
   ├─ Deploy compensating controls
   └─ Re-baseline monitoring
```


7. PERFORMANCE & MONITORING
================================================================================

7.1 Key Performance Indicators (KPIs)

Metric                          Target          Threshold
───────────────────────────────────────────────────────────────
Detection Latency               < 5 seconds     Warning: > 10s
False Positive Rate             < 5%            Alert: > 10%
Model Accuracy (F1-Score)       > 0.85          Warning: < 0.80
Alert Processing Time           < 2 seconds     Alert: > 5s
SIEM Ingestion Rate             > 99.9%         Alert: < 99%
Mean Time to Detect (MTTD)      < 60 seconds    Target KPI
Mean Time to Respond (MTTR)     < 15 minutes    Target KPI

7.2 Health Dashboard

```
Metrics to Track in Splunk/Sentinel:
- Pipeline CPU/Memory utilization
- Model prediction latency
- Alert queue depth
- SIEM connectivity status
- Data loss percentage
- Feature extraction success rate
```


8. SECURITY & GOVERNANCE
================================================================================

8.1 Access Control

- SIEM Console Access: Role-Based Access Control (RBAC)
  * SOC Analysts: Read/View alerts
  * SOC Manager: Escalation/Investigation
  * Security Lead: Configuration/Tuning
  * Admin: Full system access

- API Authentication:
  * API Keys (Splunk HEC tokens, Sentinel API keys)
  * OAuth 2.0 for third-party integrations
  * Mutual TLS (mTLS) for service-to-service

8.2 Data Classification

- Sensitivity: Confidential (Internal Use Only)
- Retention: 90 days (alerts), 1 year (investigations)
- Encryption: AES-256 in transit (TLS 1.2+), at rest
- Compliance: GDPR, HIPAA (if applicable)

8.3 Audit Logging

All integration events logged:
- Who accessed alert data (timestamp, user, IP)
- What alerts were modified/dismissed
- When automated actions were taken
- Why (justification/business reason)

Example Audit Log:
```
2026-05-03 14:35:22 | UserID: analyst01 | Action: ViewAlert | AlertID: 1234 | 
SourceIP: 10.0.0.100 | Result: Success
```


9. IMPLEMENTATION TIMELINE
================================================================================

Week 1: Setup & Configuration
  ├─ Set up Sentinel/Splunk test environment
  ├─ Configure data connectors & ingestion
  ├─ Test alert format compatibility
  └─ Validate data flow

Week 2: Integration & Testing
  ├─ Deploy Python connector scripts
  ├─ Create analytics rules & searches
  ├─ Test alert generation & escalation
  ├─ Validate SOAR workflows
  └─ Performance testing

Week 3: Tuning & Optimization
  ├─ Fine-tune detection thresholds
  ├─ Optimize alert deduplication
  ├─ Refine escalation logic
  └─ Dashboard customization

Week 4: Pilot & Validation
  ├─ Pilot with SOC team (24-hour monitoring)
  ├─ Gather feedback & iterate
  ├─ Validate metrics & KPIs
  └─ Documentation & training

Week 5+: Production Deployment
  ├─ Production environment deployment
  ├─ Ongoing monitoring & optimization
  ├─ Regular tuning & updates
  └─ Incident response integration


10. COST ESTIMATION
================================================================================

Component                    Unit Cost        Annual Cost
──────────────────────────────────────────────────────────
Microsoft Sentinel          $2-4/GB/month     $24,000 - $48,000
Splunk Enterprise           License-based     $50,000 - $100,000
Azure Infrastructure        Compute/Storage   $5,000 - $10,000
Third-party APIs (TI)       Per request       $2,000 - $5,000
SOC Team (3 FTE)            Salary-based      $225,000 - $300,000
────────────────────────────────────────────────────────────
TOTAL ANNUAL INVESTMENT                      $306,000 - $463,000

ROI Metrics:
- Reduced MTTD from 4 hours → 60 seconds (96% improvement)
- Reduced MTTR from 8 hours → 15 minutes (97% improvement)
- Prevented breach: Estimated $2-5M savings
- Compliance violations prevented: Estimated $1M+ savings


11. RECOMMENDATIONS FOR IMPLEMENTATION
================================================================================

Short Term (0-3 months):
✓ Deploy in parallel with existing SIEM (don't replace)
✓ Start with non-critical network segments
✓ Manual review of all HIGH/CRITICAL alerts initially
✓ Gather false positive feedback for tuning

Medium Term (3-6 months):
✓ Expand to all network segments
✓ Implement automated SOAR workflows (medium confidence)
✓ Integrate with firewall/endpoint platforms
✓ Train SOC team on new alerting paradigm

Long Term (6-12 months):
✓ Full automation for low-false-positive rules
✓ Integration with threat intelligence platforms
✓ Machine learning model retraining (quarterly)
✓ Extend to cloud workloads (AWS/Azure/GCP)


12. REFERENCES & DOCUMENTATION
================================================================================

- Microsoft Sentinel Documentation:
  https://docs.microsoft.com/en-us/azure/sentinel/

- Splunk SIEM Documentation:
  https://docs.splunk.com/Documentation/Splunk/

- CEF Format Specification:
  https://www.cisa.gov/uscert/security-publications

- MITRE ATT&CK Framework:
  https://attack.mitre.org/

- IsolationForest Research:
  Liu et al., "Isolation Forest," IEEE Transactions on Knowledge 
  and Data Engineering, 2008

================================================================================
END OF PROPOSAL
================================================================================

Next Steps:
1. Present to Security Leadership
2. Review with SIEM team for feasibility
3. Schedule proof-of-concept (POC) in test environment
4. Plan phased rollout timeline
5. Allocate resources for implementation

Contact: [Your Name] | [Manager Name] | Date: May 2026
"""

# Save proposal to file
if __name__ == "__main__":
    with open("SIEM_Integration_Proposal.txt", "w") as f:
        f.write(SIEM_INTEGRATION_PROPOSAL)
    
    print("✓ SIEM Integration Proposal template created!")
    print("  Location: SIEM_Integration_Proposal.txt")
    print("\nEdit this template with:")
    print("  - Your company's actual SIEM setup")
    print("  - Specific endpoint URLs and API keys")
    print("  - Integration team contact information")
    print("  - Detailed cost estimates for your environment")
