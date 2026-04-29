import subprocess
import time
from datetime import datetime, timedelta

class Unbanner:
    def __init__(self, notifier):
        # Format: { "1.2.3.4": {"unban_time": datetime, "count": 1} }
        self.banned_ips = {}
        self.notifier = notifier
        self.backoff_schedule = {
            1: 10,   # 10 minutes
            2: 30,   # 30 minutes
            3: 120,  # 2 hours
        }

    def ban_ip(self, ip):
        # Increment ban count or start at 1
        count = self.banned_ips.get(ip, {}).get("count", 0) + 1
        
        # Determine duration
        minutes = self.backoff_schedule.get(count)
        
        if minutes:
            unban_time = datetime.now() + timedelta(minutes=minutes)
            self.banned_ips[ip] = {"unban_time": unban_time, "count": count}
            duration_str = f"{minutes} min"
        else:
            # Permanent ban (4th time or more)
            self.banned_ips[ip] = {"unban_time": None, "count": count}
            duration_str = "Permanent"

        return duration_str

    def check_unbans(self):
        """Loop through banned IPs and unblock those whose time has expired."""
        now = datetime.now()
        to_unban = []

        for ip, info in self.banned_ips.items():
            if info["unban_time"] and now >= info["unban_time"]:
                to_unban.append(ip)

        for ip in to_unban:
            self.release_ip(ip)

    def release_ip(self, ip):
        print(f"DEBUG: Unbanning {ip}...")
        # Remove from iptables
        subprocess.run(["iptables", "-D", "INPUT", "-s", ip, "-j", "DROP"])
        
        # Notify Slack (Requirement: Send Slack notification on every unban)
        self.notifier.send_unban_alert(ip)
        
        # Keep the count in history but remove the active unban_time
        self.banned_ips[ip]["unban_time"] = None
