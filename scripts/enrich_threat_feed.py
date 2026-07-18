"""
enrich_threat_feed.py
Checks attacker IPs against AbuseIPDB to enrich the IOC database with reputation data.
"""

import argparse
import time
import requests
import pandas as pd

def enrich_ips(input_path, api_key, output_path):
    df = pd.read_csv(input_path)
    abuse_scores = []
    countries = []

    for ip in df["src_ip"]:
        try:
            resp = requests.get(
                "https://api.abuseipdb.com/api/v2/check",
                headers={"Key": api_key, "Accept": "application/json"},
                params={"ipAddress": ip, "maxAgeInDays": 90}
            )
            data = resp.json().get("data", {})
            abuse_scores.append(data.get("abuseConfidenceScore"))
            countries.append(data.get("countryCode"))
        except Exception:
            abuse_scores.append(None)
            countries.append(None)
        time.sleep(1)  # respect API rate limits

    df["abuse_confidence_score"] = abuse_scores
    df["country"] = countries
    df.to_csv(output_path, index=False)
    print(f"[+] Enriched {len(df)} IPs -> {output_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Enrich IOC database with AbuseIPDB reputation data")
    parser.add_argument("--input", required=True, help="Path to IOC CSV")
    parser.add_argument("--api-key", required=True, help="AbuseIPDB API key")
    parser.add_argument("--output", help="Output path (defaults to overwrite input)")
    args = parser.parse_args()
    enrich_ips(args.input, args.api_key, args.output or args.input)
