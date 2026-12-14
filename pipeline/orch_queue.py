import os, sys, json, urllib.request
KEY = os.environ["LINEAR_API_KEY"]
limit = int(sys.argv[1]) if len(sys.argv) > 1 else 2
r = urllib.request.Request("https://api.linear.app/graphql",
    data=json.dumps({"query": 'query{issues(filter:{state:{name:{eq:"Todo"}}},first:50){nodes{identifier}}}'}).encode(),
    headers={"Authorization": KEY, "Content-Type": "application/json"}, method="POST")
nodes = json.loads(urllib.request.urlopen(r, timeout=25).read())["data"]["issues"]["nodes"]
for it in nodes[:limit]:
    print(it["identifier"])
