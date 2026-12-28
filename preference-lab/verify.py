"""Disconnected qualification. Only serialized candidates cross the job boundary."""
import csv
import hashlib
import itertools
import json
import math
from pathlib import Path
from world import POLICIES, block, catalogues, feedback, stream

ARMS = ("cold", "random", "balanced", "model")


def preference(policy, diff):
    # Independent comparison using a single score with dominance for binary differences.
    a, s, b, t = policy
    value = 2*s*diff[a] + t*diff[b]
    return (value > 0) - (value < 0)


def expected(policy, rows):
    # Independent reference, stable sorts from lowest to highest priority.
    a, s, b, t = policy
    valid = sorted(r for r in rows if r[1])
    if not valid:
        return -1
    valid.sort(key=lambda r:r[2][b], reverse=t==1)
    valid.sort(key=lambda r:r[2][a], reverse=s==1)
    return valid[0][0]


def act(options, rows):
    valid = [r for r in rows if r[1]]
    if not valid:
        return -1
    choice = None
    for a, s, b, t in options:
        winner = max(valid, key=lambda r:(s*r[2][a], t*r[2][b], -r[0]))[0]
        if choice is not None and choice != winner:
            return -2
        choice = winner
    return choice


def controls():
    binary = list(itertools.product(range(2), repeat=4))
    for p in POLICIES:
        for x,y in itertools.product(binary, repeat=2):
            rows = [(0,True,x),(1,True,y)]
            d = tuple(a-b for a,b in zip(x,y))
            assert preference(p,d) == feedback(p,d)
            assert act([p],rows) == expected(p,rows)
    assert act(POLICIES, [(0,False,(0,)*4)]) == -1
    assert act(POLICIES, [(0,True,(0,)*4),(1,True,(1,)*4)]) == -2
    for bad in ([], [[0,1,0,1]], [[0,0,1,1]], [[4,1,2,1]]):
        try:
            validate(bad)
        except AssertionError:
            continue
        raise AssertionError("invalid policy accepted")
    p = (0,1,1,1)
    rows = [(0,True,(0,)*4),(1,True,(1,)*4)]
    assert classify(0, expected(p,rows)) == "wrong"


def validate(raw):
    assert isinstance(raw,list) and 1 <= len(raw) <= 48
    assert all(type(v) is int for row in raw for v in row)
    opts = [tuple(row) for row in raw]
    assert len(set(opts)) == len(opts) and set(opts) <= set(POLICIES)
    return opts


def classify(answer, gold):
    return "correct" if answer==gold else "refer" if answer==-2 else "wrong"


def score(record):
    index, arm = record["block"], record["arm"]
    gold, menus = block(index)
    candidates = validate(record["candidates"])
    assert len(record["trace"]) == (0 if arm=="cold" else 5)
    assert record["calls"] == (5 if arm=="model" else 0)
    remaining = list(POLICIES)
    strict = None
    rng = stream(index, "random-choice")
    for menu, step in zip(menus,record["trace"]):
        k, observed, count = step
        assert type(k) is int and 0 <= k < 4
        if arm=="random":
            assert k == rng.randrange(4)
        if arm=="balanced":
            losses = []
            for q in menu:
                votes = [preference(p,q) for p in remaining]
                losses.append(sum(votes.count(v)**2 for v in (-1,0,1)))
            assert k == losses.index(min(losses))
        assert observed == preference(gold,menu[k])
        if observed:
            strict = (menu[k], observed)
        remaining = [p for p in remaining if preference(p,menu[k])==observed]
        assert count == len(remaining)
    assert remaining == candidates and gold in candidates
    identified = int(len(candidates)==1)
    if identified:
        assert strict is not None
        q, old = strict
        assert not [p for p in candidates if preference(p,q)==-old]
    stats = dict(correct=0, refer=0, wrong=0)
    decisions = []
    for rows in catalogues(index):
        truth = expected(gold, rows)
        answer = act(candidates,rows)
        stats[classify(answer,truth)] += 1
        decisions.append([answer,truth])
        encoded = [(rid,ok,tuple((i+2)*v+13 for i,v in enumerate(xs))) for rid,ok,xs in rows]
        for variants in (rows[::-1],encoded):
            assert answer==act(candidates,variants) and truth==expected(gold,variants)
    digest = hashlib.sha256(json.dumps(decisions).encode()).hexdigest()
    return dict(block=index,arm=arm,identified=identified,remaining=len(candidates),
                calls=record["calls"],acquire_ns=record["ns"],digest=digest,**stats)


def main():
    assert __debug__ and not Path("acquire.py").exists()
    controls()
    scored = {}
    files = sorted(Path("/evidence").glob("*.jsonl"))
    assert [f.name for f in files] == ["controls.jsonl","model0.jsonl","model1.jsonl"]
    for path in files:
        for line in path.read_text().splitlines():
            item = json.loads(line)
            i, a = item["block"], item["arm"]
            assert type(i) is int and i in range(512) and a in ARMS and (i,a) not in scored
            assert path.stem == ("model"+str(i%2) if a=="model" else "controls")
            scored[i,a] = score(item)
    assert len(scored)==2048
    ordered = [scored[k] for k in sorted(scored)]
    with open("/result/blocks.csv","x",newline="") as out:
        w = csv.DictWriter(out, fieldnames=ordered[0])
        w.writeheader()
        w.writerows(ordered)
    report = {}
    for a in ARMS:
        group = [scored[i,a] for i in range(512)]
        report[a] = {k:sum(r[k] for r in group) for k in
                     ("identified","correct","refer","wrong","calls","acquire_ns")}
        report[a]["blocks_with_error"] = sum(bool(r["wrong"]) for r in group)
    d = [(scored[i,"balanced"]["identified"]-scored[i,"random"]["identified"]) for i in range(512)]
    delta = sum(d)/512
    lower = delta-math.sqrt(2*math.log(20)/512)
    report["paired"] = dict(delta=delta,lower95=lower,wins=d.count(1),losses=d.count(-1),
                            ties=d.count(0),screen_pass=lower>0.10 and report["balanced"]["wrong"]==0)
    report["controls"] = dict(binary_pairs=48*256,blocks=512,catalogues_per_arm=16384)
    body = json.dumps(report,indent=2,sort_keys=True)
    Path("/result/summary.json").write_text(body+"\n")
    print(body)
    assert all(report[a]["wrong"]==0 for a in ARMS)


if __name__ == "__main__":
    main()
