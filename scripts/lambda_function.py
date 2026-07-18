"""
lambda_function.py
Triggered by a CloudWatch Logs subscription filter on cowrie's log group.
Parses login events and publishes an alert to an SNS topic.
"""

import json
import gzip
import base64
import boto3
import os

sns = boto3.client("sns")
SNS_TOPIC_ARN = os.environ["SNS_TOPIC_ARN"]  # set this in Lambda env vars

def lambda_handler(event, context):
    # CloudWatch Logs subscription filter data arrives base64-gzip encoded
    compressed_payload = base64.b64decode(event["awslogs"]["data"])
    payload = json.loads(gzip.decompress(compressed_payload))

    for log_event in payload["logEvents"]:
        try:
            entry = json.loads(log_event["message"])
        except json.JSONDecodeError:
            continue

        eventid = entry.get("eventid")
        if eventid in ("cowrie.login.success", "cowrie.login.failed"):
            src_ip = entry.get("src_ip")
            username = entry.get("username")
            password = entry.get("password")
            status = "SUCCESS" if eventid == "cowrie.login.success" else "FAILED"
            timestamp = entry.get("timestamp")

            message = (
                f"Login attempt detected on honeypot.\n\n"
                f"Status: {status}\n"
                f"Source IP: {src_ip}\n"
                f"Username: {username}\n"
                f"Password: {password}\n"
                f"Timestamp: {timestamp}\n"
            )
            subject = f"[Honeypot Alert] Login {status} from {src_ip}"

            sns.publish(
                TopicArn=SNS_TOPIC_ARN,
                Subject=subject[:100],  # SNS subject limit
                Message=message
            )

    return {"statusCode": 200}
