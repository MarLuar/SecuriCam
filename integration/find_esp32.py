#!/usr/bin/env python3
"""
ESP32 Device Scanner
Scans the local network to find ESP32 devices by checking for typical ESP32-CAM endpoints
"""

import requests
import subprocess
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

def get_network_info():
    """Get current network information"""
    try:
        # Get the default route to find the network interface and gateway
        result = subprocess.run(['ip', 'route', 'show', 'default'], 
                              capture_output=True, text=True, check=True)
        
        # Extract the network interface
        match = re.search(r'dev\s+(\w+)', result.stdout)
        if match:
            interface = match.group(1)
        else:
            interface = 'wlp1s0'  # fallback
        
        # Get IP address for the interface
        result = subprocess.run(['ip', 'addr', 'show', interface], 
                              capture_output=True, text=True, check=True)
        
        # Extract IP and network
        ip_match = re.search(r'inet\s+(\d+\.\d+\.\d+\.\d+)/(\d+)', result.stdout)
        if ip_match:
            ip = ip_match.group(1)
            cidr = int(ip_match.group(2))
            
            # Calculate network range
            ip_parts = [int(x) for x in ip.split('.')]
            if cidr == 24:
                network_base = f"{ip_parts[0]}.{ip_parts[1]}.{ip_parts[2]}"
                return network_base, ip
            
        return None, None
        
    except Exception as e:
        print(f"Error getting network info: {e}")
        return None, None

def check_esp32_device(ip):
    """Check if an IP address hosts an ESP32 device"""
    try:
        # Try common ESP32-CAM endpoints
        endpoints_to_check = [
            ('/', 80),           # Main page
            ('/capture', 80),    # Capture endpoint
            ('/stream', 81),     # Stream endpoint
        ]
        
        for endpoint, port in endpoints_to_check:
            try:
                url = f"http://{ip}:{port}{endpoint}"
                response = requests.get(url, timeout=3)
                
                if response.status_code == 200:
                    # Check if response looks like ESP32-CAM
                    content = response.text.lower()
                    esp32_indicators = [
                        'esp32', 'camera', 'cam', 'stream', 'capture'
                    ]
                    
                    if any(indicator in content for indicator in esp32_indicators):
                        return {
                            'ip': ip,
                            'port': port,
                            'endpoint': endpoint,
                            'status_code': response.status_code,
                            'content_preview': content[:200]
                        }
                    elif endpoint == '/' and response.status_code == 200:
                        # Even if we don't find indicators, a web server on port 80 is promising
                        return {
                            'ip': ip,
                            'port': port,
                            'endpoint': endpoint,
                            'status_code': response.status_code,
                            'content_preview': content[:200],
                            'note': 'Possible ESP32 device'
                        }
                        
            except requests.exceptions.RequestException:
                continue  # Try next endpoint
                
        return None
        
    except Exception as e:
        return None

def scan_network(network_base, start_ip=1, end_ip=254):
    """Scan network range for ESP32 devices"""
    print(f"🔍 Scanning network {network_base}.{start_ip}-{end_ip} for ESP32 devices...")
    print("This may take a few minutes...")
    
    found_devices = []
    
    # Use ThreadPoolExecutor for parallel scanning
    with ThreadPoolExecutor(max_workers=50) as executor:
        # Submit scanning tasks
        future_to_ip = {}
        for i in range(start_ip, end_ip + 1):
            ip = f"{network_base}.{i}"
            future = executor.submit(check_esp32_device, ip)
            future_to_ip[future] = ip
        
        # Collect results
        completed = 0
        for future in as_completed(future_to_ip):
            completed += 1
            if completed % 20 == 0:
                print(f"Progress: {completed}/{end_ip - start_ip + 1} IPs scanned...")
            
            result = future.result()
            if result:
                found_devices.append(result)
                print(f"✅ Found potential ESP32 device: {result}")
    
    return found_devices

def main():
    print("🚀 ESP32 Device Scanner")
    print("=" * 50)
    
    # Get network information
    network_base, my_ip = get_network_info()
    if not network_base:
        print("❌ Could not determine network information")
        print("Please run manually: ip addr show")
        return
    
    print(f"📡 Your IP: {my_ip}")
    print(f"🌐 Network: {network_base}.0/24")
    print()
    
    # Scan for ESP32 devices
    devices = scan_network(network_base)
    
    print("\n" + "=" * 50)
    if devices:
        print(f"🎉 Found {len(devices)} potential ESP32 device(s):")
        print()
        for i, device in enumerate(devices, 1):
            print(f"Device {i}:")
            print(f"  IP Address: {device['ip']}")
            print(f"  Port: {device['port']}")
            print(f"  Endpoint: {device['endpoint']}")
            print(f"  Status: HTTP {device['status_code']}")
            if device.get('note'):
                print(f"  Note: {device['note']}")
            print()
            
        print("🔧 Update your config.json with the ESP32 IP address:")
        for device in devices:
            print(f"   \"ip_address\": \"{device['ip']}\",")
            
    else:
        print("❌ No ESP32 devices found on the network")
        print()
        print("Troubleshooting:")
        print("1. Make sure your ESP32 is powered on and connected to WiFi")
        print("2. Check that ESP32 is connected to the same network: 'Redmi Note 13'")
        print("3. Try manually accessing potential IPs in your browser:")
        for i in range(1, 255):
            if i % 50 == 0:
                print(f"   http://{network_base}.{i}")

if __name__ == "__main__":
    main()
