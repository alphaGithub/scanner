# scanner

A poor-man's radar. A servo sweeps an ultrasonic sensor across 0–180°, an
Arduino Nano measures distance at each angle and streams it to a Raspberry Pi
over Bluetooth, and the Pi renders the returns as a radar sweep on a small OLED.

## Architecture

```
┌──────────────────────────────────────────────────────────────────┐
│  Arduino Nano  (firmware — nano/)                                  │
│                                                                    │
│   HC-SR04  ──>  median filter (5 samples)  ──>  HC-05 Bluetooth    │
│   ultrasonic    scanner.ino                     bluetooth.cpp      │
└───────────────────────────────┬────────────────────────────────────┘
                                 │  JSON  {"d": <cm>}  over RFCOMM
                                 ▼
┌──────────────────────────────────────────────────────────────────┐
│  Raspberry Pi  (Python — orchestrated by main.py)                  │
│                                                                    │
│   BluetoothManager ──latest_distance──┐                            │
│   (bluetooth.py)                       │                            │
│   RFCOMM reader thread                 ▼                            │
│                                                                    │
│   ServoManger ◀──move(angle)──── ScanManger ──get_distances()──┐   │
│   (servo.py)                     (scan.py)                      │   │
│   GPIO18 servo                   distances[0..180], -1 = O.O.R   │   │
│   sweeps 0↔180°                  background sweep thread         ▼   │
│                                                                    │
│                                              DisplayManager / OLED  │
│                                              (display.py)           │
│                                              SH1106 radar @ 0x3C    │
└──────────────────────────────────────────────────────────────────┘
```

## Data flow

1. **Nano** pulses the HC-SR04, takes 5 samples, median-filters them, and sends
   the distance (cm) as a JSON line `{"d": <cm>}` over the HC-05 serial link.
   Out-of-range readings are sent as `-1`.
2. **`BluetoothManager`** connects to the HC-05 over RFCOMM and continuously
   reads the newest distance in a background thread (`latest_distance`).
3. **`ScanManger`** drives the servo back and forth (`ServoManger`), and at each
   angle records the current `latest_distance` into `distances[angle]`
   (index = degree, `-1` = out of range / not yet scanned). Runs in its own
   thread once `start()` is called.
4. **`DisplayManager` / `OLEDDisplay`** polls `get_distances()` and draws a radar
   on the SH1106: range rings as a grid, plus a lit radial line from the origin
   out to each detected object.

## Modules

| File           | Role                                                            |
|----------------|-----------------------------------------------------------------|
| `main.py`      | Wires everything together and runs the display refresh loop.    |
| `servo.py`     | `ServoManger` — angular servo on GPIO18 (0–180°).               |
| `bluetooth.py` | `BluetoothManager` — RFCOMM client + background reader thread.   |
| `scan.py`      | `ScanManger` — sweep + per-angle distance buffer.               |
| `display.py`   | `OLEDDisplay` / `DisplayManager` — SH1106 radar rendering.      |
| `nano/`        | Arduino firmware: ultrasonic read + Bluetooth send.             |
| `blt1.py`      | Standalone single-threaded Bluetooth reader (debug / reference).|

## Running

See [SETUP.md](SETUP.md) for wiring, dependencies, and OS configuration. Once
set up:

```bash
python3 main.py
```

The servo will calibrate (0 → 90 → 180°), the sweep starts, and the radar
appears on the OLED. Press `Ctrl-C` to stop.

## Tuning

- `ScanManger(..., sweepRate=10)` — angle steps per second (servo settle time).
- `OLEDDisplay.MAX_DIST` — distance (cm) mapped to the outer radar ring.
- `OLEDDisplay.RINGS` — number of reference range rings.
- `main.REFRESH_RATE` — OLED redraw rate (polls per second).
