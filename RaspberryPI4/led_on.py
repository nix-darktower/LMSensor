#!/usr/bin/env python3

import RPi.GPIO as GPIO
import time

PIN = 18          # BCM numbering: GPIO18 (physical pin 12)

GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)
GPIO.setup(PIN, GPIO.OUT)

try:
    GPIO.output(PIN, GPIO.HIGH)  # turn GPIO18 on
    print("GPIO18 ON")
    while True:
        time.sleep(1)            # keep script running so pin stays on
except KeyboardInterrupt:
    pass
finally:
    GPIO.cleanup()               # reset GPIO on exit

