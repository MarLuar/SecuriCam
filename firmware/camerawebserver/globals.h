#ifndef GLOBALS_H
#define GLOBALS_H

#include "Arduino.h"

// Forward declarations
enum SecurityState {
  IDLE,
  PIR_SETTLING,
  MOTION_DETECTED,
  AWAITING_USER_INPUT,
  ALARM_ACTIVE
};

// External variable declarations
extern bool motionAlertPending;
extern String ownerPhoneNumber;
extern String policePhoneNumber;
extern SecurityState currentState;
extern unsigned long motionDetectedTime;
const unsigned long USER_RESPONSE_TIMEOUT = 15000; // 15 seconds to respond

// External function declarations
extern void handleIntruderConfirmed();
extern void handleKnownPerson();

#endif // GLOBALS_H
