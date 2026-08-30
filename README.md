# 🧠 NetSage AI — Network Troubleshooting Assistant

NetSage AI is a **rule-based network troubleshooting assistant** designed for Cisco/Packet Tracer labs. It analyzes network symptoms and command-output evidence to identify likely root causes, recommend diagnostic commands, and provide safe troubleshooting steps.

## 🚀 Features

* 🧠 **Automated Diagnosis** — Identifies common Cisco networking issues using predefined troubleshooting rules.
* 🔍 **Evidence-Based Analysis** — Uses the supplied network evidence to determine the most likely fault.
* 📊 **Interactive Dashboard** — Displays cases, issue types, severity, and OSI layer distribution.
* 🛠️ **Diagnostic Commands** — Suggests Cisco/host commands to verify the suspected problem.
* 🛡️ **Responsible AI** — Requires human review before any configuration change.
* 🧪 **30 Test Cases** — Covers VLAN, DHCP, DNS, routing, ACL, NAT, OSPF, STP, HSRP, and other networking issues.
* ✅ **100% Dataset Match** — All 30 cases match the expected faults under the project's rule-based evaluation.

## 🛠️ Technologies

* **Python**
* **HTML / CSS / JavaScript**
* **CSV**
* **Cisco Networking**
* **Rule-Based AI**

## 📁 Project Structure

```text
NetSage-AI/
│
├── ai.py
├── checker.py
├── dashboard.py
├── dashboard.html
├── cases.csv
├── responsible_ai_log.csv
├── diagnose_prompt.md
└── checker_sample_output.txt
```

## ▶️ How to Run

Run all test cases:

```bash
python ai.py --all
```

Run a specific case:

```bash
python ai.py C001
```

Run the dashboard:

```bash
python dashboard.py
```

## 🧠 Diagnosis Workflow

```text
Network Symptom
      ↓
Evidence Analysis
      ↓
Root Cause
      ↓
Confidence
      ↓
Diagnostic Command
      ↓
Recommended Fix
      ↓
Human Review
      ↓
Retest
```

## 🛡️ Responsible AI

NetSage AI follows a **human-in-the-loop approach**. The system does not automatically apply network configuration changes. Every diagnosis must be verified and approved by a human before changes are made.

## 📊 Evaluation

The project currently achieves:

**30/30 cases — 100% dataset-level evaluation match**

This evaluation measures the rule-based diagnosis against the expected faults in the dataset and does not represent real-world network diagnostic accuracy.

## 🎯 Future Improvements

* Integrate an LLM for flexible diagnosis
* Add RAG using Cisco documentation
* Support uploaded `show` command outputs
* Add network topology visualization
* Expand the troubleshooting dataset
* Improve automated testing

## 👨‍💻 Author

**Vikash Kumar**
