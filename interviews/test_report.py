import unittest

import interview
from report import summarize
from test_interview import fake, reply


def sample(seed):
    def get(path, *args):
        if path == "models":
            return {"data": [fake()]}
        body = args[0]
        prompt = body["messages"][0]["content"]
        tasks = dict(interview.exam(t, seed) for t in interview.TASKS)
        return reply(body["model"], tasks[prompt])
    return interview.run(seed, "dummy", get, lambda _: None)


class History(unittest.TestCase):
    def test_duplicates_and_outages(self):
        a, b, c = map(sample, "123")
        self.assertEqual(summarize([a]*3)["tasks"][0]["passed"], 1)
        self.assertEqual(summarize([a,b,c])["tasks"][0]["stage"], "BLIND_TEST_CANDIDATE")
        c["records"][0].update(status="INCOMPLETE")
        c["records"][1].update(status="HTTP_ERROR")
        stages = {r["task"]:r["stage"] for r in summarize([a,b,c])["tasks"]}
        self.assertEqual(stages[interview.TASKS[0]], "REVIEW_MISSES")
        self.assertEqual(stages[interview.TASKS[1]], "COLLECT_MORE")

    def test_drift_and_scoring(self):
        for change in (dict(correct=0), dict(prompt_sha256="changed"), dict(cost=1)):
            a = sample("1")
            a["records"][0].update(change)
            with self.assertRaises(ValueError):
                summarize([a])
