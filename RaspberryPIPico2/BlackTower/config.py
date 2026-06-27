#!/usr/bin/env python3
import os
import sys
import subprocess
from pathlib import Path

# Since I am learning: Local shadow copies
FAN_CFG_LOCAL = Path("./fans.cfg")
LED_CFG_LOCAL = Path("./leds.cfg")

# Since I am learning: Serial device for mpremote
PICO_PORT = "/dev/pico"  # adjust if needed

def usage():
    print("Usage:")
    print("  config.py fan F1|F2|F3|F4 <value0-10>")
    print("  config.py led L1..L13 <value 0-10>")
    sys.exit(1)

def load_local_cfg(path, count):
    if not path.exists():
        return [0] * count
    with path.open("r", encoding="utf-8") as f:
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
        vals.append(max(0, min(10, v)))
    while len(vals) < count:
        vals.append(0)
    return vals

def save_local_cfg(path, vals):
    tmp = path.with_suffix(".tmp")
    with tmp.open("w", encoding="utf-8") as f:
        f.write(",".join(str(v) for v in vals) + "\n")
    os.replace(tmp, path)

# Since I am learning: Define function push_to_pico
def push_to_pico(local_path, remote_name):
    # Copy config file
	subprocess.run(
    	["mpremote", "connect", PICO_PORT, "cp", str(local_path), f":{remote_name}"],
    	check=True,
	)

# Since I am learning: Define function main function
def main():
	if len(sys.argv) != 4:
		usage()

	mode = sys.argv[1].lower()   # "fan" or "led"
	chan = sys.argv[2].upper()   # "F1"/"L5" etc.
	try:
		new_val = int(sys.argv[3])
	except ValueError:
		usage()

	if not (0 <= new_val <= 10):
		usage()

	if mode == "fan":
		if chan not in ("F1", "F2", "F3", "F4"):
			usage()
		idx = int(chan[1]) - 1           # F1->0...
		count = 4
		local_path = FAN_CFG_LOCAL
		remote_name = "fans.cfg"
	elif mode == "led":
		if not chan.startswith("L"):
			usage()
		try:
			led_idx = int(chan[1:])
		except ValueError:
			usage()
		if not (1 <= led_idx <= 13):
			usage()
		idx = led_idx - 1                # L1->0...
		count = 13
		local_path = LED_CFG_LOCAL
		remote_name = "leds.cfg"
	else:
		usage()

	vals = load_local_cfg(local_path, count)
	vals[idx] = new_val
	save_local_cfg(local_path, vals)
	print(f"{mode} updated {chan} to {new_val}: {','.join(str(v) for v in vals)}")

	try:
		push_to_pico(local_path, remote_name)
		print(f"Pushed {remote_name} to Pico via mpremote.")

		# Now reset the Pico so main.py runs from boot
		subprocess.run(
			[
				"mpremote",
				"connect",
				PICO_PORT,
				"reset",
			],
			check=True,
		)
		print("Reset Pico via mpremote.")

	except subprocess.CalledProcessError as e:
		print("Error talking to Pico via mpremote:", e)
		sys.exit(1)

# Since I am learning: run main
if __name__ == "__main__":
    main()