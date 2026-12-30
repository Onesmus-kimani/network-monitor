import platform
import socket
import sqlite3
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

import requests
from config import TOKEN, CHAT_ID

def is_up(ip):
    windows = platform.system() == "Windows"
    count_flag = "-n" if windows else "-c"
    result = subprocess.run(["ping", count_flag, "1", ip],
                            capture_output=True, text=True)
    if windows:
        return "TTL=" in result.stdout
    return result.returncode == 0

def is_open(ip, port):
    try:
        with socket.create_connection((ip, port), timeout=3):
            return True
    except OSError:
        return False

def check(device):
    device_id, name, ip, port = device
    return is_open(ip, port) if port else is_up(ip)

def now():
    return datetime.now().isoformat(sep=" ", timespec="seconds")

def alert(message):
    text = f"{now()} {message}"
    print(text)
    try:
        response = requests.post(
            f"https://api.telegram.org/bot{TOKEN}/sendMessage",
            data={"chat_id": CHAT_ID, "text": text},
            timeout=10,
        )
        response.raise_for_status()
    except requests.RequestException:
        print("Could not send the Telegram alert")

def setup_database():
    db = sqlite3.connect("monitor.db")
    db.executescript("""
        CREATE TABLE IF NOT EXISTS devices (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            ip TEXT NOT NULL UNIQUE
        );
        CREATE TABLE IF NOT EXISTS outages (
            id INTEGER PRIMARY KEY,
            device_id INTEGER NOT NULL REFERENCES devices(id),
            down_at TEXT NOT NULL,
            up_at TEXT
        );
    """)
    return db

def load_devices(db, filename):
    devices = []
    with open(filename) as file:
        for line in file:
            if line.strip():
                parts = [part.strip() for part in line.split(",")]
                name, ip = parts[0], parts[1]
                port = int(parts[2]) if len(parts) > 2 else None
                db.execute("INSERT OR IGNORE INTO devices (name, ip) VALUES (?, ?)",
                           (name, ip))
                device_id = db.execute("SELECT id FROM devices WHERE ip = ?",
                                       (ip,)).fetchone()[0]
                devices.append((device_id, name, ip, port))
    db.commit()
    return devices

def record(db, device_id, name, up, fails):
    open_outage = db.execute(
        "SELECT id FROM outages WHERE device_id = ? AND up_at IS NULL",
        (device_id,)).fetchone()

    if up:
        fails[device_id] = 0
        if open_outage:
            db.execute("UPDATE outages SET up_at = ? WHERE id = ?",
                       (now(), open_outage[0]))
            alert(f"{name} RECOVERED")
    else:
        fails[device_id] = fails.get(device_id, 0) + 1
        if fails[device_id] >= 3 and not open_outage:
            db.execute("INSERT INTO outages (device_id, down_at) VALUES (?, ?)",
                       (device_id, now()))
            alert(f"{name} is DOWN")
    db.commit()

db = setup_database()
devices = load_devices(db, "devices.txt")
fails = {}
print("Monitoring... press Ctrl+C to stop")

try:
    while True:
        with ThreadPoolExecutor() as pool:
            results = list(pool.map(check, devices))
        for (device_id, name, ip, port), up in zip(devices, results):
            record(db, device_id, name, up, fails)
            target = f"{ip}:{port}" if port else ip
            print(f"{name:12} {target:21} {'UP' if up else 'DOWN'}")
        print("---", now())
        time.sleep(10)
except KeyboardInterrupt:
    print("Stopped")
    db.close()