#!/usr/bin/env python3
"""
InMoov PC Relay Server — Dual Arduino
======================================
Arduino MEGA  -> Eyes, Head, Jaw   (all commands except W_)
Arduino UNO   -> Wheels / L293D    (commands: W_FWD, W_BWD, W_LEFT, W_RIGHT, W_STOP, W_SPIN)

Requirements:
  pip install flask pyserial

Usage (Windows):
  python server.py --mega COM3 --uno COM4 --port 8080

Usage (Raspberry Pi):
  python server.py --mega /dev/ttyUSB0 --uno /dev/ttyUSB1 --port 8080

To find your ports:
  Windows  -> Device Manager -> Ports (COM & LPT)
  Linux/Pi -> ls /dev/tty*
"""

import argparse
import threading
import time
from flask import Flask, request, jsonify
import serial
import serial.tools.list_ports

app = Flask(__name__)

# Two serial connections
ser_mega = None   # Arduino Mega - Eyes / Head / Jaw
ser_uno  = None   # Arduino Uno  - Wheels

lock_mega = threading.Lock()
lock_uno  = threading.Lock()

def connect_serial(port, baud=9600, name="Arduino"):
    try:
        s = serial.Serial(port, baud, timeout=1)
        time.sleep(2)
        print(f"OK {name} connected on {port} @ {baud} baud")
        return s
    except Exception as e:
        print(f"FAIL {name} on {port}: {e}")
        return None

def send_to(ser, lock, cmd):
    if ser is None or not ser.is_open:
        return False, "Serial not connected"
    with lock:
        try:
            ser.write((cmd.strip() + "\n").encode("utf-8"))
            ser.flush()
            response = ""
            deadline = time.time() + 0.5
            while time.time() < deadline:
                if ser.in_waiting:
                    response += ser.read(ser.in_waiting).decode("utf-8", errors="ignore")
                    if "\n" in response:
                        break
                time.sleep(0.01)
            return True, response.strip() or "OK"
        except Exception as e:
            return False, str(e)

def route_command(cmd):
    # W_ commands go to Uno (wheels), everything else to Mega (head)
    if cmd.startswith("W_"):
        return send_to(ser_uno, lock_uno, cmd)
    else:
        return send_to(ser_mega, lock_mega, cmd)

@app.route("/ping", methods=["GET"])
def ping():
    return jsonify({
        "status": "ok",
        "mega": ser_mega is not None and ser_mega.is_open,
        "uno":  ser_uno  is not None and ser_uno.is_open,
    })

@app.route("/command", methods=["POST"])
def command():
    data = request.get_json(force=True, silent=True) or {}
    cmd  = data.get("cmd", "").strip().upper()
    if not cmd:
        return jsonify({"error": "No command"}), 400
    if cmd == "PING":
        return jsonify({"status": "pong"}), 200
    target = "UNO (Wheels)" if cmd.startswith("W_") else "MEGA (Head)"
    print(f"-> [{target}] {cmd}")
    ok, response = route_command(cmd)
    print(f"<- {response}")
    if ok:
        return jsonify({"status": "ok", "response": response}), 200
    else:
        return jsonify({"status": "error", "message": response}), 500

@app.route("/status", methods=["GET"])
def status():
    return jsonify({
        "mega": {"connected": ser_mega is not None and ser_mega.is_open, "port": ser_mega.port if ser_mega else "none"},
        "uno":  {"connected": ser_uno  is not None and ser_uno.is_open,  "port": ser_uno.port  if ser_uno  else "none"},
    })

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--mega",  type=str, default=None)
    parser.add_argument("--uno",   type=str, default=None)
    parser.add_argument("--port",  type=int, default=8080)
    parser.add_argument("--baud",  type=int, default=9600)
    args = parser.parse_args()

    print("=" * 50)
    print("  InMoov Dual Arduino Relay Server")
    print("=" * 50)

    if not args.mega and not args.uno:
        ports = [p.device for p in serial.tools.list_ports.comports()]
        print(f"  Available ports: {ports}")
        if len(ports) >= 1: args.mega = ports[0]
        if len(ports) >= 2: args.uno  = ports[1]

    if args.mega:
        ser_mega = connect_serial(args.mega, args.baud, "Arduino MEGA (Head)")
    else:
        print("  WARNING: No MEGA port - head controls disabled")

    if args.uno:
        ser_uno = connect_serial(args.uno, args.baud, "Arduino UNO (Wheels)")
    else:
        print("  WARNING: No UNO port - wheel controls disabled")

    print(f"\n  Routing:")
    print(f"  W_* commands   -> UNO  ({args.uno  or 'not connected'})")
    print(f"  Other commands -> MEGA ({args.mega or 'not connected'})")
    print(f"\n  HTTP: http://0.0.0.0:{args.port}")
    print(f"  Run 'ipconfig' to find your PC IP\n")

    app.run(host="0.0.0.0", port=args.port, debug=False)
