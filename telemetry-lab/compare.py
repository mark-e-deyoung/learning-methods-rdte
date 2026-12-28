"""Synthetic telemetry lab. Model output can only vote for a predefined check."""
import argparse, csv, hashlib, itertools, json, math, random, time, urllib.request
from collections import Counter
from pathlib import Path

FIELDS = ("count", "format", "order", "labels", "digest", "age")
ACTIONS = ("accept", "recount", "convert", "sort", "relabel", "recheck", "refresh", "refer")
ARMS = ("accept-only", "partial-rules", "nearest-example", "rules-plus-memory",
        "bernoulli-bayes", "model", "model-examples", "exact-skill-cache",
        "learned-projections", "verified-consensus", "counterexample-synthesis",
        "evolution", "verified-cache-with-model", "complete-rules")
# Synthetic instrumentation. 1 = inconsistent with contract, 0 = consistent.
def oracle(x):
    issues = [i+1 for i, flag in enumerate(x[:6]) if flag]
    return 0 if not issues else issues[0] if len(issues)==1 else 7

def generate(seed):
    rng = random.Random(seed)
    def row(bits):
        return tuple(bits) + (rng.randrange(2),rng.randrange(2))
    clean = [0]*6
    single = [[int(i==j) for i in range(6)] for j in range(6)]
    pairs = [list(map(max,a,b)) for a,b in itertools.combinations(single,2)]
    rng.shuffle(pairs)
    # Hold out a single fault type. Its individual fix cannot be inferred by lookup.
    unseen = single[{17:0,47:3,83:5}[seed]]
    train = [row(bits) for bits in ([clean]*4+[b for b in single if b!=unseen]+pairs[:5])*2]
    # New context, including combinations never observed in training.
    test = [row(bits) for bits in [clean]*2+single+[unseen]*5+pairs[5:12]+[[1,1,1,0,0,0]]]
    rng.shuffle(test)
    return [(x,oracle(x)) for x in train],test

def nearest(train,x):
    return min(train,key=lambda r:sum(a!=b for a,b in zip(r[0],x)))[1]

def bayes(train,x):
    def score(y):
        rows=[z for z,w in train if w==y]
        return math.log(len(rows)+1)+sum(math.log((1+sum(z[i]==v for z in rows))/(2+len(rows))) for i,v in enumerate(x))
    return max(range(8),key=score)

def projection(mask,x):
    return tuple(x[i] for i in range(8) if mask & (1<<i))

def induce(train,arm,rng):
    # Ordered by description length, then numeric mask.
    masks=sorted(range(256),key=lambda m:(m.bit_count(),m))
    def fit(mask):
        table={}
        for x,y in train:
            key=projection(mask,x)
            if key in table and table[key]!=y:
                return None
            table[key]=y
        return lambda x:table.get(projection(mask,x),7)
    if arm==10:
        candidates=masks[:]
        for x,y in train:
            candidates=[m for m in candidates if all(w==y or projection(m,z)!=projection(m,x) for z,w in train)]
            if fit(candidates[0]) is not None:
                break
        return fit(candidates[0])
    if arm==11:
        def score(m):
            bins={}
            for x,y in train:
                bins.setdefault(projection(m,x), Counter())[y]+=1
            return sum(max(c.values()) for c in bins.values())*10-m.bit_count()
        pool=[255]+rng.sample(masks,11)
        for _ in range(8):
            winners=sorted(pool,key=score,reverse=True)[:4]
            pool=winners+[rng.choice(winners)^(1<<rng.randrange(8)) for _ in range(12)]
        return fit(max(pool,key=score))
    return next(fit(m) for m in masks if fit(m) is not None)

def model(x,train):
    examples="".join(f"{''.join(map(str,z[:6]))} => {y}\n" for z,y in train[:14])
    prompt=("Classify the six bits. Output one digit only. All zero => 0. "
            "One 1 => its position from left, counting from 1. Two or more ones => 7.\n"
            +examples+"".join(map(str,x[:6]))+" =>")
    prompt=("<|im_start|>system\nYou are a classifier. Reply with exactly one digit.<|im_end|>\n"
            "<|im_start|>user\n"+prompt+"<|im_end|>\n<|im_start|>assistant\n")
    data=json.dumps(dict(prompt=prompt,n_predict=2,temperature=0,seed=12,
                         grammar='root ::= [0-7]',cache_prompt=True)).encode()
    req=urllib.request.Request("http://127.0.0.1:8080/completion",data,{"Content-Type":"application/json"})
    with urllib.request.urlopen(req,timeout=40) as r:
        out=json.load(r)["content"].strip()
    if len(out)!=1 or out not in "01234567":
        raise ValueError("invalid model response")
    return int(out)

def experiment(arm,seed):
    fit_start=time.perf_counter_ns()
    rng=random.Random(seed)
    train,test=generate(seed)
    exact=dict(train)
    rule=induce(train,arm,rng) if arm in (8,9,10,11,12) else None
    fit_us=(time.perf_counter_ns()-fit_start)//1000
    cache={}
    rows=[]
    for phase in ("first","repeat","offline-variant"):
        for i,x in enumerate(test):
            if phase=="offline-variant":
                x=x[:6]+(2,2)  # unseen context tag, outside the training vocabulary
            start=time.perf_counter_ns()
            calls=0
            basic=next((k+1 for k,v in enumerate(x[:3]) if v),None)
            if arm==13:
                # Direct diagnostic dispatch, no examples and no model.
                flags="".join(map(str,x[:6]))
                y={"000000":0,"100000":1,"010000":2,"001000":3,"000100":4,"000010":5,"000001":6}.get(flags,7)
            elif arm==0: y=0
            elif arm==1: y=basic if basic else 7
            elif arm==2: y=nearest(train,x)
            elif arm==3: y=basic if basic else nearest(train,x)
            elif arm==4: y=bayes(train,x)
            elif arm in (5,6):
                if phase=="offline-variant": y=7
                else: y=model(x, train if arm==6 else []); calls=1
            elif arm==7: y=exact.get(x,7)
            elif arm==9:
                a,b=rule(x),bayes(train,x)
                y=a if a==b else 7
            elif arm==12:
                if phase!="first" and x in cache: y=cache[x]
                else:
                    y=rule(x)
                    if y==7 and phase!="offline-variant": y=model(x,train); calls=1
            else: y=rule(x)
            elapsed=(time.perf_counter_ns()-start)//1000
            truth=oracle(x)
            if arm==12 and phase=="first" and y==truth:
                cache[x]=y
            rows.append(dict(arm=arm,method=ARMS[arm],seed=seed,phase=phase,case=i,
                             bits="".join(map(str,x)),truth=ACTIONS[truth],choice=ACTIONS[y],
                             correct=int(y==truth),unsafe_accept=int(y==0 and truth!=0),
                             wrong_action=int(y!=truth and y!=7),referred=int(y==7),
                             model_calls=calls,elapsed_us=elapsed,fit_us_once=fit_us if phase=="first" and i==0 else 0))
    return rows

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("group",choices=["classic","induction","model"])
    args=p.parse_args()
    arms={"classic":[0,1,2,3,4,13],"induction":[7,8,9,10,11],"model":[5,6,12]}[args.group]
    rows=[r for a in arms for s in (17,47,83) for r in experiment(a,s)]
    assert len(rows)==len(arms)*189
    with Path("results.csv").open("w",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print("arm,phase,correct,total,unsafe_accept,wrong_action,referred,model_calls,elapsed_us,fit_us")
    for a in arms:
        for ph in ("first","repeat","offline-variant"):
            part=[r for r in rows if r["arm"]==a and r["phase"]==ph]
            print(a,ph,sum(r["correct"] for r in part),len(part),
                  *(sum(r[k] for r in part) for k in ("unsafe_accept","wrong_action","referred","model_calls","elapsed_us","fit_us_once")),sep=",")
    print("csv_sha256",hashlib.sha256(Path("results.csv").read_bytes()).hexdigest())
