"""QA 결과를 Linear 이슈에 반영: 통과→Done, 실패→QA Failed. 코멘트도 남긴다.
사용: LINEAR_API_KEY 환경변수 + 인자(이슈ID, pass|fail, [실행URL])."""
import os, sys, json, re, urllib.request, urllib.error

KEY = os.environ["LINEAR_API_KEY"]
ident, result = sys.argv[1], sys.argv[2]
run_url = sys.argv[3] if len(sys.argv) > 3 else ""
m = re.match(r"^([A-Z]{2,5})-(\d+)$", ident)
if not m:
    print("잘못된 이슈 ID:", ident); sys.exit(1)
key, num = m.group(1), int(m.group(2))
target_state = "Done" if result == "pass" else "QA Failed"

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

r2 = gql("""query($tid:ID!,$name:String!){workflowStates(filter:{team:{id:{eq:$tid}},name:{eq:$name}}){nodes{id}}}""",
         {"tid": issue["team"]["id"], "name": target_state})
states = r2.get("data", {}).get("workflowStates", {}).get("nodes", [])
if not states:
    print(f"'{target_state}' 상태 없음:", r2.get("errors")); sys.exit(1)

gql("""mutation($id:String!,$sid:String!){issueUpdate(id:$id,input:{stateId:$sid}){success}}""",
    {"id": issue["id"], "sid": states[0]["id"]})

icon = "✅" if result == "pass" else "❌"
body = f"{icon} **자동 QA {('통과' if result=='pass' else '실패')}** → `{target_state}`"
if run_url:
    body += f"\n\n[실행 로그]({run_url})"
rc = gql("""mutation($iid:String!,$b:String!){commentCreate(input:{issueId:$iid,body:$b}){success}}""",
         {"iid": issue["id"], "b": body})
ok = rc.get("data", {}).get("commentCreate", {}).get("success")
print(f"{'✓' if ok else '✗'} {ident} → {target_state}, 코멘트={'남김' if ok else '실패'}")
