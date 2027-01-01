"""Public synthetic Linux controller-loss and external cleanup trial."""
import ctypes, json, os, pathlib, platform, shutil, signal, tempfile, time
def require(v, label):
    if not v: raise RuntimeError(label)
def waitpid(pid, timeout=5):
    deadline=time.monotonic()+timeout
    while time.monotonic()<deadline:
        got,status=os.waitpid(pid,os.WNOHANG)
        if got: return os.waitstatus_to_exitcode(status)
        time.sleep(.01)
    raise RuntimeError("wait timeout")
def ppid(pid):
    with open(f"/proc/{pid}/status") as f:
        return int(next(l.split()[1] for l in f if l.startswith("PPid:")))
def kill(fd):
    try: signal.pidfd_send_signal(fd,signal.SIGKILL)
    except ProcessLookupError: pass
def trial(root):
    root.mkdir(); outside=root/"outside"; outside.write_text("unchanged")
    work=root/"workcell";work.mkdir()
    r,w=os.pipe()
    controller=os.fork()
    if controller==0:
        os.close(r)
        child=os.fork()
        if child==0:
            try:
                (work/"partial").write_text("public synthetic")
                os.write(w,str(os.getpid()).encode())
                os.close(w)
                time.sleep(12)
                os._exit(0)
            except BaseException: os._exit(3)
        os.close(w)
        try: os.waitpid(child,0)
        finally: os._exit(0)
    os.close(w)
    cfd=os.pidfd_open(controller);wfd=None;worker=None
    try:
        import select
        require(bool(select.select([r],[],[],5)[0]),"worker signal timeout")
        worker=int(os.read(r,64))
        require(ppid(worker)==controller and (work/"partial").is_file(),"live worker not owned")
        wfd=os.pidfd_open(worker)
        kill(cfd)
        require(waitpid(controller)==-signal.SIGKILL,"controller not reaped")
        require(ppid(worker)==os.getpid(),"subreaper did not adopt worker")
        kill(wfd)
        require(waitpid(worker)==-signal.SIGKILL,"worker not reaped")
        require(not pathlib.Path(f"/proc/{worker}").exists(),"worker process still visible")
        shutil.rmtree(work)
        require(list(root.iterdir())==[outside] and outside.read_text()=="unchanged","residue or collateral")
        return {"controller_loss":True,"adopted":True,"worker_reaped":True,"owned_storage_removed":True,"outside_preserved":True}
    finally:
        os.close(r)
        kill(cfd);os.close(cfd)
        if wfd is not None: kill(wfd);os.close(wfd)
        # Reap any surviving owned descendants; worker is bounded even if signal failed.
        deadline=time.monotonic()+13
        while time.monotonic()<deadline:
            try: got,_=os.waitpid(-1,os.WNOHANG)
            except ChildProcessError: break
            if not got: time.sleep(.05)
        else: raise RuntimeError("descendant retirement unresolved")
def main():
    libc=ctypes.CDLL(None,use_errno=True)
    require(libc.prctl(36,1,0,0,0)==0,"subreaper unsupported")
    results=[]
    for i in range(3):
        with tempfile.TemporaryDirectory(prefix="external-lease-") as directory:
            p=pathlib.Path(directory)
            results.append(trial(p/"fixture"))
        require(not p.exists(),"scratch remains")
    print(json.dumps({"scope":"synthetic-controller-loss","machine":platform.machine(),"results":results,"scratch_retired":True},sort_keys=True))
if __name__=="__main__": main()
