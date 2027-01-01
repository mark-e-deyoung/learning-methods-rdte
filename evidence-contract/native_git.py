"""Synthetic only. Native Git CAS, competing writers, lost-reply recovery."""
import concurrent.futures, json, os, pathlib, platform, subprocess, tempfile
def require(ok, label):
    if not ok: raise RuntimeError(label)
def git(*args, cwd=None, must=True):
    env = {k:v for k,v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_TERMINAL_PROMPT="0")
    result = subprocess.run(["git",*map(str,args)], cwd=cwd, env=env, text=True, capture_output=True, timeout=30)
    if must and result.returncode: raise RuntimeError("git "+str(args[0])+" failed: "+result.stderr)
    return result
def commit(cwd, label):
    (cwd/"record.txt").write_text(label+"\n", encoding="utf-8")
    git("add","record.txt",cwd=cwd)
    git("-c","user.name="+label,"-c","user.email="+label+"@example.invalid","commit","-m",label,cwd=cwd)
    return git("rev-parse","HEAD",cwd=cwd).stdout.strip()
def tip(remote):
    return git("--git-dir",remote,"rev-parse","refs/heads/work").stdout.strip()
def trial(root):
    remote=root/"remote.git"
    git("init","--bare",remote)
    a=root/"a"; b=root/"b"; cold=root/"cold"
    git("clone",remote,a)
    git("switch","-c","work",cwd=a)
    base=commit(a,"base")
    git("push","origin","HEAD:refs/heads/work",cwd=a)
    git("clone","--branch","work",remote,b)
    one=commit(a,"alpha"); two=commit(b,"beta")
    require(one!=two and tip(remote)==base,"initial state")
    def push(wd):
        return git("push","--force-with-lease=refs/heads/work:"+base,"origin","HEAD:refs/heads/work",cwd=wd,must=False).returncode
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        x=pool.submit(push,a); y=pool.submit(push,b)
        status=[x.result(), y.result()]
    require(status.count(0)==1,"one winner")
    winning=tip(remote)
    require(winning==(one if status[0]==0 else two),"winner identity")
    loser=b if status[0]==0 else a
    require(push(loser)!=0 and tip(remote)==winning,"stale refusal")
    # Simulate lost knowledge of the response, recover through independent read.
    git("clone","--branch","work",remote,cold)
    require(git("rev-parse","HEAD",cwd=cold).stdout.strip()==winning,"cold head")
    require((cold/"record.txt").read_text(encoding="utf-8").strip()==("alpha" if status[0]==0 else "beta"),"cold content")
    require(git("rev-list","--count","HEAD",cwd=cold).stdout.strip()=="2","no duplicate commit")
    bundle=root/"record.bundle"
    git("bundle","create",bundle,"work",cwd=cold)
    restored=root/"restored"
    git("clone","--branch","work",bundle,restored)
    require(git("rev-parse","HEAD",cwd=restored).stdout.strip()==winning,"bundle recovered")
    return {"one_winner":True,"stale_refused":True,"recovered_exact":True,"one_effect":True,"bundle_recovered":True}
def main():
    reps=[]
    for i in range(3):
        with tempfile.TemporaryDirectory(prefix="evidence-contract-") as directory:
            p=pathlib.Path(directory)
            reps.append(trial(p))
        require(not p.exists(),"scratch retirement")
    print(json.dumps({"scope":"synthetic-local-git","platform":platform.system(),"machine":platform.machine(),"git":git("--version").stdout.strip(),"repetitions":reps,"scratch_retired":True},sort_keys=True))
if __name__=="__main__": main()
