from pathlib import Path
import tempfile
import unittest

from export import export
from interview import shortlist, TASKS, run
from test_interview import fake
from test_report import sample


class Packages(unittest.TestCase):
    def test_priority_and_pause(self):
        names = [fake(f"org{i}/toy:free") for i in range(5)]
        model = names[2]["id"]
        stages = {(model,TASKS[0]):dict(stage="COLLECT_MORE",passed=2),
                  (model,TASKS[1]):dict(stage="REVIEW_MISSES")}
        self.assertEqual(shortlist(names, "5",stages)[0],model)
        stages[model,TASKS[0]] = dict(stage="BLIND_TEST_CANDIDATE")
        r = run("5","test",lambda _:dict(data=[names[2]]),stages=stages)
        self.assertEqual(r["requests"],0)

    def test_budget_isolation(self):
        from report import summarize
        new = sample("123")
        old = sample("124")
        del old["max_tokens"]
        with self.assertRaises(ValueError):
            summarize([old,new])

    def test_immutable_and_mismatched(self):
        s = sample("123")
        with tempfile.TemporaryDirectory() as d:
            export(s,"a"*40,Path(d))
            self.assertEqual(len(list(Path(d).glob("*/candidate/answers.json"))),2)
            with self.assertRaises(FileExistsError):
                export(s,"a"*40,Path(d))
            s["records"][0]["answers"][0] = -1
            with self.assertRaises(ValueError):
                export(s,"a"*40,Path(d)/"other")
