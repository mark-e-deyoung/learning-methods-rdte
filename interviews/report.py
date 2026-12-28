"""Compare trusted version 1 interview receipts. Never enable a route."""
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import sys

from interview import exam, TASKS, N

OUTAGES = {"HTTP_ERROR", "UNAVAILABLE", "UNVERIFIED_MODEL", "UNVERIFIED_COST"}


def summarize(receipts):
    history = defaultdict(dict)
    skipped = set()
    budgets = set()
    for r in receipts:
        budgets.add(r.get("max_tokens",1600))
        if len(budgets) > 1:
            raise ValueError("separate token budgets")
        if r["version"] != 1 or r["requests"] != len(r["records"]):
            raise ValueError("unexpected receipt")
        if not r["records"]:
            skipped.add(r["seed"])
        for row in r["records"]:
            name, task, status = row["requested"], row["task"], row["status"]
            if name not in r["selected"] or not name.endswith(":free") or task not in TASKS:
                raise ValueError("invalid model or task")
            digest = hashlib.sha256(exam(task, r["seed"])[0].encode()).hexdigest()
            if digest != row["prompt_sha256"]:
                raise ValueError("prompt drift")
            if status in {"SCREEN_PASS", "SCREEN_MISS"}:
                score = row["correct"]
                if (type(score) is not int or not 0 <= score <= N or row["total"] != N
                        or row["cost"] != 0 or row["actual"] not in (name, name[:-5])
                        or (score == N) != (status == "SCREEN_PASS")):
                    raise ValueError("inconsistent score")
            elif status not in OUTAGES | {"INVALID_FORMAT", "INCOMPLETE"}:
                raise ValueError("unknown status")
            group = history[name, task]
            if group.setdefault(digest, status) != status:
                raise ValueError("conflicting duplicate")
    report = []
    for (model, task), group in sorted(history.items()):
        passed = list(group.values()).count("SCREEN_PASS")
        unavailable = sum(s in OUTAGES for s in group.values())
        missed = len(group) - passed - unavailable
        stage = ("REVIEW_MISSES" if missed else "BLIND_TEST_CANDIDATE" if passed >= 3
                 else "COLLECT_MORE" if passed else "UNAVAILABLE")
        report.append(dict(model=model, task=task, passed=passed, missed=missed,
                           unavailable=unavailable, stage=stage))
    return dict(no_requests=len(skipped), tasks=report)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Supply one or more interviews.json files")
    print(json.dumps(summarize(json.loads(Path(p).read_text()) for p in sys.argv[1:]), indent=2))
