#!/bin/bash
# Double-click this file to play Pinpoint on this machine.
#
# The game loads places.json and countries.js with fetch(), which browsers refuse
# to do from a file:// page, so it needs a web server. This starts a tiny local
# one in this folder and opens the game in your browser.

cd "$(dirname "$0")" || exit 1
PORT=8777
URL="http://localhost:$PORT/"

alive() { [ "$(curl -s -o /dev/null -m 1 -w '%{http_code}' "$URL" 2>/dev/null)" = "200" ]; }

if alive; then
  echo "A server is already running on port $PORT — opening the game."
else
  if ! command -v python3 >/dev/null 2>&1; then
    echo "python3 was not found, so the server cannot start."
    echo "Install the Xcode command line tools with:  xcode-select --install"
    echo "Press return to close this window."
    read -r _
    exit 1
  fi
  echo "Starting a local server for Pinpoint on port $PORT…"
  python3 -m http.server "$PORT" --bind 127.0.0.1 >/dev/null 2>&1 &
  SERVER_PID=$!
  for _ in $(seq 1 40); do
    alive && break
    sleep 0.25
  done
  if ! alive; then
    echo "The server did not come up. Is something else using port $PORT?"
    echo "Press return to close this window."
    read -r _
    exit 1
  fi
fi

"${PINPOINT_OPEN_CMD:-open}" "$URL"

if [ -n "$SERVER_PID" ]; then
  echo
  echo "Pinpoint is playing at $URL"
  echo "Keep this window open while you play. Close it (or press Ctrl-C) when you are done."
  trap 'kill "$SERVER_PID" 2>/dev/null' EXIT
  wait "$SERVER_PID"
fi
