"""Check the pinned contracts and every packaged verifier before publication."""
import json
from pathlib import Path
import subprocess
import sys
import jsonschema
from export import digest, tree


def load(path):
    return json.loads(path.read_text())


def validate(root, schemas):
    for name, file in [("actor-profile","actor-profile.json"),("task-profile","task/task.json"),
                       ("run-receipt","run-receipt.json")]:
        jsonschema.validate(load(root/file), load(schemas/(name+".schema.json")))
    receipt = load(root/"run-receipt.json")
    evidence = load(root/"evidence.json")
    if (digest(evidence) != receipt["evidence_digest"] or tree(root/"task") != receipt["task"]["package_digest"]
            or digest(load(root/"candidate-metadata.json")) != receipt["candidate"]["configuration_digest"]):
        raise ValueError("digest mismatch")
    cmd = [sys.executable,"-I","-B",str(root/"task/verify.py")]
    subprocess.run(cmd+["--self-test"],check=True)
    if evidence["representation"] == "normalized-integers":
        result = subprocess.run(cmd+[str(root/"candidate")])
        if result.returncode != receipt["observation"]["verifier_exit_code"]:
            raise ValueError("replay mismatch")


if __name__ == "__main__":
    for directory in sorted(Path(sys.argv[1]).glob("*-gha-*")):
        validate(directory,Path(sys.argv[2]))
        print("validated",directory.name)
