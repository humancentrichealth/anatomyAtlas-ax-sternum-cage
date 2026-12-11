# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Freeze the audited canonical anatomy package and flat artifact receipts."""
import json
import os
from pathlib import Path
import complete as p

m=p.m
A=p.A
C=p.C


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def pointer(path):
    value=A.pin(path)
    if os.name=="nt" and len(value["path"])>=248 and not value["path"].startswith("\\\\?\\"):
        value["path"]="\\\\?\\"+os.path.normpath(value["path"])
    return value


def freeze():
    g=read(C/"geometry-qualification.json")
    assert read(C/"semantic-parity.json")["parity"]
    status=read(C/"model-validation.json")["response"]["result"]
    model=status.get("structuredContent") or json.loads(status["content"][0]["text"])
    assert model["status"]=="pass"
    assert read(C/"verify-native.json")["overall_technical_status"]=="pass"
    assert A.sha(p.PRIMARY)==A.sha(p.STRICT)
    assert g["topology"]["triangles"]>=5500 and not g["properCrossings"]["properCrossings"]
    assert not g["jointSignedConnectivity"]["touchesExterior"]
    assert g["openTarget"]["failedLumenGate"]["actual"]==0
    files={"leaf":pointer(p.LEAF),"field":pointer(p.FIELD),"bundle":pointer(p.PRIMARY),
           "structureVault":pointer(C/(m.SLUG+".q42")),"elementVault":pointer(C/"element.q42")}
    views={j:pointer(p.PREVIEW/(name+"-view-assumed.png"))
           for j,name in (("front","front"),("side","side"),("threeQuarter","three-quarter"))}
    evidence=[pointer(C/k) for k in ("geometry-qualification.json","model-validation.json","parameter-ledger.json",
              "semantic-parity.json","source-register.json","hmc-member-evidence.json","verify-native.json",
              "preview/review-receipt.json","native-view-observations.json")]
    row={"job":m.JOB,"assetId":m.ASSET,"producer":m.PRODUCER,"scope":p.SCOPE,"openScope":p.OPEN,
         "mode":"repaired","packageRoot":str(m.HERE),"files":files,"threeViews":views,"strictHmc":pointer(p.STRICT),
         "reviewEvidence":evidence}
    path=m.HERE/"selection.json"
    A.write_json(path,{**A.RIGHTS_JSON,"licenseUrl":A.LICENSE_IRI,"schema":"qualia.anatomy.wave73.selection/v1","rows":[row]})
    records={x["path"]:x for x in (*files.values(),*views.values(),*evidence,pointer(path),row["strictHmc"])}
    more=[Path(__file__),m.HERE/"author.py",m.HERE/"semantics.py",m.HERE/"complete.py",C/"source.vibe",C/"repack.vibe"]
    for root in (p.X,C/"supplementary-retrosternal",C/"supplementary-joint"):
        more.extend(file for file in root.rglob("*") if file.is_file())
    for item in more:
        item=pointer(item)
        records.setdefault(item["path"],item)
    ignored=m.HERE/"native-a/field-retrosternal/source.vibe"
    issue={"candidate":pointer(ignored),"reason":"Rejected artificial landmark sleeve; adopted real open posterior sternal space."}
    records[issue["candidate"]["path"]]=issue["candidate"]
    doc={**A.RIGHTS_JSON,"licenseUrl":A.LICENSE_IRI,"schema":"qualia.anatomy.producer-handoff/v1","job":m.JOB,
         "assetId":m.ASSET,"producer":m.PRODUCER,"candidateRun":"canonical","geometryAttempt":m.RUN.name,
         "hmc":str(p.PRIMARY),"candidateMember":"outputs/"+p.LEAF.name,"fieldMember":"outputs/"+p.FIELD.name,
         "meshTriangleCount":g["topology"]["triangles"],"reopenMatch":True,"sections":g["sections"],
         "scope":p.SCOPE,"openScope":p.OPEN,"openTargetEvidence":g["openTarget"],"rejectedPreliminarySpace":issue,
         "artifacts":list(records.values())}
    result=A.write_json(m.HERE/"producer-handoff.json",doc)
    assert result["bytes"]>=2000
    print({"selection":pointer(path),"handoff":result,"bundle":files["bundle"]},flush=True)


if __name__=="__main__":
    freeze()
