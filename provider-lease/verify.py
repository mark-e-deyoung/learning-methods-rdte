import json, pathlib, os, subprocess
def require(v,label):
    if not v: raise RuntimeError(label)
def git(*args,cwd=None):
    return subprocess.check_output(["git",*args],cwd=cwd,text=True,timeout=60).strip()
def main():
    receipts=[json.loads((pathlib.Path("receipts")/("writer-"+x)/"receipt.json").read_text()) for x in ["alpha","beta"]]
    require({r["writer"] for r in receipts}=={"alpha","beta"},"writers")
    base=os.environ["GITHUB_SHA"]; target="trial/provider-lease-target-20270101"
    require(all(r["base"]==base and r["target"]=="refs/heads/"+target for r in receipts),"scope")
    require(len({r["candidate"] for r in receipts})==2,"distinct candidates")
    winners=[r for r in receipts if r["exit"]==0]; losers=[r for r in receipts if r["exit"]!=0]
    require(len(winners)==1 and len(losers)==1,"one winner")
    w=winners[0]; l=losers[0]
    require(w["observed"]==w["candidate"] and l["observed"]==w["candidate"],"independent writer readback")
    require(l["classification"]=="stale-ref-refused","loser not stale refusal")
    repo="https://github.com/"+os.environ["GITHUB_REPOSITORY"]+".git"
    git("clone","--branch",target,"--single-branch",repo,"cold")
    require(git("rev-parse","HEAD",cwd="cold")==w["candidate"],"cold head")
    require(git("rev-list","--parents","-n","1","HEAD",cwd="cold").split()==[w["candidate"],base],"one parent")
    require(git("diff","--name-status","HEAD^","HEAD",cwd="cold")=="A\tprovider-lease/witness.txt","one witness path")
    require(pathlib.Path("cold/provider-lease/witness.txt").read_text().strip()==w["writer"],"witness content")
    print(json.dumps({"scope":"public-hosted-cas","writers":receipts,"one_winner":True,"one_effect":True,"cold_verified":True},sort_keys=True))
if __name__=="__main__": main()
