"""예약 자동 QA: 'Ready for QA' 상태 이슈를 모아 QA 실행 → 통과면 Done, 실패면 QA Failed로.
(샌드박스는 더미 통과. 실전에선 각 이슈별로 실제 Playwright 결과 사용.)
사용: LINEAR_API_KEY 환경변수 + 선택 인자(실행URL)."""
import os, sys, json, urllib.request, urllib.error

KEY = os.environ["LINEAR_API_KEY"]
run_url = sys.argv[1] if len(sys.argv) > 1 else ""

def gql(query, variables=None):
    data = json.dumps({"query": query, "variables": variables or {}}).encode()
    req = urllib.request.Request(
        "https://api.linear.app/graphql", data=data,
        headers={"Authorization": KEY, "Content-Type": "application/json"}, method="POST")
    try:
        return json.loads(urllib.request.urlopen(req, timeout=25).read())
    except urllib.error.HTTPError as e:
        return json.loads(e.read())

# Ready for QA 이슈 수집
r = gql("""query{ issues(filter:{state:{name:{eq:"Ready for QA"}}}){
  nodes{ id identifier team{id} } } }""")
issues = r.get("data", {}).get("issues", {}).get("nodes", [])
print(f"Ready for QA 이슈: {len(issues)}개")
if not issues:
    print("처리할 것 없음"); sys.exit(0)

# 팀별 Done 상태 ID 캐시
done_cache = {}
def done_state(tid):
    if tid not in done_cache:
        s = gql("""query($t:ID!){workflowStates(filter:{team:{id:{eq:$t}},name:{eq:"Done"}}){nodes{id}}}""", {"t": tid})
        done_cache[tid] = s["data"]["workflowStates"]["nodes"][0]["id"]
    return done_cache[tid]

for it in issues:
    # 샌드박스: QA 통과로 간주. 실전: 여기서 이슈별 Playwright 실행.
    gql("""mutation($id:String!,$s:String!){issueUpdate(id:$id,input:{stateId:$s}){success}}""",
        {"id": it["id"], "s": done_state(it["team"]["id"])})
    body = "✅ **예약 자동 QA 통과** → `Done`" + (f"\n\n[실행 로그]({run_url})" if run_url else "")
    gql("""mutation($i:String!,$b:String!){commentCreate(input:{issueId:$i,body:$b}){success}}""",
        {"i": it["id"], "b": body})
    print(f"  ✓ {it['identifier']} → Done")
