import numpy as np
from collections import deque
import time

class TrafficBaseline:
    def __init__(self):
        # 60-second sliding windows for real-time rates
        self.global_window = deque()
        self.ip_windows = {}  # {ip: deque()}
        
        # 30-minute history of "requests-per-second" counts
        # (30 mins * 60 seconds = 1800 data points)
        self.history_counts = deque(maxlen=1800)
        
        # Stats
        self.mean = 0.0
        self.stddev = 0.0
        self.last_recalc = time.time()

    def add_request(self, ip):
        now = time.time()
        
        # 1. Update Global Window
        self.global_window.append(now)
        self.evict_old(self.global_window, now)
        
        # 2. Update Per-IP Window
        if ip not in self.ip_windows:
            self.ip_windows[ip] = deque()
        self.ip_windows[ip].append(now)
        self.evict_old(self.ip_windows[ip], now)
        
        # 3. Add to history for baseline (per-second rate)
        # We'll calculate the current global rate and store it
        self.history_counts.append(len(self.global_window))

    def evict_old(self, window, now):
        """Requirement: Evict timestamps older than 60 seconds."""
        while window and window[0] < now - 60:
            window.popleft()

    def recalculate_baseline(self):
        """Requirement: Recalculate mean/stddev every 60 seconds."""
        now = time.time()
        if now - self.last_recalc >= 60:
            if len(self.history_counts) > 1:
                data = list(self.history_counts)
                self.mean = np.mean(data)
                self.stddev = np.std(data)
                
                # Floor value to prevent division by zero in Z-score
                if self.stddev < 0.1:
                    self.stddev = 0.1
            
            self.last_recalc = now
            print(f"BASELINE RECALCULATED: Mean={self.mean:.2f}, StdDev={self.stddev:.2f}")

    def get_rates(self, ip):
        global_rate = len(self.global_window)
        ip_rate = len(self.ip_windows.get(ip, []))
        return global_rate, ip_rate
