"""Protocol 04: all transition weights share denominator 10000 per step."""
from collections import Counter
import itertools
import json

TOTAL = 10000**12


def run(rule, switch, missing, persistence):
    live = {(None,""):1}
    out = Counter()
    for i in range(1,13):
        nxt = Counter()
        for (prev,tail),w in live.items():
            error = 10 if prev is None else (10*(100-persistence)//100 + prev*persistence)
            for flip,p in enumerate((100-error,error)):
                for skip,q in enumerate((100-missing,missing)):
                    seq = tail if skip else tail + str(flip ^ int(i>=switch))
                    weight = w*p*q
                    if not weight:
                        continue
                    if (rule==2 and seq.endswith("11")) or (rule==4 and len(seq)==4 and seq.count("1")>=3):
                        out[i] += weight*10000**(12-i)
                    else:
                        nxt[flip,seq[-3:]] += weight
        live = nxt
    out[0] = sum(live.values())
    assert sum(out.values())==TOTAL
    return out


def brute(rule,switch,persistence):
    dist = Counter()
    for bits in itertools.product((0,1),repeat=12):
        w = (10 if bits[0] else 90)*100
        for a,b in zip(bits,bits[1:]):
            w *= (100-persistence)*(10 if b else 90) + (100*persistence if a==b else 0)
        obs = [int(x != (i>=switch)) for i,x in enumerate(bits,1)]
        fire = next((i for i in range(rule,13) if sum(obs[i-rule:i])>=min(3,rule)),0)
        dist[fire] += w
    return dist


def timely(d,s):
    return sum(d[i] for i in range(s,s+4))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    assert round(timely(run(4,5,0,0),5)/TOTAL,10)==0.9476343900
    report = {}
    for rule in (2,4):
        cells = []
        false = good = 0
        for miss,per in itertools.product((0,20),(0,50)):
            cases = {s:run(rule,s,miss,per) for s in [13,*range(3,10)]}
            if not miss:
                for s,d in cases.items():
                    assert brute(rule,s,per)==d
            f = TOTAL-cases[13][0]
            g = sum(timely(cases[s],s) for s in range(3,10))
            false += f
            good += g
            cells.append(dict(missing=miss,persistence=per,false=f/TOTAL,timely=g/(7*TOTAL)))
        report[rule] = dict(cells=cells,false=false/(4*TOTAL),timely=good/(28*TOTAL),
                            screen=(false*20<=4*TOTAL and good*10>=9*28*TOTAL) if rule==4 else None)
    print(json.dumps(report,indent=2))
