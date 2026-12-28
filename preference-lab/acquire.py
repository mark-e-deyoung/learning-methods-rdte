"""Acquire finite policies from comparisons. Emits data only."""
import argparse
import json
import time
import urllib.request
from world import POLICIES, block, feedback, stream


def predict(policy, question):
    a, s, b, t = policy
    left = (s*question[a], t*question[b])
    return int(left > (0, 0)) - int(left < (0, 0))


def splits(options, menu):
    return [[sum(predict(p, q) == v for p in options) for v in (-1, 0, 1)]
            for q in menu]


def ask_model(parts):
    prompt = ("<|im_start|>system\nChoose the most informative question. Answer one digit only.<|im_end|>\n"
              "<|im_start|>user\nEach row counts remaining possibilities for 3 outcomes. "
              "Prefer a balanced split. Minimize the sum of squares. Choose a row index from 0 to 3.\n"
              + "\n".join(f"{i}: {p}" for i, p in enumerate(parts))
              + "<|im_end|>\n<|im_start|>assistant\n")
    data = json.dumps(dict(prompt=prompt, n_predict=2, temperature=0, seed=12,
                           grammar='root ::= [0-3]', cache_prompt=True)).encode()
    req = urllib.request.Request("http://127.0.0.1:8080/completion", data,
                                 {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as reply:
        out = json.load(reply)["content"].strip()
    if out not in ("0", "1", "2", "3"):
        raise ValueError("invalid answer")
    return int(out)


def learn(index, arm, menus, observe):
    rng = stream(index, "random-choice")
    options = list(POLICIES)
    trace = []
    start = time.perf_counter_ns()
    for menu in menus if arm != "cold" else []:
        parts = splits(options, menu)
        if arm == "random":
            choice = rng.randrange(4)
        elif arm == "balanced":
            choice = min(range(4), key=lambda k: sum(v*v for v in parts[k]))
        else:
            choice = ask_model(parts)
        query = menu[choice]
        outcome = observe(query)
        options = [p for p in options if predict(p, query) == outcome]
        if not options:
            raise ValueError("contradiction")
        trace.append([choice, outcome, len(options)])
    return dict(block=index, arm=arm, candidates=options, trace=trace,
                calls=len(trace) if arm == "model" else 0,
                ns=time.perf_counter_ns()-start)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("group", choices=["controls", "model0", "model1"])
    group = parser.parse_args().group
    arms = ["cold", "random", "balanced"] if group == "controls" else ["model"]
    ids = range(512) if group == "controls" else range(int(group[-1]), 512, 2)
    with open(group+".jsonl", "x") as out:
        for i in ids:
            policy, menus = block(i)
            for arm in arms:
                r = learn(i, arm, menus, lambda q: feedback(policy, q))
                print(json.dumps(r, separators=(",", ":")), file=out, flush=True)
            if i % 64 < 2:
                print(group, i, flush=True)


if __name__ == "__main__":
    main()
