import sqlite3

db = sqlite3.connect("monitor.db")

query = """
SELECT d.name,
       COUNT(o.id) AS outages,
       COALESCE(SUM((julianday(COALESCE(o.up_at, datetime('now', 'localtime')))
                     - julianday(o.down_at)) * 1440), 0) AS minutes_down,
       SUM(o.id IS NOT NULL AND o.up_at IS NULL) AS still_open
FROM devices d
LEFT JOIN outages o ON o.device_id = d.id
GROUP BY d.id
ORDER BY minutes_down DESC
"""

print(f"{'Device':12} {'Outages':>7} {'Minutes down':>13}  Status")
for name, outages, minutes, still_open in db.execute(query):
    status = "DOWN" if still_open else "OK"
    print(f"{name:12} {outages:7} {minutes:13.1f}  {status}")

db.close()