"""
Tugas 12 - Aplikasi Flask sederhana untuk dideploy ke platform PaaS.
"""

import datetime
import html
import os
import platform
import socket
from flask import Flask, jsonify

app = Flask(__name__)

# Dapat diubah langsung di sini atau melalui Environment Variable NAMA_KELOMPOK di dashboard PaaS
NAMA_KELOMPOK = os.environ.get("NAMA_KELOMPOK", "Kelompok FoodGo")


def get_server_times():
    now_utc = datetime.datetime.now(datetime.timezone.utc)
    now_wib = now_utc + datetime.timedelta(hours=7)
    return now_utc, now_wib


@app.route("/")
def index():
    now_utc, now_wib = get_server_times()
    service_name = os.environ.get("RENDER_SERVICE_NAME", "Local / PythonAnywhere")
    kelompok_safe = html.escape(NAMA_KELOMPOK)
    service_safe = html.escape(service_name)
    hostname_safe = html.escape(socket.gethostname())
    python_ver = html.escape(platform.python_version())

    return f"""<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>FoodGo PaaS App — {kelompok_safe}</title>
  <style>
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: #0f172a;
      color: #e2e8f0;
      margin: 0;
      min-height: 100vh;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 24px;
    }}
    .card {{
      background: #1e293b;
      border: 1px solid #334155;
      border-radius: 14px;
      max-width: 560px;
      width: 100%;
      padding: 28px 32px;
      box-shadow: 0 20px 45px rgba(0, 0, 0, 0.35);
    }}
    .badge {{
      display: inline-block;
      background: #065f46;
      color: #a7f3d0;
      font-size: 12px;
      font-weight: 700;
      padding: 4px 10px;
      border-radius: 999px;
      margin-bottom: 12px;
    }}
    h1 {{
      margin: 0 0 6px 0;
      font-size: 24px;
      color: #ffffff;
    }}
    p.subtitle {{
      margin: 0 0 20px 0;
      color: #94a3b8;
      font-size: 14px;
    }}
    .grid {{
      display: grid;
      gap: 10px;
      background: #0f172a;
      border: 1px solid #334155;
      border-radius: 10px;
      padding: 16px;
    }}
    .row {{
      display: flex;
      justify-content: space-between;
      gap: 12px;
      font-size: 14px;
      border-bottom: 1px solid #1e293b;
      padding-bottom: 8px;
    }}
    .row:last-child {{
      border-bottom: none;
      padding-bottom: 0;
    }}
    .label {{ color: #94a3b8; }}
    .val {{ color: #f8fafc; font-weight: 600; text-align: right; }}
    .footer {{
      margin-top: 18px;
      font-size: 13px;
      color: #94a3b8;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }}
    a {{ color: #38bdf8; text-decoration: none; font-weight: 600; }}
    a:hover {{ text-decoration: underline; }}
  </style>
</head>
<body>
  <main class="card">
    <span class="badge">LIVE ON PAAS</span>
    <h1>FoodGo Web Service</h1>
    <p class="subtitle">Tugas 12 — Implementasi Platform as a Service (Flask + Gunicorn)</p>
    <div class="grid">
      <div class="row"><span class="label">Nama Kelompok</span><span class="val">{kelompok_safe}</span></div>
      <div class="row"><span class="label">Waktu Server (WIB)</span><span class="val">{now_wib.strftime('%Y-%m-%d %H:%M:%S WIB')}</span></div>
      <div class="row"><span class="label">Waktu Server (UTC)</span><span class="val">{now_utc.strftime('%Y-%m-%d %H:%M:%S UTC')}</span></div>
      <div class="row"><span class="label">Platform / Service</span><span class="val">{service_safe}</span></div>
      <div class="row"><span class="label">Host Container</span><span class="val">{hostname_safe}</span></div>
      <div class="row"><span class="label">Python Runtime</span><span class="val">Python {python_ver}</span></div>
    </div>
    <div class="footer">
      <span>Health Endpoint:</span>
      <a href="/health">/health (JSON)</a>
    </div>
  </main>
</body>
</html>"""


@app.route("/health")
def health():
    now_utc, _ = get_server_times()
    return jsonify({
        "status": "ok",
        "service": "foodgo-paas-app",
        "kelompok": NAMA_KELOMPOK,
        "timestamp": now_utc.isoformat(),
        "python_version": platform.python_version(),
    }), 200


if __name__ == "__main__":
    # Platform PaaS umumnya menyediakan PORT lewat environment variable.
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
