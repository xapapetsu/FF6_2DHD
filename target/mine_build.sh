# all parts at the same time, then the world file and the checks at the same time: mine_build.sh [part ...]   (no parts = everything, "none" = only write and check)
# MINE=mine (the default) builds map 317, MINE=rail map 323, MINE=esper map 324, MINE=wayout map 322, MINE=shaft map 321, MINE=trial map 320, MINE=den map 319, MINE=spur map 325, MINE=depot map 326, MINE=loop map 327.  The cave of South Figaro: MINE=spring map 329, MINE=deep map 330, MINE=chasm map 331, MINE=bend map 332, MINE=gate map 333.  The caves inside Mount Kolts: MINE=koltsa to MINE=koltsg, maps 335 to 341.  The hideout of the Returners: MINE=hidehall, hidebed, hidestore, hideinn, hidestudy, hideboat, maps 67 to 72.
# FF6_MAPS = folder written by tools/extract_maps.py, FF6_PYTHON and FF6_BLENDER = the programs. They can also stand in local/env.sh.
cd "$(dirname "$0")"; [ -f ../local/env.sh ] && . ../local/env.sh; export PYTHONDONTWRITEBYTECODE=1; PY=${FF6_PYTHON:-python}; export MINE=${MINE:-mine}; case $MINE in mine) O=mine1;; *) O=$MINE;; esac; O=${FF6_MAPS:?set FF6_MAPS first}/$O; MAP=$("$PY" -c "from mine_place import MAP; print(MAP)" | tr -d "\r"); B=${FF6_BLENDER:-blender}; T=$SECONDS; mkdir -p "$O"; PARTS=${@:-things floor rocks}; [ "$1" = none ] && PARTS=
run() { local t=$SECONDS; "$B" -b --factory-startup --python mine_scene.py -- $O $1 > $O/log_$1.txt 2>&1; echo "$1 took $((SECONDS-t))s" >> $O/log_$1.txt; }
[ $# -eq 0 ] && { "$PY" mine_prep.py $FF6_MAPS $O || exit 1; }
case " $PARTS " in *" things "*) rm -f $O/part_things.npz; run things;; esac      # the rock needs to know where the timber is
for p in $PARTS; do [ $p = things ] || { rm -f $O/part_$p.npz; run $p & }; done; wait
for p in $PARTS; do grep -vE '^(Blender|Read|$)' $O/log_$p.txt | tail -12 | cut -c1-600; done; echo parts $((SECONDS-T))s
for p in things floor rocks; do [ -f $O/part_$p.npz ] || { echo "part $p is missing, so nothing was written"; exit 1; }; done
rm -f $O/mine.world; for p in write ways cuts sight; do run $p & done; wait
for p in ways cuts sight write; do grep -vE '^(Blender|Read|$)' $O/log_$p.txt | tail -${LINES_:-22} | cut -c1-${WIDE:-300}; done; echo total $((SECONDS-T))s
case $MINE in hide*) [ -f $O/mine.world ] && "$PY" polish.py $O/mine.world;; esac      # where people live the wood is drawn as in the houses
[ -f $O/mine.world ] && "$PY" mine_heights.py $O ../worlds/$MAP > /dev/null && cp $O/mine.world ../worlds/$MAP.world      # what build.ps1 puts into the game
