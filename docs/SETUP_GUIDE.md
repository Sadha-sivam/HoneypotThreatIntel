# Setup Guide

Complete step-by-step instructions to deploy this project from scratch. Written for someone new to AWS.

## Prerequisites

- An AWS account (free tier is sufficient)
- A local machine with SSH access (Windows PowerShell, macOS/Linux Terminal, or similar)
- Basic comfort with the command line

---

## Part 1 — Launch the EC2 instance

1. AWS Console → **EC2** → **Launch Instance**
2. Name: `honeypot-lab`
3. AMI: **Ubuntu Server 24.04 LTS** (free tier eligible)
4. Instance type: **t3.micro** (free tier eligible)
5. Key pair: create a new one, download the `.pem` file, and keep it safe — you cannot re-download it later
6. Network settings → Edit → create a new security group:
   - Allow **SSH (22)** — restrict source to **My IP** (management access only)
   - Add a custom TCP rule: **port 2222**, source **Anywhere (0.0.0.0/0)** — this is the honeypot's public-facing port
7. Storage: default (8 GB) is fine
8. Launch the instance

## Part 2 — Install Cowrie

SSH into your new instance:
```bash
ssh -i honeypot-key.pem ubuntu@<YOUR_INSTANCE_PUBLIC_IP>
```

Install dependencies and Cowrie:
```bash
sudo apt update && sudo apt install -y git python3-venv python3-pip
git clone https://github.com/cowrie/cowrie.git
cd cowrie
python3 -m venv cowrie-env
source cowrie-env/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
pip install -e .
cowrie init
```

Edit the config to use a more convincing hostname:
```bash
nano etc/cowrie.cfg
```
Change the `hostname` value to something like `prod-webserver-01`, save (`Ctrl+O`, Enter) and exit (`Ctrl+X`).

Start Cowrie:
```bash
cowrie start
```

Verify it's listening:
```bash
ss -tulnp | grep 2222
```

## Part 3 — Ship logs to CloudWatch

1. **IAM → Roles → Create role** → trusted entity: **AWS service** → use case: **EC2** → attach policy `CloudWatchAgentServerPolicy` → name it `cowrie-cloudwatch-role`
2. **EC2 → Instances** → select your instance → **Actions → Security → Modify IAM role** → attach the role you just created
3. On the instance, install the CloudWatch agent:
   ```bash
   sudo apt install -y amazon-cloudwatch-agent
   ```
4. Create the agent config:
   ```bash
   sudo nano /opt/aws/amazon-cloudwatch-agent/etc/amazon-cloudwatch-agent.json
   ```
   ```json
   {
     "logs": {
       "logs_collected": {
         "files": {
           "collect_list": [
             {
               "file_path": "/home/ubuntu/cowrie/var/log/cowrie/cowrie.json",
               "log_group_name": "cowrie-honeypot-logs",
               "log_stream_name": "{instance_id}"
             }
           ]
         }
       }
     }
   }
   ```
5. Start the agent with this config:
   ```bash
   sudo /opt/aws/amazon-cloudwatch-agent/bin/amazon-cloudwatch-agent-ctl \
     -a fetch-config -m ec2 -s \
     -c file:/opt/aws/amazon-cloudwatch-agent/etc/amazon-cloudwatch-agent.json
   ```
6. Confirm logs are arriving: **CloudWatch → Log groups → `cowrie-honeypot-logs`**

## Part 4 — Set up real-time alerting

1. **SNS → Topics → Create topic** (Standard) → name it `honeypot-login-alerts`
2. **Create subscription** → Protocol: **Email** → enter your address → **confirm the subscription from your inbox**
3. Copy the topic's **ARN**
4. **Lambda → Create function** → Author from scratch → name `honeypot-login-notifier` → runtime **Python 3.14**
5. Paste in the code from [`scripts/lambda_function.py`](../scripts/lambda_function.py) → **Deploy**
6. **Configuration → Environment variables** → add `SNS_TOPIC_ARN` = (the ARN you copied)
7. **Configuration → Permissions** → open the execution role → attach `AmazonSNSFullAccess` (or scope to `sns:Publish` on your topic for tighter permissions)
8. **CloudWatch → Log groups → `cowrie-honeypot-logs` → Actions → Create Lambda subscription filter**
   - Function: `honeypot-login-notifier`
   - Filter pattern: `"cowrie.login"`
   - Save

## Part 5 — Run the analysis pipeline

```bash
cd ~/cowrie
mkdir -p analysis && cd analysis
# copy log_parser.py and ioc_extractor.py here
pip install pandas

python log_parser.py --input ../var/log/cowrie/cowrie.json --output parsed_events.csv
python ioc_extractor.py --input parsed_events.csv --output ioc_database.csv
```

## Part 6 — Test end-to-end

From your local machine:
```bash
ssh -p 2222 test@<YOUR_INSTANCE_PUBLIC_IP>
```
Enter any password. You should receive an email alert within ~10–30 seconds, and the attempt should appear in `cowrie.json`.

## Troubleshooting

| Symptom | Likely cause |
|---|---|
| `cp: cannot stat cowrie.cfg.dist` | Newer Cowrie versions use `cowrie init` instead of copying a `.dist` file — see Part 2 |
| No logs appear in CloudWatch | Check the IAM role is attached, and the `file_path` in the agent config matches your actual Cowrie install path |
| No email received | Confirm the SNS email subscription (check your inbox for the confirmation link) and check the Lambda function's execution role has `sns:Publish` permission |
| `ssh: connect to host ... port 2222: Connection refused` | The instance may be stopped, the security group may not allow port 2222, or Cowrie may not be running (`cowrie status`) |
