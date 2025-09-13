"""
Telegram Notification Module for ESP32-CAM Facial Recognition System
Handles sending notifications to Telegram when faces are recognized
"""

import asyncio
import logging
import time
from datetime import datetime
from typing import Dict, List, Optional
from telegram import Bot
from telegram.error import TelegramError
import threading

from config import (
    ENABLE_TELEGRAM_NOTIFICATIONS, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID,
    ALERT_COOLDOWN_MINUTES
)

class TelegramNotifier:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.bot = None
        self.last_notification_times = {}  # Track last notification time for each person
        
        if ENABLE_TELEGRAM_NOTIFICATIONS:
            self._initialize_bot()
    
    def _initialize_bot(self):
        """Initialize Telegram bot"""
        try:
            if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
                self.logger.error("Telegram bot token or chat ID not configured")
                return False
                
            self.bot = Bot(token=TELEGRAM_BOT_TOKEN)
            self.logger.info("Telegram bot initialized successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to initialize Telegram bot: {e}")
            return False
    
    def should_send_notification(self, person_name: str) -> bool:
        """Check if enough time has passed since last notification for this person"""
        if not ENABLE_TELEGRAM_NOTIFICATIONS:
            return False
            
        current_time = time.time()
        last_notification = self.last_notification_times.get(person_name, 0)
        time_diff = (current_time - last_notification) / 60  # Convert to minutes
        
        return time_diff >= ALERT_COOLDOWN_MINUTES
    
    def send_recognition_notification(self, person_name: str, confidence: float = None, 
                                    image_path: str = None) -> bool:
        """
        Send notification when a person is recognized
        
        Args:
            person_name: Name of the recognized person
            confidence: Recognition confidence score (optional)
            image_path: Path to the image file (optional)
        
        Returns:
            bool: True if notification sent successfully, False otherwise
        """
        if not ENABLE_TELEGRAM_NOTIFICATIONS or not self.bot:
            return False
            
        if not self.should_send_notification(person_name):
            self.logger.debug(f"Skipping notification for {person_name} due to cooldown")
            return False
        
        try:
            # Create the notification message
            current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            message = f"🚨 *Face Recognition Alert*\n\n"
            message += f"👤 **{person_name}** has arrived\n"
            message += f"🕐 Time: {current_time}\n"
            
            if confidence is not None:
                message += f"🎯 Confidence: {confidence:.2%}\n"
            
            # Send the message
            self._run_async(self._send_message_async(message))
            
            # Update last notification time
            self.last_notification_times[person_name] = time.time()
            
            self.logger.info(f"Sent Telegram notification for {person_name}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to send Telegram notification: {e}")
            return False
    
    async def _send_message_async(self, message: str):
        """Send message to Telegram chat asynchronously"""
        try:
            await self.bot.send_message(
                chat_id=TELEGRAM_CHAT_ID,
                text=message,
                parse_mode='Markdown'
            )
        except TelegramError as e:
            if "can't parse entities" in str(e).lower():
                # Fallback to plain text if markdown parsing fails
                await self.bot.send_message(
                    chat_id=TELEGRAM_CHAT_ID,
                    text=message.replace('*', '').replace('**', '')
                )
            else:
                raise e
    
    def _run_async(self, coro):
        """Run async coroutine in a thread-safe way"""
        try:
            # Try to get the current event loop
            loop = asyncio.get_event_loop()
            if loop.is_running():
                # If loop is running, we need to run in a new thread
                def run_in_thread():
                    new_loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(new_loop)
                    try:
                        return new_loop.run_until_complete(coro)
                    finally:
                        new_loop.close()
                
                import concurrent.futures
                with concurrent.futures.ThreadPoolExecutor() as executor:
                    future = executor.submit(run_in_thread)
                    return future.result(timeout=10)
            else:
                # Loop is not running, safe to use run_until_complete
                return loop.run_until_complete(coro)
        except RuntimeError:
            # No event loop, create a new one
            return asyncio.run(coro)
    
    def send_multiple_recognitions(self, recognized_faces: List[Dict]) -> bool:
        """
        Send notification for multiple recognized faces
        
        Args:
            recognized_faces: List of recognized face dictionaries with 'name' and 'confidence'
        
        Returns:
            bool: True if any notifications sent successfully
        """
        if not ENABLE_TELEGRAM_NOTIFICATIONS or not self.bot:
            return False
            
        if not recognized_faces:
            return False
        
        # Filter faces that need notifications
        faces_to_notify = [
            face for face in recognized_faces 
            if self.should_send_notification(face['name'])
        ]
        
        if not faces_to_notify:
            return False
        
        try:
            current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            if len(faces_to_notify) == 1:
                # Single person notification
                face = faces_to_notify[0]
                return self.send_recognition_notification(
                    face['name'], 
                    face.get('confidence'),
                )
            else:
                # Multiple people notification
                message = f"🚨 *Multiple Face Recognition Alert*\n\n"
                message += f"🕐 Time: {current_time}\n"
                message += f"👥 **{len(faces_to_notify)} people detected:**\n\n"
                
                for i, face in enumerate(faces_to_notify, 1):
                    name = face['name']
                    confidence = face.get('confidence', 0)
                    message += f"{i}. **{name}**"
                    if confidence:
                        message += f" ({confidence:.2%})"
                    message += "\n"
                
                # Send the message
                self._run_async(self._send_message_async(message))
                
                # Update last notification times for all recognized faces
                current_timestamp = time.time()
                for face in faces_to_notify:
                    self.last_notification_times[face['name']] = current_timestamp
                
                self.logger.info(f"Sent Telegram notification for {len(faces_to_notify)} people")
                return True
                
        except Exception as e:
            self.logger.error(f"Failed to send multiple recognition notification: {e}")
            return False
    
    def test_connection(self) -> bool:
        """Test Telegram bot connection"""
        if not ENABLE_TELEGRAM_NOTIFICATIONS or not self.bot:
            return False
            
        try:
            test_message = f"🤖 ESP32-CAM Face Recognition System\n\nTest message sent at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            self._run_async(self._send_message_async(test_message))
            self.logger.info("Telegram connection test successful")
            return True
            
        except Exception as e:
            self.logger.error(f"Telegram connection test failed: {e}")
            return False
    
    def send_system_status(self, status: str, details: str = None) -> bool:
        """Send system status message"""
        if not ENABLE_TELEGRAM_NOTIFICATIONS or not self.bot:
            return False
            
        try:
            current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            message = f"🤖 *System Status Update*\n\n"
            message += f"Status: **{status}**\n"
            message += f"Time: {current_time}\n"
            
            if details:
                message += f"\nDetails: {details}\n"
            
            self._run_async(self._send_message_async(message))
            self.logger.info(f"Sent system status notification: {status}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to send system status: {e}")
            return False

# Global telegram notifier instance
telegram_notifier = TelegramNotifier()
