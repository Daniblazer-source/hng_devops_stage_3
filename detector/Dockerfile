FROM python:3.11-slim

# 1. Install system tools
RUN apt-get update && apt-get install -y iptables iproute2 && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# 2. Copy requirements FIRST
COPY requirements.txt .

# 3. Install Python libraries (numpy, etc.)
RUN pip install --no-cache-dir -r requirements.txt

# 4. Copy the rest of the code (main.py, baseline.py, etc.)
COPY . .

CMD ["python", "main.py"]





