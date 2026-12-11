# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Package and qualify the registered sternocostal sources."""
from concurrent.futures import ThreadPoolExecutor
from collections import deque
from itertools import product
from functools import lru_cache
from pathlib import Path
from struct import unpack_from
import json
import os
import sys

import author as m
import semantics as s

A=m.a
C=s.C
X=C/"export"
PRIMARY=C/(m.SLUG+".hmc")
LEAF=X/(m.SLUG+".10d")
FIELD=X/(m.SLUG+".sdfb")
STRICT=C/"strict"/PRIMARY.name
PREVIEW=C/"preview"
m.w.HERE=m.HERE
SCOPE="Adult anterior thoracic sternum, bilateral costal cartilages 1–10 and interchondral contacts, with a representative right third sternocostal synovial cleft and a measured naturally open retrosternal region."
OPEN="Scope is an adult synthetic anterior wall. Bony ribs and visceral mediastinal tissues are outside this chart. The retrosternal region remains open and its ordinary lumen triangle gate is intentionally unmet under the user-approved open-anatomy rule. The right third cleft models an enlarged teaching interval. The second intra-articular ligament, real respiratory mechanics and qualified clinical review remain open."


def run(args,log=None):
    return m.w.native(C,args,log)


def pack():
    bank={}
    for region in ("whole","joint","retrosternal"):
        folder=m.RUN/("field-"+region)
        for p in sorted((folder/"export").rglob("*")):
            if p.is_file(): bank[p.relative_to(folder/"export").as_posix()]=p
        bank[f"authoring/{region}.vibe"]=folder/"source.vibe"
    for key in ("element.n3","element.q42",m.SLUG+".q42","element.shacl.ttl","element.shex",
                "partonomy-rules.n3","rights/authorship.n3","manifest.q42.yaml","species.md",
                "source-register.json","semantic-parity.json"):
        bank[key]=C/key
    for key in ("author.py","semantics.py","complete.py"):
        bank["authoring/"+key]=m.HERE/key
    inputs=[]
    files=[]
    for i,(key,path) in enumerate(bank.items()):
        kind=path.suffix[1:]
        kind="text" if kind in ("shex","md","py") else kind
        inputs.extend(["--input",f"source-{i}",kind,path])
        files.append(f'{{key:"{key}",kind:"{kind}",input:"source-{i}"}}')
    A.write_text(C/"repack.vibe",A.HEADER.replace("# ","// ")+"let mut asset={files:[\n"+",\n".join(files)+"\n]};\n")
    A.write_text(C/"source.vibe",(m.RUN/"field-whole/source.vibe").read_text(encoding="utf-8"))
    if not PRIMARY.exists():
        run(["produce","--profile","files","--quality-profile","production16","--source",C/"repack.vibe",
             "--out",PRIMARY,"--export-dir",X,*inputs],C/"produce.log")
    A.write_json(C/"hmc-member-evidence.json",{**A.RIGHTS_JSON,"members":A.verify_hmc_members(PRIMARY,X,bank)})


def cavity_component(field, point):
    origin,step,dims,refinement,distance=A.read_field(field)
    sample=lru_cache(maxsize=None)(distance)
    seed=tuple(round((x-o)/h) for x,o,h in zip(point,origin,step))
    assert sample(seed)>0
    moves=[tuple(sign*v for v in combo) for combo in product((0,1),repeat=3)
           if any(combo) for sign in (-1,1)]
    todo=deque([seed])
    nodes={seed}
    exterior=False
    while todo:
        here=todo.popleft()
        if any(i in (0,n-1) for i,n in zip(here,dims)):
            exterior=True
            break
        for move in moves:
            q=tuple(i+j for i,j in zip(here,move))
            if q not in nodes and all(0<=i<n for i,n in zip(q,dims)) and sample(q)>0:
                nodes.add(q)
                todo.append(q)
    assert not exterior
    return {"field":A.pin(field),"seedGridIndex":seed,"seedModelPositionM":point,
            "sampledPositiveNodes":len(nodes),"touchesExterior":exterior,"tetrahedralNeighborCount":len(moves)}


def cortex_depth(path,x,y):
    points,faces,_=A.decoded_points(path)
    hits=[]
    for i,j,k in faces:
        a,b,c=points[i],points[j],points[k]
        if not min(a[0],b[0],c[0])<=x<=max(a[0],b[0],c[0]):
            continue
        if not min(a[1],b[1],c[1])<=y<=max(a[1],b[1],c[1]):
            continue
        u=(b[0]-a[0],b[1]-a[1])
        v=(c[0]-a[0],c[1]-a[1])
        det=u[0]*v[1]-u[1]*v[0]
        if abs(det)<1e-16:
            continue
        alpha=((x-a[0])*v[1]-(y-a[1])*v[0])/det
        beta=(u[0]*(y-a[1])-u[1]*(x-a[0]))/det
        if alpha>=-1e-9 and beta>=-1e-9 and alpha+beta<=1+1e-9:
            hits.append(a[2]+alpha*(b[2]-a[2])+beta*(c[2]-a[2]))
    return sorted(set(round(v,8) for v in hits))


def native_geometry():
    raw=A.identity_from_10d(LEAF)
    assert all(raw["has_"+k] for k in ("holo","cbld","sdfb","skl2"))
    assert A.section_bytes(LEAF,24)==FIELD.read_bytes()
    topology=A.topology_probe(LEAF)
    crossing=A.proper_intersections(LEAF)
    assert A.no_edge_faults(topology) and not crossing["properCrossings"] and topology["triangles"]>=5500,(topology,crossing)
    rig=A.section_bytes(LEAF,16)
    lex=A.section_bytes(LEAF,8)
    joints=unpack_from("<H",rig,8)[0]
    assert joints==25
    sk=[]
    for iri in (*m.CAVITIES,*(m.ASSET+f"#{side}-costal-cartilage-{i}" for side in ("left","right") for i in range(1,11))):
        q=0xcbf29ce484222325
        for b in iri.encode("utf-8"): q=((q^b)*0x100000001b3)&0xffffffffffffffff
        word=(q&0xfffffffffffffff).to_bytes(8,"little")
        slots=[i for i in range(joints) if rig[32+64*i:40+64*i]==word]
        assert iri.encode() in lex and len(slots)==1,iri
        sk.append({"iri":iri,"jointIndex":slots[0],"parent":unpack_from("<H",rig,40+64*slots[0])[0]})
    local=X/(m.CAVITIES[1].split("#")[1]+".10d")
    retro=X/(m.CAVITIES[0].split("#")[1]+".10d")
    registration=m.w.registration(LEAF,local)
    surfaces={role:A.mesh_surface(path) for role,path in (("whole",LEAF),("joint",local),("retrosternal",retro))}
    by_region={"whole":LEAF,"joint":local,"retrosternal":retro}
    sections=[]
    for key,plane,role in m.PLANES:
        path=X/"sections"/(key+".json")
        desc=json.loads(path.read_text(encoding="utf-8"))
        source=by_region[role]
        assert desc["source_sha256"]==A.sha(source) and desc["cut_wall_triangles"]>=200
        assert all(abs(a-b)<1e-9 for a,b in zip(plane,desc["plane_abcd"]))
        native=A.cut_contours(surfaces[role],plane,include_tissue=True)
        full=A.cut_contours(surfaces["whole"],plane,include_tissue=True)
        if role=="joint":
            assert desc["lumen_triangles"]>=350 and len(native["cavities"])==1 and not native["openVertices"]
            assert any(p.get("iri")==m.CAVITIES[1] and p.get("surface_region")==2 and p.get("index_count",0)>=1050 for p in desc["pick_groups"])
            assert any(abs(native["cavities"][0]["areaMm2"]-p["areaMm2"])<.12 for p in full["cavities"]),(native,full)
        if role=="retrosternal":
            assert desc["lumen_triangles"]==0 and not native["cavities"]
        sections.append({"sectionKey":key,"plane_abcd":plane,"source":A.pin(source),"descriptor":A.pin(path),
                         "wall_triangles":desc["cut_wall_triangles"],"lumen_triangles":desc["lumen_triangles"],
                         "picks":desc["pick_groups"],"nativeContours":native,"fullPrimaryContours":full})
    retro_field=retro.with_suffix(".sdfb")
    assert A.section_bytes(retro,24)==retro_field.read_bytes()
    assert A.section_bytes(local,24)==local.with_suffix(".sdfb").read_bytes()
    closed=cavity_component(local.with_suffix(".sdfb"),(.02512,.0271,.00246))
    retro_geo=A.cut_contours(surfaces["retrosternal"],m.PLANES[-1][1],include_tissue=True)
    x,y=0.0,-.0128
    def sample_path(field):
        origin,step,dims,_,tensor=A.read_field(field)
        lower=origin[2]
        positions=[(x,y,-.0065 + (lower+.00002+.0065)*i/20) for i in range(21)]
        result=[{"xyzM":p,"signedM":A.tetra_sample(p,origin,step,tensor)} for p in positions]
        assert min(q["signedM"] for q in result)>0
        return {"field":A.pin(field),"lowerGridFaceZM":lower,"path":result,
                "endDistanceToExteriorFaceM":result[-1]["xyzM"][2]-lower}
    retained_cortex=cortex_depth(retro,x,y)
    primary_cortex=cortex_depth(LEAF,x,y)
    assert len(retained_cortex)==len(primary_cortex)==2 and abs(retained_cortex[0]-primary_cortex[0])<.000025
    assert retained_cortex[0]>-.0065
    sternum_profile=[{"yM":yy,"cortexZM":cortex_depth(LEAF,0,yy)}
                     for yy in (.088,.075,.063,.056,.052,.045,.027,-.0128)]
    assert all(len(row["cortexZM"])==2 for row in sternum_profile)
    chart_route=sample_path(retro_field)
    whole_route=sample_path(FIELD)
    for route in (chart_route,whole_route):
        field=Path(route["field"]["path"])
        route["nativeGraphRoute"]=m.w.trace(field,[tuple(q["xyzM"]) for q in route["path"][::5]],.010)
        assert abs(route["nativeGraphRoute"]["snappedEndM"][2]-route["lowerGridFaceZM"])<.0000001
    assert retro_geo["contoursWithNesting"]
    receipt={**A.RIGHTS_JSON,"primary":A.pin(LEAF),"identity":raw,"topology":topology,
             "midlineSternalAngleCortexProfile":sternum_profile,"properCrossings":crossing,"jointRegistration":registration,"rigJoints":joints,
             "identifiedRigJoints":sk,"sections":sections,"jointSignedConnectivity":closed,
             "openTarget":{"iri":m.CAVITIES[0],"decision":"accepted-open-target","reason":"Anatomical posterior sternal wall followed by physically open specimen space",
                           "failedLumenGate":{"actual":sections[-1]["lumen_triangles"],"usualFloor":350},
                           "registeredSource":A.pin(retro),"mainSource":A.pin(LEAF),"sourceMember":"outputs/"+retro.name,
                           "sourceSha256":A.sha(retro),"wallIri":m.REGISTERED_TISSUE,
                           "seedMetres":[x,y,-.0065],"descriptor":sections[-1]["descriptor"],
                           "descriptorMember":"outputs/sections/"+m.PLANES[-1][0]+".json",
                           "cortexDepths":{"registeredZM":retained_cortex,"primaryZM":primary_cortex,
                                            "clearanceFromPosteriorCortexM":retained_cortex[0]+.0065},
                           "registeredRoute":chart_route,"primaryRoute":whole_route,
                           "anteriorBoundaryContour":retro_geo}}
    A.write_json(C/"geometry-qualification.json",receipt)


def model():
    _,_,lo,hi=A.mesh_sections(LEAF)
    fields={"height_or_length_m":(hi[1]-lo[1],"Derived"),"body_mass_kg":(None,"Unknown"),
            "cortical_bmd_g_cm3":(None,"Unknown"),
            "kinematic_solver_regime":("Illustrative sternocostal compliance coordinates","ModelAssumption"),
            "joint_swing_twist_limits":([.045,.045,0,0],"ModelAssumption"),
            "musculotendon_actuation_pathways":(None,"Unknown"),
            "multiscale_strata_l0_l6":(["L0","L1","L2","L3","L4","L5","L6QuantumPhysics"],"Derived")}
    parameter=[{"name":k,"value":v,"claim_basis":b} for k,(v,b) in fields.items()]
    path=X/(m.CAVITIES[1].split("#")[1]+".10d")
    data=path.read_bytes()
    table,count=unpack_from("<II",data,56)
    offset=next(unpack_from("<I",data,table+24*i+4)[0] for i in range(count) if data[table+24*i]==24)
    parameter.append({"name":"histological_boundary_description","value":"Bone, hyaline cartilage and representative capsular interval",
                      "claim_basis":"Described","references":[{"source_id":u,"kind":"bookmark_iri","observation_method":"Human thorax anatomical reference"} for u,_ in s.REFERENCES]})
    loci=[{"node_id":m.CAVITIES[1],"shape":"AnatomicalCavity","did":m.CAVITIES[1],"ontology_ref":s.TERMS[2][0],
           "stream_state":"LoadedHmcPayload","sdf_buffer_offset":offset,"ten_d_vector_ref":"outputs/"+path.name}]
    args={"subject_class":"HumanAnatomy","asset_10d_path":str(LEAF),"fields":parameter,"shex_nodes":loci,
          "data_ttl":(C/"element.n3").read_text(encoding="utf-8"),
          "shapes_ttl":(C/"element.shacl.ttl").read_text(encoding="utf-8")}
    calls=[{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},
                                                             "clientInfo":{"name":m.PRODUCER,"version":"1"}}},
           {"jsonrpc":"2.0","method":"notifications/initialized"},
           {"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"synth_validate_model","arguments":args}}]
    proc=A.subprocess.run([str(A.SYNTH),"mcp"],cwd=m.HERE,env=dict(os.environ,SYNTH_INPUT_ROOT="C:/github",SYNTH_OUTPUT_ROOT=str(m.HERE)),
                          input="\n".join(map(json.dumps,calls))+"\n",capture_output=True,encoding="utf-8",check=True,timeout=240)
    raw=next(j for ln in proc.stdout.splitlines() if ln.startswith("{") and (j:=json.loads(ln)).get("id")==2)
    result=raw["result"]
    status=result.get("structuredContent") or json.loads(result["content"][0]["text"])
    A.write_json(C/"model-validation.json",{**A.RIGHTS_JSON,"response":raw})
    A.write_json(C/"parameter-ledger.json",{**A.RIGHTS_JSON,"fields":parameter,"shexNodes":loci})
    assert status["status"]=="pass",status


def output_checks():
    def previews():
        if not PREVIEW.exists():
            run(["preview","--asset",LEAF,"--out",PREVIEW,"--hmc",PRIMARY,"--asset-key","outputs/"+LEAF.name],C/"preview.log")
        for i,iri in enumerate(m.CAVITIES):
            leaf=X/(iri.split("#")[1]+".10d")
            location=C/("supplementary-retrosternal" if i==0 else "supplementary-joint")
            if not location.exists():
                run(["preview","--asset",leaf,"--out",location],C/(location.name+".log"))
    def strict():
        STRICT.parent.mkdir(exist_ok=True)
        if not STRICT.exists():
            run(["produce","--reopen",PRIMARY,"--out",STRICT,"--export-dir",STRICT.parent/"export"],C/"reopen.log")
        assert A.sha(STRICT)==A.sha(PRIMARY)
    def verify():
        status=json.loads(run(["verify-outputs",X]).stdout)
        assert status["overall_technical_status"]=="pass",status
        A.write_json(C/"verify-native.json",{**A.RIGHTS_JSON,**status})
    with ThreadPoolExecutor(max_workers=5) as pool:
        for future in [pool.submit(task) for task in (previews,strict,verify,model,native_geometry)]:
            future.result()


if __name__=="__main__":
    if "pack" in sys.argv: pack()
    if "checks" in sys.argv: output_checks()
