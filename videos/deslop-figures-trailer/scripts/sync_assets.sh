#!/usr/bin/env bash
# Copy repo-owned brand, font, and figure assets from rstack into public/.
set -euo pipefail

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
REPO="$(cd "$DIR/../.." && pwd)"

mkdir -p "$DIR/public/brand" "$DIR/public/fonts" "$DIR/public/figures/before" "$DIR/public/figures/after"

cp "$REPO/.claude-plugin/icon.png" "$DIR/public/brand/icon.png"
cp "$REPO/skills/deslop-figures/deslopfig/fonts/"IBMPlexSans-*.ttf "$DIR/public/fonts/"
cp "$REPO/gallery/before/"*.png "$DIR/public/figures/before/"

for fig in "$REPO/skills/deslop-figures/examples/"*/figure.png; do
  name="$(basename "$(dirname "$fig")")"
  cp "$fig" "$DIR/public/figures/after/${name}.png"
done

echo "Synced brand, fonts, $(ls "$DIR/public/figures/before" | wc -l | tr -d ' ') before figures, and $(ls "$DIR/public/figures/after" | wc -l | tr -d ' ') after figures."
