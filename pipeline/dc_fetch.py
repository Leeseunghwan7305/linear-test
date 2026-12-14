import os, sys, re, json, urllib.request
KEY = os.environ["LINEAR_API_KEY"]
k, n = re.match(r"^([A-Z]{2,5})-(\d+)$", sys.argv[1]).groups()
def gql(q, v):
    r = urllib.request.Request("https://api.linear.app/graphql",
        data=json.dumps({"query": q, "variables": v}).encode(),
        headers={"Authorization": KEY, "Content-Type": "application/json"}, method="POST")
    return json.loads(urllib.request.urlopen(r, timeout=25).read())
d = gql("query($k:String!,$n:Float!){issues(filter:{team:{key:{eq:$k}},number:{eq:$n}}){nodes{id title description}}}",
        {"k": k, "n": int(n)})
iss = d["data"]["issues"]["nodes"][0]
open("/tmp/dc_title.txt", "w").write(iss["title"])
open("/tmp/dc_desc.txt", "w").write(iss.get("description") or "")
