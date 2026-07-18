#!/bin/bash
# deploy_honeypot.sh
# Deploys Cowrie honeypot and redirects port 22 -> 2222

set -e

echo "[*] Updating system..."
sudo apt update

echo "[*] Installing dependencies..."
sudo apt install -y git python3-venv python3-pip

echo "[*] Cloning Cowrie..."
git clone https://github.com/cowrie/cowrie.git
cd cowrie

echo "[*] Setting up virtual environment..."
python3 -m venv cowrie-env
source cowrie-env/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

echo "[*] Copying default config..."
cp etc/cowrie.cfg.dist etc/cowrie.cfg

echo "[*] Redirecting port 22 -> 2222 (make sure real SSH is moved to another port first!)"
sudo iptables -t nat -A PREROUTING -p tcp --dport 22 -j REDIRECT --to-port 2222

echo "[*] Starting Cowrie..."
bin/cowrie start

echo "[+] Honeypot deployed. Logs at var/log/cowrie/cowrie.json"
