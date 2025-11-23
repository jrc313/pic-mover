#!/bin/bash

# Resolve the directory this script lives in so we can reference the virtualenv.
# Follow symlinks so the script still finds the real repo directory when invoked
# via a symlink (for example, a link in /usr/local/bin).
SOURCE="${BASH_SOURCE[0]}"
while [ -L "$SOURCE" ]; do
	# Resolve symbolic link
	DIR="$(cd -P "$(dirname "$SOURCE")" >/dev/null 2>&1 && pwd)"
	SOURCE="$(readlink "$SOURCE")"
	# If SOURCE was a relative symlink, resolve it relative to the symlink dir
	[[ $SOURCE != /* ]] && SOURCE="$DIR/$SOURCE"
done
SCRIPT_DIR="$(cd -P "$(dirname "$SOURCE")" >/dev/null 2>&1 && pwd)"

# Source the virtualenv activation script relative to the script directory
if [ -f "$SCRIPT_DIR/.venv/bin/activate" ]; then
	# shellcheck disable=SC1090
	source "$SCRIPT_DIR/.venv/bin/activate"
else
	echo "Warning: virtualenv activation not found at $SCRIPT_DIR/.venv/bin/activate" >&2
fi

# Use the venv python to run the script (this works even if activation failed)
"$SCRIPT_DIR/.venv/bin/python" "$SCRIPT_DIR/pic_mover.py" /Volumes/LEICA\ Q343/DCIM/100LEICA /Volumes/home/Photos/Library/2025 --on-exists skip