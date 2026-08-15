#!/usr/bin/env bash
# Convenience script: install deps, seed DB, start the dashboard.
set -e
cd "$(dirname "$0")/.."

echo "Installing dependencies..."
pip install -r requirements.txt --break-system-packages -q

echo "Seeding database..."
python3 backend/seed.py

echo "Starting server at http://localhost:8000 ..."
python3 -m uvicorn app:app --app-dir backend --host 0.0.0.0 --port 8000
