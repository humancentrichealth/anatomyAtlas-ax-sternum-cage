# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Author the adult anterior costal cage from registered metric section profiles."""
import importlib.util
import os
import sys
from math import cos, exp, pi, sin, sqrt
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
RUN = HERE / os.getenv("W73_P3_NATIVE", "native-e")
W70 = Path("C:/github/synth/production/anatomy-wave70/dev-variants-congenital-r2/author.py")
GOLD = Path("C:/github/synth/production/anatomy-wave59/limb-ankle-subtalar-r2/author.py")


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


gold = module("w59_template_a", GOLD)
w = module("w70_native_support", W70)
a = w.a
ASSET = "urn:qualia:anatomy:medical-atlas:thoracic:adult-reference:adult-sternum-manubrium-body-xiphoid-and-bilateral-chondrosternal-costal-cartilage-cage-skl2:r2"
SLUG = ASSET.split(":")[-2]
JOB = "AX-STERNUM-CAGE"
PRODUCER = "w73-p3-ax-sternum-costal-cage"
CAVITIES = (
    ASSET + "#retro-sternal-anterior-mediastinal-cavity",
    ASSET + "#chondrosternal-synovial-cleft-lumen",
)
TISSUE = ASSET + "#bone-cartilage-capsule"
REGISTERED_TISSUE = ASSET + "#prevascular-registered-boundary"
PLANES = (
    ("coronal-sternocostal-arches", (0, 0, 1, -.0019), "whole"),
    ("midsagittal-manubriosternal-angle", (1, 0, 0, 0), "whole"),
    ("axial-sternocostal-articulation", (0, 1, 0, -.027), "whole"),
    ("sagittal-third-sternocostal-synovial-cleft-companion", (1, 0, 0, -.0249), "joint"),
    ("axial-prevascular-compartment-registered-companion", (0, 1, 0, .0128), "retrosternal"),
)
HEADER = "# Copyright (c) 2026 Timothy Charles Holborn\n# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/\n"
N = 48
ANGLES = [2*pi*k/N for k in range(N)]
COSTAL = (
    (80, 32.85, 8, 52, 89, -10, 8, 4.2),
    (54, 24.75, 6, 68, 54, -16, 7.4, 4.4),
    (27, 31.4, 1.5, 87, 21, -23, 7.2, 4.6),
    (4, 21.6, 2, 104, -5, -28, 6.8, 4.5),
    (-21, 23.5, 2, 119, -30, -35, 6.5, 4.5),
    (-45, 22.3, 1, 129, -60, -41, 6.8, 4.9),
    (-66, 16.5, -1, 133, -87, -47, 7.1, 4.9),
    (-80.25, 51, -10, 137, -111, -53, 5.2, 4.0),
    (-97.3, 69, -14, 141, -131, -60, 4.6, 3.6),
    (-114.2, 87, -20, 145, -151, -65, 4.1, 3.2),
)


def start_rows():
    return [HEADER.replace("# ", "// "), 'requires [capability("capability.invoke")];']


def loft(name, rings, caps):
    metric = [[[v * .001 for v in p] for p in ring] for ring in rings]
    return a.loft_invoke(name, a.vibe_sections(metric), interpolation="linear", caps=caps, samples=2)


def cube_vertex(value, power=.64):
    return (1 if value >= 0 else -1) * abs(value)**power


def crown(t):
    x = abs(cube_vertex(cos(t))) * 30
    return -8.8*exp(-(x/8.2)**2) - 5.8*exp(-((x-24.0)/5.3)**2) + .9*sin(t)


def sternum_ring(y, width, z, depth, warp):
    if RUN.name in ("native-f","native-g"):
        # The manubrium slopes anteriorly into the Louis angle, then the body
        # descends posteriorly. Preserve the lower body and the y=54 joint level.
        if y>54.84:
            z+=5.65*max(0,1-(y-55)/24)-.065*max(y-80,0)
        elif y>44:
            z+=4.50*min((y-44)/9,1)
    return [(width*cube_vertex(cos(t)), y + warp*crown(t), z-depth*cube_vertex(sin(t))
             + .65*(1-cos(t)**2)) for t in ANGLES]


STERNUM = {
        "manubrium": [(55.0,18.2,5.3,5.6,0), (56.0,21.8,5.7,7.3,0), (61,23,6,7.8,0), (68,25,6.8,8.1,0),
                      (75,29.8,7.8,8.9,0), (80,30.7,8,8.95,0), (87,32.7,9.1,9.4,.04), (95,34,10,9.2,.08),
                      (102,34.3,10.9,8.9,.32), (108,33.4,11.2,8.5,.68), (113,31.7,11.4,7.8,.92),
                      (114,29.8,11.3,6.5,1)],
        "sternal_body": [(-70,14.6,-1.4,3.9,0), (-68,15.8,-1.2,5.0,0), (-65,15.8,-.9,5.3,0), (-58,18.5,-.2,6,0),
                 (-51,21.1,.6,6.4,0), (-45,21.5,1,6.7,0), (-36,23.5,1.6,6.6,0), (-29,25,2.2,6.5,0),
                 (-21,22.6,2.2,6.3,0), (-12,24.3,2.4,6.3,0), (-3,22.8,2.6,6.3,0), (4,20.9,2.6,6.0,0),
                 (14,19.0,3.2,6.5,0), (20,18.6,3.8,6.5,0), (27,18.3,4.4,6.6,0), (33,19.0,4.8,6.8,0),
                 (42,22.3,5.2,6.9,0), (48,21.3,5.7,6.7,0), (52.5,18.8,5.9,5.9,0), (53.4,17.8,5.7,5.4,0)],
        "manubriosternal_disk": [(53.52,16.7,5.75,4.75,0),(54.08,17.9,5.6,5.05,0),(54.84,16.7,5.48,4.65,0)],
        "xiphoid": [(-106,1.0,6.5,1.0,0),(-104,2.4,6,1.6,0),(-98,4.6,4.3,2.4,0),(-90,5.4,2.0,2.8,0),
                    (-82,7.1,.5,3.5,0),(-76,9.3,-.7,3.8,0),(-71.3,11.6,-1.2,3.4,0)],
        "xiphisternal_disc": [(-71.18,9.2,-1.22,2.6,0),(-70.63,10.8,-1.31,3.2,0),(-70.12,9.2,-1.37,2.6,0)],
    }


def sternum(rows):
    for name, keys in STERNUM.items():
        rows.append(loft(name, [list(reversed(sternum_ring(*key))) for key in keys], True))
    return list(STERNUM)


def mix(a_value, b_value, weight):
    return a_value*(1-weight)+b_value*weight


def medial_stop(point, side, gap=.26):
    x,y,z=point
    section = STERNUM["manubrium"] if y>54.85 else STERNUM["sternal_body"]
    if y<section[0][0] or y>section[-1][0]:
        return point
    for start,end in zip(section,section[1:]):
        if start[0]<=y<=end[0]:
            edge=mix(start[1],end[1],(y-start[0])/(end[0]-start[0]))
            return (side*max(abs(x),edge+gap),y,z)
    return point


def sweep_cartilage(index, side):
    ya, xa, za, xb, yb, zb, ry, rz = COSTAL[index-1]
    if index==3 and side<0:
        xa=20.15
    rings = []
    count = (13 if index > 3 else 11) if RUN.name in ("native-f","native-g") else (23 if index > 3 else 17)
    # Longitudinal shape is raised in the middle relative to the lateral costochondral end.
    for i in range(count):
        t = i/(count-1)
        x = side*mix(xa, xb, t)
        y = mix(ya, yb, t)+(3.1 if index < 7 else 5.1)*sin(pi*t)
        z = mix(za, zb, t*t*(2-t))+.85*sin(pi*t)
        dy = (yb-ya)+(3.1 if index < 7 else 5.1)*pi*cos(pi*t)
        dz = (zb-za)*t*(4-3*t)+.85*pi*cos(pi*t)
        tangent = gold.norm((side*(xb-xa), dy*min(t*8,1.0), dz*min(t*8,1.0)))
        u = gold.norm((-side*tangent[1], side*tangent[0], 0.0))
        v = gold.cross(tangent, u)
        if side < 0:
            v = tuple(-p for p in v)
        ft = 1-.15*sin(pi*t)+.09*t
        # Rounded faces stop at the contact chart; first pairs have broad flattened ends.
        end = .73 if i in (0,count-1) else (.94 if i in (1,count-2) else 1)
        ring = gold.oval_ring((x,y,z),u,v,ry*ft*end,rz*ft*end,.13,N)
        if index<=7:
            ring=[medial_stop(point,side) for point in ring]
        if RUN.name in ("native-f","native-g"):
            ring=ring[::2]
        rings.append(ring if side>0 else list(reversed(ring)))
    return rings


def split_cleft(rows, side):
    # The native right third joint is a representative unpartitioned synovial interval.
    # The capsule spans local facing cartilage and sternal interfaces without mesh overlap.
    outer = []
    inner = []
    for k in range(27):
        u = k/26
        x = 21.05 + 9.95*u
        y = 27+.38*sin((u-.4)*pi)
        z = 3.1-1.6*u
        outer.append(gold.oval_ring((side*x,y,z),(0,1,0),(0,0,side),6.35+1.0*sin(pi*u),
                                    5.55+.60*sin(pi*u),.045,N))
        v = (u-.5)*pi*.98
        scale = max(.14, cos(v)**.58)
        x = 25.12 + 2.36*(2*u-1)
        inner.append(gold.oval_ring((side*x,27.1,2.46),(0,1,0),(0,0,side),5.16*scale,4.31*scale,.04,N))
    name = "right_third_capsule" if side > 0 else "left_third_capsule"
    rows.append(loft(name+"_outer", outer, True))
    rows.append(loft(name+"_inner", [list(reversed(r)) for r in inner], True))
    rows.extend(a.as_mesh(name, (name+"_outer",name+"_inner")))
    return name


def costal_contact(rows, side, index):
    # Place a small articular capsular insert between the two actual remodeled contours.
    upper=sweep_cartilage(index-1,side)
    lower=sweep_cartilage(index,side)
    x=COSTAL[index-1][1]
    a=[p for ring in upper for p in ring if abs(abs(p[0])-x)<5.0]
    b=[p for ring in lower[:3] for p in ring]
    a,b=min(((p,q) for p in a for q in b),
            key=lambda pq:sum((r-s)**2 for r,s in zip(*pq)))
    delta=tuple(bv-av for av,bv in zip(a,b))
    distance=sqrt(sum(v*v for v in delta))
    tangent=gold.norm(delta)
    u=gold.norm(gold.cross(tangent,(0,0,1)))
    v=gold.cross(tangent,u)
    width=min(1.4,(.065 if RUN.name=="native-g" else .31)*distance)
    name=("right" if side>0 else "left")+f"_interchondral_{index-1}_{index}"
    rings=[]
    indices=((.52,.7),(.555,.95),(.59,1),(.625,.95),(.66,.7)) if RUN.name=="native-g" else ((.22,.7),(.36,.95),(.50,1),(.64,.95),(.78,.7))
    for t,scale in indices:
        mid=tuple(a[k]+t*delta[k] for k in range(3))
        rings.append(gold.oval_ring(mid,u,v,width*scale,width*.71*scale,.025,N))
    rows.append(loft(name,rings,True))
    return name


def anterior_cage(rows):
    names = sternum(rows)
    for side, label in ((1, "right"),(-1,"left")):
        for index in range(1,11):
            name = f"{label}_costal_cartilage_{index:02}"
            rows.append(loft(name, sweep_cartilage(index, side), True))
            names.append(name)
        names.extend(costal_contact(rows,side,i) for i in (8,9,10))
    names.append(split_cleft(rows, 1))
    rows.extend(a.as_mesh("whole", names))
    return names


def retrosternal(rows, existing=False):
    # Use the very same posterior sternal surface as the primary. The prevascular
    # space remains open posteriorly and inferiorly in this anterior-wall chart.
    if not existing:
        sternum(rows)
    rows.extend(a.as_mesh("retrosternal", ("manubrium","sternal_body","xiphoid",
                                           "manubriosternal_disk","xiphisternal_disc")))


def rig():
    labels = [(ASSET+"#manubrium", None, 0), (ASSET+"#sternal-body",0,.035),(ASSET+"#xiphoid",1,.025)]
    for label in ("right","left"):
        for i in range(1,11):
            parent = (0 if i<3 else 1) if i < 8 else len(labels)-1
            labels.append((ASSET+f"#{label}-costal-cartilage-{i}",parent,0 if i==1 else .045))
    labels.extend(((CAVITIES[0],1,0),(CAVITIES[1],5,.035)))
    records=[]
    for iri,parent,flex in labels:
        binding="" if parent is None else f"parent:{parent},"
        records.append(f'{{iri:"{iri}",{binding}swing_twist_rad:[{flex},{flex},0,0],solver_regime:0,'
                       'cortical_bmd_mg_cm3:0,trabecular_bv_tv:0,bone_length_m:0,segment_mass_kg:0,'
                       'epistemic_tier:6,observation_method:0,confidence_q8:155,flags:0,provenance_assertion_idx:0}')
    return 'let registered=capability.invoke("hypermedia.kinetics.compile_skl2_rig",{source:sealed.asset,joints:['+",".join(records)+']});'


def raw():
    rows = start_rows()
    anterior_cage(rows)
    retrosternal(rows,existing=True)
    refs = {"whole":"whole","joint":"right_third_capsule","retrosternal":"retrosternal"}
    entries = {}
    for key,mesh in refs.items():
        rows.append(a.compile_mesh(key+"_asset",mesh,ASSET+"#"+key))
        entries[key+".10d"] = key+"_asset"
    return w.produce(RUN/"geometry", a.file_bank(rows,entries))


if __name__ == "__main__" and "probe" in sys.argv:
    print(raw(), flush=True)


def field(region):
    rows = start_rows()
    if region == "whole":
        anterior_cage(rows)
    elif region == "joint":
        split_cleft(rows, 1)
    else:
        retrosternal(rows)
    mesh = "right_third_capsule" if region == "joint" else region
    stem = SLUG if region == "whole" else CAVITIES[0 if region=="retrosternal" else 1].split("#")[1]
    lumen = CAVITIES[0 if region=="retrosternal" else 1]
    wall = REGISTERED_TISSUE if region=="retrosternal" else TISSUE
    resolution = 56 if region=="whole" else 48
    refine = ""
    rows.append(f'let sealed=capability.invoke("hypermedia.manifold.seal_sdf_brick_10d",'
                f'{{mesh:{mesh},entity_iri:"{ASSET}",wall_iri:"{wall}",lumen_iri:"{lumen}",'
                f'resolution:{resolution},padding:0.003,narrow_band_voxels:4.0{refine}}});')
    asset = "sealed.asset"
    if region == "whole":
        rows.append(rig())
        asset = "registered.container_10d"
    bank = {stem+".10d":asset,stem+".sdfb":"sealed.field"}
    for i,(key,plane,which) in enumerate(PLANES):
        if which == region:
            tag=f"section_{i}"
            rows.append(f'let {tag}=capability.invoke("hypermedia.manifold.configure_interactive_cutaway",'
                        f'{{source:{asset},plane_abcd:{list(plane)}}});')
            bank["sections/"+key+".json"]=tag+".descriptor"
    return w.produce(RUN/("field-"+region),a.file_bank(rows,bank))


if __name__ == "__main__" and "field" in sys.argv:
    from concurrent.futures import ThreadPoolExecutor
    w.HERE = HERE
    with ThreadPoolExecutor(max_workers=3) as pool:
        for export in pool.map(field,sys.argv[2:] or ("whole","joint","retrosternal")):
            print(export,flush=True)
