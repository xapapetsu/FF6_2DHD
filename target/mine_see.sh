# draw spots of the finished mine, three at a time: mine_see.sh name:column,row ...   (tiles as in the original map file)
cd "$(dirname "$0")/../native"; [ -f ../local/env.sh ] && . ../local/env.sh; export PYTHONDONTWRITEBYTECODE=1 PY=${FF6_PYTHON:-python} MINE=${MINE:-mine}; case $MINE in mine) O=mine1;; *) O=$MINE;; esac; O=${FF6_MAPS:?set FF6_MAPS first}/$O
"$PY" - "$@" <<'P' | xargs -P 3 -I{} bash -c 'set -- {}; echo "$1 $("$PY" try_world.py '$O' '$O'/$1.png $2 $3 $4 | grep -E "RESULT|mean|complaints" | tr "\n" " " | cut -c1-260)"'
import sys; sys.path.insert(0, '../target'); from mine_place import *
for q in sys.argv[1:]: n, p = q.split(':'); c, r = map(float, p.split(',')); print(n, X(c)+8, Y(r)+8, round(lane(int(c), int(r))[1](Y(r)+8), 1))
P
