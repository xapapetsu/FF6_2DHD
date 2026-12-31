# builds the machine hall of Terra's memory (map 179): hall_build.sh     A few seconds.
# FF6_MAPS = folder written by tools/extract_maps.py, FF6_PYTHON and FF6_BLENDER = the programs. They can also stand in local/env.sh.
cd "$(dirname "$0")"; [ -f ../local/env.sh ] && . ../local/env.sh; export PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1; PY=${FF6_PYTHON:-python}; B=${FF6_BLENDER:-blender}; O=${FF6_MAPS:?set FF6_MAPS first}/hall; T=$SECONDS; mkdir -p "$O"; rm -f "$O/hall.npz"
"$PY" -c "import sys, numpy as np; o = sys.argv[1]; np.savez(o+'/masks.npz', pad=0, mid=(1024, 536), ground=np.zeros((1, 1), np.float32)); np.savez(o+'/fields.npz', none=np.zeros((2, 2)))" "$O"
"$B" -b --factory-startup --python hall_scene.py -- "$O" < /dev/null 2>&1 | grep -vE '^(Blender|Read|$)' | tail -12 | cut -c1-900; [ -f "$O/hall.npz" ] || exit 1; "$PY" hall_write.py "$O" ../worlds Map_20261_1 || exit 1; echo "took $((SECONDS-T))s"
