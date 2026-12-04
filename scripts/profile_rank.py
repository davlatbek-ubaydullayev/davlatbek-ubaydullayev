import os,json,urllib.request,datetime,math
from pathlib import Path
q="""query($login:String!,$from:DateTime!,$to:DateTime!){user(login:$login){followers{totalCount} pullRequests{totalCount} issues{totalCount} contributionsCollection(from:$from,to:$to){totalCommitContributions totalPullRequestReviewContributions} repositories(ownerAffiliations:OWNER,first:100,after:null,privacy:PUBLIC){nodes{stargazerCount} pageInfo{hasNextPage endCursor}}}}"""
now=datetime.datetime.now(datetime.timezone.utc)
start=now-datetime.timedelta(days=364)
def call(query,variables):
    req=urllib.request.Request("https://api.github.com/graphql",data=json.dumps({"query":query,"variables":variables}).encode(),headers={"Authorization":"Bearer "+os.environ["GH_TOKEN"],"Content-Type":"application/json"})
    with urllib.request.urlopen(req) as r: data=json.load(r)
    if data.get("errors"): raise RuntimeError("GitHub GraphQL query failed")
    return data["data"]["user"]
u=call(q,{"login":"davlatbek-ubaydullayev","from":start.isoformat(),"to":now.isoformat()})
c=u["contributionsCollection"]; commits=c["totalCommitContributions"]; reviews=c["totalPullRequestReviewContributions"]; prs=u["pullRequests"]["totalCount"]; issues=u["issues"]["totalCount"]; followers=u["followers"]["totalCount"]
repos=u["repositories"]; stars=sum(x["stargazerCount"] for x in repos["nodes"])
while repos["pageInfo"]["hasNextPage"]:
    repos=call("query($cursor:String!){user(login:\"davlatbek-ubaydullayev\"){repositories(ownerAffiliations:OWNER,first:100,after:$cursor,privacy:PUBLIC){nodes{stargazerCount} pageInfo{hasNextPage endCursor}}}}",{"cursor":repos["pageInfo"]["endCursor"]})["repositories"]
    stars+=sum(x["stargazerCount"] for x in repos["nodes"])
e=lambda x:1-2**(-x)
l=lambda x:x/(1+x)
p=100*(1-(2*e(commits/250)+3*e(prs/50)+e(issues/25)+e(reviews/2)+4*l(stars/50)+l(followers/10))/12)
rank=next(v for t,v in zip([1,12.5,25,37.5,50,62.5,75,87.5,100],["S","A+","A","A-","B+","B","B-","C+","C"]) if p<=t)
rows=[("Total Stars",stars),("Commits (last 365 days)",commits),("Total Pull Requests",prs),("Total Issues",issues),("Reviews (last 365 days)",reviews),("Followers",followers)]
labels="".join(f'<text x="24" y="{68+i*25}" fill="#f8d66d" font-size="13">{k}: {v}</text>' for i,(k,v) in enumerate(rows))
svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="480" height="250" viewBox="0 0 480 250"><rect x="1" y="1" width="478" height="248" rx="12" fill="#141321" stroke="#51435c"/><g font-family="Arial,sans-serif"><text x="24" y="35" font-size="19" font-weight="bold" fill="#fe428e">GitHub Rank &amp; Stats</text>{labels}<circle cx="385" cy="124" r="48" fill="none" stroke="#49334c" stroke-width="7"/><circle cx="385" cy="124" r="48" fill="none" stroke="#fe428e" stroke-width="7" stroke-dasharray="{(100-p)*3.0159:.2f} 302" transform="rotate(-90 385 124)"/><text x="385" y="136" text-anchor="middle" font-size="34" font-weight="bold" fill="#f8d66d">{rank}</text><text x="385" y="190" text-anchor="middle" font-size="11" fill="#b8a9c8">Unofficial rank</text><text x="24" y="235" font-size="10" fill="#b8a9c8">Readme Stats formula · available activity · {now.date()}</text></g></svg>'
Path("github-rank.svg").write_text(svg)
