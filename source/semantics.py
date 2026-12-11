# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Seal and read back anatomy, provenance, partonomy, and sectional intent."""
from pathlib import Path
import json
import author as m

A=m.a
C=m.HERE/"canonical"
m.w.HERE=m.HERE
BASE=A.NS
FMA="http://purl.org/sig/ont/fma/fma"
UBO="http://purl.obolibrary.org/obo/UBERON_"
TERMS = (
    (FMA+"7485","sternum","C:/github/ontology/biomedical/FMA/fma.q42"),
    (UBO+"0000975","sternum","C:/github/ontology/biomedical/uberon/uberon.q42"),
    (UBO+"0002236","costal cartilage","C:/github/ontology/biomedical/uberon/uberon.q42"),
    (UBO+"0008820","anterior mediastinum","C:/github/ontology/biomedical/uberon/uberon.q42"),
)
REFERENCES = (
    ("https://accessmedicine.mhmedical.com/content.aspx?bookid=3475&sectionid=286445621","Cunningham thorax dissection and sternocostal joints"),
    ("https://doi.org/10.1097/TA.0000000000004115","Cadaveric variability of the costal margin"),
    ("https://pubs.rsna.org/doi/10.1148/rg.2017160095","ITMIG prevascular mediastinal boundaries"),
)
OPEN = (
    "The model is a synthetic adult anterior thoracic preparation with bilateral costal cartilages 1–10, including one classical 10-to-9 attachment pattern. The posterior bony ribs and full thoracic organs are outside this chart.",
    "The right third sternocostal synovial cleft is enlarged modestly for registered sectional observation. The second cartilage identifies the angle of Louis and its demifacet. The model does not resolve an internal ligament or partition at that second articulation.",
    "The retrosternal landmark is an open contextual space behind the posterior cortex in this preparation. The actual prevascular compartment contains tissue and has posterior, lateral, inferior and superior limits provided by anatomy beyond this anterior wall. Open positive signed distance expresses local clearance and does not label a synovial lumen.",
    "The SKL2 records set local illustrative degrees of freedom. Patient-specific motion, mechanical calibration and clinical qualification remain open.",
)
PREFIX=f"""@prefix a: <{BASE}> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix dct: <http://purl.org/dc/terms/> .
@prefix sh: <http://www.w3.org/ns/shacl#> .
"""


def read_vault(vault,query):
    result=m.w.native(C,["sparql","--vault",vault,"--query",query,"--format","json","--limit",1000])
    return json.loads(result.stdout)["bindings"]


def prepare():
    C.mkdir(parents=True,exist_ok=True)
    ontology=[]
    for iri,label,vault in TERMS:
        rows=read_vault(vault,f"SELECT ?label WHERE {{ <{iri}> <http://www.w3.org/2000/01/rdf-schema#label> ?label }}")
        assert any(r["?label"].removesuffix("@en").strip('"').lower()==label for r in rows),(iri,rows)
        ontology.append({"iri":iri,"label":label,"readback":rows,"vault":A.pin(vault)})
    asset=m.ASSET
    rights=f'<{asset}> dct:rights "{A.RIGHTS}" ; dct:license <{A.LICENSE_IRI}> .\n'
    n3=f"""<{asset}> a a:HumanAnatomy ; rdfs:label "Adult sternum and bilateral costal cartilage cage" ;
 a:fmaReference <{TERMS[0][0]}> ; a:uberonReference <{TERMS[1][0]}> .
<{m.TISSUE}> a a:NativeTissueWall ; a:partOf <{asset}> .
<{m.REGISTERED_TISSUE}> a a:RegisteredNativeTissueWall ; a:partOf <{asset}#sternal-body> .
<{m.CAVITIES[0]}> a a:OpenAnatomicalRegion ; a:partOf <{asset}> ; a:anteriorBoundary <{m.REGISTERED_TISSUE}> ;
 a:uberonReference <{TERMS[3][0]}> ; a:compartmentIdentity "open retrosternal prevascular region in anterior-wall chart" .
<{m.CAVITIES[1]}> a a:AnatomicalCavity ; a:partOf <{asset}#right-third-sternocostal-capsule> ;
 a:compartmentIdentity "right third sternocostal synovial interval" .
<{asset}#angle-of-Louis> a a:ArticulationLandmark ; a:partOf <{asset}#manubriosternal-joint> ;
 a:levelWitness <{asset}#right-costal-cartilage-2>, <{asset}#left-costal-cartilage-2> .
<{asset}#right-third-sternocostal-capsule> a a:SynovialCapsule ; a:partOf <{asset}> .
"""
    for name,anatomical_class in (
        ("manubrium","SternalBone"),("sternal-body","SternalBone"),("xiphoid","SternalProcess"),
        ("manubriosternal-joint","FibrocartilaginousArticulation"),("xiphisternal-joint","CartilaginousArticulation"),
        ("jugular-notch","SternalLandmark"),("right-clavicular-notch","SternalLandmark"),("left-clavicular-notch","SternalLandmark"),
    ):
        parent=asset+"#manubrium" if "notch" in name else asset
        n3+=f'<{asset}#{name}> a a:{anatomical_class} ; a:partOf <{parent}> .\n'
    for side in ("left","right"):
        for rank in range(1,11):
            part=f"{asset}#{side}-costal-cartilage-{rank}"
            target=asset+("#manubrium" if rank==1 else "#angle-of-Louis" if rank==2 else "#sternal-body" if rank<=7 else f"#{side}-costal-cartilage-{rank-1}")
            rel="directCartilaginousAttachment" if rank==1 else "sternalArticulation" if rank<=7 else "interchondralArticulation"
            n3+=f'<{part}> a a:CostalCartilage ; a:partOf <{asset}> ; a:side "{side}" ; a:ordinal {rank} ; a:{rel} <{target}> ; a:uberonReference <{TERMS[2][0]}> .\n'
    for key,plane,kind in m.PLANES:
        cls="NamedLumenSection" if kind=="joint" else "MorphologySection"
        description=f'<{asset}#section-{key}> a a:{cls} ; a:sectionKey "{key}" ; a:plane "{",".join(A.fmt(x) for x in plane)}"'
        if kind=="joint":
            description+=f' ; a:sectionLumen <{m.CAVITIES[1]}>'
        if kind=="retrosternal":
            description+=f' ; a:showsOpenRegion <{m.CAVITIES[0]}>'
        n3+=description+' .\n'
    for source,_ in REFERENCES:
        n3+=f'<{asset}> dct:references <{source}> .\n'
    shacl=PREFIX+"""a:CostalCartilageShape a sh:NodeShape ; sh:targetClass a:CostalCartilage ; sh:property a:CartilagePart, a:CartilageSide, a:CartilageOrdinal .
a:CartilagePart sh:path a:partOf ; sh:minCount 1 ; sh:maxCount 1 ; sh:nodeKind sh:IRI .
a:CartilageSide sh:path a:side ; sh:minCount 1 ; sh:maxCount 1 .
a:CartilageOrdinal sh:path a:ordinal ; sh:minCount 1 ; sh:maxCount 1 .
a:AnatomicalCavityShape a sh:NodeShape ; sh:targetClass a:AnatomicalCavity ; sh:property a:CavityParent .
a:CavityParent sh:path a:partOf ; sh:minCount 1 ; sh:maxCount 1 .
a:NamedLumenSectionShape a sh:NodeShape ; sh:targetClass a:NamedLumenSection ; sh:property a:SectionLumen .
a:SectionLumen sh:path a:sectionLumen ; sh:minCount 1 ; sh:maxCount 1 .
"""
    manifest=f"""schema: yaml-ld-q42/v2
id: "{asset}"
copyright: "{A.RIGHTS}"
license: "{A.LICENSE}"
license_iri: "{A.LICENSE_IRI}"
units: metre
geometry:
  primary: export/{m.SLUG}.10d
  field: export/{m.SLUG}.sdfb
  resolutions: [56, 48, 48]
  padding_m: 0.003
  narrow_band_voxels: 4
multiscale_strata_l0_l6:
  L0: tissue, synovial cleft, and open contextual distance fields
  L1: sternocostal compliance rig and cartilaginous attachment hierarchy
  L2: cartilage and capsular mesoscale teaching surfaces
  L3: Outside teaching scope
  L4: adult gross morphology and cartilage classification
  L5: Outside teaching scope
  L6QuantumPhysics: Outside teaching scope
"""
    docs={"element.n3":PREFIX+rights+n3,"element.shacl.ttl":shacl,"manifest.q42.yaml":manifest,
          "element.shex":f"PREFIX a: <{BASE}>\n<CostalCartilage> {{ a:partOf IRI ; a:side . ; a:ordinal . }}\n<AnatomicalCavity> {{ a:partOf IRI ; a:compartmentIdentity . }}\n",
          "partonomy-rules.n3":PREFIX+"{ ?x a:partOf ?y . ?y a:partOf ?r . } => { ?x a:regionalPartOf ?r . } .\n",
          "rights/authorship.n3":PREFIX+rights,
          "species.md":"# Adult anterior sternocostal cage\n\n"+"\n\n".join(OPEN)+"\n\n"+
             "\n".join(f"- [{title}]({source})" for source,title in REFERENCES)+"\n"}
    for key,value in docs.items():
        A.write_text(C/key,A.HEADER+value)
    A.write_json(C/"source-register.json",{**A.RIGHTS_JSON,"verifiedOntologies":ontology,
        "references":[{"uri":uri,"label":label} for uri,label in REFERENCES],"goldenTemplate":A.pin(m.GOLD),
        "nativePipelineReference":A.pin(m.W70),"synth":A.pin(A.SYNTH)})
    outputs=[]
    for stem in ("element",m.SLUG):
        vault=C/(stem+".q42")
        if not vault.exists():
            m.w.native(C,["compile","--source",C/"element.n3","--out",vault,"--format","n3"],C/(stem+"-compile.log"))
        cart=read_vault(vault,f"SELECT ?s ?n ?side WHERE {{ ?s <{BASE}ordinal> ?n . ?s <{BASE}side> ?side }}")
        targets=read_vault(vault,f"SELECT ?key ?lumen WHERE {{ ?s <{BASE}sectionKey> ?key . ?s <{BASE}sectionLumen> ?lumen }}")
        assert len(cart)==20 and len({r['?s'] for r in cart})==20
        assert len(targets)==1 and targets[0]["?lumen"].strip("<>")==m.CAVITIES[1]
        outputs.append({"vault":A.pin(vault),"cartilages":cart,"lumenSections":targets,
                        "statements":read_vault(vault,"SELECT ?s ?p ?o WHERE { ?s ?p ?o }")})
    assert outputs[0]["statements"]==outputs[1]["statements"]
    A.write_json(C/"semantic-parity.json",{**A.RIGHTS_JSON,"parity":True,"vaults":outputs})


if __name__=="__main__":
    prepare()
