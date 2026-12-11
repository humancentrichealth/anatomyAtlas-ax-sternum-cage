# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
from complete import *
local=m.RUN/'field-joint/export'/("chondrosternal-synovial-cleft-lumen.sdfb")
retro=m.RUN/'field-retrosternal/export'/("retro-sternal-anterior-mediastinal-cavity.sdfb")
for path in (local,retro):
 plane=next(path.parent.glob('sections/*.json'))
 q=json.loads(plane.read_text(encoding='utf-8'))
 print(path.name,A.sha(path),q['source_sha256'],q['cut_wall_triangles'],q['lumen_triangles'],q['pick_groups'],flush=True)
print('joint',cavity_component(local,(.02512,.0271,.00246)),flush=True)
print('cortex',cortex_depth(retro.with_suffix('.10d'),0,-.0128),flush=True)
origin,step,dims,_,distance=A.read_field(retro)
start=(0,-.0128,-.0065)
end=(0,-.0128,origin[2]+.00002)
print('route',m.w.trace(retro,[start,end],.010),flush=True)
