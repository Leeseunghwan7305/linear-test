"""커밋에 참조된 Linear 이슈(예: SEU-123)를 'Ready for QA' 상태로 옮긴다.
사용: LINEAR_API_KEY 환경변수 + 인자로 이슈 식별자."""
import os, sys, json, re, urllib.request, urllib.error

KEY = os.environ["LINEAR_API_KEY"]
ident = sys.argv[1]
m = re.match(r"^([A-Z]{2,5})-(\d+)$", ident)
if not m:
    print("잘못된 이슈 ID:", ident); sys.exit(1)
key, num = m.group(1), int(m.group(2))

def gql(query, variables=None):
    data = json.dumps({"query": query, "variables": variables or {}}).encode()
    req = urllib.request.Request(
        "https://api.linear.app/graphql", data=data,
        headers={"Authorization": KEY, "Content-Type": "application/json"}, method="POST")
    try:
        return json.loads(urllib.request.urlopen(req, timeout=25).read())
    except urllib.error.HTTPError as e:
        return json.loads(e.read())

r = gql("""query($key:String!,$num:Float!){
  issues(filter:{team:{key:{eq:$key}},number:{eq:$num}}){nodes{id identifier team{id}}}}""",
        {"key": key, "num": num})
nodes = r.get("data", {}).get("issues", {}).get("nodes", [])
if not nodes:
    print("이슈 못 찾음:", ident, r.get("errors")); sys.exit(1)
issue = nodes[0]

r2 = gql("""query($tid:ID!){workflowStates(filter:{team:{id:{eq:$tid}},name:{eq:"Ready for QA"}}){nodes{id}}}""",
         {"tid": issue["team"]["id"]})
states = r2.get("data", {}).get("workflowStates", {}).get("nodes", [])
if not states:
    print("Ready for QA 상태 없음:", r2.get("errors")); sys.exit(1)

r3 = gql("""mutation($id:String!,$sid:String!){issueUpdate(id:$id,input:{stateId:$sid}){success issue{identifier state{name}}}}""",
         {"id": issue["id"], "sid": states[0]["id"]})
upd = r3.get("data", {}).get("issueUpdate", {})
if upd.get("success"):
    print(f"✓ {upd['issue']['identifier']} → {upd['issue']['state']['name']}")
else:
    print("실패:", r3.get("errors")); sys.exit(1)
