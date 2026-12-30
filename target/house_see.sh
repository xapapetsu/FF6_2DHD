# draw spots of a finished house, three at a time: house_see.sh arvis name:column,row ...   (tiles as in the original map file)
cd "$(dirname "$0")/../native"; [ -f ../local/env.sh ] && . ../local/env.sh; export PYTHONDONTWRITEBYTECODE=1 PY=${FF6_PYTHON:-python}; N=${1:?which house?}; shift; O=${FF6_MAPS:?set FF6_MAPS first}/room_$N
"$PY" - $N "$@" <<'P' | xargs -P 3 -I{} bash -c 'set -- {}; echo "$1 $("$PY" try_world.py '$O' '$O'/$1.png $2 $3 $4 | grep -E "RESULT|mean|complaints" | tr "\n" " " | cut -c1-260)"'
import importlib, sys; sys.path.insert(0, '../target'); plan = importlib.import_module(sys.argv[1]+'_plan')
for q in sys.argv[2:]: n, p = q.split(':'); c, r = map(float, p.split(',')); print(n, c*16+8, r*16+8, round(plan.lane(int(c), int(r))[1](r*16+8), 1))
P
