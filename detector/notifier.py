import requests
import json
from datetime import datetime

class SlackNotifier:
    def __init__(self, webhook_url):
        self.webhook_url = webhook_url

    def send_ban_alert(self, ip, condition, rate, baseline, duration):
        """Alert for a specific IP being blocked."""
        payload = {
            "text": "🚨 *IP BAN ISSUED*",
            "attachments": [{
                "color": "#ff0000",
                "fields": [
                    {"title": "Source IP", "value": ip, "short": True},
                    {"title": "Condition", "value": condition, "short": True},
                    {"title": "Current Rate", "value": f"{rate} req/s", "short": True},
                    {"title": "Baseline", "value": f"{baseline:.2f} req/s", "short": True},
                    {"title": "Ban Duration", "value": duration, "short": True},
                    {"title": "Timestamp", "value": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "short": False}
                ]
            }]
        }
        self._post(payload)

    def send_global_alert(self, rate, baseline):
        """Alert for a global traffic spike (No IP block per requirements)."""
        payload = {
            "text": "⚠️ *GLOBAL TRAFFIC ANOMALY*",
            "attachments": [{
                "color": "#ffaa00",
                "fields": [
                    {"title": "Total Rate", "value": f"{rate} req/s", "short": True},
                    {"title": "Mean Baseline", "value": f"{baseline:.2f} req/s", "short": True},
                    {"title": "Status", "value": "Monitoring (Alert Only)", "short": True}
                ]
            }]
        }
        self._post(payload)

    def send_unban_alert(self, ip):
        """Alert when an IP is unblocked."""
        payload = {
            "text": f"✅ *IP UNBANNED*: {ip}",
            "color": "#00ff00"
        }
        self._post(payload)

    def _post(self, payload):
        try:
            response = requests.post(self.webhook_url, json=payload, timeout=5)
            response.raise_for_status()
        except Exception as e:
            print(f"Error sending Slack alert: {e}")
