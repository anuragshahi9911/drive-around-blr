#!/bin/bash
# One area of the city, from the open map to public/a/<id>/.   pipeline/area.sh <id> [first step]
#   needs: the area in public/areas.json; raw/city/ (fetch_city.py, once for all areas); BLR_OV (trees.npy and the far houses of the whole city); BLR_DEM (heights); the fonts kn700.ttf, kn900.ttf in /tmp/kn
#   steps: cut world bridges places rail shops street ground far words check      Give one of them to begin there; TO=<step> stops after one. A stage is made again only when raw/stage/<id>/<name>.pkl is gone.
set -euo pipefail; cd "$(dirname "$0")/.."; [ $# -ge 1 ] || { sed -n 2,4p "$0"; exit 1; }
export BLR_AREA="$1" BLR_OV="${BLR_OV:-/home/user/ov}"; FROM="${2:-cut}"; ON=0; P="python3 -W ignore"; t0=$SECONDS
step() { [ -n "${LAST:-}" ] && [ "$LAST" = "${TO:-}" ] && { echo "stopped after $LAST as asked"; exit 0; }; [ "$1" = "$FROM" ] && ON=1; [ $ON = 1 ] && LAST="$1"; [ $ON = 1 ] || return 1; echo "== $BLR_AREA: $1 (${2:-}) after $((SECONDS - t0)) s"; }
if [ ! -f /tmp/kn/kn700.ttf ]; then echo "no Kannada fonts in /tmp/kn (README-areas.md)"; exit 1; fi
if step cut "its part of the open map, neighbourhoods"; then
  if [ -f raw/city/seg.pq ]; then $P pipeline/cut_area.py; else [ -f "raw/a/$BLR_AREA/blr/seg.pq" ] || { echo "run pipeline/fetch_city.py first"; exit 1; }; fi; $P pipeline/x_hoods.py; fi
if step world "stages s1..s5, tiles, graph, far.bin"; then $P pipeline/s6_pack.py; fi
if step bridges "how high every deck runs, columns, foot bridges"; then $P pipeline/x_bridges.py; fi
if step places "models by hand (places/$BLR_AREA.py), metro, lakes"; then $P pipeline/x_places3d.py; fi
if step rail "tracks, platforms, masts, walls, trains"; then $P pipeline/x_rail.py; fi
if step shops "which shop stands where, letters of the signs"; then $P pipeline/x_shops.py shops letters /tmp/kn; fi
if step street "poles, wires, boards; then what stands in the way of decks and roads"; then $P pipeline/x_furniture.py; $P pipeline/x_tidy.py; $P pipeline/x_low.py; fi
if step ground "paint, kerbs, humps; lamps of the night"; then $P pipeline/x_ground.py; node tools/night/lamps.mjs; fi
if step far "the distance"; then node pipeline/x_far_tones.mjs || echo "no tones: far boxes pick their own colours"; $P pipeline/x_far.py; fi
if step words "search, map, stories, scooters, sounds"; then $P pipeline/x_search.py; $P tools/journey/paper.py; $P tools/journey/blr.py --world; $P tools/sound/blr.py; $P pipeline/x_all.py; fi
if step check "trees and poles against decks and roads"; then $P pipeline/audit.py; $P pipeline/audit_clear.py; fi
echo "done after $((SECONDS - t0)) s: $(du -sh "public/a/$BLR_AREA" | cut -f1)"
