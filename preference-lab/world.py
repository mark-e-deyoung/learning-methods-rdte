"""Protocol 01 simulation streams. No learner or scoring code."""
import hashlib
import itertools as it
import random

PROTOCOL = "6dbb808449bb1030bf21019beedb22bfdeb7a1c3"
POLICIES = [(i, s, j, t) for i, j in it.permutations(range(4), 2)
            for s, t in it.product((-1, 1), repeat=2)]
QUESTIONS = [d for d in it.product((-1, 0, 1), repeat=4) if d > (0, 0, 0, 0)]
assert len(POLICIES) == 48 and len(QUESTIONS) == 40


def stream(index, purpose):
    material = f"{PROTOCOL}/{index}/{purpose}".encode()
    return random.Random(int.from_bytes(hashlib.sha256(material).digest(), "big"))


def block(index):
    policy = stream(index, "preference").choice(POLICIES)
    questions = stream(index, "menus").sample(QUESTIONS, 20)
    return policy, [questions[i:i+4] for i in range(0, 20, 4)]


def feedback(policy, diff):
    i, s, j, t = policy
    value = diff[i] * s or diff[j] * t
    return (value > 0) - (value < 0)


def catalogues(index):
    rng = stream(index, "evaluation")
    for trial in range(32):
        rows = []
        for rid in range(8):
            flags = tuple(rng.randrange(10) for _ in range(4))
            rows.append((rid, trial == 1 or (trial > 1 and rng.random() < 0.75),
                         (3, 3, 3, 3) if trial == 1 else flags))
        yield rows
