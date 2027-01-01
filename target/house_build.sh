# builds, checks and writes the inside of a house: house_build.sh arvis      (<name>_plan.py and <name>_scene.py; every other name is a house in houses_plan.py)
# FF6_MAPS = folder written by tools/extract_maps.py, FF6_PYTHON and FF6_BLENDER = the programs. They can also stand in local/env.sh.
cd "$(dirname "$0")"; [ -f ../local/env.sh ] && . ../local/env.sh; export PYTHONDONTWRITEBYTECODE=1; N=${1:?which house?}; O=${FF6_MAPS:?set FF6_MAPS first}/room_$N; PY=${FF6_PYTHON:-python}; T=$SECONDS; F=$N; [ -f ${N}_plan.py ] || { F=houses; export HOUSE=$N; }; case $N in figaro_*) F=figaro;; esac; S=$F; case ${N#figaro_} in gallery|office|vaults|backstairs|strongroom|machines|treasury) S=cellar;; esac
"$PY" room_prep.py ${F}_plan $FF6_MAPS $O || exit 1; rm -f $O/*.world
"${FF6_BLENDER:-blender}" -b --factory-startup --python ${S}_scene.py -- $O > $O/log.txt 2>&1 < /dev/null; grep -vE '^(Blender|Read|$)' $O/log.txt | tail -${LINES_:-40} | cut -c1-${WIDE:-900}; ls $O/*.world > /dev/null 2>&1 || exit 1
"$PY" room_heights.py ${F}_plan ../worlds > $O/log_heights.txt && cp $O/*.world ../worlds/ && head -1 $O/log_heights.txt; echo total $((SECONDS-T))s      # what build.ps1 puts into the game
