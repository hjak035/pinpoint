#!/bin/bash
# Double-click this file to play Pinpoint on this machine.
#
# The game loads places.json, coastline.js and the satellite tiles with fetch(),
# which browsers refuse to do from a file:// page, so it needs a web server.
# serve.py is a plain static server that tells the browser to revalidate, so you
# never get served a stale build out of the browser cache.

cd "$(dirname "$0")" || exit 1

# Is the server on this port one of ours? It must serve a file only this project
# has, AND send the no-cache header serve.py adds. A plain `python3 -m http.server`
# left running from an earlier session fails the second test, so we leave it alone
# and take another port rather than reusing a server that lets the browser cache.
ours() {
  curl -sI -m 1 "http://localhost:$1/coastline.js" 2>/dev/null \
    | awk 'NR==1 && $2!="200"{bad=1} tolower($0) ~ /^cache-control:.*no-cache/{ok=1} END{exit !(ok && !bad)}'
}
# Is anything at all listening there?
busy() { [ -n "$(lsof -nP -iTCP:"$1" -sTCP:LISTEN 2>/dev/null)" ]; }

PORT=""
for p in 8777 8778 8779 8780; do
  if ours "$p"; then PORT=$p; RUNNING=1; break; fi     # already serving this folder
  if ! busy "$p"; then PORT=$p; break; fi              # free, we can take it
done

if [ -z "$PORT" ]; then
  echo "Ports 8777-8780 are all taken by something else."
  echo "Press return to close this window."
  read -r _
  exit 1
fi

URL="http://localhost:$PORT/"

if [ -n "$RUNNING" ]; then
  echo "Pinpoint is already being served on port $PORT — opening it."
else
  if ! command -v python3 >/dev/null 2>&1; then
    echo "python3 was not found, so the server cannot start."
    echo "Install the Xcode command line tools with:  xcode-select --install"
    echo "Press return to close this window."
    read -r _
    exit 1
  fi
  echo "Starting Pinpoint on port $PORT…"
  python3 serve.py "$PORT" &
  SERVER_PID=$!
  for _ in $(seq 1 40); do
    ours "$PORT" && break
    sleep 0.25
  done
  if ! ours "$PORT"; then
    echo "The server did not come up."
    echo "Press return to close this window."
    read -r _
    exit 1
  fi
fi

"${PINPOINT_OPEN_CMD:-open}" "$URL"

if [ -n "$SERVER_PID" ]; then
  echo
  echo "Playing at $URL"
  echo "Keep this window open while you play. Close it (or press Ctrl-C) when you are done."
  trap 'kill "$SERVER_PID" 2>/dev/null' EXIT
  wait "$SERVER_PID"
fi
