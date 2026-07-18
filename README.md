# 🍯 Honeypot Threat Intelligence Lab

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.x-blue.svg)](https://www.python.org/)
[![AWS](https://img.shields.io/badge/Cloud-AWS-orange.svg)](https://aws.amazon.com/)
[![Cowrie](https://img.shields.io/badge/Honeypot-Cowrie-black.svg)](https://github.com/cowrie/cowrie)

A hands-on threat intelligence lab that deploys a real, internet-facing SSH honeypot on AWS to **capture, analyze, and report on live attacker behavior** — with serverless, real-time email alerting the moment anyone logs in.

Built to demonstrate practical blue-team, cloud security, and threat-intelligence skills using **real captured attack data**, not simulated or synthetic examples.

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Architecture](#️-architecture)
- [Features](#-features)
- [Tech Stack](#️-tech-stack)
- [Folder Structure](#-folder-structure)
- [Requirements](#-requirements)
- [Installation & Setup](#-installation--setup)
- [Configuration](#-configuration)
- [Usage / Workflow](#-usage--workflow)
- [Real Findings](#-real-findings-sample-run)
- [Defensive Recommendations](#️-defensive-recommendations)
- [Screenshots](#-screenshots)
- [Roadmap](#-roadmap)
- [Safety & Ethics](#️-safety--ethics)
- [Acknowledgements](#-acknowledgements)
- [Author](#-author)
- [License](#-license)

---

## 🎯 Overview

This project answers a simple question: **what actually happens when you expose a fake SSH server to the internet?**

A decoy SSH service (powered by [Cowrie](https://github.com/cowrie/cowrie)) is deployed on an AWS EC2 instance and left publicly reachable. Real attackers and automated scanners find it, probe it, and sometimes log in and explore. Every connection, login attempt, and command is captured, piped through a serverless alerting pipeline for real-time notification, and processed into structured indicators of compromise (IOCs) and a written threat report.

**Goals:**
- Capture real attacker behavior in a safe, isolated environment
- Build a real-time alerting pipeline using serverless AWS services
- Turn raw log data into structured, actionable threat intelligence
- Produce defensive recommendations grounded in observed, real-world TTPs

---

## 🏗️ Architecture

```
Attacker (internet)
        │
        ▼
  AWS EC2 (Ubuntu 24.04)
        │
   Cowrie Honeypot (port 2222, fake SSH)
        │
        ▼
  cowrie.json (session/command logs)
        │
        ▼
  CloudWatch Agent → CloudWatch Log Group
        │
        ▼
  Subscription Filter ("cowrie.login")
        │
        ▼
     AWS Lambda (parses event)
        │
        ▼
      Amazon SNS Topic
        │
        ▼
   Email alert to analyst
```

**Parallel offline analysis pipeline:**
```
cowrie.json → log_parser.py → parsed_events.csv → ioc_extractor.py → ioc_database.csv
```

See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for a full breakdown of each component and the design rationale.

---

## 🚀 Features

- ✅ **Live honeypot deployment** on AWS EC2 using Cowrie, emulating a real SSH service
- ✅ **Real attacker data capture** — connection metadata, login attempts, full command sessions
- ✅ **Serverless real-time alerting** — CloudWatch → Lambda → SNS → Email, firing within seconds
- ✅ **Automated log parsing** — raw JSON logs converted into structured CSV
- ✅ **IOC extraction** — attacker IPs grouped by first/last seen, event count, and commands used
- ✅ **Threat intelligence reporting** — attacker behavior mapped to MITRE ATT&CK-style TTPs
- ✅ **Threat-feed enrichment support** — optional AbuseIPDB reputation lookups

---

## 🛠️ Tech Stack

| Category | Technology |
|---|---|
| Honeypot | [Cowrie](https://github.com/cowrie/cowrie) (SSH/Telnet emulation) |
| Cloud hosting | AWS EC2 (Ubuntu 24.04 LTS, t3.micro) |
| Log shipping | AWS CloudWatch Agent + CloudWatch Logs |
| Event-driven alerting | AWS Lambda (Python 3.14) + Amazon SNS |
| Analysis & scripting | Python 3, pandas |
| Threat enrichment | AbuseIPDB API |

---

## 📁 Folder Structure

```
HoneypotThreatIntel/
├── README.md
├── LICENSE
├── CONTRIBUTING.md
├── requirements.txt
├── .gitignore
│
├── docs/
│   ├── ARCHITECTURE.md        # Detailed architecture & design rationale
│   ├── SETUP_GUIDE.md         # Full step-by-step deployment walkthrough
│   └── CONFIGURATION.md       # Config reference & environment variables
│
├── scripts/
│   ├── deploy_honeypot.sh     # Automates Cowrie installation
│   ├── log_parser.py          # Parses cowrie.json into structured CSV
│   ├── ioc_extractor.py       # Extracts unique IOCs from parsed events
│   ├── enrich_threat_feed.py  # Enriches IPs via AbuseIPDB
│   └── lambda_function.py     # Serverless login-alert handler
│
├── analysis/
│   ├── parsed_events.csv      # Sample parsed event data (real capture)
│   └── ioc_database.csv       # Sample extracted IOC database (real capture)
│
├── reports/
│   └── attacker_behavior_report.md  # Full written threat report
│
└── assets/
    └── screenshots/           # Redacted/cropped screenshots of the live deployment
```

---

## 📦 Requirements

- An AWS account (free tier is sufficient)
- Python 3.9+
- Basic command-line familiarity

Python dependencies:
```
pandas>=2.0.0
requests>=2.31.0
boto3>=1.34.0
```

Install with:
```bash
pip install -r requirements.txt
```

---

## ⚙️ Installation & Setup

Full step-by-step instructions (including exact AWS Console click-paths) are in [`docs/SETUP_GUIDE.md`](docs/SETUP_GUIDE.md). Quick summary:

```bash
# 1. Clone this repo
git clone https://github.com/Sadha-sivam/HoneypotThreatIntel.git
cd HoneypotThreatIntel

# 2. On your EC2 instance: install Cowrie
sudo apt update && sudo apt install -y git python3-venv python3-pip
git clone https://github.com/cowrie/cowrie.git
cd cowrie
python3 -m venv cowrie-env
source cowrie-env/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
pip install -e .
cowrie init
cowrie start

# 3. Verify it's listening on port 2222
ss -tulnp | grep 2222
```

Then follow [`docs/SETUP_GUIDE.md`](docs/SETUP_GUIDE.md) Parts 3–4 to wire up CloudWatch, Lambda, and SNS for real-time alerting.

---

## 🔧 Configuration

See [`docs/CONFIGURATION.md`](docs/CONFIGURATION.md) for the full reference, including:
- Cowrie config options (`etc/cowrie.cfg`)
- Required Lambda environment variables (`SNS_TOPIC_ARN`)
- AbuseIPDB API key setup for `enrich_threat_feed.py`
- A checklist of all AWS resources this project provisions

**Security note:** never commit `.pem` files, API keys, or filled-in `.cfg` files to version control. The included `.gitignore` covers the common cases.

---

## 🔄 Usage / Workflow

1. **Deploy** the honeypot on EC2 (see Setup Guide)
2. **Let it run** — real internet scanners typically discover an open port within hours to a couple of days
3. **Get alerted instantly** whenever someone logs in, via the Lambda → SNS → email pipeline
4. **Run the analysis pipeline** periodically to turn raw logs into structured data:
   ```bash
   cd scripts
   python log_parser.py --input ../var/log/cowrie/cowrie.json --output ../analysis/parsed_events.csv
   python ioc_extractor.py --input ../analysis/parsed_events.csv --output ../analysis/ioc_database.csv
   ```
5. **Enrich IOCs** with reputation data (optional):
   ```bash
   python enrich_threat_feed.py --input ../analysis/ioc_database.csv --api-key YOUR_ABUSEIPDB_KEY
   ```
6. **Write up findings** — update `reports/attacker_behavior_report.md` with observed patterns and recommendations

---

## 📊 Real Findings (Sample Run)

During the initial observation window, the honeypot captured **3 unique external sources**:

| Source IP | Events | Behavior |
|---|---|---|
| `27.60.167.244` | 18 | Full interactive session — logged in, then ran recon commands (`whoami`, `ls -la`, directory traversal into `/root` and `/etc`) |
| `8.156.83.235` | 7 | Sent a malformed SSH packet before disconnecting — automated scanner/fuzzer signature |
| `86.54.31.32` | 2 | Sub-second connect/disconnect — consistent with mass internet-wide port scanning |

The full write-up, including a command-by-command breakdown and MITRE ATT&CK mapping, is in [`reports/attacker_behavior_report.md`](reports/attacker_behavior_report.md).

---

## 🛡️ Defensive Recommendations

Based on observed attacker TTPs:

- Disable password-based SSH authentication; enforce key-based auth only
- Move SSH off the default port 22 where feasible, or front it with a bastion host/VPN
- Rate-limit and monitor authentication attempts for common weak credential pairs
- Alert immediately on any successful login from an unrecognized IP (as implemented here)
- Restrict outbound traffic from production systems to limit post-access reconnaissance value

---

## 📸 Screenshots

| Screenshot | Description |
|---|---|
| ![EC2 instance running](assets/screenshots/01_ec2_instance_running.png) | Honeypot EC2 instance (`Bitterpot-lab`) running and passing all status checks |
| ![Security group rules](assets/screenshots/02_security_groups.png) | Inbound rules: port 2222 open to the internet, management SSH restricted |
| ![Instance summary](assets/screenshots/03_instance_summary.png) | EC2 instance network summary (sensitive identifiers redacted) |
| ![Simulated attacker shell](assets/screenshots/04_attacker_shell_simulation.png) | Verifying the honeypot's fake shell responds convincingly to a test login |
| ![Live honeypot logs](assets/screenshots/05_honeypot_live_logs.png) | Real-time Cowrie JSON logs showing genuine external connection attempts |
| ![Email alert](assets/screenshots/06_email_alert_notification.png) | Real-time SNS email alert triggered by a login event |
| ![IOC extraction output](assets/screenshots/07_ioc_extraction_output.png) | Running the analysis pipeline — parsing logs and extracting structured IOCs |
| ![Lambda function code](assets/screenshots/08_lambda_function_code.png) | The deployed Lambda function that powers real-time alerting |
| ![SNS dashboard](assets/screenshots/09_sns_dashboard.png) | Amazon SNS topic and subscription overview |

*All screenshots have had AWS account IDs, IP addresses, and other identifying details redacted or cropped.*

---

## 🗺️ Roadmap

- [ ] Add a Kibana/Grafana dashboard for visualizing attack trends over time
- [ ] Extend threat-feed enrichment to VirusTotal and Shodan
- [ ] Containerize the full stack with Docker Compose
- [ ] Add scheduled automated reporting (daily/weekly digest via Lambda)
- [ ] Add Slack/Discord alert channel as an alternative to email

Contributions welcome — see [`CONTRIBUTING.md`](CONTRIBUTING.md).

---

## ⚠️ Safety & Ethics

- The honeypot was deployed on an **isolated cloud instance**, never on a home network or any system holding real data
- **No payloads or files uploaded by attackers were ever executed or opened**
- All analysis in this repository is performed on **log data only**
- This project is intended for **educational and defensive research purposes**. Deploying honeypots on infrastructure you don't own or control, or in violation of your cloud provider's acceptable use policy, is out of scope and not endorsed by this project
- Sensitive identifiers (AWS account IDs, private IPs, personal file paths, email addresses) have been redacted from all documentation and screenshots in this repository

---

## 🙏 Acknowledgements

- [Cowrie](https://github.com/cowrie/cowrie) — the open-source SSH/Telnet honeypot this project is built on
- [The Honeynet Project](https://www.honeynet.org/) — foundational research and community resources on honeypot deployment and analysis
- [AbuseIPDB](https://www.abuseipdb.com/) — IP reputation data used for optional threat-feed enrichment
- [MITRE ATT&CK](https://attack.mitre.org/) — framework referenced for mapping observed attacker behavior

---

## 👨‍💻 Author

**Sadhasivam**
Cybersecurity enthusiast focused on threat intelligence, cloud security, and blue-team defense.

- LinkedIn: [linkedin.com/in/sadhasivam-mr](https://www.linkedin.com/in/sadhasivam-mr/)
- GitHub: [github.com/Sadha-sivam](https://github.com/Sadha-sivam)
- Email: [sadhasivam7172@gmail.com](mailto:sadhasivam7172@gmail.com)

---

## 📜 License

This project is licensed under the [MIT License](LICENSE).
