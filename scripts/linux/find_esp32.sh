#!/bin/bash
# Script to find ESP32 on a new network

echo "🔍 Finding ESP32 on local network..."
echo ""

# Get your current network range
GATEWAY=$(ip route | grep default | awk '{print $3}')
NETWORK=$(echo $GATEWAY | cut -d'.' -f1-3)

echo "📡 Current network: ${NETWORK}.0/24"
echo "🌐 Gateway: $GATEWAY"
echo ""

# Method 1: Scan for devices with ports 80 and 81 open
echo "Method 1: Scanning for ESP32 web servers..."
nmap -p 80,81 ${NETWORK}.0/24 --open | grep -B5 -A5 "80/tcp\|81/tcp"

echo ""
echo "Method 2: Check ARP table for recently active devices..."
arp -a | grep "${NETWORK}."

echo ""
echo "Method 3: Ping sweep to find active devices..."
for i in {100..110}; do
    ping -c 1 -W 1 ${NETWORK}.$i >/dev/null 2>&1 && echo "✅ ${NETWORK}.$i is alive"
done

echo ""
echo "💡 Once you find the ESP32 IP, update the configuration files!"
