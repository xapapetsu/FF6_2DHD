# builds the snow plain of the opening (map 572) and draws it from three places on the way: march_build.sh
# FF6_MAPS = folder written by tools/extract_maps.py, FF6_PYTHON and FF6_BLENDER = the programs. They can also stand in local/env.sh.
cd "$(dirname "$0")"; [ -f ../local/env.sh ] && . ../local/env.sh; export PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1; PY=${FF6_PYTHON:-python}; B=${FF6_BLENDER:-blender}; O=${FF6_MAPS:?set FF6_MAPS first}/march; T=$SECONDS; mkdir -p "$O"
"$PY" -c "import sys, numpy as np; o = sys.argv[1]; np.savez(o+'/masks.npz', pad=0, mid=(0, 0), ground=np.zeros((1, 1), np.float32)); np.savez(o+'/fields.npz', none=np.zeros((2, 2)))" "$O"; rm -f "$O/march.world"
"$B" -b --factory-startup --python march_scene.py -- "$O" < /dev/null 2>&1 | grep -vE '^(Blender|Read|$)' | tail -14 | cut -c1-500; [ -f "$O/march.world" ] || exit 1
cp "$O/march.world" ../worlds/Map_40000.world; echo "took $((SECONDS-T))s"
