"""
log_parser.py
Parses Cowrie's cowrie.json log file into a clean CSV of events.
"""

import json
import argparse
import pandas as pd

def parse_logs(input_path, output_path):
    events = []
    with open(input_path, "r") as f:
        for line in f:
            try:
                entry = json.loads(line)
                events.append({
                    "timestamp": entry.get("timestamp"),
                    "src_ip": entry.get("src_ip"),
                    "event_id": entry.get("eventid"),
                    "username": entry.get("username"),
                    "password": entry.get("password"),
                    "input": entry.get("input"),
                    "message": entry.get("message"),
                })
            except json.JSONDecodeError:
                continue

    df = pd.DataFrame(events)
    df.to_csv(output_path, index=False)
    print(f"[+] Parsed {len(df)} events -> {output_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Parse Cowrie honeypot logs")
    parser.add_argument("--input", required=True, help="Path to cowrie.json")
    parser.add_argument("--output", required=True, help="Path to output CSV")
    args = parser.parse_args()
    parse_logs(args.input, args.output)
