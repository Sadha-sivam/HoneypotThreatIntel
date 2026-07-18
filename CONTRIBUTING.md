# Contributing

Contributions, issues, and feature suggestions are welcome.

## How to contribute

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature-name`
3. Make your changes
4. Commit with a clear message: `git commit -m "Add: short description of change"`
5. Push to your fork and open a Pull Request

## Ideas for extending this project

- Add threat-feed enrichment for more sources (VirusTotal, Shodan, GreyNoise)
- Build a Kibana or Grafana dashboard for visualizing attack trends over time
- Add a Slack/Discord alerting option alongside the existing SNS email alert
- Containerize the Cowrie + analysis pipeline with Docker Compose
- Add automated daily/weekly report generation via a scheduled Lambda

## Code style

- Python scripts follow standard PEP 8 formatting
- Keep functions small and single-purpose
- Document any new environment variables or configuration in `docs/CONFIGURATION.md`

## Reporting issues

Please open a GitHub Issue with a clear description, steps to reproduce (if applicable), and relevant log output (with any IPs, credentials, or account IDs redacted).
