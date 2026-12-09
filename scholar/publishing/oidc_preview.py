"""Narrow short-lived OIDC publication API; never log JWTs or accept arbitrary REST routes."""
import os,json,urllib.request,urllib.parse
ENDPOINT="https://mdknugxofamcvjbxyhcy.supabase.co/functions/v1/scholar-preview-ci-v2"
AUDIENCE="urn:uym-scholar:preview-ci:v2"
def enabled():return os.environ.get("SCHOLAR_PUBLISHER_OIDC")=="1"
def call(payload):
    url=os.environ["ACTIONS_ID_TOKEN_REQUEST_URL"]
    url+=("&" if "?" in url else "?")+urllib.parse.urlencode({"audience":AUDIENCE})
    req=urllib.request.Request(url,headers={"Authorization":"Bearer "+os.environ["ACTIONS_ID_TOKEN_REQUEST_TOKEN"]})
    with urllib.request.urlopen(req,timeout=15) as r:token=json.load(r)["value"]
    req=urllib.request.Request(ENDPOINT,data=json.dumps(payload,ensure_ascii=False).encode(),headers={"Authorization":"Bearer "+token,"Content-Type":"application/json"},method="POST")
    with urllib.request.urlopen(req,timeout=40) as r:raw=r.read(4000001)
    if len(raw)>4000000:raise RuntimeError("Oversized publisher response")
    return json.loads(raw)
def state(books):
    result=call({"action":"state","books":books})
    if result.get("state")!="snapshot":raise RuntimeError("Invalid snapshot receipt")
    return result["catalog"],result["releases"]
