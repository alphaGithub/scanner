import socket
import json

HC05_MAC = "20:25:05:00:CB:AD"
PORT = 1

def connect():
    sock = socket.socket(socket.AF_BLUETOOTH, socket.SOCK_STREAM, socket.BTPROTO_RFCOMM)
    sock.connect((HC05_MAC, PORT))
    sock.settimeout(5)
    return sock

def read_line(sock):
    data = b""
    while True:
        char = sock.recv(1)
        if not char:
            break
        data += char
        if char == b'\n':
            break
    return data.decode('utf-8', errors='ignore').strip()

print("Connecting to HC-05...")

try:
    sock = connect()
    print("Connected! Reading distance...\n")

    while True:
        try:
            line = read_line(sock)
            if not line:
                continue

            # Parse JSON
            data = json.loads(line)
            distance = data.get("d")

            if distance is None:
                print("Out of range")
            else:
                print(f"Distance: {distance} cm  |  {distance/100:.3f} m")

        except json.JSONDecodeError:
            print(f"Bad data: {line}")

        except socket.timeout:
            continue

        except KeyboardInterrupt:
            print("\nStopping...")
            break

except Exception as e:
    print(f"Connection failed: {e}")

finally:
    sock.close()
    print("Disconnected.")
