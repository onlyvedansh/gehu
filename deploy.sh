#!/bin/bash
# ═══════════════════════════════════════════════════════════════
#   LSTM Market Predictor — Full Auto Deploy Script
#   Run this once. It builds Docker, starts the server,
#   and creates a public URL your friends can access.
# ═══════════════════════════════════════════════════════════════

set -e

APP_NAME="lstm-predictor"
PORT=8000

CYAN='\033[0;36m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BOLD='\033[1m'
NC='\033[0m'

echo ""
echo -e "${BOLD}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${BOLD}   LSTM Market Predictor — Auto Deploy${NC}"
echo -e "${BOLD}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

# ── STEP 1: Check Docker ──────────────────────────────────────
echo -e "${CYAN}[1/5] Checking Docker...${NC}"
if ! command -v docker &>/dev/null; then
    echo -e "${RED}✗ Docker not found. Install from https://docker.com${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Docker found: $(docker --version)${NC}"
echo ""

# ── STEP 2: Stop any old container ───────────────────────────
echo -e "${CYAN}[2/5] Cleaning up old containers...${NC}"
docker stop $APP_NAME 2>/dev/null && echo "  stopped old container" || true
docker rm   $APP_NAME 2>/dev/null && echo "  removed old container" || true
echo -e "${GREEN}✓ Clean${NC}"
echo ""

# ── STEP 3: Build Docker image ────────────────────────────────
echo -e "${CYAN}[3/5] Building Docker image (first run takes ~5 min)...${NC}"
docker build -t $APP_NAME .
echo -e "${GREEN}✓ Image built${NC}"
echo ""

# ── STEP 4: Run container ─────────────────────────────────────
echo -e "${CYAN}[4/5] Starting container on port $PORT...${NC}"
docker run -d \
    --name $APP_NAME \
    -p $PORT:$PORT \
    -v "$(pwd)/media:/app/media" \
    --restart unless-stopped \
    $APP_NAME

# Wait for Django to be ready
echo -n "  Waiting for server"
for i in $(seq 1 30); do
    if docker exec $APP_NAME nc -z localhost $PORT 2>/dev/null; then
        break
    fi
    echo -n "."
    sleep 1
done
echo ""
echo -e "${GREEN}✓ Container running${NC}"
echo ""

# ── STEP 5: Create public tunnel via serveo.net ───────────────
echo -e "${CYAN}[5/5] Creating public tunnel (serveo.net)...${NC}"
echo -e "  ${YELLOW}Your friends will get a public URL in a moment...${NC}"
echo ""

# serveo.net is a free SSH tunnel — no install needed, just SSH
# It gives a public HTTPS URL like: https://abc123.serveo.net
echo -e "${BOLD}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}  Local URL  : http://localhost:$PORT${NC}"
echo -e "${BOLD}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
echo -e "${YELLOW}  Public URL will appear below ↓ (share this with friends)${NC}"
echo -e "${YELLOW}  Press Ctrl+C to STOP the server and close public access${NC}"
echo ""

# Cleanup function — stops Docker when you Ctrl+C
cleanup() {
    echo ""
    echo -e "${YELLOW}Shutting down...${NC}"
    docker stop $APP_NAME 2>/dev/null || true
    echo -e "${GREEN}✓ Server stopped. Friends can no longer access it.${NC}"
    exit 0
}
trap cleanup SIGINT SIGTERM

# Open SSH tunnel via serveo.net
# The URL printed will be: https://<random>.serveo.net
ssh -o StrictHostKeyChecking=no \
    -o ServerAliveInterval=60 \
    -R 80:localhost:$PORT \
    serveo.net
