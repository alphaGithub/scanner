#!/usr/bin/env python3
"""Read distance data streamed from the HC-05 over /dev/rfcomm0.

Prereqs (run once on the Pi):
    sudo apt install python3-serial
    sudo rfcomm bind /dev/rfcomm0 20:25:05:00:CB:AD 1
"""

import json
import time
import serial

PORT = "/dev/rfcomm0"
BAUD = 9600
RECONNECT_DELAY = 2  # seconds between reconnect attempts


def read_stream():
    ser = serial.Serial(PORT, BAUD, timeout=1)
    print(f"[reader] connected to {PORT}")
    try:
        while True:
            line = ser.readline().decode(errors="ignore").strip()
            if not line:
                continue
            try:
                data = json.loads(line)
            except json.JSONDecodeError:
                continue  # partial or garbled frame
            d = data.get("d")
            if d is None:
                print("OUT OF RANGE")
            else:
                print(f"{d:.1f} cm")
    finally:
        ser.close()


def main():
    while True:
        try:
            read_stream()
        except (serial.SerialException, OSError) as e:
            print(f"[reader] {e}; retrying in {RECONNECT_DELAY}s")
            time.sleep(RECONNECT_DELAY)
        except KeyboardInterrupt:
            print("\n[reader] bye")
            return


if __name__ == "__main__":
    main()
