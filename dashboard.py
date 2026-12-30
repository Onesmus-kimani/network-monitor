import sqlite3
from flask import Flask, render_template_string

app = Flask(__name__)

PAGE = """
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="refresh" content="15">
<title>Network monitor</title>
<style>
  body { font-family: system-ui, sans-serif; max-width: 48rem; margin: 2rem auto; padding: 0 1rem; color: #111; }
  .scroll { overflow-x: auto; }
  table { width: 100%; border-collapse: collapse; margin-bottom: 2rem; }
  th, td { text-align: left; padding: .5rem; border-bottom: 1px solid #ccc; }
  .down { color: #a30000; font-weight: bold; }
</style>
</head>
<body>
<h1>Network monitor</h1>
<p>Status comes from the outage log, so keep monitor.py running. This page refreshes every 15 seconds.</p>

{% if error %}
  <p class="down">Cannot read monitor.db. Run monitor.py first.</p>
{% else %}
  <h2>Devices</h2>
  {% if devices %}
  <div class="scroll"><table>
    <tr><th scope="col">Name</th><th scope="col">IP address</th><th scope="col">Status</th></tr>
    {% for name, ip, down in devices %}
    <tr><td>{{ name }}</td><td>{{ ip }}</td>
        <td class="{{ 'down' if down else '' }}">{{ 'Down' if down else 'Up' }}</td></tr>
    {% endfor %}
  </table></div>
  {% else %}<p>No devices yet. Add them to devices.txt.</p>{% endif %}

  <h2>Last 10 outages</h2>
  {% if outages %}
  <div class="scroll"><table>
    <tr><th scope="col">Device</th><th scope="col">Went down</th><th scope="col">Came back</th></tr>
    {% for name, down_at, up_at in outages %}
    <tr><td>{{ name }}</td><td>{{ down_at }}</td><td>{{ up_at or 'Still down' }}</td></tr>
    {% endfor %}
  </table></div>
  {% else %}<p>No outages recorded.</p>{% endif %}
{% endif %}
</body>
</html>
"""

@app.route("/")
def home():
    try:
        db = sqlite3.connect("file:monitor.db?mode=ro", uri=True)
        devices = db.execute("""
            SELECT name, ip, EXISTS(SELECT 1 FROM outages o
                   WHERE o.device_id = d.id AND o.up_at IS NULL)
            FROM devices d ORDER BY name""").fetchall()
        outages = db.execute("""
            SELECT d.name, o.down_at, o.up_at FROM outages o
            JOIN devices d ON d.id = o.device_id
            ORDER BY o.down_at DESC LIMIT 10""").fetchall()
        db.close()
    except sqlite3.Error:
        return render_template_string(PAGE, error=True)
    return render_template_string(PAGE, devices=devices, outages=outages, error=False)

app.run(port=5000)