#!/bin/sh
cd "$(dirname "$0")" || exit 1
if ! python3 -c 'import sys; sys.exit(sys.version_info < (3, 9))' 2>/dev/null; then
    echo "Install Python 3.9 or newer from python.org, then reopen start.command."
    echo "Press Return to close."
    read -r answer
    exit 1
fi
exec python3 serve.py
