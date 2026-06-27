# fans.py - handle 4 PWM fans from fans.cfg (for now)

from machine import Pin, PWM
import uos

FAN_PINS = [18, 19, 20, 21]
FAN_FREQ = 25_000  # Hz

_fans = []
for gp in FAN_PINS:
    p = PWM(Pin(gp))
    p.freq(FAN_FREQ)
    p.duty_u16(0)
    _fans.append(p)

FAN_CFG = "fans.cfg"
_last_fan_sig = None
_last_fan_vals = [0] * len(_fans)

def _map_value_to_duty(v):
    if v <= 0:
        return 0
    if v >= 10:
        return 65535
    return int(65535 * v / 10)

def _read_values_from_file(path, count):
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

def _get_file_signature(path):
    try:
        st = uos.stat(path)
        size = st[6]
        mtime = st[8] if len(st) > 8 else 0
        return (size, mtime)
    except OSError:
        return None

def refresh():
    """
    Call this from main.py; it checks fans.cfg and updates PWM if changed.
    Later we can integrate temps here instead of reading the file.
    """
    global _last_fan_sig, _last_fan_vals
    sig = _get_file_signature(FAN_CFG)
    if sig is None:
        if any(_last_fan_vals):
            _last_fan_vals = [0] * len(_fans)
            for pwm in _fans:
                pwm.duty_u16(0)
        return

    if sig != _last_fan_sig:
        _last_fan_sig = sig
        try:
            vals = _read_values_from_file(FAN_CFG, len(_fans))
        except OSError:
            return
        if vals != _last_fan_vals:
            _last_fan_vals = vals
            for pwm, v in zip(_fans, vals):
                pwm.duty_u16(_map_value_to_duty(v))
