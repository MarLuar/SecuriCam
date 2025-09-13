#!/usr/bin/env python3
"""
Test script for Telegram integration
This script will test the Telegram notification functionality
"""

import os
import sys
from datetime import datetime

# Set environment variables with your provided credentials
os.environ['TELEGRAM_BOT_TOKEN'] = '8465944909:AAHg7ml4qZ6oWX6NfVoo0jZvbrC1b6sV5Vg'
os.environ['TELEGRAM_CHAT_ID'] = '5127185724'
os.environ['ENABLE_TELEGRAM_NOTIFICATIONS'] = 'true'

def test_telegram_integration():
    """Test the Telegram integration"""
    print("Testing Telegram Integration...")
    print("=" * 50)
    
    try:
        # Import config first to load environment variables
        from config import ENABLE_TELEGRAM_NOTIFICATIONS, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID
        
        print(f"Telegram notifications enabled: {ENABLE_TELEGRAM_NOTIFICATIONS}")
        print(f"Bot token configured: {'Yes' if TELEGRAM_BOT_TOKEN else 'No'}")
        print(f"Chat ID configured: {'Yes' if TELEGRAM_CHAT_ID else 'No'}")
        
        if not ENABLE_TELEGRAM_NOTIFICATIONS:
            print("ERROR: Telegram notifications are disabled!")
            return False
            
        if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
            print("ERROR: Telegram bot token or chat ID not configured!")
            return False
        
        # Try to import telegram notifier
        print("\nImporting telegram_notifier module...")
        from telegram_notifier import telegram_notifier
        print("✓ telegram_notifier imported successfully")
        
        # Test connection
        print("\nTesting Telegram bot connection...")
        success = telegram_notifier.test_connection()
        
        if success:
            print("✓ Telegram test message sent successfully!")
        else:
            print("✗ Failed to send test message")
            return False
        
        # Test face recognition notification
        print("\nTesting face recognition notification...")
        success = telegram_notifier.send_recognition_notification(
            person_name="TestUser",
            confidence=0.95
        )
        
        if success:
            print("✓ Face recognition notification sent successfully!")
        else:
            print("✗ Failed to send face recognition notification")
            return False
        
        # Test multiple face notification
        print("\nTesting multiple face recognition notification...")
        test_faces = [
            {'name': 'Person1', 'confidence': 0.92},
            {'name': 'Person2', 'confidence': 0.87}
        ]
        
        success = telegram_notifier.send_multiple_recognitions(test_faces)
        
        if success:
            print("✓ Multiple face recognition notification sent successfully!")
        else:
            print("✗ Failed to send multiple face recognition notification")
            return False
        
        print("\n" + "=" * 50)
        print("✓ All Telegram integration tests passed!")
        return True
        
    except ImportError as e:
        print(f"✗ Import error: {e}")
        print("Make sure python-telegram-bot is installed:")
        print("pip install python-telegram-bot==20.7")
        return False
        
    except Exception as e:
        print(f"✗ Error during testing: {e}")
        return False

def main():
    """Main function"""
    print("ESP32-CAM Facial Recognition - Telegram Integration Test")
    print(f"Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    success = test_telegram_integration()
    
    if success:
        print("\n🎉 Telegram integration is working correctly!")
        print("Your ESP32-CAM system will now send notifications when faces are recognized.")
        print()
        print("Messages will be in format:")
        print("🚨 Face Recognition Alert")
        print("👤 [Name] has arrived")
        print("🕐 Time: [timestamp]")
        print("🎯 Confidence: [percentage]")
    else:
        print("\n❌ Telegram integration test failed!")
        print("Please check your configuration and try again.")
    
    return 0 if success else 1

if __name__ == '__main__':
    exit_code = main()
    sys.exit(exit_code)
