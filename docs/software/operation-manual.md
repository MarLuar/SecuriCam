# SecuriCam Operation Manual

This manual covers the day-to-day operation of your SecuriCam security system. Once your system is built and configured, this guide will help you use it effectively and maintain it properly.

## 🎯 Quick Start Checklist

Before using your system daily, ensure:

- [ ] **ESP32-CAM powered on and connected to WiFi**
- [ ] **PIR sensor calibrated and responding to motion**
- [ ] **SIM800L connected to cellular network (LED blinking slowly)**
- [ ] **Android app installed and connected to ESP32**
- [ ] **SD card inserted and formatted (FAT32)**
- [ ] **All phone numbers configured for SMS alerts**
- [ ] **System tested with intentional motion trigger**

## 📱 Daily Operation Flow

### Normal Operation Sequence

1. **System Monitoring:**
   - ESP32 continuously monitors PIR sensor
   - Camera remains ready for instant activation
   - Android app can connect anytime for live viewing

2. **Motion Detection:**
   - PIR sensor detects movement
   - ESP32 starts recording 30 photos to SD card
   - Android app receives motion alert notification

3. **User Decision:**
   - You receive notification: "Motion detected - Do you know this person?"
   - Tap "YES, I KNOW THEM" or "NO, STRANGER!"
   - Or tap "View Live Stream" to see current camera feed

4. **System Response:**
   - **If KNOWN:** System logs event and returns to monitoring
   - **If UNKNOWN:** Buzzer activates, SMS sent to configured numbers

5. **Return to Monitoring:**
   - System automatically returns to monitoring mode
   - Ready for next motion detection event

## 🎮 Using the Android App

### Opening the App

1. **Launch SecuriCam** from your phone's app drawer
2. **Wait for connection** - status should show "Connected"
3. **Live video stream** should start automatically
4. **System status indicators** show current state

### Live Video Monitoring

**Viewing Live Stream:**
- Video updates continuously when app is active
- Tap screen to refresh if video appears frozen
- Double-tap for fullscreen mode
- Pinch to zoom in/out

**Stream Indicators:**
- **Green indicator:** Good connection, smooth video
- **Yellow indicator:** Slow connection, buffering
- **Red indicator:** Connection problems

**Battery Saving:**
- Close app when not actively monitoring
- Video streaming uses significant battery
- Enable auto-sleep in app settings

### Responding to Motion Alerts

When you receive a motion alert:

1. **Read the notification** - shows "Motion Detected!"
2. **Open the app** by tapping the notification
3. **See the decision dialog** with three options:

**Option 1: "YES, I KNOW THEM"**
- Use when: Family member, expected visitor, delivery person you recognize
- Result: No alarm, no SMS, event logged as "known person"

**Option 2: "NO, STRANGER!"**  
- Use when: Unrecognized person, suspicious activity
- Result: Buzzer sounds, SMS alerts sent, event logged as "intruder"

**Option 3: "View Live Stream"**
- Use when: You need to see current situation before deciding
- Result: Shows live video, decision dialog remains available

### Checking System Status

**Connection Status:**
- **Connected (Green):** All systems operational
- **Connecting (Yellow):** Attempting to reach ESP32
- **Disconnected (Red):** Cannot reach ESP32, check network

**System Components:**
- **📹 Camera:** Video stream active/inactive
- **🚶 Motion:** PIR sensor status
- **📱 SMS:** SIM800L network connection
- **💾 Storage:** SD card space available

## ⚙️ Configuration Changes

### Changing WiFi Network

If you need to connect ESP32 to different WiFi:

1. **Open app settings** (gear icon)
2. **Go to WiFi Configuration**
3. **Enter new network name** (case-sensitive)
4. **Enter new password**
5. **Tap "Update ESP32"**
6. **Wait for ESP32 to restart** (about 30 seconds)
7. **Find new IP address** and update app

### Updating Phone Numbers

To change SMS alert numbers:

1. **Open app settings**
2. **Go to SMS Configuration**
3. **Owner Number:** Your primary phone number
4. **Emergency Number:** Police, family, or security company
5. **Include country code** (e.g., +1 for US)
6. **Test with "Send Test SMS"** button

### Adjusting Motion Sensitivity

**Via Android App:**
1. Settings → Motion Configuration
2. Adjust sensitivity slider
3. Test with deliberate movement
4. Fine-tune until optimal

**Physically on PIR Sensor:**
- **Sensitivity pot (left):** Turn clockwise to increase
- **Time delay pot (right):** Controls how long output stays active
- **Wait 1-2 minutes** after adjustment for PIR to recalibrate

## 📊 Monitoring and Logs

### Motion Event History

**Viewing Recent Events:**
1. Open app and tap "History"
2. See chronological list of motion events
3. Events show: Date, Time, Decision, Action Taken

**Event Details:**
- **Timestamp:** Exact date and time
- **Decision:** Known person vs. stranger
- **Response:** Alarm/SMS actions taken  
- **Photos:** Number of photos saved to SD card

### System Performance

**Normal Operation Indicators:**
- ESP32 responds to app connection within 5 seconds
- Video stream loads within 10 seconds
- Motion detection response within 2 seconds
- SMS delivery within 15-30 seconds

**Performance Issues:**
- **Slow response:** Check WiFi signal strength
- **Video lag:** Reduce video quality in settings
- **Missed alerts:** Verify app running in background

### SD Card Storage

**Storage Management:**
- System automatically manages SD card space
- Oldest photos deleted when storage full
- Typical capacity: ~2,600 events per 8GB card

**Checking Storage:**
- App shows available storage percentage
- Warning at 90% full
- Critical warning at 95% full

**Manual Storage Review:**
- Remove SD card and insert in computer
- Photos organized by date in folders
- JPEG format, timestamped filenames

## 🔧 Routine Maintenance

### Daily Checks

**System Health:**
- Verify ESP32 power LED is on
- Check SIM800L LED blinking (slow = good)
- Confirm app connects successfully
- Test motion sensor occasionally

**Network Status:**
- WiFi connection stable
- Internet connectivity for SMS
- App able to reach ESP32
- No error messages in app

### Weekly Maintenance

**Physical Inspection:**
- Clean camera lens if dusty
- Check all wire connections secure
- Verify PIR sensor dome is clean
- Ensure enclosure properly sealed

**System Testing:**
- Trigger intentional motion detection
- Verify SMS alerts received
- Test "unknown person" response
- Check SD card photo saving

**Settings Review:**
- Verify phone numbers current
- Check WiFi credentials valid
- Review motion sensitivity
- Update any changed passwords

### Monthly Tasks

**Storage Management:**
- Check SD card free space
- Back up important photos to computer
- Clean old event logs if desired
- Verify SD card not corrupted

**Security Review:**
- Change WiFi passwords if needed
- Update app if new version available
- Review and test emergency procedures
- Check SIM card plan and balance

## 🚨 Emergency Procedures

### System Not Responding

**Quick Diagnosis:**
1. **Check power supplies** - ESP32 and SIM800L LEDs
2. **Test WiFi connection** - other devices working?
3. **Try app connection** - can you reach ESP32?
4. **Check for error messages** in app or serial monitor

**Recovery Steps:**
1. **Power cycle ESP32** - unplug for 10 seconds
2. **Restart WiFi router** if network issues
3. **Close and restart app**
4. **Check recent configuration changes**

### Motion Detection Fails

**Immediate Actions:**
1. **Test PIR sensor** - wave hand in front
2. **Check wiring connections** - PIR to ESP32
3. **Verify power** - PIR should have 5V
4. **Allow recalibration** - wait 1-2 minutes

**If Still Not Working:**
1. **Adjust sensitivity** potentiometer clockwise
2. **Replace PIR sensor** (inexpensive backup)
3. **Check GPIO 13** assignment in code
4. **Test with multimeter** - should see 3.3V when triggered

### SMS Alerts Not Sending

**Critical Checks:**
1. **SIM800L LED status** - should blink every 3 seconds
2. **4V power supply** - measure with multimeter
3. **SIM card active** - test in regular phone
4. **Phone numbers correct** - include country code

**Troubleshooting:**
1. **Send test SMS** from app
2. **Check cellular signal** strength
3. **Verify SIM plan** has SMS capability
4. **Reset SIM800L** - power cycle

### False Alarms

**Reducing False Triggers:**
1. **Lower PIR sensitivity** - turn pot counter-clockwise
2. **Reposition sensor** - avoid heat sources, moving objects
3. **Add software delay** - cooldown period between triggers
4. **Shield from wind/vibration**

### App Connection Lost

**Reconnection Steps:**
1. **Check WiFi** - both phone and ESP32 connected
2. **Verify IP address** - may have changed
3. **Restart app** - force close and reopen
4. **Power cycle ESP32** if needed

## 📈 Optimizing Performance

### Video Quality Optimization

**For Smooth Streaming:**
- Use strong WiFi signal location
- Reduce resolution if network slow
- Close other bandwidth-heavy apps
- Position ESP32 closer to router

**For Battery Life:**
- Don't keep video stream open constantly
- Use lower video quality setting
- Enable app auto-sleep mode
- Close app when not monitoring

### Motion Detection Tuning

**Optimal Settings:**
- **Sensitivity:** Adjust for environment
- **Indoor use:** Lower sensitivity
- **Outdoor use:** Higher sensitivity, account for weather
- **Time delay:** Minimum for testing, adjust as needed

### Network Performance

**WiFi Optimization:**
- Use 2.4GHz network for ESP32
- Place router centrally
- Minimize interference from other devices
- Use quality of service (QoS) if available

### Power Management

**Maximizing Uptime:**
- Use quality power supplies
- Add backup power (UPS or battery pack)
- Monitor power consumption
- Keep spare components available

## 🎯 Best Practices

### Security Effectiveness

**Positioning:**
- Mount camera at 8-10 feet height
- Cover main entry points
- Avoid obvious locations that can be disabled
- Ensure clear view of monitored area

**Response Procedures:**
- Establish clear decision criteria (known vs. unknown)
- Have emergency contact numbers ready
- Practice using app under stress
- Know when to contact authorities

### System Reliability

**Preventive Maintenance:**
- Regular testing of all functions
- Keep spare components available
- Document any changes made
- Maintain current backup procedures

**Environmental Considerations:**
- Protect from weather if outdoor installation
- Ensure adequate ventilation
- Avoid extreme temperatures
- Shield from direct sunlight

### Privacy and Legal

**Responsible Use:**
- Post signs if legally required
- Respect neighbors' privacy
- Only monitor areas you own/control
- Secure system from unauthorized access

## 📞 Getting Support

### When to Seek Help

**Hardware Issues:**
- Components not responding despite troubleshooting
- Physical damage to equipment
- Power supply problems
- Persistent connection failures

**Software Problems:**
- App consistently crashing
- Features not working as described
- Configuration changes not taking effect
- Unusual error messages

### Information to Gather

Before seeking help, document:
- **Exact error messages** (screenshots helpful)
- **Steps leading to problem**
- **What troubleshooting you've tried**
- **System configuration details**
- **Recent changes made**

Your SecuriCam system is designed for reliable, long-term operation with minimal maintenance. Regular monitoring and occasional testing will ensure it continues protecting your property effectively. Remember that like any security system, it works best when properly maintained and used consistently.

---
*Operation Manual Version: 1.0*  
*Part of SecuriCam ESP32 Security System Documentation*  
*For technical problems, see Troubleshooting Guide and Hardware Debug Guide*
