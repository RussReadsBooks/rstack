#!/usr/bin/env bash
# Copy repo-owned brand, font, and clean-to-slop figure pairs from rstack into public/.
set -euo pipefail

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
REPO="$(cd "$DIR/../.." && pwd)"

mkdir -p "$DIR/public/brand" "$DIR/public/fonts" "$DIR/public/figures/before" "$DIR/public/figures/after"
rm -f "$DIR/public/figures/before/"*.png "$DIR/public/figures/after/"*.png

cp "$REPO/.claude-plugin/icon.png" "$DIR/public/brand/icon.png"
cp "$REPO/skills/deslop-figures/deslopfig/fonts/"IBMPlexSans-*.ttf "$DIR/public/fonts/"

SLOP="$REPO/skills/slop-figures/examples"
DESLOP="$REPO/skills/deslop-figures/examples"

# Clean (Before) figures
cp "$SLOP/01-snowman-growth/before.png" "$DIR/public/figures/before/01-snowman-growth.png"
cp "$SLOP/02-budget-3d-pie/before.png" "$DIR/public/figures/before/02-budget-3d-pie.png"
cp "$DESLOP/01-sky-spectrum/figure.png" "$DIR/public/figures/before/03-sky-spectrum.png"
cp "$DESLOP/03-absorbers-by-gas/figure.png" "$DIR/public/figures/before/04-absorbers-by-gas.png"
cp "$DESLOP/04-shadow-height/figure.png" "$DIR/public/figures/before/05-shadow-height.png"
cp "$DESLOP/06-receiver-noise/figure.png" "$DIR/public/figures/before/06-receiver-noise.png"
cp "$DESLOP/08-model-against-measurement/figure.png" "$DIR/public/figures/before/07-model-measurement.png"
cp "$DESLOP/10-noise-sources/figure.png" "$DIR/public/figures/before/08-noise-budget-bars.png"
cp "$DESLOP/12-verdict-grid/figure.png" "$DIR/public/figures/before/09-verdict-grid.png"
cp "$DESLOP/14-data-product-diagram/figure.png" "$DIR/public/figures/before/10-data-diagram.png"
cp "$DESLOP/15-propellant-trade-space/figure.png" "$DIR/public/figures/before/11-propellant-trade-space.png"

# Sloppified (After) figures
cp "$SLOP/01-snowman-growth/figure.png" "$DIR/public/figures/after/01-snowman-growth.png"
cp "$SLOP/02-budget-3d-pie/figure.png" "$DIR/public/figures/after/02-budget-3d-pie.png"
cp "$SLOP/03-sky-spectrum-slop/figure.png" "$DIR/public/figures/after/03-sky-spectrum.png"
cp "$SLOP/04-absorbers-by-gas-slop/figure.png" "$DIR/public/figures/after/04-absorbers-by-gas.png"
cp "$SLOP/05-shadow-height-slop/figure.png" "$DIR/public/figures/after/05-shadow-height.png"
cp "$SLOP/06-receiver-noise-slop/figure.png" "$DIR/public/figures/after/06-receiver-noise.png"
cp "$SLOP/07-model-measurement-slop/figure.png" "$DIR/public/figures/after/07-model-measurement.png"
cp "$SLOP/08-noise-budget-bars-slop/figure.png" "$DIR/public/figures/after/08-noise-budget-bars.png"
cp "$SLOP/09-verdict-grid-slop/figure.png" "$DIR/public/figures/after/09-verdict-grid.png"
cp "$SLOP/10-data-diagram-slop/figure.png" "$DIR/public/figures/after/10-data-diagram.png"
cp "$SLOP/11-propellant-trade-space-slop/figure.png" "$DIR/public/figures/after/11-propellant-trade-space.png"

echo "Synced brand, fonts, $(ls "$DIR/public/figures/before" | wc -l | tr -d ' ') clean figures, and $(ls "$DIR/public/figures/after" | wc -l | tr -d ' ') slop figures."
