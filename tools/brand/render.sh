#!/bin/sh
# Render the brand images from tools/brand/serve.py (running on $1, default 5052)
# into the web adapter's static/. Needs playwright-cli.
set -e
PORT=${1:-5052}
OUT=$(cd "$(dirname "$0")/../.." && pwd)/vellum/adapters/web/static
S=-s=brand
playwright-cli $S open "http://127.0.0.1:$PORT/_brand/og" >/dev/null
playwright-cli $S resize 1200 630 >/dev/null
playwright-cli $S goto "http://127.0.0.1:$PORT/_brand/og" >/dev/null
playwright-cli $S eval "document.fonts.ready.then(() => true)" >/dev/null
playwright-cli $S screenshot --filename="$OUT/og.png" >/dev/null
playwright-cli $S resize 16 16 >/dev/null
playwright-cli $S goto "http://127.0.0.1:$PORT/_brand/icon/16" >/dev/null
playwright-cli $S screenshot --omit-background --filename="$OUT/favicon-16.png" >/dev/null
playwright-cli $S resize 180 180 >/dev/null
playwright-cli $S goto "http://127.0.0.1:$PORT/_brand/icon/180" >/dev/null
playwright-cli $S screenshot --filename="$OUT/apple-touch-icon.png" >/dev/null
playwright-cli $S close >/dev/null
