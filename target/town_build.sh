# PLACE=town (the default) builds the town, PLACE=upper its upper end (map 18), PLACE=cliffs the Narshe Cliffs (map 19), PLACE=summit the summit with the bridge (map 20), PLACE=opening the same summit on the night the story begins (map 609), PLACE=hollow the green hollow before the South Figaro cave (map 328).
# heights and all parts at the same time, then the world file and the three checks at the same time: build.sh [part ...]   (no parts = everything, "none" = only write and check)
# FF6_MAPS = folder written by tools/extract_maps.py, FF6_PYTHON and FF6_BLENDER = the programs. They can also stand in local/env.sh.
cd "$(dirname "$0")"; [ -f ../local/env.sh ] && . ../local/env.sh; export PYTHONDONTWRITEBYTECODE=1; export PLACE=${PLACE:-town}; case $PLACE in town) O=narshe; MAP=Map_20010;; upper) O=narshe_upper; MAP=Map_20020;; cliffs) O=narshe_cliffs; MAP=Map_20030;; summit) O=narshe_summit; MAP=Map_20040;; opening) O=narshe_opening; MAP=Map_40037;; hollow) O=south_hollow; MAP=Map_30030;; esac; O=${FF6_MAPS:?set FF6_MAPS first}/$O; PY=${FF6_PYTHON:-python}; B=${FF6_BLENDER:-blender}; T=$SECONDS; mkdir -p "$O"; case $PLACE in cliffs|summit|opening|hollow) ALL='things ground rocks faces';; *) ALL='gate west east things ground rocks faces';; esac; PARTS=${@:-$ALL}; [ "$1" = none ] && PARTS=
run() { local t=$SECONDS; "$B" -b --factory-startup --python town_scene.py -- $O $1 > $O/log_$1.txt 2>&1; echo "$1 took $((SECONDS-t))s" >> $O/log_$1.txt; }
[ $# -eq 0 ] && { "$PY" town_prep.py $FF6_MAPS $O | tail -1; }
for p in $PARTS; do rm -f $O/part_$p.npz; run $p & done; wait
for p in $PARTS; do grep -vE '^(Blender|Read|$)' $O/log_$p.txt | tail -12; done; echo parts $((SECONDS-T))s
for p in $PARTS; do [ -f $O/part_$p.npz ] || { echo "part $p failed"; exit 1; }; done
rm -f $O/town.world; for p in write ways cuts0 cuts1 cuts2 sight; do run $p & done; wait
for p in ways cuts0 cuts1 cuts2 sight write; do grep -vE '^(Blender|Read|$)' $O/log_$p.txt | cut -c1-${WIDE:-260}; done; echo total $((SECONDS-T))s
[ -f $O/town.world ] && "$PY" town_smoke.py $O ../worlds/$MAP.smoke > /dev/null && "$PY" town_heights.py $O ../worlds/$MAP.heights && cp $O/town.world ../worlds/$MAP.world      # what build.ps1 puts into the game
