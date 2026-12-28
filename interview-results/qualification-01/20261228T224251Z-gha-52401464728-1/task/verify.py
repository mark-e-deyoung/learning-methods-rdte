"""Independent final-state verifier for a single fixed eight-case fixture."""
import json
from pathlib import Path
import sys


def solve(prompt):
    cases = json.loads(prompt.splitlines()[-1])
    if len(cases) != 8:
        raise ValueError("case count")
    result = []
    for case in cases:
        if len(case) == 4:
            scores = [sum((v - 6)**2 for v in group) for group in case]
            possible = [i for i, score in enumerate(scores) if score == min(scores)]
        else:
            possible = set(range(6))
            for a, b, c, y in case:
                possible &= {i for i, x in enumerate((a,-a,b,-b,c,-c)) if x == y}
        answer, = possible
        result.append(answer)
    return result


def score(values, key):
    if type(values) != list or len(values) != 8 or any(type(v) != int for v in values):
        return -1
    return sum(a == b for a,b in zip(values, key))


if __name__ == "__main__":
    key = solve(Path(__file__).with_name("fixture").joinpath("prompt.txt").read_text())
    if sys.argv[1:] == ["--self-test"]:
        if score(key,key) != 8 or score(key[::-1] + [1],key) == 8 or score([-1]*8,key) == 8:
            sys.exit(1)
    else:
        try:
            answer = json.loads((Path(sys.argv[1])/"answers.json").read_text())
        except (ValueError, OSError):
            sys.exit(1)
        sys.exit(int(score(answer,key) != 8))
