from machine import Pin, PWM
from neopixel import NeoPixel
import time

# ---- Fan setup: 4 fans driven from one PWM line ----
FAN_PWM_GPIO = 16
FAN_PWM_HZ = 25_000       # Intel 4-wire spec nominal [web:22]
FAN_DUTY = 0.50           # 50% duty, all 4 fans

fan_pwm = PWM(Pin(FAN_PWM_GPIO, Pin.OUT))
fan_pwm.freq(FAN_PWM_HZ)
fan_pwm.duty_u16(int(FAN_DUTY * 65535))

# ---- Tach setup: only one fan's tach connected ----
TACH_GPIO = 17
tach_pin = Pin(TACH_GPIO, Pin.IN)  # assume external/fan pull-up or safe level shifting

PULSES_PER_REV = 2  # standard PC fan tach [web:13][web:18][web:22]

def read_rpm(sample_time=0.5):
    pulses = 0
    last = tach_pin.value()
    start = time.ticks_ms()

    while time.ticks_diff(time.ticks_ms(), start) < int(sample_time * 1000):
        v = tach_pin.value()
        if v == 1 and last == 0:
            pulses += 1
        last = v

    pps = pulses / sample_time
    rpm = int((pps * 60) / PULSES_PER_REV)
    return rpm

# ---- LED strip: one long strip on one pin ----
LED_GPIO = 0
LED_COUNT = 150
BRIGHTNESS = 0.3  # keep current reasonable on 10 A PSU [web:32][web:44]

np = NeoPixel(Pin(LED_GPIO, Pin.OUT), LED_COUNT)

def wheel(pos):
    if pos < 85:
        return (255 - pos * 3, pos * 3, 0)
    if pos < 170:
        pos -= 85
        return (0, 255 - pos * 3, pos * 3)
    pos -= 170
    return (pos * 3, 0, 255 - pos * 3)

def scale(rgb, s):
    return (int(rgb[0]*s), int(rgb[1]*s), int(rgb[2]*s))

# ---- Main loop ----
i = 0
h = 0
last_rpm_time = time.ticks_ms()

while True:
    # LED animation over the entire 150-LED strip
    for k in range(LED_COUNT):
        np[k] = (0, 0, 0)
    np[i] = scale(wheel(h), BRIGHTNESS)
    np.write()

    i = (i + 1) % LED_COUNT
    h = (h + 2) & 0xFF

    # Periodic RPM read of single reference fan
    now = time.ticks_ms()
    if time.ticks_diff(now, last_rpm_time) > 1000:
        rpm = read_rpm(sample_time=0.5)
        print("Reference fan RPM:", rpm)
        last_rpm_time = now

    time.sleep_ms(30)

