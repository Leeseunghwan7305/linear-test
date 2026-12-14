import os, sys, re, json, urllib.request
KEY = os.environ["LINEAR_API_KEY"]
ident, state = sys.argv[1], sys.argv[2]
k, n = re.match(r"^([A-Z]{2,5})-(\d+)$", ident).groups()
def gql(q, v):
    r = urllib.request.Request("https://api.linear.app/graphql",
        data=json.dumps({"query": q, "variables": v}).encode(),
        headers={"Authorization": KEY, "Content-Type": "application/json"}, method="POST")
    return json.loads(urllib.request.urlopen(r, timeout=25).read())
iss = gql("query($k:String!,$n:Float!){issues(filter:{team:{key:{eq:$k}},number:{eq:$n}}){nodes{id team{id}}}}",
          {"k": k, "n": int(n)})["data"]["issues"]["nodes"][0]
sid = gql("query($t:ID!,$s:String!){workflowStates(filter:{team:{id:{eq:$t}},name:{eq:$s}}){nodes{id}}}",
          {"t": iss["team"]["id"], "s": state})["data"]["workflowStates"]["nodes"][0]["id"]
gql("mutation($id:String!,$s:String!){issueUpdate(id:$id,input:{stateId:$s}){success}}",
    {"id": iss["id"], "s": sid})
print(f"  {ident} -> {state}")
