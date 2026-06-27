from machine import Pin
import time

# Use on-board LED instead of an external pin
KEY_PIN = "LED"       # special name for the built-in LED[web:105][web:110]
WPM = 12.5
MESSAGE = "CQ "
PAUSE_BETWEEN_LOOPS = 1.0   # seconds between repeats

# Morse timing (seconds)
DIT = 1.2 / WPM                    # length of one dit[web:91]
DAH = 3 * DIT                      # dash is 3 dits[web:92][web:98]
INTRA_GAP = DIT                    # between dits/dahs in a character[web:92][web:98]
LETTER_GAP = 3 * DIT               # between characters[web:92][web:98]
WORD_GAP = 7 * DIT                 # between words[web:92][web:98]

# Morse table (C, Q and space)
MORSE = {
    "C": "-.-.",
    "Q": "--.-",
    " ": " "
}

key = Pin(KEY_PIN, Pin.OUT, value=0)

def key_down():
    key.value(1)

def key_up():
    key.value(0)

def send_symbol(symbol: str):
    if symbol == '.':
        key_down()
        time.sleep(DIT)
        key_up()
    elif symbol == '-':
        key_down()
        time.sleep(DAH)
        key_up()
    else:
        return
    # gap between elements in same character
    time.sleep(INTRA_GAP)

def send_char(ch: str):
    ch = ch.upper()
    if ch == ' ':
        time.sleep(WORD_GAP)
        return

    pattern = MORSE.get(ch)
    if not pattern:
        return

    for s in pattern:
        send_symbol(s)
    time.sleep(LETTER_GAP)

def send_message(msg: str):
    for ch in msg:
        send_char(ch)

while True:
    send_message(MESSAGE)          # blink "CQ " on the LED
    time.sleep(PAUSE_BETWEEN_LOOPS)

