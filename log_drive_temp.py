#!/usr/bin/env python3
import csv
import subprocess
import datetime
from pathlib import Path

DEVICE = "/dev/sda"
CSV_FILE = "/var/log/drive_temp_log.csv"
ATTRIBUTE_ID = "194"          # Temperature_Celsius for most SATA SSDs
ATTRIBUTE_NAME = "Temperature_Celsius"


def get_smart_temp_line() -> str | None:
    """
    Run smartctl and return the line for attribute 194 Temperature_Celsius,
    or None if not found.
    """
    result = subprocess.run(
        ["smartctl", "-A", DEVICE],
        capture_output=True,
        text=True,
        check=False,  # don't raise on non-zero
    )

    if result.returncode != 0:
        # Optional: print stderr if you want debugging
        # print("smartctl exited with", result.returncode)
        # print(result.stderr)
        pass

    for line in result.stdout.splitlines():
        if ATTRIBUTE_ID in line and ATTRIBUTE_NAME in line:
            return line.strip()
    return None


def parse_temp_line(line: str) -> dict:
    """
    Parse a line like:
    194 Temperature_Celsius ... 29 (Min/Max 24/40)

    Returns dict with current, min, max.
    """
    parts = line.split()

    # Find current value: last plain integer before '('
    current = None
    for p in parts[::-1]:
        if p.startswith("("):
            continue
        try:
            current = int(p)
            break
        except ValueError:
            continue

    if current is None:
        raise ValueError(f"Could not parse current temperature from line: {line}")

    # Find token like "24/40)" and split for Min/Max
    min_val = None
    max_val = None
    for p in parts:
        if "/" in p and p.rstrip(")").replace("/", "").isdigit():
            mm = p.rstrip(")").split("/", 1)
            try:
                min_val = int(mm[0])
                max_val = int(mm[1])
                break
            except (ValueError, IndexError):
                continue

    if min_val is None or max_val is None:
        raise ValueError(f"Could not parse Min/Max from line: {line}")

    return {
        "temp_current_c": current,
        "temp_min_c": min_val,
        "temp_max_c": max_val,
    }


def append_to_csv(filename: str, row: dict) -> None:
    """
    Append one row with timestamp + temps to CSV, no header.
    """
    path = Path(filename)
    write_header = False  # explicitly never write a header

    row = {
        "timestamp": datetime.datetime.now().isoformat(),
        **row,
    }

    fieldnames = ["timestamp", "temp_current_c", "temp_min_c", "temp_max_c"]

    with path.open("a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if write_header:
            writer.writeheader()
        writer.writerow(row)


def main():
    line = get_smart_temp_line()
    if line is None:
        raise SystemExit("Temperature attribute line not found in smartctl output")

    temps = parse_temp_line(line)
    append_to_csv(CSV_FILE, temps)


if __name__ == "__main__":
    main()
