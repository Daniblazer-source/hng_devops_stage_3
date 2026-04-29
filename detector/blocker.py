import subprocess
from datetime import datetime

def apply_block(ip):
    """Adds a DROP rule to iptables for the specific IP."""
    try:
        # -A adds the rule, -s specifies the source, -j DROP blocks the traffic
        subprocess.run(["iptables", "-A", "INPUT", "-s", ip, "-j", "DROP"], check=True)
        
        # Requirement: Audit Log format
        # [timestamp] ACTION ip | condition | rate | baseline | duration
        log_entry = f"[{datetime.now()}] BANNED {ip} | Z-Score Anomaly | iptables DROP\n"
        with open("audit.log", "a") as f:
            f.write(log_entry)
            
        print(f"Successfully blocked {ip}")
    except subprocess.CalledProcessError as e:
        print(f"Failed to block {ip}: {e}")
