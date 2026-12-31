# reads the moogle cave (map 318) from the installed game, builds and checks it, and writes the world file: cave_build.sh
# FF6_MAPS = folder written by tools/extract_maps.py, FF6_PYTHON and FF6_BLENDER = the programs. They can also stand in local/env.sh.
cd "$(dirname "$0")"; [ -f ../local/env.sh ] && . ../local/env.sh; export PYTHONDONTWRITEBYTECODE=1; O=${FF6_MAPS:?set FF6_MAPS first}/${CAVE:-cave}; W=${WORLDS:-../worlds}; T=$SECONDS
"${FF6_PYTHON:-python}" cave_prep.py "$FF6_MAPS" "$O" || exit 1; rm -f "$O/cave.world" "$O/cave.heights"
"${FF6_BLENDER:-blender}" -b --factory-startup --python cave_scene.py -- "$O" export > "$O/log.txt" 2>&1 < /dev/null; grep -vE '^(Blender|Read|$)' "$O/log.txt" | tail -${LINES_:-30} | cut -c1-${WIDE:-300}
[ -f "$O/cave.heights" ] || { echo "nothing was written, see $O/log.txt"; exit 1; }
mkdir -p "$W"; printf '%s\n' '# fall  x, from y, to y (places on the original map), height, speed, pose: who comes down through the hole above, see src/Parts.cs' 'fall 200 56 168 190 99 腕あげっぱ' 'fall 216 24 184 190 164 Fall' > "$W/Map_30011_2.parts"      # Locke, and Terra before him
cp "$O/cave.world" "$W/Map_30011_2.world" && cp "$O/cave.heights" "$W/Map_30011_2.heights"; echo total $((SECONDS-T))s      # what build.ps1 puts into the game
