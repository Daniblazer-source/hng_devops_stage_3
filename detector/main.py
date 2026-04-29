import threading
import time
from monitor import tail_log
from baseline import TrafficBaseline
from detector import AnomalyDetector
from blocker import apply_block
from unbanner import Unbanner
from notifier import SlackNotifier
from dashboard import run_dashboard, metrics as live_stats

# CONFIGURATION
SLACK_WEBHOOK = "YOUR_WEBHOOK_URL_HERE"
Z_THRESHOLD = 3.0

def main():
    # Initialize all systems
    notifier = SlackNotifier(SLACK_WEBHOOK)
    baseline = TrafficBaseline()
    detector = AnomalyDetector(z_threshold=Z_THRESHOLD)
    unbanner = Unbanner(notifier)
    
    print("--- HNG ANOMALY DETECTION DAEMON STARTING ---")

    # 1. Start Dashboard Thread (Mandatory UI)
    dash_thread = threading.Thread(target=run_dashboard, daemon=True)
    dash_thread.start()

    # 2. Start Unbanner Thread (Requirement: Auto-Unban backoff)
    unban_thread = threading.Thread(target=unban_loop, args=(unbanner,), daemon=True)
    unban_thread.start()

    # 3. Main processing loop (Tails the JSON Nginx logs)
    for entry in tail_log():
        ip = entry['source_ip']
        
        # Update baseline math
        baseline.add_request(ip)
        baseline.recalculate_baseline() 
        
        # Get current rates for the Dashboard and Detector
        global_rate, ip_rate = baseline.get_rates(ip)
        
        # Update Live Dashboard Metrics
        live_stats['global_req_s'] = global_rate
        live_stats['mean'] = baseline.mean
        live_stats['stddev'] = baseline.stddev
        live_stats['banned_ips'] = list(unbanner.banned_ips.keys())

        # Check for individual IP Anomaly
        is_anomalous, reason = detector.is_anomalous(
            ip_rate, 
            baseline.mean, 
            baseline.stddev
        )

        if is_anomalous:
            # Check if not already banned or if previously unbanned
            if ip not in unbanner.banned_ips or unbanner.banned_ips[ip]['unban_time'] is None:
                duration = unbanner.ban_ip(ip)
                apply_block(ip)
                notifier.send_ban_alert(ip, reason, ip_rate, baseline.mean, duration)
                print(f"[!] BAN ACTION: {ip} blocked for {duration}")

        # Check for Global Anomaly
        is_global, global_reason = detector.is_anomalous(
            global_rate, 
            baseline.mean, 
            baseline.stddev
        )
        if is_global:
            notifier.send_global_alert(global_rate, baseline.mean)

def unban_loop(unbanner):
    """Requirement: Release bans on a backoff schedule."""
    while True:
        unbanner.check_unbans()
        time.sleep(30) # Check every 30 seconds

if __name__ == "__main__":
    main()
