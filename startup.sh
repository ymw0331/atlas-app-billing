#!/usr/bin/sh
set -eu

uvicorn app.main:app --host 0.0.0.0 --port 80 --workers 4 &

# Auto-restart main_worker.py if it crashes
while true; do
    python -m app.main_worker
    echo "app.main_worker.py crashed with exit code $?. Restarting in 2 seconds..." >&2
    sleep 2
done &

wait
