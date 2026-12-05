#!/bin/sh
# Baut stadion.js für die Homepage. Aufruf: tools/stadion/build.sh /pfad/zu/sportwetten-radar.net
set -e
cd "$(dirname "$0")"
[ -d node_modules ] || npm install --silent
npx esbuild stadion-src.js --bundle --minify --format=esm --target=es2019 --legal-comments=none --outfile="${1:-../../../sportwetten-radar.net}/stadion.js"
