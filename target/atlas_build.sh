# builds the world map, the World of Balance (map 1): atlas_build.sh [land|trees|places|write|check]     Without a word everything is built; with one of them from there on.
# Nothing of the map is kept in this repository: the scripts read it from the installed game. FF6_MAPS, FF6_GAME, FF6_PYTHON: see port_build.sh; they can also stand in local/env.sh. Blender is not needed.
cd "$(dirname "$0")"; [ -f ../local/env.sh ] && . ../local/env.sh; export FF6_MAPS FF6_GAME PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1; PY=${FF6_PYTHON:-python}; O=${FF6_MAPS:?set FF6_MAPS first}/atlas; W=${ATLAS_OUT:-../worlds}; T=$SECONDS; mkdir -p "$O"
case "${1:-land}" in land) S=1;; trees|places) S=2;; write) S=3;; check) S=4;; *) echo "land, trees, places, write or check"; exit 1;; esac
if [ $S -le 1 ]; then "$PY" atlas_land.py "$O" || exit 1; fi
if [ $S -le 2 ]; then "$PY" atlas_trees.py "$O" & A=$!; "$PY" atlas_places.py "$O" && wait $A || exit 1; fi
if [ $S -le 3 ]; then "$PY" atlas_write.py "$O" "$W" || exit 1; fi
"$PY" atlas_check.py "$O" "$W"; echo "took $((SECONDS-T))s"
