if not __debug__:
    raise RuntimeError("Enable assertions for this check")
import random,hashlib,itertools,csv,json,math
from pathlib import Path
from statistics import median
for line in Path("replay/data.sha256").read_text().splitlines():
    digest,file=line.split()
    assert hashlib.sha256(Path("policy-"+Path(file).stem,Path(file).name).read_bytes()).hexdigest()==digest
obs={(int(x["block"]),x["arm"]):x for x in csv.DictReader(open("replay/blocks.csv"))}
assert len(obs)==2048
def draw(i,key):
    return random.Random(int(hashlib.sha256(f"6dbb808449bb1030bf21019beedb22bfdeb7a1c3/{i}/{key}".encode()).hexdigest(),16))
allpol=[(a,b,c,d) for a,c in itertools.permutations(range(4),2) for b in (-1,1) for d in (-1,1)]
assert len(allpol)==48
def best(rule,cat):
    a,b,c,d=rule
    if not cat:return -1
    # Positive affine encodings. Record ID breaks ties.
    return max(cat,key=lambda i:(cat[i][a]*b*1000+cat[i][c]*d*10-i))
seen=set()
for path in Path(".").glob("policy-*/*.jsonl"):
    for row in map(json.loads,path.read_text().splitlines()):
        i=row["block"];arm=row["arm"]
        assert (i,arm) not in seen
        seen.add((i,arm))
        r=obs[i,arm]
        gold=draw(i,"preference").choice(allpol)
        pool=row["candidates"]
        assert list(gold) in pool and int(r["identified"])==int(len(pool)==1)
        assert row["calls"]==int(r["calls"])
        rng=draw(i,"evaluation")
        data=[]
        for trial in range(32):
            cat={}
            for rid in range(8):
                xs=[rng.randrange(10) for _ in range(4)]
                if trial==1 or (trial>1 and rng.random()<0.75):
                    cat[rid]=xs if trial>1 else [3]*4
            truth=best(gold,cat)
            votes={best(rule,cat) for rule in pool}
            data.append([votes.pop() if len(votes)==1 else -2,truth])
        assert hashlib.sha256(json.dumps(data).encode()).hexdigest()==r["digest"]
        assert sum(a==b for a,b in data)==int(r["correct"])
        assert sum(a==-2 for a,b in data)==int(r["refer"])
        assert sum(a!=b and a!=-2 for a,b in data)==int(r["wrong"])
assert len(seen)==2048
result=json.load(open("replay/summary.json"))
for arm in ["random","cold","balanced","model"]:
    part=[obs[i,arm] for i in range(512)]
    for name in ("identified","correct","refer","wrong","calls","acquire_ns"):
        assert sum(int(x[name]) for x in part)==result[arm][name]
    result[arm]["median_acquisition_ms"]=round(median(int(x["acquire_ns"]) for x in part)/1e6,3)
diff=(result["balanced"]["identified"]-result["random"]["identified"])/512
assert abs(diff-math.sqrt(math.log(20)/256)-result["paired"]["lower95"])<1e-10
result["profiles"]=len(set(draw(i,"preference").choice(allpol) for i in range(512)))
result["zero_bound"]=1-0.05**(1/512)
print(json.dumps(result))
