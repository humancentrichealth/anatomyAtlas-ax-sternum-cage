# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Diagnose welded components and pair collisions in the native export."""
import author as m
from collections import Counter
a=m.a
for name in ('whole','joint','retrosternal'):
    p=m.RUN/'geometry/export'/f'{name}.10d'
    g=a.topology_probe(p)
    result=a.proper_intersections(p)
    print(name,g['triangles'],len(g['components']),g['negativeComponents'],result,flush=True)
    pts,faces,_=a.decoded_points(p)
    for i,j in (result['properCrossings'][:8] if name=='whole' else []):
        print(i,j,*[tuple(round(1000*sum(pts[v][k] for v in faces[f])/3,3) for k in range(3)) for f in (i,j)])
