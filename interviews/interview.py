"""Bounded optional interviews. Only generated integer puzzles leave this program."""
import datetime
import hashlib
import json
import os
import random
import re
import time
import urllib.error
import urllib.request
from decimal import Decimal
from pathlib import Path

BASE = "https://openrouter.ai/api/v1/"
TASKS = ("question_selection", "preference_compilation")
N = 8


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def fetch(endpoint, body=None, key=None):
    headers = {"Content-Type": "application/json"}
    if key:
        headers["Authorization"] = "Bearer " + key
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(BASE + endpoint, data, headers)
    with urllib.request.build_opener(NoRedirect()).open(req, timeout=65) as r:
        return json.loads(r.read(8_000_000))


def free(model):
    try:
        price = model["pricing"]
        return bool(re.fullmatch(r"[a-z0-9._-]+/[a-zA-Z0-9._-]+:free",model["id"])
                    and "reasoning" in model["supported_parameters"]
                    and "prompt" in price and "completion" in price
                    and all(Decimal(str(v))==0 for v in price.values()))
    except (TypeError, KeyError, ArithmeticError, ValueError):
        return False


def shortlist(catalog, seed, stages=None):
    stages = stages or {}
    names = sorted({m["id"] for m in catalog if free(m)})
    random.Random(seed).shuffle(names)
    # Revisit a promising model first. Leave the other slot for exploration.
    def priority(name):
        return max((stages.get((name,t),{}).get("passed",0) for t in TASKS
                    if eligible(stages,name,t)), default=-1)
    names = [name for name in names if priority(name) >= 0]
    if names:
        names.insert(0,names.pop(names.index(max(names,key=priority))))
    chosen = []
    for name in names:
        if all(name.split("/")[0]!=s.split("/")[0] for s in chosen):
            chosen.append(name)
        if len(chosen)==2:
            break
    return chosen


def exam(task, seed):
    rng = random.Random(f"lab01/{task}/{seed}")
    cases, answers = [], []
    while len(cases)<N:
        if task == TASKS[0]:
            options = []
            for _ in range(4):
                x,y = sorted(rng.sample(range(1,18),2))
                options.append([x,y-x,18-y])
            costs = [sum(v*v for v in row) for row in options]
            if costs.count(min(costs))!=1:
                continue
            answer = costs.index(min(costs))
            instruction = ("Each case has four three-way partitions. Choose the most balanced "
                           "partition by minimizing the sum of squares. Return its index 0..3.")
        else:
            field = rng.randrange(3)
            direction = rng.choice([-1,1])
            options = []
            for _ in range(6):
                d = [rng.choice([-1,1]) for _ in range(3)]
                options.append(d+[d[field]*direction])
            possible = [2*i+sign for i in range(3) for sign in range(2)
                        if all(row[i]*(1 if sign==0 else -1)==row[3] for row in options)]
            if len(possible)!=1:
                continue
            answer = possible[0]
            instruction = ("Each case has six rows [a,b,c,out]. Choose the one rule that always "
                           "predicts out. Rule IDs: 0=a, 1=-a, 2=b, 3=-b, 4=c, 5=-c.")
        cases.append(options)
        answers.append(answer)
    task_text = instruction+" Return only a JSON array of eight integer answers in case order. No prose.\n"
    return task_text + json.dumps(cases,separators=(",",":")), answers


def request_body(name, prompt):
    return {"model":name, "messages":[{"role":"user","content":prompt}],
            "max_tokens":4096, "reasoning":{"enabled":True,"exclude":True},
            "provider":{"allow_fallbacks":False,"require_parameters":True,
                        "max_price":{"prompt":0,"completion":0,"request":0}}}


def assess(response, name, task, expected):
    actual = response.get("model")
    if actual not in (name, name.removesuffix(":free")):
        return {"status":"UNVERIFIED_MODEL"}
    cost = response.get("usage",{}).get("cost")
    if cost is None or Decimal(str(cost))!=0:
        return {"status":"UNVERIFIED_COST"}
    verified = {"actual":actual, "cost":0}
    tokens = response["usage"].get("completion_tokens")
    if type(tokens) is int and 0 <= tokens <= 1000000:
        verified["completion_tokens"] = tokens
    try:
        choice = response["choices"][0]
        reason = choice.get("finish_reason")
        verified["finish"] = reason if reason in ("stop","length","content_filter","error","tool_calls") else "other"
        if reason != "stop":
            return {**verified, "status":"INCOMPLETE"}
        result = json.loads(choice["message"]["content"])
        limit = 4 if task==TASKS[0] else 6
        if type(result) is not list or len(result)!=N or any(type(x) is not int or not 0<=x<limit for x in result):
            raise ValueError()
    except (ValueError,TypeError,KeyError,IndexError):
        return {**verified, "status":"INVALID_FORMAT"}
    hit = sum(a==b for a,b in zip(result,expected))
    return {"status":"SCREEN_PASS" if hit==N else "SCREEN_MISS","correct":hit,"total":N,"answers":result,
            **verified}


def eligible(stages, model, task):
    stage = stages.get((model,task),{}).get("stage")
    return stage in (None, "COLLECT_MORE", "UNAVAILABLE")


def run(seed, key, get=fetch, wait=time.sleep, stages=None):
    stages = stages or {}
    result = {"seed":seed,"utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
              "version":1,"max_tokens":4096,"requests":0,"records":[],"disposition":"UNAVAILABLE"}
    try:
        selected = shortlist(get("models")["data"],seed,stages)
    except Exception:
        result["disposition"]="CATALOG_UNAVAILABLE"
        return result
    result["selected"]=selected
    if not key:
        result["disposition"]="NOT_RUN_NO_KEY"
        return result
    if not selected:
        return result
    for model in selected:
        for task in TASKS:
            if not eligible(stages,model,task):
                continue
            prompt,expected = exam(task,seed)
            if result["requests"]:
                wait(5)
            row={"requested":model,"task":task,"prompt_sha256":hashlib.sha256(prompt.encode()).hexdigest()}
            result["records"].append(row)
            result["requests"]+=1
            start=time.monotonic()
            try:
                reply=get("chat/completions",request_body(model,prompt),key)
                row.update(assess(reply,model,task,expected))
            except urllib.error.HTTPError as error:
                row.update(status="HTTP_ERROR",code=error.code)
                delay = (error.headers or {}).get("Retry-After","")
                if error.code == 429 and re.fullmatch(r"[0-9]{1,8}", delay):
                    row["retry_after_seconds"] = int(delay)
            except Exception:
                row.update(status="UNAVAILABLE")
            row["ms"]=round(1000*(time.monotonic()-start))
            if row["status"] in ("HTTP_ERROR","UNAVAILABLE","UNVERIFIED_COST","UNVERIFIED_MODEL"):
                result["disposition"]="STOPPED"
                return result
    result["disposition"]="SCREENED"
    return result


if __name__=="__main__":
    seed=os.environ.get("GITHUB_RUN_ID","local")
    previous = Path("stages.json")
    rows = json.loads(previous.read_text())["tasks"] if previous.exists() else []
    stages = {(row["model"],row["task"]):row for row in rows}
    result=run(seed,os.environ.get("OPENROUTER_API_KEY",""),stages=stages)
    body=json.dumps(result,sort_keys=True,indent=2)
    Path("interviews.json").write_text(body+"\n")
    print(body)
