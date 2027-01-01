import json,os,subprocess as sp,tempfile,pathlib,time,platform,secrets
def check(b,msg):
    if not b: raise RuntimeError(msg)
def cmd(*a):
    return sp.check_output(a,text=True,timeout=45).strip()
def docker(*a):return cmd("docker",*a)
def read(obj):return json.loads(docker("inspect",obj))[0]
image=os.environ["IMAGE"]
meta=read(image)
arch={"x86_64":"amd64","aarch64":"arm64"}[platform.machine()]
check(meta["Architecture"]==arch,"native image")
print("native",arch,"image",meta["Id"],"size_bytes",meta["Size"],flush=True)
opts=["--network=none","--read-only","--cap-drop=ALL","--security-opt=no-new-privileges","--pids-limit=32","--memory=48m","--memory-swap=48m","--cpus=0.5","--user",str(os.getuid())+":"+str(os.getgid())]
check(os.getuid()!=0,"nonroot")
with tempfile.TemporaryDirectory() as td:
    base=pathlib.Path(td)
    token=base/"token";token.write_text(secrets.token_hex(16));token.chmod(0o400)
    state=base/"state"
    def fresh():
        global state
        state=pathlib.Path(tempfile.mkdtemp(dir=base));(state/"anchor").write_text("fixture")
    def snapshot():return {p.name:p.read_text() for p in state.iterdir()}
    def start(mode,omit=""):
        args=["create",*opts]
        if omit!="token": args+=["--mount","type=bind,source="+str(token)+",target=/token,readonly"]
        if omit!="state": args+=["--mount","type=bind,source="+str(state)+",target=/state"]
        return docker(*args,image,mode)
    def logs(cid):
        s=docker("logs",cid)
        check(token.read_text() not in s,"token leak")
        return s
    def remove(cid):
        docker("rm","-f",cid)
        check(not docker("ps","-aq","--no-trunc","--filter","id="+cid),"container survived")
    def once(out,code=0,omit=""):
        cid=start("normal",omit)
        try:
            docker("start",cid)
            check(int(docker("wait",cid))==code and logs(cid)==out,"unexpected "+out)
        finally: remove(cid)
    fresh();once("refused-token",42,"token");once("refused-state",42,"state")
    check(snapshot()=={"anchor":"fixture"},"missing mounts mutated")
    once("committed");before=snapshot();once("replay");check(snapshot()==before,"replay mutation")
    print("PASS missing mounts, commit and replay")
    for mode,event in [("claim","claimed"),("effect","applied")]:
        fresh();cid=start(mode)
        try:
            t=time.monotonic();docker("start",cid)
            for i in range(50):
                lines=logs(cid).splitlines()
                if len(lines)>=3:break
                time.sleep(.1)
            check(lines[:3]==[event,"pulse 1","pulse 2"],"worker progress")
            obj=read(cid);h=obj["HostConfig"];pid=obj["State"]["Pid"]
            check(h["ReadonlyRootfs"] and h["NetworkMode"]=="none" and h["Memory"]==48*1024**2 and h["NanoCpus"]==500000000 and h["PidsLimit"]==32,"resource profile")
            status=pathlib.Path("/proc/%d/status"%pid).read_text()
            rss=int(next(l.split()[1] for l in status.splitlines() if l.startswith("VmRSS:")))
            check(rss>0,"resident sample")
            print("sample",mode,"rss_KiB",rss,"start_to_second_pulse_ms",round(1000*(time.monotonic()-t)))
            once("busy",42)
            docker("pause",cid)
            time.sleep(.35);old=logs(cid)
            for i in range(3):
                time.sleep(.3);check(read(cid)["State"]["Paused"] and logs(cid)==old,"stale worker")
            docker("unpause",cid)
            time.sleep(.5);check(logs(cid)!=old,"progress did not resume")
            docker("kill","--signal=KILL",cid);check(docker("wait",cid)=="137","SIGKILL")
        finally:remove(cid)
        prior=snapshot();token.chmod(0o600);token.write_text(secrets.token_hex(16));token.chmod(0o400)
        if mode=="claim":
            once("unknown",42);check(prior==snapshot() and "effect" not in prior,"unknown retried")
        else:
            check(prior=={"anchor":"fixture","claim":"op","effect":"done"},"effect boundary")
            original=(state/"effect").stat()
            once("reconciled");once("replay")
            final=(state/"effect").stat()
            check((original.st_ino,original.st_mtime_ns)==(final.st_ino,final.st_mtime_ns) and snapshot()==dict(prior,receipt="ok"),"effect repeated")
        print("PASS",mode,"loss, independent stale observation, busy exclusion, replacement")
    fresh();(state/"receipt").write_text("ok");before=snapshot();once("unknown",42);check(before==snapshot(),"orphan receipt")
check(not base.exists(),"scratch survived")
print("PASS orphan receipt and exact scratch removal")
