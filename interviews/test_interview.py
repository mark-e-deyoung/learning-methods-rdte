import json
import unittest
from urllib.error import HTTPError
import interview as lab


def fake(name="test/cohort:free", **prices):
    return {"id":name,"pricing":{"prompt":"0","completion":"0",**prices},"supported_parameters":["reasoning"]}


def reply(name,answers):
    return {"model":name,"usage":{"cost":0},
            "choices":[{"finish_reason":"stop","message":{"content":json.dumps(answers)}}]}


class Controls(unittest.TestCase):
    def test_paid_unknown_and_aliases(self):
        for bad in [fake("name/nonfree"),fake("~alias/unknown:free"),fake(request="0.02"),
                    fake(completion="1"),fake(image=".01"),fake(prompt="unknown"),{},dict(fake(),supported_parameters=[])]:
            self.assertFalse(lab.free(bad))
        self.assertTrue(lab.free(fake()))

    def test_unavailable(self):
        def catalog(endpoint):
            self.assertEqual(endpoint,"models")
            return {"data":[fake()]}
        self.assertEqual(lab.run("1","",catalog)["disposition"],"NOT_RUN_NO_KEY")

    def test_budget_and_rubric(self):
        def get(endpoint,*args):
            if endpoint=="models":
                return {"data":[fake(f"org{i}/toy:free") for i in range(10)]}
            body,_ = args
            self.assertFalse(body["provider"]["allow_fallbacks"])
            self.assertEqual(set(body["provider"]["max_price"].values()),{0})
            for task in lab.TASKS:
                prompt,truth = lab.exam(task,"1")
                if prompt==body["messages"][0]["content"]:
                    return reply(body["model"],truth)
            raise AssertionError()
        report=lab.run("1","test",get,lambda _:None)
        self.assertEqual(report["requests"],4)
        self.assertEqual([x["status"] for x in report["records"]],["SCREEN_PASS"]*4)

    def test_refusal_stops(self):
        def get(endpoint,*args):
            if endpoint=="models":
                return {"data":[fake()]}
            raise HTTPError("",429,"",{"Retry-After":"120"},None)
        r=lab.run("1","test",get)
        self.assertEqual((r["requests"],r["disposition"]),(1,"STOPPED"))

        self.assertEqual(r["records"][0]["retry_after_seconds"],120)

    def test_safe_diagnostics(self):
        name = fake()["id"]
        response = reply(name, [0]*8)
        response["usage"]["completion_tokens"] = 1600
        for reason, label in [("length","length"),("unexpected payload","other")]:
            response["choices"][0]["finish_reason"] = reason
            result = lab.assess(response,name,lab.TASKS[0],[0]*8)
            self.assertEqual(result,dict(status="INCOMPLETE",actual=name,cost=0,
                                         completion_tokens=1600,finish=label))

    def test_grading(self):
        name=fake()["id"]
        task=lab.TASKS[0]
        expected=[1]*lab.N
        def status(r):
            return lab.assess(r,name,task,expected)["status"]
        for invalid in [[True]*lab.N,[5]*lab.N,expected[:-1],"answer"]:
            self.assertEqual(status(reply(name,invalid)),"INVALID_FORMAT")
        self.assertEqual(status(reply(name,[0]*lab.N)),"SCREEN_MISS")
        self.assertEqual(status(reply("other",expected)),"UNVERIFIED_MODEL")
        self.assertEqual(status(dict(reply(name,expected),usage={"cost":1})),"UNVERIFIED_COST")

    def test_independent_answers(self):
        for task in lab.TASKS:
            for n in range(30):
                prompt,truth=lab.exam(task,str(n))
                cases=json.loads(prompt.splitlines()[-1])
                for i,case in enumerate(cases):
                    if task==lab.TASKS[0]:
                        weights=[sum((v-6)**2 for v in x) for x in case]
                        self.assertEqual([j for j,v in enumerate(weights) if v==min(weights)],[truth[i]])
                    else:
                        rules=set(range(6))
                        for a,b,c,y in case:
                            rules &= {j for j,x in enumerate((a,-a,b,-b,c,-c)) if x==y}
                        self.assertEqual(rules,{truth[i]})
