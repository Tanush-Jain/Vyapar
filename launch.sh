#!/usr/bin/env bash
# ============================================================
# launch.sh — Vyapar Full-Stack Launch Script
# Starts: seed DB → FastAPI :8000 → Next.js :3000
# Usage: chmod +x launch.sh && ./launch.sh
# ============================================================
set -e

# Colors
CYAN='\033[0;36m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BOLD='\033[1m'
RESET='\033[0m'

VENV=".venv"
LOG_BACKEND="backend.log"
LOG_FRONTEND="frontend.log"

echo ""
echo -e "${BOLD}${CYAN}  ██╗   ██╗██╗   ██╗ █████╗ ██████╗  █████╗ ██████╗ ${RESET}"
echo -e "${BOLD}${CYAN}  ██║   ██║╚██╗ ██╔╝██╔══██╗██╔══██╗██╔══██╗██╔══██╗${RESET}"
echo -e "${BOLD}${CYAN}  ██║   ██║ ╚████╔╝ ███████║██████╔╝███████║██████╔╝${RESET}"
echo -e "${BOLD}${CYAN}  ╚██╗ ██╔╝  ╚██╔╝  ██╔══██║██╔═══╝ ██╔══██║██╔══██╗${RESET}"
echo -e "${BOLD}${CYAN}   ╚████╔╝    ██║   ██║  ██║██║     ██║  ██║██║  ██║${RESET}"
echo -e "${BOLD}${CYAN}    ╚═══╝     ╚═╝   ╚═╝  ╚═╝╚═╝     ╚═╝  ╚═╝╚═╝  ╚═╝${RESET}"
echo ""
echo -e "${BOLD}  Project Vyapar — Razorpay AI Buildathon 2026${RESET}"
echo -e "  ${CYAN}Kelan Gate Engine · nemotron-mini · Fail-Closed${RESET}"
echo ""
echo "──────────────────────────────────────────────────────────────"

# ── Step 1: Virtual Environment ───────────────────────────────────────────────
if [ ! -d "$VENV" ]; then
  echo -e "${YELLOW}[1/5] Creating virtual environment…${RESET}"
  python3 -m venv "$VENV"
  source "$VENV/bin/activate"
  pip install -q -r requirements.txt
else
  echo -e "${GREEN}[1/5] Virtual environment found ✔${RESET}"
  source "$VENV/bin/activate"
fi

# ── Step 2: Seed the DB ───────────────────────────────────────────────────────
echo ""
echo -e "${YELLOW}[2/5] Seeding database with 50 synthetic recovery records…${RESET}"
echo ""
python -m src.db.seed_db
echo ""
echo -e "${GREEN}      Database seeded ✔${RESET}"

# ── Step 3: Start FastAPI backend ─────────────────────────────────────────────
echo ""
echo -e "${YELLOW}[3/5] Starting Kelan Gate Engine API on http://localhost:8000 …${RESET}"
pkill -f "uvicorn src.api.server" 2>/dev/null || true
uvicorn src.api.server:app --port 8000 --log-level warning > "$LOG_BACKEND" 2>&1 &
BACKEND_PID=$!
echo -e "${GREEN}      FastAPI started (PID $BACKEND_PID) ✔${RESET}"
sleep 2   # let uvicorn bind before we continue

# Verify backend is up
if curl -s "http://localhost:8000/api/v1/dashboard/stats" > /dev/null; then
  echo -e "${GREEN}      Health check passed ✔${RESET}"
else
  echo -e "${RED}      Backend did not start — check $LOG_BACKEND${RESET}"
fi

# ── Step 4: Start Next.js frontend ───────────────────────────────────────────
echo ""
echo -e "${YELLOW}[4/5] Starting Vyapar frontend on http://localhost:3000 …${RESET}"
pkill -f "next dev" 2>/dev/null || true
(cd webpage && npm run dev > "../$LOG_FRONTEND" 2>&1) &
FRONTEND_PID=$!
echo -e "${GREEN}      Next.js started (PID $FRONTEND_PID) ✔${RESET}"

# ── Step 5: Tail live logs ────────────────────────────────────────────────────
echo ""
echo "──────────────────────────────────────────────────────────────"
echo -e "${BOLD}  System is live!${RESET}"
echo ""
echo -e "  ${CYAN}Frontend:${RESET}  http://localhost:3000"
echo -e "  ${CYAN}API:${RESET}       http://localhost:8000/docs"
echo -e "  ${CYAN}Demo:${RESET}      http://localhost:3000/demo"
echo -e "  ${CYAN}SOC:${RESET}       http://localhost:3000/soc"
echo -e "  ${CYAN}Console:${RESET}   http://localhost:3000/merchant"
echo ""
echo -e "${YELLOW}  Tailing backend logs (Kelan colorized output)…${RESET}"
echo -e "  ${YELLOW}Press Ctrl+C to stop all services.${RESET}"
echo "──────────────────────────────────────────────────────────────"
echo ""

# Trap SIGINT to clean up both processes
cleanup() {
  echo ""
  echo -e "${RED}  Shutting down…${RESET}"
  kill $BACKEND_PID $FRONTEND_PID 2>/dev/null || true
  echo -e "${GREEN}  All services stopped.${RESET}"
  exit 0
}
trap cleanup SIGINT SIGTERM

# Tail backend log in foreground — Rich output appears here
tail -f "$LOG_BACKEND"
