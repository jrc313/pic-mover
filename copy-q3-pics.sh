#!/bin/bash

# Resolve the directory this script lives in so we can reference the virtualenv
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Source the virtualenv activation script relative to the script directory
if [ -f "$SCRIPT_DIR/.venv/bin/activate" ]; then
	# shellcheck disable=SC1090
	source "$SCRIPT_DIR/.venv/bin/activate"
else
	echo "Warning: virtualenv activation not found at $SCRIPT_DIR/.venv/bin/activate" >&2
fi

# Use the venv python to run the script (this works even if activation failed)
"$SCRIPT_DIR/.venv/bin/python" "$SCRIPT_DIR/pic_mover.py" /Volumes/LEICA\ Q343/DCIM/100LEICA /Volumes/home/Photos/Library/2025 --on-exists skip