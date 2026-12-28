"""Protocol 02. Use only stdlib and integer responses before aggregation."""
import csv
import hashlib
from itertools import product
import json
import math
from pathlib import Path
import random
import sys

PROTOCOL = "59ea31f46594c690625431f7f9e35e21938f8db7"
N = 8192
X = list(product((-1,1), repeat=4))
CELLS = list(product((0,1), repeat=4))
VOTES = {x: tuple(s*v for v in x for s in (1,-1)) for x in X}


def best(errors):
    minimum = min(errors)
    return [i for i,v in enumerate(errors) if v == minimum]


def evaluate(rules, truth):
    good = bad = 0
    for x in X:
        votes = {VOTES[x][i] for i in rules}
        if len(votes) == 1:
            answer = votes.pop()
            expected = x[truth//2] * (-1 if truth%2 else 1)
            good += answer == expected
            bad += answer != expected
    return good, bad, len(X)-good-bad


def block(index):
    rng = random.Random(hashlib.sha256(f"{PROTOCOL}/{index}".encode()).digest())
    initial, changed = rng.sample(range(8),2)
    draws = [(rng.sample(X,4),rng.randrange(4),rng.random()) for _ in range(8)]
    for cell in rng.sample(CELLS,len(CELLS)):
        balanced, reset, noise, drift = cell
        errors = [0]*8
        for step,(menu,random_index,u) in enumerate(draws):
            if step == 4 and reset:
                errors = [0]*8
            rules = best(errors)
            def margin(q):
                return abs(sum(VOTES[q][i] for i in rules))
            question = min(menu,key=margin) if balanced else menu[random_index]
            truth = changed if drift and step >= 4 else initial
            sign = VOTES[question][truth] * (-1 if noise and u < 0.1 else 1)
            errors = [e+(v != sign) for e,v in zip(errors,VOTES[question])]
        assert best(errors) == best([e+7 for e in errors])
        counts = evaluate(best(errors), truth)
        assert sum(counts) == 16 and min(counts) >= 0
        if not noise and (not drift or reset):
            assert counts[1] == 0
        yield index,*cell,*counts


def collect(folder):
    totals = {c:[0,0,0] for c in CELLS}
    paired = [0]*N
    seen = set()
    for shard in range(4):
        with (folder/f"{shard}.csv").open() as f:
            for row in csv.reader(f):
                i,a,b,c,d,good,bad,refer = map(int,row)
                cell = a,b,c,d
                assert 0 <= i < N and i%4 == shard and cell in totals and (i,cell) not in seen
                seen.add((i,cell))
                assert min(good,bad,refer) >= 0 and good+bad+refer == 16
                paired[i] += (2*a-1)*(good-bad)
                for k,v in enumerate([good,bad,refer]):
                    totals[cell][k] += v
    assert len(seen) == N*16
    mean = sum(paired)/(N*128)
    lower = mean-math.sqrt(8*math.log(20)/N)
    print(json.dumps(dict(blocks=N,delta=mean,lower95=lower,screen=lower>0.05,
          wrong=sum(v[1] for v in totals.values()),
          fields="balanced reset noise drift -> correct wrong referred",
          counts={"".join(map(str,c)):t for c,t in totals.items()}),indent=2))


if __name__ == "__main__":
    if not __debug__:
        sys.exit("assertions required")
    for truth in range(8):
        assert evaluate([truth],truth) == (16,0,0)
        assert evaluate(range(8),truth) == (0,0,16)
    if sys.argv[1] == "collect":
        collect(Path(sys.argv[2]))
    else:
        shard = int(sys.argv[1])
        assert shard in range(4)
        writer = csv.writer(sys.stdout,lineterminator="\n")
        for i in range(shard,N,4):
            writer.writerows(block(i))
