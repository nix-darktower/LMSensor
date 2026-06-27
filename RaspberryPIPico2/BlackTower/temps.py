# temps.py - DS18B20 manager, up to 10 sensors on one GPIO

from machine import Pin
import onewire, ds18x20
import time

DS18_PIN = 16  # single 1-Wire bus pin

class TempManager:
    def __init__(self, pin_num=DS18_PIN):
        self._ow = onewire.OneWire(Pin(pin_num))
        self._ds = ds18x20.DS18X20(self._ow)
        self._roms = self._ds.scan()  # up to 10 devices on the bus [web:197][web:199]
        if len(self._roms) > 10:
            self._roms = self._roms[:10]
        self._temps = [None] * len(self._roms)
        self._last_conv = time.ticks_ms()
        self._conv_interval = 1000  # ms
        if self._roms:
            self._do_conversion_and_read()

    def sensor_count(self):
        return len(self._roms)

    def get_temps(self):
        return self._temps

    def _do_conversion_and_read(self):
        self._ds.convert_temp()
        time.sleep_ms(750)
        for i, rom in enumerate(self._roms):
            try:
                t = self._ds.read_temp(rom)
            except Exception:
                t = None
            self._temps[i] = t
        self._last_conv = time.ticks_ms()

    def refresh(self):
        """
        Call periodically; it will update temps every _conv_interval ms.
        """
        now = time.ticks_ms()
        if time.ticks_diff(now, self._last_conv) >= self._conv_interval:
            self._do_conversion_and_read()
