from flask import Flask, jsonify
import psutil
import time

app = Flask(__name__)
start_time = time.time()

# This data will be updated by your main.py daemon
metrics = {
    "banned_ips": [],
    "global_req_s": 0,
    "top_ips": [],
    "mean": 0.0,
    "stddev": 0.0
}

@app.route('/')
def index():
    # Basic HTML with 3-second auto-refresh
    html = f"""
    <html>
        <head><meta http-equiv="refresh" content="3"></head>
        <body style="font-family: sans-serif; padding: 20px;">
            <h1>HNG Anomaly Detection Dashboard</h1>
            <p><b>Uptime:</b> {int(time.time() - start_time)}s</p>
            <p><b>CPU Usage:</b> {psutil.cpu_percent()}% | <b>RAM:</b> {psutil.virtual_memory().percent}%</p>
            <hr>
            <h3>Live Stats</h3>
            <p>Global req/s: {metrics['global_req_s']}</p>
            <p>Baseline Mean: {metrics['mean']:.2f} | StdDev: {metrics['stddev']:.2f}</p>
            <hr>
            <h3>Banned IPs</h3>
            <ul>{"".join([f"<li>{ip}</li>" for ip in metrics['banned_ips']])}</ul>
        </body>
    </html>
    """
    return html

def run_dashboard():
    # Use 0.0.0.0 so it's accessible from outside the container
    app.run(host='0.0.0.0', port=5000)
