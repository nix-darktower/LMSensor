#!/bin/sh
set -e
PORT=/dev/pico      # or /dev/ttyACM0

mpremote connect "$PORT" cp leds.cfg :leds.cfg
mpremote connect "$PORT" cp fans.cfg :fans.cfg
mpremote connect "$PORT" reset
