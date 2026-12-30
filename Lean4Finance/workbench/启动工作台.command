#!/bin/zsh
set -e
cd "$(dirname "$0")"
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"
umask 077
if curl -fsS --max-time 2 http://127.0.0.1:8787/native.html | grep -q native.js; then
  open http://127.0.0.1:8787/
  exit 0
fi
(sleep 1 && open http://127.0.0.1:8787/) &
exec python3 -u server.py
