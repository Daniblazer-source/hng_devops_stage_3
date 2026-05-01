### Adaptive Anomaly Detection & Automated Mitigation

A real-time security daemon designed to protect web applications (Nextcloud, etc.) from Layer 7 DDoS attacks, brute-force attempts, and traffic spikes. This system utilizes a dynamic **Z-Score Anomaly Detection** algorithm to distinguish between legitimate traffic surges and malicious activity.

### 🚀 The Problem
Static rate limiting (e.g., "block after 100 req/s") is brittle. It leads to false positives during marketing events or legitimate traffic growth. **TrafficSentry** solves this by using a rolling baseline that "learns" what normal traffic looks like for your specific server.

### 🛠️ Tech Stack
- **Engine:** Python 3.10 (Numpy for math, Flask for Dashboard)
- **Proxy:** Nginx (Structured JSON Logging)
- **Firewall:** Linux `iptables`
- **Orchestration:** Docker & Docker Compose
- **Alerting:** Slack Webhooks

### 🏗️ Architecture
1. **Ingestion:** Nginx outputs structured JSON logs to a shared Docker volume.
2. **Analysis:** The Python daemon tails the log in real-time using a sliding window.
3. **Statistical Modeling:** Calculates the Mean and Standard Deviation of requests per second (RPS).
4. **Mitigation:** If an IP's RPS exceeds the Z-Score threshold ($Z > 3$), the system:
   - Executes an `iptables -A INPUT -s <IP> -j DROP` command on the host.
   - Triggers a Slack Alert with detailed metrics.
   - Updates the Live Metrics Dashboard.
5. **Recovery:** Automatically releases bans after a cooldown period using an asynchronous unbanner thread.

### 📊 Live Metrics Dashboard
The system includes a Flask-based UI (Port 5000) that displays:
- **Real-time RPS:** Current global and per-IP traffic.
- **Statistical Baseline:** Current Mean and Standard Deviation.
- **Active Bans:** A live list of currently blocked IP addresses.
- **System Health:** CPU and RAM utilization.

### 📋 Audit Log Format
Compliance-ready logging for security audits:
`[Timestamp] ACTION | IP | Condition | Rate | Baseline | Duration`

### ⚙️ Installation & Setup

### Prerequisites
- Docker & Docker Compose
- Linux Host (for `iptables` integration)

### Deployment
1. Clone the repository:
   ```bash
   https://github.com/Daniblazer-source/hng_devops_stage_3.git
   cd hng_devops_stage_3
   ```
2. Configure your Slack Webhook in main.py (or via .env).
3. Launch the stack:
   ```bash
   docker-compose up --build -d
   ```
4. Access the Dashboard:
   `http://localhost:5000`
### 🛡️ Security Features
Adaptive Thresholds: No hardcoded limits; the system adjusts to your traffic.

Graceful Unbanning: Prevents permanent accidental lockouts.

Host-Level Protection: By using network_mode: host, the container directly manages the VPS firewall for maximum performance.
