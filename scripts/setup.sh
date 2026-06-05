#!/usr/bin/env bash
# GALACTICA MCP Server — Setup Script
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

echo "=== GALACTICA MCP Server Setup ==="

# Create virtual environment
if [ ! -d "$PROJECT_DIR/.venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv "$PROJECT_DIR/.venv"
fi

echo "Activating virtual environment..."
source "$PROJECT_DIR/.venv/bin/activate"

echo "Installing dependencies..."
pip install --upgrade pip
pip install -r "$PROJECT_DIR/requirements.txt"

echo ""
echo "=== Setup complete ==="
echo "To start the server:"
echo "  cd $PROJECT_DIR"
echo "  bash scripts/start-mcp.sh"
