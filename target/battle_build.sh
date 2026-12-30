# builds battlefields, all at the same time, and draws each one the way the game will show it: battle_build.sh 18 10 ...   (numbers of the game's own battle pictures)
# FF6_MAPS = folder written by tools/extract_maps.py, FF6_PYTHON and FF6_BLENDER = the programs. They can also stand in local/env.sh.
cd "$(dirname "$0")"; [ -f ../local/env.sh ] && . ../local/env.sh; export PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1 PY=${FF6_PYTHON:-python} B=${FF6_BLENDER:-blender} M=${FF6_MAPS:?set FF6_MAPS first}
one() { O=$M/battle_$1; T=$SECONDS; mkdir -p $O; "$PY" -c "import numpy as np; np.savez('$O/masks.npz', pad=0, mid=(0, 0), ground=np.zeros((1, 1), np.float32)); np.savez('$O/fields.npz', none=np.zeros((2, 2)))"; rm -f $O/battle.world
  "$B" -b --factory-startup --python battle_scene.py -- $O $1 < /dev/null 2>&1 | grep -vE '^(Blender|Read|$)' | tail -14 | cut -c1-400 | sed "s/^/$1 /"; [ -f $O/battle.world ] || return 1
  "$PY" ../native/try_battle.py $O $O/view.png 2>&1 | sed "s/^/$1 /"; cp $O/battle.world ../worlds/Battle_$1.world; echo "$1 took $((SECONDS-T))s"; }
export -f one; printf '%s\n' "$@" | xargs -P 3 -I{} bash -c 'one {}'
