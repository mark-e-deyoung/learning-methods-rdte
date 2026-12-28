"""Recompute the primary statistic and cell contrasts using a paired SQL join."""
import json
from pathlib import Path
import math
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("create table trials(i,a,b,c,d,g,w,r,primary key(i,a,b,c,d))")
for path in sorted(Path("result").glob("*.csv")):
    db.executemany("insert into trials values (?,?,?,?,?,?,?,?)",
                   (tuple(map(int,x.split(","))) for x in path.read_text().splitlines()))
report = json.loads(Path("result/summary.json").read_text())
assert db.execute("select count(*) from trials where g+w+r=16").fetchone()[0] == 8192*16
for a,b,c,d,g,w,r in db.execute("select a,b,c,d,sum(g),sum(w),sum(r) from trials group by a,b,c,d"):
    assert report["counts"][f"{a}{b}{c}{d}"] == [g,w,r]
db.execute("""create view pairs as select i,b,c,d,(x.g-x.w-y.g+y.w)/16.0 as delta
              from trials x join trials y using(i,b,c,d) where x.a=1 and y.a=0""")
n,lo,hi,mean = db.execute("""select count(*),min(n),max(n),avg(effect) from
    (select i,count(*) as n,avg(delta) as effect from pairs group by i)""").fetchone()
assert (n,lo,hi) == (8192,8,8)
bound = mean-math.sqrt(8*math.log(20)/n)
assert (mean,bound,bound>0.05)==(report["delta"],report["lower95"],report["screen"])
print("paired mean, lower bound",mean,bound)
print("noise, drift, reset, balanced minus uniform")
for row in db.execute("select c,d,b,avg(delta) from pairs group by c,d,b"):
    print(*row)
print("drift, reset, incorrect decisions, total")
for row in db.execute("select d,b,sum(w),sum(g+w+r) from trials group by d,b"):
    print(*row)
