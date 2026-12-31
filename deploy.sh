#!/bin/sh
# Puts the page on https://planitnyc.pages.dev (Cloudflare Pages). The old
# 4eezy.github.io/planit address forwards there from the `forward` branch.
set -e
cd "$(dirname "$0")"
out=$(mktemp -d)
cp -R index.html style.css motion.js og.jpg fonts img "$out"
"${WRANGLER:-$HOME/kalshi-perp-basis/dashboard/node_modules/.bin/wrangler}" pages deploy "$out" --project-name planitnyc --branch main
