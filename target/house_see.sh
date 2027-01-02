# draw spots of a finished house, three at a time: house_see.sh arvis name:column,row ...   (tiles as in the original map file)
cd "$(dirname "$0")/../native"; [ -f ../local/env.sh ] && . ../local/env.sh; export PYTHONDONTWRITEBYTECODE=1 PY=${FF6_PYTHON:-python}; N=${1:?which house?}; shift; O=${FF6_MAPS:?set FF6_MAPS first}/room_$N; F=$N; [ -f ../target/${N}_plan.py ] || { F=houses; export HOUSE=$N; }; case $N in figaro_*) F=figaro;; haven_*) F=haven;; esac
"$PY" - $F "$@" <<'P' | xargs -P 3 -I{} bash -c 'set -- {}; echo "$1 $("$PY" try_world.py '$O' '$O'/$1.png $2 $3 $4 | grep -E "RESULT|mean|complaints" | tr "\n" " " | cut -c1-260)"'
import importlib, sys; sys.path.insert(0, '../target'); plan = importlib.import_module(sys.argv[1]+'_plan')
for q in sys.argv[2:]: n, p = q.split(':'); c, r = map(float, p.split(',')); q = plan.lane(int(c), int(r))+(lambda y: 0.,); print(n, c*16+8, r*16+8-q[2](r*16+8), round(q[1](r*16+8), 1))
P
