# Architecture

## Overview

This project runs a decoy SSH service (a "honeypot") on a public cloud instance to attract and record real attacker activity, then processes those recordings into structured threat intelligence — with a real-time alert firing the moment anyone logs in.

## Data Flow

```
                    ┌─────────────────────┐
                    │   Attacker (internet) │
                    └──────────┬───────────┘
                               │ SSH connection attempt (port 2222)
                               ▼
                    ┌─────────────────────┐
                    │   AWS EC2 Instance    │
                    │   Ubuntu 24.04 LTS    │
                    │                       │
                    │  ┌─────────────────┐  │
                    │  │ Cowrie Honeypot │  │
                    │  │  (fake SSH svc) │  │
                    │  └────────┬────────┘  │
                    │           │            │
                    │           ▼            │
                    │  var/log/cowrie/       │
                    │     cowrie.json        │
                    └───────────┬────────────┘
                                │
                                ▼
                    ┌─────────────────────┐
                    │  CloudWatch Agent     │
                    │  (ships log file)     │
                    └───────────┬───────────┘
                                ▼
                    ┌─────────────────────┐
                    │ CloudWatch Log Group  │
                    │ cowrie-honeypot-logs  │
                    └───────────┬───────────┘
                                ▼
                    ┌─────────────────────┐
                    │ Subscription Filter   │
                    │ pattern: "cowrie.login"│
                    └───────────┬───────────┘
                                ▼
                    ┌─────────────────────┐
                    │   AWS Lambda          │
                    │ honeypot-login-notifier│
                    │  (Python 3.14)        │
                    └───────────┬───────────┘
                                ▼
                    ┌─────────────────────┐
                    │   Amazon SNS Topic    │
                    │ honeypot-login-alerts │
                    └───────────┬───────────┘
                                ▼
                    ┌─────────────────────┐
                    │  Email Notification   │
                    │   (to analyst inbox)  │
                    └─────────────────────┘
```

## Components

| Component | Purpose |
|---|---|
| **Cowrie** | Emulates an SSH server, logging every connection, login attempt, and command an attacker types, without giving them a real shell or real system access |
| **AWS EC2** | Hosts the honeypot on an isolated cloud instance, kept separate from any personal or production infrastructure |
| **CloudWatch Agent** | Ships the local `cowrie.json` log file to CloudWatch Logs in near real-time |
| **CloudWatch Subscription Filter** | Watches the log group for any line matching `cowrie.login`, and invokes Lambda immediately when found |
| **AWS Lambda** | Decodes the compressed CloudWatch Logs event, extracts the login details (IP, username, password, status), and publishes a formatted message to SNS |
| **Amazon SNS** | Delivers the alert as an email to the analyst — typically within 10–30 seconds of the actual login attempt |
| **Analysis scripts** (`log_parser.py`, `ioc_extractor.py`) | Run on-demand (or on a schedule) against the raw log file to produce structured CSV output for deeper analysis and reporting |

## Why this design

- **Serverless alerting** (Lambda + SNS) means there's no long-running polling process to maintain or that could silently die — the alert path is entirely event-driven
- **Separating live alerting from batch analysis** keeps the real-time path fast and simple, while the CSV-based pipeline supports deeper, offline investigation without adding latency to the alert
- **Isolating the honeypot on its own EC2 instance** ensures that even if an attacker did find a way to escape the emulated shell (Cowrie is not a real shell, so this is extremely unlikely), no real infrastructure or data would be exposed
