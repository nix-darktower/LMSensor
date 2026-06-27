#!/usr/bin/env python3
import csv
import subprocess
import datetime
from pathlib import Path

CSV_FILE = "/var/log/sensors_temp_log.csv"
SENSORS_CMD = ["sensors", "-u"]

# Optional mapping to rename keys:
# e.g. {"coretemp-isa-0000.temp1_input": "cpu_package_temp"}
LABEL_MAP = {}


def parse_sensors_output(text: str) -> dict:
    """
    Parse 'sensors -u' output into a flat dict, but only keep
    keys ending in '_input' (e.g. temp1_input).
    """
    data = {}
    current_chip = None

    for raw_line in text.splitlines():
        line = raw_line.rstrip()

        if not line:
            continue

        # Chip header, e.g. 'coretemp-isa-0000'
        if line and not line.startswith((" ", "\t")) and ":" not in line:
            current_chip = line.strip()
            continue

        if current_chip is None:
            continue

        # Key/value lines, e.g. '  temp1_input: 39.000'
        if ":" not in line:
            continue

        key_part, value_part = line.split(":", 1)
        key = key_part.strip()

        # Only keep *_input entries
        if not key.endswith("_input"):
            continue

        tokens = value_part.strip().split()
        if not tokens:
            continue

        value_str = tokens[0]

        try:
            value = float(value_str)
        except ValueError:
            continue

        full_label = f"{current_chip}.{key}"
        label = LABEL_MAP.get(full_label, full_label)
        data[label] = value

    return data


def read_sensors() -> dict:
    """Run sensors and return parsed readings."""
    result = subprocess.run(
        SENSORS_CMD,
        capture_output=True,
        text=True,
        check=True,
    )
    return parse_sensors_output(result.stdout)


def append_to_csv(filename: str, row: dict) -> None:
    """
    Append one row (dict) to CSV, no header row.
    """
    if "timestamp" not in row:
        row = {"timestamp": datetime.datetime.now().isoformat(), **row}

    path = Path(filename)

    # Fixed column order: timestamp first, then keys sorted for stability
    keys = sorted(k for k in row.keys() if k != "timestamp")
    fieldnames = ["timestamp"] + keys

    # Reorder row according to fieldnames
    ordered_row = {k: row.get(k, "") for k in fieldnames}

    with path.open("a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        # No header write here
        writer.writerow(ordered_row)


def main():
    sensors_data = read_sensors()
    append_to_csv(CSV_FILE, sensors_data)


if __name__ == "__main__":
    main()
