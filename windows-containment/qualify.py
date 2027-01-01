"""Original public-safe synthetic Windows containment qualification."""
import ctypes as C
from ctypes import wintypes as W
import json, os, pathlib, shutil, subprocess, sys, tempfile, time

if os.name != "nt":
    raise SystemExit("native Windows required")
K = C.WinDLL("kernel32", use_last_error=True)
SZ = C.c_size_t
class Basic(C.Structure):
    _fields_ = [("PerProcessUserTimeLimit", C.c_int64), ("PerJobUserTimeLimit", C.c_int64),
        ("LimitFlags", W.DWORD), ("MinimumWorkingSetSize", SZ), ("MaximumWorkingSetSize", SZ),
        ("ActiveProcessLimit", W.DWORD), ("Affinity", SZ), ("PriorityClass", W.DWORD), ("SchedulingClass", W.DWORD)]
class IO(C.Structure):
    _fields_ = [(name,C.c_uint64) for name in ("ReadOperationCount","WriteOperationCount","OtherOperationCount",
        "ReadTransferCount","WriteTransferCount","OtherTransferCount")]
class Extended(C.Structure):
    _fields_ = [("BasicLimitInformation", Basic), ("IoInfo", IO), ("ProcessMemoryLimit", SZ),
        ("JobMemoryLimit", SZ), ("PeakProcessMemoryUsed", SZ), ("PeakJobMemoryUsed", SZ)]
class Startup(C.Structure):
    _fields_ = [("cb",W.DWORD),("lpReserved",W.LPWSTR),("lpDesktop",W.LPWSTR),("lpTitle",W.LPWSTR),
        ("dwX",W.DWORD),("dwY",W.DWORD),("dwXSize",W.DWORD),("dwYSize",W.DWORD),
        ("dwXCountChars",W.DWORD),("dwYCountChars",W.DWORD),("dwFillAttribute",W.DWORD),
        ("dwFlags",W.DWORD),("wShowWindow",W.WORD),("cbReserved2",W.WORD),
        ("lpReserved2",C.POINTER(C.c_ubyte)),("hStdInput",W.HANDLE),("hStdOutput",W.HANDLE),("hStdError",W.HANDLE)]
class PI(C.Structure):
    _fields_ = [("hProcess",W.HANDLE),("hThread",W.HANDLE),("dwProcessId",W.DWORD),("dwThreadId",W.DWORD)]
def api(name, restype, *args):
    f=getattr(K,name); f.restype=restype; f.argtypes=args; return f
create_job=api("CreateJobObjectW", W.HANDLE, W.LPVOID,W.LPCWSTR)
set_info=api("SetInformationJobObject",W.BOOL,W.HANDLE,C.c_int,W.LPVOID,W.DWORD)
create_proc=api("CreateProcessW",W.BOOL,W.LPCWSTR,W.LPWSTR,W.LPVOID,W.LPVOID,W.BOOL,W.DWORD,W.LPVOID,W.LPCWSTR,C.POINTER(Startup),C.POINTER(PI))
assign=api("AssignProcessToJobObject",W.BOOL,W.HANDLE,W.HANDLE)
is_in_job=api("IsProcessInJob",W.BOOL,W.HANDLE,W.HANDLE,C.POINTER(W.BOOL))
resume=api("ResumeThread",W.DWORD,W.HANDLE)
terminate=api("TerminateProcess",W.BOOL,W.HANDLE,W.UINT)
wait=api("WaitForSingleObject",W.DWORD,W.HANDLE,W.DWORD)
close=api("CloseHandle",W.BOOL,W.HANDLE)
open_proc=api("OpenProcess",W.HANDLE,W.DWORD,W.BOOL,W.DWORD)
pid_of=api("GetProcessId",W.DWORD,W.HANDLE)
exit_code=api("GetExitCodeProcess",W.BOOL,W.HANDLE,C.POINTER(W.DWORD))
def require(x,label):
    if not x: raise RuntimeError(label)
def win(x):
    if not x: raise C.WinError(C.get_last_error())
    return x
def handle(pid):
    h=win(open_proc(0x00100000|0x1000,False,pid))
    require(pid_of(h)==pid,"opened different process")
    return h
def alive(h): return wait(h,0)==258
def dead(h):
    require(wait(h,15000)==0,"process did not terminate")
    rc=W.DWORD()
    win(exit_code(h,C.byref(rc)))
    require(rc.value!=259,"STILL_ACTIVE")
    return rc.value
def member(p,j):
    yes=W.BOOL(); win(is_in_job(p,j,C.byref(yes))); return bool(yes.value)
def atomic(path,d):
    tmp=path.with_suffix(".tmp"); tmp.write_text(json.dumps(d),encoding="utf-8"); os.replace(tmp,path)
def await_json(path):
    until=time.monotonic()+15
    while time.monotonic()<until:
        if path.exists(): return json.loads(path.read_text(encoding="utf-8"))
        time.sleep(.025)
    raise RuntimeError("no readiness marker")
def cmd(role,root):
    return [sys.executable,*(['-O'] if sys.flags.optimize else []),'-I',str(pathlib.Path(__file__).resolve()),role,str(root)]
def own_job(root):
    j=win(create_job(None,None)); p=PI(); resumed=False; worker=None
    try:
        limits=Extended(); limits.BasicLimitInformation.LimitFlags=0x2000 # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
        win(set_info(j,9,C.byref(limits),C.sizeof(limits)))
        si=Startup(); si.cb=C.sizeof(si)
        line=C.create_unicode_buffer(subprocess.list2cmdline(cmd("controller",root)))
        win(create_proc(sys.executable,line,None,None,False,4|0x08000000,None,None,C.byref(si),C.byref(p)))
        win(assign(j,p.hProcess))
        require(member(p.hProcess,j),"controller not in exact job")
        require(resume(p.hThread)!=0xffffffff,"resume failed"); resumed=True
        d=await_json(root/"worker.json")
        require(d["controller"]==p.dwProcessId,"worker parent mismatch")
        worker=handle(d["worker"])
        require(member(worker,j),"worker not in exact job")
        require(alive(p.hProcess) and alive(worker),"not both active")
        return j,p,worker,d
    except BaseException:
        if not resumed and p.hProcess: terminate(p.hProcess,99)
        close(j)
        if worker: wait(worker,15000); close(worker)
        if p.hProcess: wait(p.hProcess,15000); close(p.hProcess)
        if p.hThread: close(p.hThread)
        raise
def controller(root):
    subprocess.Popen(cmd("worker",root))
    while True: time.sleep(1)
def worker(root):
    (root/"payload.txt").write_text("synthetic disposable state",encoding="utf-8")
    atomic(root/"worker.json",{"controller":os.getppid(),"worker":os.getpid()})
    while True: time.sleep(1)
def holding_supervisor(root):
    j,p,w,d=own_job(root)
    try:
        atomic(root/"supervisor.json",dict(d,supervisor=os.getpid(),members_verified=True))
        while True: time.sleep(1)
    finally:
        close(j); dead(w); dead(p.hProcess); close(w); close(p.hProcess); close(p.hThread)
def local_case(root,loss):
    j,p,w,d=own_job(root)
    try:
        if loss:
            win(terminate(p.hProcess,73)); require(dead(p.hProcess)==73,"controller exit")
            require(alive(w) and member(w,j),"worker not alive/contained after controller loss")
        win(close(j)); j=None
        worker_rc=dead(w); controller_rc=dead(p.hProcess)
        return dict(d,closed_job=True,worker_exit=worker_rc,controller_exit=controller_rc)
    finally:
        if j: close(j)
        dead(w); dead(p.hProcess); close(w); close(p.hProcess); close(p.hThread)
def outer_case(root):
    sp=subprocess.Popen(cmd("holder",root))
    cp=wp=None
    try:
        d=await_json(root/"supervisor.json")
        require(d["supervisor"]==sp.pid and d["members_verified"] is True,"supervisor evidence")
        cp=handle(d["controller"]); wp=handle(d["worker"])
        require(alive(cp) and alive(wp),"not active before supervisor loss")
        sp.kill(); sp.wait(timeout=15)
        return dict(d,supervisor_exit=sp.returncode,worker_exit=dead(wp),controller_exit=dead(cp))
    finally:
        if sp.poll() is None: sp.kill(); sp.wait(timeout=15)
        if cp: dead(cp); close(cp)
        if wp: dead(wp); close(wp)
def qualify():
    with tempfile.TemporaryDirectory(prefix="native-job-fixture-") as base:
        base=pathlib.Path(base); outside=base/"outside.txt"; outside.write_text("outside sentinel",encoding="utf-8")
        for label in ("controlled-close","controller-loss","supervisor-loss"):
            root=base/label; root.mkdir()
            d=outer_case(root) if label=="supervisor-loss" else local_case(root,label=="controller-loss")
            require((root/"payload.txt").read_text(encoding="utf-8")=="synthetic disposable state","missing positive payload control")
            shutil.rmtree(root); require(not root.exists(),"owned root survived")
            require(outside.read_text(encoding="utf-8")=="outside sentinel","outside touched")
            print(json.dumps(dict(d,case=label,owned_removed=True,outside_intact=True,optimize=sys.flags.optimize),sort_keys=True),flush=True)
    require(not base.exists(),"outer temporary root survived")
    print("RESULT 3/3 Windows Job Object containment/cleanup cases PASS; outer root removed",flush=True)
if __name__=="__main__":
    if len(sys.argv)==3:
        {"controller":controller,"worker":worker,"holder":holding_supervisor}[sys.argv[1]](pathlib.Path(sys.argv[2]))
    else: qualify()
