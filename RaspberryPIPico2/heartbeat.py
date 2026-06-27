from machine import Pin
import time

led = Pin("LED", Pin.OUT)

while True:
    led.value(1)     # LED on
    time.sleep(.2)    # Stay on for .2 seconds
    led.value(0)     # LED off
    time.sleep(2.5)    # Stay off for 1 second