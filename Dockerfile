# ── Base image ────────────────────────────────────────────────────────────────
FROM python:3.11-slim

# ── System dependencies (netcat + build tools for TensorFlow) ─────────────────
RUN apt-get update && apt-get install -y --no-install-recommends \
        netcat-openbsd \
        gcc \
        g++ \
        libgomp1 \
        curl \
    && rm -rf /var/lib/apt/lists/*

# ── Working directory ─────────────────────────────────────────────────────────
WORKDIR /app

# ── Python dependencies ───────────────────────────────────────────────────────
COPY requirements.txt .
RUN pip install --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# ── Copy project source ───────────────────────────────────────────────────────
COPY . .

# ── Create media directories ──────────────────────────────────────────────────
RUN mkdir -p media/datasets media/models

# ── Copy and set entrypoint ───────────────────────────────────────────────────
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

# ── Expose port ───────────────────────────────────────────────────────────────
EXPOSE 8000

ENTRYPOINT ["/entrypoint.sh"]
