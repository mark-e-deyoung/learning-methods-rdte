"""Protocol 03. Weights have the common denominator 100**12."""
from collections import Counter
import csv
from itertools import product
import sys

TOTAL = 100**12


def trigger(bits, rule):
    if rule == 0:
        return 0
    for end in range(rule,13):
        window = bits[end-rule:end]
        if sum(window) >= min(rule,3):
            return end
    return 0


def exhaustive(noise, drift, rule):
    out = Counter()
    for flips in product((0,1), repeat=12):
        choices = [f ^ (drift and i>=4) for i,f in enumerate(flips)]
        index = trigger(choices,rule)
        if rule == 2 and sum(choices) <= 1:
            assert index == 0
        count = sum(flips)
        out[index] += noise**count * (100-noise)**(12-count)
    return out


def states(noise, drift, rule):
    alive = Counter({"":1})
    out = Counter()
    for i in range(1,13):
        probability_b = 100-noise if drift and i>=5 else noise
        nxt = Counter()
        for suffix,weight in alive.items():
            for bit,p in [("A",100-probability_b),("B",probability_b)]:
                s = suffix+bit
                fire = (rule in (1,2,3) and s.endswith("B"*rule)) or (
                    rule==4 and len(s)==4 and s.count("A")<=1)
                if fire:
                    out[i] += weight*p * 100**(12-i)
                else:
                    nxt[s[-3:]] += weight*p
        alive = nxt
    out[0] = sum(alive.values())
    return out


if __name__ == "__main__":
    if not __debug__:
        sys.exit("assertions required")
    writer = csv.writer(sys.stdout,lineterminator="\n")
    writer.writerow(["noise_percent","rule","stable_false","switch_premature","switch_timely","switch_late","switch_missed","screen"])
    for noise,rule in product((0,5,10,20),range(5)):
        stable,change = [exhaustive(noise,d,rule) for d in (False,True)]
        for d,dist in enumerate((stable,change)):
            assert sum(dist.values())==TOTAL and dist==states(noise,bool(d),rule)
        false = TOTAL-stable[0]
        early,timely,late = [sum(change[i] for i in range(a,a+4)) for a in (1,5,9)]
        assert early+timely+late+change[0]==TOTAL
        verdict = "descriptive"
        if noise==10 and rule==2:
            verdict = "pass" if false*20<=TOTAL and timely*10>=9*TOTAL else "fail"
        writer.writerow([noise,rule,*[f"{v/TOTAL:.10f}" for v in (false,early,timely,late,change[0])],verdict])
