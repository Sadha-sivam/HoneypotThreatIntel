# Configuration Guide

## Cowrie configuration (`cowrie/etc/cowrie.cfg`)

Key settings worth customizing:

| Setting | Purpose | Suggested value |
|---|---|---|
| `hostname` | The hostname the fake shell presents | Something generic, e.g. `prod-webserver-01` — avoid anything that signals "honeypot" |
| `listen_endpoints` | Port Cowrie listens on | Default `tcp:2222:interface=0.0.0.0` |
| `[shell]` filesystem | Fake filesystem contents attackers see | Default fake filesystem is fine for most use cases; can be customized in `share/cowrie/fs.pickle` |

## `scripts/lambda_function.py` environment variables

| Variable | Description |
|---|---|
| `SNS_TOPIC_ARN` | The ARN of the SNS topic to publish login alerts to. Set this under Lambda → Configuration → Environment variables. **Never hardcode this in the source file.** |

## `scripts/enrich_threat_feed.py`

Requires an AbuseIPDB API key, passed as a command-line argument:
```bash
python enrich_threat_feed.py --input ioc_database.csv --api-key YOUR_ABUSEIPDB_KEY
```
Get a free API key at [abuseipdb.com](https://www.abuseipdb.com/) (free tier supports limited daily lookups).

**Do not commit API keys to the repository.** Pass them as command-line arguments or environment variables at runtime.

## AWS resources checklist

| Resource | Name used in this project | Notes |
|---|---|---|
| IAM Role | `cowrie-cloudwatch-role` | Attached to the EC2 instance; grants `CloudWatchAgentServerPolicy` |
| CloudWatch Log Group | `cowrie-honeypot-logs` | Receives shipped Cowrie logs |
| Lambda Function | `honeypot-login-notifier` | Parses login events, publishes to SNS |
| SNS Topic | `honeypot-login-alerts` | Delivers email alerts |
| Security Group | Custom (e.g. `launch-wizard-2`) | Port 22 restricted to admin IP; port 2222 open to `0.0.0.0/0` |

## Security notes

- Never expose the honeypot's real SSH management port (22) to `0.0.0.0/0` — restrict it to your own IP
- Never commit `.pem` key files, API keys, or `.cfg` files containing credentials to the repository (see `.gitignore`)
- Rotate the AbuseIPDB key and any AWS credentials if they are ever accidentally exposed
