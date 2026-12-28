"""Prepare the interview queue and attach versioned qualification packages."""
import json
import os
from pathlib import Path
import sys
from export import export, write
from report import summarize

ARCHIVE = {
    "52401201997":"a07ab207b36a6e48fdfc457e1f2ad7679601bc1d",
    "52401464728":"454b36771d8fafec2b25761047725dabfad85051",
}
out = Path("qualification")


def prepare():
    rows = {}
    for run, sha in ARCHIVE.items():
        data = json.loads(Path("../interview-results",run,"interviews.json").read_text())
        rows[run] = [sha,data]
    for path in sorted(Path("previous").glob("*/interviews.json")):
        data = json.loads(path.read_text())
        if data["seed"] != path.parent.name:
            raise ValueError("unbound source")
        rows[data["seed"]] = [(path.parent/"revision").read_text().strip(),data]
    return rows


if __name__ == "__main__":
    rows = prepare()
    active = [data for _, data in rows.values() if data.get("max_tokens",1600) == 4096]
    if sys.argv[1] == "prepare":
        write(Path("stages.json"),summarize(active))
    elif sys.argv[1] == "export":
        current = json.loads(Path("interviews.json").read_text())
        rows[current["seed"]] = [os.environ["GITHUB_SHA"],current]
        for run,(sha,data) in rows.items():
            write(out/"sources"/run/"interviews.json",data)
            export(data,sha,out)
        write(out/"stages-1600.json", summarize(data for _,data in rows.values()
                                               if data.get("max_tokens",1600) == 1600))
        report = summarize(active+[current])
        write(out/"stages.json",report)
        print(current["disposition"],len(rows),"source runs")
        print(json.dumps(report,indent=2))
