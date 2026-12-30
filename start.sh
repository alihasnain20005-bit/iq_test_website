#!/usr/bin/env bash
# Brain Frame - Unified Start Script
# Boots the whole site with one command: installs deps, seeds the
# question DB, builds the frontend (if needed) and serves everything
# from Flask on http://localhost:5000

set -e
cd "$(dirname "$0")"

echo "Starting Brain Frame..."
echo

# --- Backend dependencies (virtualenv if available, else system python) ---
if [ ! -d "backend/venv" ]; then
    echo "Creating Python virtual environment..."
    python -m venv backend/venv
fi

if [ -f "backend/venv/bin/activate" ]; then
    # POSIX (Linux/macOS/Git-Bash)
    source backend/venv/bin/activate
else
    # Windows venv
    source backend/venv/Scripts/activate
fi

echo "Installing backend dependencies..."
pip install -q -r backend/requirements.txt

echo "Checking question database..."
python backend/populate_db.py

# --- Frontend build (only if missing) ---
if [ ! -d "frontend/build" ]; then
    echo "Building frontend (this runs once)..."
    if [ ! -d "frontend/node_modules" ]; then
        (cd frontend && npm ci --no-audit --no-fund)
    fi
    (cd frontend && npm run build)
fi

echo
echo "Serving Brain Frame on http://localhost:5000"
echo "Press Ctrl+C to stop"
echo

python backend/app.py