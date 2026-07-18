# Attacker Behavior Report

**Lab:** Honeypot Threat Intelligence Lab
**Analyst:** Sadhasivam
**Period covered:** 2026-07-17 – 2026-07-18 (initial 24-hour observation window)
**Honeypot:** Cowrie (fake SSH service, port 2222) on AWS EC2, fronted as `prod-webserver-01`

---

## 1. Summary

During the observation window, the honeypot logged connection attempts from **3 unique external IP addresses**, ranging from brief automated port-scan touches to a full interactive session with manual-style filesystem enumeration. The most notable session (`27.60.167.244`) authenticated successfully and executed a 10-step reconnaissance sequence consistent with an attacker (or script) confirming access and searching for sensitive files.

## 2. Top Attacker Sources

| IP Address | Events | Behavior Summary |
|---|---|---|
| `27.60.167.244` | 18 | Successful login, full interactive recon session |
| `8.156.83.235` | 7 | Sent a malformed SSH packet, disconnected — automated scanner/fuzzer signature |
| `86.54.31.32` | 2 | Brief connect/disconnect (~194ms) — consistent with a mass internet-wide port scanner |

## 3. Common Commands Observed

From the `27.60.167.244` session, in execution order:

| Command | Likely Intent |
|---|---|
| `whoami` | Confirm the privilege level of the compromised account |
| `ls -la` | Enumerate current directory contents |
| `cd ..` (x2) | Navigate up to filesystem root |
| `ls` | List root-level directories |
| `cd root` / `ls -la` | Attempt to inspect the root user's home directory |
| `cd ..` | Return to filesystem root |
| `cd etc` / `ls` | Enumerate `/etc` — typically searched for config files, credentials, and cron jobs |

## 4. Attack Patterns / TTPs

This session matches a classic **post-access enumeration pattern**, broadly aligned with MITRE ATT&CK techniques:

- **T1078 – Valid Accounts:** successful authentication using weak/guessable credentials (`test` / `anonyous`)
- **T1033 – System Owner/User Discovery:** `whoami`
- **T1083 – File and Directory Discovery:** repeated `ls`, `ls -la`, directory traversal into `/root` and `/etc`

The short-lived sessions from `8.156.83.235` and `86.54.31.32` are consistent with **mass internet scanning** (e.g., Shodan/Censys-style crawlers or botnet propagation scanners) rather than targeted, manual attacks — they connected, exchanged SSH version/handshake data, and disconnected within milliseconds to a few seconds without authenticating.

## 5. Attack Timeline

```
2026-07-18 00:44 UTC  →  86.54.31.32   connects, disconnects (194ms)     [scanner]
2026-07-18 01:51 UTC  →  8.156.83.235  connects, malformed packet (1.7s) [scanner/fuzzer]
2026-07-18 04:24 UTC  →  27.60.167.244 LOGIN SUCCESS (test/anonyous)
2026-07-18 04:25 UTC  →  27.60.167.244 recon commands executed (whoami, ls, cd)
2026-07-18 04:29 UTC  →  27.60.167.244 session closed (~5 min duration)
```

## 6. Defensive Recommendations

- **Disable password authentication** on any internet-facing SSH service; enforce key-based auth only
- **Move SSH off port 22** where operationally feasible, or place it behind a bastion host / VPN
- **Rate-limit and monitor login attempts** — flag any account testing common weak credential pairs (`test`/`anonyous` and similar)
- **Alert immediately on successful logins from unrecognized IPs** — implemented here via the Lambda + SNS pipeline, which notified the analyst within seconds of the `27.60.167.244` login
- **Restrict outbound traffic** from production hosts to reduce the impact of any successful post-access reconnaissance

## 7. Indicators of Compromise (IOCs)

See [`analysis/ioc_database.csv`](../analysis/ioc_database.csv) for the full structured list of observed source IPs, event counts, and commands.
