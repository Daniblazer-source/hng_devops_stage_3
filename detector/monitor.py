import time
import json
import os

LOG_FILE = "/var/log/nginx/hng-access.log"

def tail_log():
    # Ensure the file exists before starting
    if not os.path.exists(LOG_FILE):
        open(LOG_FILE, 'a').close()

    with open(LOG_FILE, "r") as f:
        # Move to the end of the file so we don't process old logs on restart
        f.seek(0, os.SEEK_END)
        
        while True:
            line = f.readline()
            if not line:
                time.sleep(0.1)  # Sleep briefly to avoid CPU spike
                continue
            
            try:
                data = json.loads(line)
                yield data
            except json.JSONDecodeError:
                continue

if __name__ == "__main__":
    print("Monitoring started...")
    for entry in tail_log():
        print(f"New Request from {entry['source_ip']} to {entry['path']}")
