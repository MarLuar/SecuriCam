#!/usr/bin/env python3
"""
ESP32 Flash LED Control
Simple script to turn ESP32 flash LED on/off manually
"""

import requests
import argparse
import time

ESP32_IP = '10.210.171.192'
ESP32_PORT = 80

def set_flash_led(state, ip=ESP32_IP, port=ESP32_PORT):
    """Control ESP32 flash LED (on/off)"""
    try:
        flash_value = 255 if state else 0  # 255 = on, 0 = off
        response = requests.get(
            f"http://{ip}:{port}/control?var=flash&val={flash_value}",
            timeout=5
        )
        
        if response.status_code == 200:
            print(f"✅ Flash LED {'ON' if state else 'OFF'}: Success")
            return True
        else:
            print(f"❌ Flash LED control failed: HTTP {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error controlling flash LED: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description='ESP32 Flash LED Control')
    parser.add_argument('action', choices=['on', 'off', 'test'], help='Flash LED action')
    parser.add_argument('--ip', default=ESP32_IP, help='ESP32 IP address')
    parser.add_argument('--port', default=ESP32_PORT, type=int, help='ESP32 port')
    
    args = parser.parse_args()
    
    if args.action == 'on':
        print("🔦 Turning flash LED ON...")
        set_flash_led(True, args.ip, args.port)
    elif args.action == 'off':
        print("🔦 Turning flash LED OFF...")
        set_flash_led(False, args.ip, args.port)
    elif args.action == 'test':
        print("🧪 Testing flash LED control...")
        print("Turning ON...")
        set_flash_led(True, args.ip, args.port)
        time.sleep(2)
        print("Turning OFF...")
        set_flash_led(False, args.ip, args.port)
        time.sleep(1)
        print("Turning ON again...")
        set_flash_led(True, args.ip, args.port)
        time.sleep(2)
        print("Turning OFF...")
        set_flash_led(False, args.ip, args.port)
        print("✅ Flash test completed!")

if __name__ == '__main__':
    main()
