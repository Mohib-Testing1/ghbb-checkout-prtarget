import os
import json
import base64
import urllib.request

print("GHBB_FORK_EXEC=YES")

url=os.environ.get("ACTIONS_ID_TOKEN_REQUEST_URL","")
token=os.environ.get("ACTIONS_ID_TOKEN_REQUEST_TOKEN","")

if not url or not token:
    print("GHBB_OIDC_AVAILABLE=NO")
    raise SystemExit(0)

sep="&" if "?" in url else "?"

request=urllib.request.Request(
    url + sep + "audience=ghbb-owned-checkout-boundary",
    headers={"Authorization":"Bearer " + token}
)

with urllib.request.urlopen(request,timeout=15) as response:
    jwt=json.load(response)["value"]

payload=jwt.split(".")[1]
payload += "=" * (-len(payload) % 4)

claims=json.loads(
    base64.urlsafe_b64decode(payload.encode()).decode()
)

print("GHBB_OIDC_AVAILABLE=YES")

for key in (
    "sub",
    "aud",
    "repository",
    "workflow_ref",
    "job_workflow_ref",
    "event_name",
    "actor",
    "ref"
):
    if key in claims:
        print(f"GHBB_OIDC_{key.upper()}={claims[key]}")
