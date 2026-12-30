# Network Monitor

A Python tool that monitors devices on a local network, logs outages and sends Telegram alerts.

## Dashboard

![Network monitor dashboard showing device status and recent outages](dashboard.png)

## Features

- Pings multiple devices concurrently
- Checks TCP ports for services and devices that block ping
- Marks a device as down after three consecutive failed checks
- Records outages in an SQLite database
- Sends Telegram alerts on failure and recovery
- Provides a command-line report and a web dashboard

## Setup

1. Install the dependencies: `python -m pip install -r requirements.txt`
2. Create `config.py` containing `TOKEN` and `CHAT_ID` for your Telegram bot.
3. Create `devices.txt` with one `name,ip` entry per line. Add `,port` to check a TCP port instead of pinging.

## Usage

- `python monitor.py` starts monitoring.
- `python report.py` shows outage totals.
- `python dashboard.py` serves the dashboard at http://127.0.0.1:5000.