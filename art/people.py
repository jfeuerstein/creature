"""The neighbors. Builds public/models/people.glb. Pass ids to build only those into the scratch pack people_wip:
    tools/blender.sh art/people.py                               everything
    tools/blender.sh art/people.py pell wick                     scratch pack for quick looks
    tools/blender.sh art/people.py sepple-coat-sleeveL-sleeveR   the same, leaving parts off"""
import sys
from people_kit import *
import people_a, people_b, people_c, people_d

ALL = {**people_a.ALL, **people_b.ALL, **people_c.ALL, **people_d.ALL}
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def bare(spec):
    n, *off = spec.split('-'); A = ALL[n]()
    for k in off: [bpy.data.objects.remove(o) for o in A.parts.pop(k)[1]]
    return A


if args: export('people_wip', [bare(a) for a in args])
else: export('people', [f() for f in ALL.values()])
