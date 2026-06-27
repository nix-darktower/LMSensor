# leds.py - handle 13 PWM LEDs from leds.cfg

from machine import Pin, PWM

# Adjust pins for your wiring
LED_PINS = [16, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14]
LED_FREQ = 1000  # Hz

# Create PWM objects for each LED and start them off
_leds = []
for gp in LED_PINS:
    p = PWM(Pin(gp))
    p.freq(LED_FREQ)
    p.duty_u16(0)
    _leds.append(p)

LED_CFG = "leds.cfg"
_last_led_vals = [0] * len(_leds)

def _map_value_to_duty(v: int) -> int:
    # Map 0..10 -> 0..65535
    if v <= 0:
        return 0
    if v >= 10:
        return 65535
    return int(65535 * v / 10)

def _read_values_from_file(path: str, count: int):
    with open(path) as f:
        line = f.readline().strip()
    if not line:
        return [0] * count

    parts = line.split(",")
    vals = []
    for x in parts[:count]:
        try:
            v = int(x)
        except ValueError:
            v = 0
        v = max(0, min(10, v))
        vals.append(v)

    while len(vals) < count:
        vals.append(0)

    return vals

def refresh():
    """
    Call this periodically from main.py.
    It reads leds.cfg and updates PWM when values change.
    """
    global _last_led_vals

    try:
        vals = _read_values_from_file(LED_CFG, len(_leds))
    except OSError:
        vals = [0] * len(_leds)

    if vals != _last_led_vals:
        _last_led_vals = vals
        for pwm, v in zip(_leds, vals):
            pwm.duty_u16(_map_value_to_duty(v))
