from machine import Pin
import time, sys
import uselect

led = Pin("LED", Pin.OUT)

interval = 500  # default blink interval in ms
last_toggle = time.ticks_ms()

poll = uselect.poll()
poll.register(sys.stdin, uselect.POLLIN)

print("Type a number (ms) and Enter to change blink rate.")

def check_usb():
    global interval
    # See if there is data waiting on USB stdin
    res = poll.poll(0)
    if res:
        line = sys.stdin.readline().strip()
        try:
            new_int = int(line)
            if new_int > 0:
                interval = new_int
                print("New interval:", interval, "ms")
        except ValueError:
            print("Invalid value:", line)

while True:
    now = time.ticks_ms()

    # Blink LED based on current interval
    if time.ticks_diff(now, last_toggle) >= interval:
        last_toggle = now
        led.toggle()

    # Check for incoming USB commands
    check_usb()

