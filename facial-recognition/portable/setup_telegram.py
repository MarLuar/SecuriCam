#!/usr/bin/env python3
"""
Setup script for Telegram integration
This will configure the Telegram bot credentials for your ESP32-CAM facial recognition system
"""

import os
import sys
from pathlib import Path

def setup_telegram_credentials():
    """Setup Telegram credentials in the config"""
    
    # Your provided credentials
    TELEGRAM_BOT_TOKEN = '8465944909:AAHg7ml4qZ6oWX6NfVoo0jZvbrC1b6sV5Vg'
    TELEGRAM_CHAT_ID = '5127185724'
    
    print("ESP32-CAM Facial Recognition - Telegram Setup")
    print("=" * 50)
    print(f"Bot Token: {TELEGRAM_BOT_TOKEN}")
    print(f"Chat ID: {TELEGRAM_CHAT_ID}")
    print()
    
    try:
        # Read the current config file
        config_path = Path(__file__).parent / 'config.py'
        
        if not config_path.exists():
            print("❌ config.py file not found!")
            return False
        
        with open(config_path, 'r') as f:
            config_content = f.read()
        
        # Update the config content to hardcode the credentials
        updated_content = config_content.replace(
            "TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', '')",
            f"TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', '{TELEGRAM_BOT_TOKEN}')"
        )
        
        updated_content = updated_content.replace(
            "TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID', '')",
            f"TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID', '{TELEGRAM_CHAT_ID}')"
        )
        
        # Write the updated config
        with open(config_path, 'w') as f:
            f.write(updated_content)
        
        print("✅ Telegram credentials configured successfully!")
        print()
        print("Configuration updated:")
        print(f"  - TELEGRAM_BOT_TOKEN: {TELEGRAM_BOT_TOKEN}")
        print(f"  - TELEGRAM_CHAT_ID: {TELEGRAM_CHAT_ID}")
        print(f"  - ENABLE_TELEGRAM_NOTIFICATIONS: True")
        print()
        
        return True
        
    except Exception as e:
        print(f"❌ Error updating configuration: {e}")
        return False

def create_env_file():
    """Create a .env file with Telegram credentials"""
    
    # Your provided credentials
    TELEGRAM_BOT_TOKEN = '8465944909:AAHg7ml4qZ6oWX6NfVoo0jZvbrC1b6sV5Vg'
    TELEGRAM_CHAT_ID = '5127185724'
    
    env_content = f"""# ESP32-CAM Facial Recognition - Environment Variables
# Telegram Bot Configuration
TELEGRAM_BOT_TOKEN={TELEGRAM_BOT_TOKEN}
TELEGRAM_CHAT_ID={TELEGRAM_CHAT_ID}
ENABLE_TELEGRAM_NOTIFICATIONS=true

# You can also set other configuration variables here
# DEBUG_MODE=false
# SERVER_PORT=5003
# API_KEY=your-secure-api-key
"""
    
    try:
        env_path = Path(__file__).parent / '.env'
        
        with open(env_path, 'w') as f:
            f.write(env_content)
        
        print("✅ Created .env file with Telegram credentials")
        print(f"   File location: {env_path}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error creating .env file: {e}")
        return False

def main():
    """Main setup function"""
    
    print("Setting up Telegram integration for ESP32-CAM Facial Recognition...")
    print()
    
    success = True
    
    # Update config.py with hardcoded credentials
    if not setup_telegram_credentials():
        success = False
    
    # Also create a .env file as backup
    if not create_env_file():
        success = False
    
    if success:
        print("🎉 Setup completed successfully!")
        print()
        print("Next steps:")
        print("1. Install python-telegram-bot library:")
        print("   pip install python-telegram-bot==20.7")
        print()
        print("2. Test the integration:")
        print("   python test_telegram.py")
        print()
        print("3. Start your ESP32-CAM server:")
        print("   python app.py")
        print()
        print("When someone is recognized, you'll receive a Telegram message like:")
        print("🚨 Face Recognition Alert")
        print("👤 [Name] has arrived")
        print("🕐 Time: 2025-01-03 12:34:56")
        print("🎯 Confidence: 95%")
    else:
        print("❌ Setup failed! Please check the errors above.")
    
    return 0 if success else 1

if __name__ == '__main__':
    exit_code = main()
    sys.exit(exit_code)
