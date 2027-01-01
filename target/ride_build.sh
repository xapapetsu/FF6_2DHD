# builds the desert of the chocobo ride (map 588): ride_build.sh
# FF6_MAPS = folder written by tools/extract_maps.py, FF6_PYTHON and FF6_BLENDER = the programs. They can also stand in local/env.sh.
cd "$(dirname "$0")"; [ -f ../local/env.sh ] && . ../local/env.sh; export PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1; PY=${FF6_PYTHON:-python}; B=${FF6_BLENDER:-blender}; O=${FF6_MAPS:?set FF6_MAPS first}/ride; T=$SECONDS; mkdir -p "$O"
"$PY" -c "import sys, numpy as np; o = sys.argv[1]; np.savez(o+'/masks.npz', pad=0, mid=(0, 0), ground=np.zeros((1, 1), np.float32)); np.savez(o+'/fields.npz', none=np.zeros((2, 2)))" "$O"; rm -f "$O/ride.world"
"$B" -b --factory-startup --python ride_scene.py -- "$O" < /dev/null 2>&1 | grep -vE '^(Blender|Read|$)' | tail -20 | cut -c1-500; [ -f "$O/ride.world" ] || exit 1
cp "$O/ride.world" ../worlds/Map_40016.world; cp "$O/ride.heights" ../worlds/Map_40016.heights; echo "took $((SECONDS-T))s"
