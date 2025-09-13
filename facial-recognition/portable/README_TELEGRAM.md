# Telegram Integration for ESP32-CAM Facial Recognition

This document explains how to set up and use Telegram notifications with your ESP32-CAM facial recognition system.

## Overview

The Telegram integration sends real-time notifications when known faces are recognized by your ESP32-CAM system. Messages include:
- Person's name
- Time of recognition
- Recognition confidence score
- Support for multiple people in one image

## Features

✅ **Real-time notifications** when faces are recognized  
✅ **Cooldown period** to prevent spam (configurable)  
✅ **Multiple face support** in single messages  
✅ **System status messages** (startup, errors)  
✅ **Test functionality** to verify setup  
✅ **Confidence scoring** in notifications  

## Quick Setup

Your Telegram integration has been configured with these credentials:
- **Bot Token**: `8465944909:AAHg7ml4qZ6oWX6NfVoo0jZvbrC1b6sV5Vg`
- **Chat ID**: `5127185724`

### 1. Install Dependencies

```bash
pip install python-telegram-bot==20.7
```

### 2. Test the Integration

```bash
python test_telegram.py
```

This will send test messages to verify everything is working.

### 3. Start Your Server

```bash
python app.py
```

## Message Format

When someone is recognized, you'll receive a message like:

```
🚨 Face Recognition Alert

👤 **John Doe** has arrived
🕐 Time: 2025-01-03 12:34:56
🎯 Confidence: 95%
```

For multiple people:

```
🚨 Multiple Face Recognition Alert

🕐 Time: 2025-01-03 12:34:56
👥 **2 people detected:**

1. **John Doe** (95%)
2. **Jane Smith** (87%)
```

## Configuration

The following settings control Telegram notifications:

### In `config.py`:

```python
# Enable/disable Telegram notifications
ENABLE_TELEGRAM_NOTIFICATIONS = True

# Bot credentials (already configured)
TELEGRAM_BOT_TOKEN = "8465944909:AAHg7ml4qZ6oWX6NfVoo0jZvbrC1b6sV5Vg"
TELEGRAM_CHAT_ID = "5127185724"

# Time between notifications for same person (minutes)
ALERT_COOLDOWN_MINUTES = 5
```

### Environment Variables:

You can also use environment variables to override settings:

```bash
export TELEGRAM_BOT_TOKEN="your-bot-token"
export TELEGRAM_CHAT_ID="your-chat-id"
export ENABLE_TELEGRAM_NOTIFICATIONS=true
```

## API Endpoints

### Test Telegram (Web Interface)
- **URL**: `/api/test_telegram`
- **Method**: POST
- **Description**: Sends a test message to verify bot connection

## Files Added/Modified

### New Files:
- `telegram_notifier.py` - Main Telegram integration module
- `test_telegram.py` - Test script for Telegram functionality  
- `setup_telegram.py` - Configuration setup script
- `.env` - Environment variables file
- `README_TELEGRAM.md` - This documentation

### Modified Files:
- `config.py` - Added Telegram configuration settings
- `requirements.txt` - Added python-telegram-bot dependency
- `facial_recognition.py` - Integrated notification calls
- `app.py` - Added Telegram initialization and test endpoint

## Troubleshooting

### Common Issues:

1. **Import Error**: `ModuleNotFoundError: No module named 'telegram'`
   ```bash
   pip install python-telegram-bot==20.7
   ```

2. **Bot Token Invalid**:
   - Check that your bot token is correct
   - Make sure the bot is active (send `/start` to your bot)

3. **Chat ID Invalid**:
   - Verify the chat ID is correct
   - Make sure you've sent at least one message to the bot

4. **No Notifications**:
   - Check `ENABLE_TELEGRAM_NOTIFICATIONS = True` in config
   - Verify cooldown period hasn't been exceeded
   - Check server logs for errors

### Testing Without Dependencies:

If you can't install python-telegram-bot, you can disable Telegram notifications:

```python
# In config.py
ENABLE_TELEGRAM_NOTIFICATIONS = False
```

## Advanced Configuration

### Customizing Messages:

Edit `telegram_notifier.py` to customize message format:

```python
# Line ~64 in telegram_notifier.py
message = f"🚨 *Face Recognition Alert*\\n\\n"
message += f"👤 **{person_name}** has arrived\\n"
message += f"🕐 Time: {current_time}\\n"
```

### Cooldown Settings:

Adjust notification frequency in `config.py`:

```python
# Send notification every 1 minute (instead of 5)
ALERT_COOLDOWN_MINUTES = 1

# Disable cooldown completely (send every recognition)
ALERT_COOLDOWN_MINUTES = 0
```

### Multiple Chat Support:

To send to multiple chats, modify `telegram_notifier.py`:

```python
CHAT_IDS = ['5127185724', 'another_chat_id']

# In _send_message_async method:
for chat_id in CHAT_IDS:
    await self.bot.send_message(chat_id=chat_id, text=message, parse_mode='Markdown')
```

## Security Notes

- Bot tokens are sensitive - keep them secure
- The `.env` file contains credentials and should not be committed to version control
- Consider using environment variables in production environments
- Your current bot token and chat ID are hardcoded for convenience

## Support

If you need help:
1. Run `python test_telegram.py` to diagnose issues
2. Check the server logs in `face_recognition.log`
3. Verify your bot is active by messaging it directly
4. Ensure the chat ID is from the correct chat/user

## Example Usage

Once set up, the system works automatically:

1. ESP32-CAM captures image
2. System recognizes face
3. If person is known → Telegram notification sent
4. Cooldown prevents spam
5. Multiple people handled in single message

The integration is designed to be:
- **Non-blocking**: Won't slow down face recognition
- **Error-tolerant**: Continues working even if Telegram is unavailable  
- **Configurable**: Easy to customize message format and behavior
