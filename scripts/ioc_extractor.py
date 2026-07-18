"""
ioc_extractor.py
Extracts unique attacker IPs and commands from parsed events to build an IOC database.
"""

import argparse
import pandas as pd

def extract_iocs(input_path, output_path):
    df = pd.read_csv(input_path)

    ioc_df = df.groupby("src_ip").agg(
        first_seen=("timestamp", "min"),
        last_seen=("timestamp", "max"),
        total_events=("event_id", "count"),
        commands_used=("input", lambda x: "; ".join(sorted(set(str(i) for i in x if pd.notna(i)))))
    ).reset_index()

    ioc_df.to_csv(output_path, index=False)
    print(f"[+] Extracted {len(ioc_df)} unique IOCs -> {output_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Extract IOCs from parsed honeypot events")
    parser.add_argument("--input", required=True, help="Path to parsed events CSV")
    parser.add_argument("--output", required=True, help="Path to output IOC CSV")
    args = parser.parse_args()
    extract_iocs(args.input, args.output)
