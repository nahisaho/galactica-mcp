#!/usr/bin/env bash
# GALACTICA MCP Server — Start Script
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

# Configuration (override via environment variables)
GALACTICA_MODEL="${GALACTICA_MODEL:-standard}"
GALACTICA_TRANSPORT="${GALACTICA_TRANSPORT:-http}"
GALACTICA_HOST="${GALACTICA_HOST:-0.0.0.0}"
GALACTICA_PORT="${GALACTICA_PORT:-3002}"
GALACTICA_PRELOAD="${GALACTICA_PRELOAD:-true}"

echo "=== GALACTICA MCP Server ==="
echo "Model:     $GALACTICA_MODEL"
echo "Transport: $GALACTICA_TRANSPORT"
echo "Host:      $GALACTICA_HOST"
echo "Port:      $GALACTICA_PORT"
echo "Preload:   $GALACTICA_PRELOAD"

# Activate virtual environment
if [ -d "$PROJECT_DIR/.venv" ]; then
    source "$PROJECT_DIR/.venv/bin/activate"
else
    echo "ERROR: Virtual environment not found. Run scripts/setup.sh first."
    exit 1
fi

# Build command
CMD="python3 $PROJECT_DIR/server.py \
    --model $GALACTICA_MODEL \
    --transport $GALACTICA_TRANSPORT \
    --host $GALACTICA_HOST \
    --port $GALACTICA_PORT"

if [ "$GALACTICA_PRELOAD" = "true" ]; then
    CMD="$CMD --preload"
fi

echo ""
echo "Starting: $CMD"
echo ""

exec $CMD
