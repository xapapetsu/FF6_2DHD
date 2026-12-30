"""Which mine is being built: MINE=mine (the default, map 317) MINE=rail (map 323), MINE=esper (map 324), MINE=wayout (map 322), MINE=shaft (map 321), MINE=trial (map 320) or MINE=den (map 319).  <name>_levels.py says where everything lies and how high, <name>_parts.py what is built there."""
import importlib, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); MINE = os.environ.get('MINE', 'mine'); globals().update({k: v for k, v in vars(importlib.import_module(MINE+'_levels')).items() if not k.startswith('__')})
