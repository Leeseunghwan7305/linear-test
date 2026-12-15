"""PR 테스트 결과를 Linear 이슈에 기록. 통과=코멘트만(머지 가능), 실패=코멘트+QA Failed.
사용: LINEAR_API_KEY=... linear_pr_qa.py SEU-9 pass|fail [run_url]"""
import os, sys, re, json, urllib.request, urllib.error
KEY = os.environ["LINEAR_API_KEY"]
ident, result = sys.argv[1], sys.argv[2]
run_url = sys.argv[3] if len(sys.argv) > 3 else ""
k, n = re.match(r"^([A-Z]{2,5})-(\d+)$", ident).groups()
def gql(q, v=None):
    r = urllib.request.Request("https://api.linear.app/graphql",
        data=json.dumps({"query": q, "variables": v or {}}).encode(),
        headers={"Authorization": KEY, "Content-Type": "application/json"}, method="POST")
    try: return json.loads(urllib.request.urlopen(r, timeout=25).read())
    except urllib.error.HTTPError as e: return json.loads(e.read())
nodes = gql("query($k:String!,$n:Float!){issues(filter:{team:{key:{eq:$k}},number:{eq:$n}}){nodes{id team{id}}}}",
            {"k": k, "n": int(n)})["data"]["issues"]["nodes"]
if not nodes:
    print("이슈 못 찾음:", ident); sys.exit(0)
iss = nodes[0]
passed = (result == "pass")
icon = "✅" if passed else "❌"
body = f"{icon} **PR 테스트 {'통과' if passed else '실패'}**"
if passed: body += " · 머지 가능"
if run_url: body += f"\n\n[테스트 로그]({run_url})"
gql("mutation($i:String!,$b:String!){commentCreate(input:{issueId:$i,body:$b}){success}}", {"i": iss["id"], "b": body})
if not passed:
    sid = gql('query($t:ID!){workflowStates(filter:{team:{id:{eq:$t}},name:{eq:"QA Failed"}}){nodes{id}}}',
              {"t": iss["team"]["id"]})["data"]["workflowStates"]["nodes"][0]["id"]
    gql("mutation($id:String!,$s:String!){issueUpdate(id:$id,input:{stateId:$s}){success}}", {"id": iss["id"], "s": sid})
print(f"{ident}: {'통과' if passed else '실패→QA Failed'} 기록")
