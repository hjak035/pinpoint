#!/usr/bin/env bash
# Collect just the files the site needs into dist/, leaving the build scripts,
# the README and the local-play helpers out of what gets uploaded.
set -euo pipefail
cd "$(dirname "$0")"
rm -rf dist && mkdir -p dist
cp index.html game-core.js coastline.js places.json _headers dist/
cp -R sat dist/
cp -R functions dist/        # Pages looks for functions/ inside the output directory
echo "dist: $(find dist -type f | wc -l | tr -d ' ') files, $(du -sh dist | cut -f1)"
