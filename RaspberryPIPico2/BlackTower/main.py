# main.py - top-level scheduler, runs every 5 seconds

import time
import leds
#import fans as fans
#from temps import TempManager

# create temperature manager (blank logic for now)
#temps = TempManager()
#ds.refresh()

while True:
    # Update temperature readings (non-blocking-ish)
 	#   temps.refresh()
 
 	# Optionally inspect temps here:
	#int(temps.get_temps())

    # Let LEDs and fans check their cfg files and update PWM
	#    fans.refresh()
	leds.refresh()
    # Sleep ~1 second between cycles
	time.sleep(.05) #20 FPS-ish
