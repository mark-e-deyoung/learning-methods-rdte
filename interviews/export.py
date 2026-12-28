"""Export Model Spelunker configured-actor v1 evidence. No network access."""
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
import sys

from interview import exam, request_body
from report import summarize
from verify import solve, score


def write(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, sort_keys=True)+"\n", encoding="utf-8", newline="\n")


def digest(obj):
    return "sha256:"+hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",",":")).encode()).hexdigest()


def tree(root):
    h = hashlib.sha256()
    for path in sorted(p for p in root.rglob("*") if p.is_file()):
        h.update(path.relative_to(root).as_posix().encode()+b"\0"+path.read_bytes()+b"\0")
    return "sha256:"+h.hexdigest()


def export(source, sha, out):
    summarize([source])
    seed = source["seed"]
    if not re.fullmatch("[0-9]+",seed) or not re.fullmatch("[a-f0-9]{40}",sha):
        raise ValueError("missing source identity")
    stamp = datetime.fromisoformat(source["utc"]).strftime("%Y%m%dT%H%M%SZ")
    for number, row in enumerate(source["records"], 1):
        run = f"{stamp}-gha-{seed}-{number}"
        root = out/run
        root.mkdir(parents=True, exist_ok=False)
        task = row["task"]
        model = row["requested"]
        prompt, key = exam(task, seed)
        if key != solve(prompt):
            raise ValueError("independent oracle mismatch")
        status = row["status"]
        passed = status == "SCREEN_PASS"
        scored = status in ("SCREEN_PASS","SCREEN_MISS")
        terminal = scored or status == "INVALID_FORMAT"
        if "answers" in row:
            if not scored or score(row["answers"], key) != row["correct"]:
                raise ValueError("independent score mismatch")
            write(root/"candidate"/"answers.json",row["answers"])
        options = request_body(model,prompt)
        options["max_tokens"] = source.get("max_tokens",1600)
        del options["messages"], options["model"]
        substrate = "gha-ubuntu-24.04-openrouter-free"
        actor = dict(schema_version=1, id="free-"+digest([sha,model,options])[7:31],
                     harness=dict(name="integer-interview",version=sha),
                     model=dict(provider="openrouter",id=model,realization="hosted-service"),
                     execution_environment=dict(venue="github-hosted-actions/ubuntu-24.04-x64",
                                                inference_route="openrouter:"+model, substrate_profile=substrate),
                     toolset=[], configuration=options, authority_profile="answer-only")
        write(root/"actor-profile.json",actor)
        candidate = dict(harness=actor["harness"], model=dict(provider="openrouter",id=model,treatment_kind="model"),
                         configuration=options, toolset=[])
        write(root/"candidate-metadata.json",candidate)
        package = root/"task"
        profile = dict(schema_version=1,id=f"{task.replace('_','-')}-v1-{seed}",task_class="reasoning."+task,
                       instruction="Solve prompt.txt and write only the requested JSON array to answers.json.",
                       fixture="fixture",verifier="verify.py",limits=dict(wall_seconds=65),
                       success=dict(kind="deterministic-final-state"),allowed_write_paths=["answers.json"])
        write(package/"task.json",profile)
        (package/"fixture").mkdir()
        (package/"fixture"/"prompt.txt").write_bytes(prompt.encode())
        (package/"verify.py").write_bytes(Path(__file__).with_name("verify.py").read_bytes().replace(b"\r\n",b"\n"))
        evidence = dict(source_commit=sha, source_run=seed, source_digest=digest(source),
                        source_utc=source["utc"],record=row, attempt=number,
                        representation="normalized-integers" if "answers" in row else "summary-only",
                        exit_codes="adapter status, 0 pass, 1 rejection, 2 incomplete, -1 verifier unavailable")
        write(root/"evidence.json",evidence)
        obs = dict(success=passed, failure_class=None if passed else status.lower().replace("_","-"),
                   wall_seconds=row["ms"]/1000, human_interventions=0,
                   candidate_exit_code=0 if terminal else 2, verifier_exit_code=int(not passed) if terminal else -1,
                   termination_class=("semantic-success" if passed else "semantic-failure" if terminal else "execution-error"),
                   tool_calls=0, cost=row.get("cost"))
        if not terminal:
            obs["engine_error_types"]=[status.lower().replace("_","-")]
        if "completion_tokens" in row:
            obs["output_tokens"]=row["completion_tokens"]
        write(root/"run-receipt.json",dict(schema_version=1,run_id=run,
              task=dict(id=profile["id"],task_class=profile["task_class"],source_commit=sha,package_digest=tree(package)),
              candidate=dict(harness=candidate["harness"],model=candidate["model"],
                             configuration_digest=digest(candidate),toolset=[]),
              substrate=dict(profile_id=substrate,profile_commit=sha),
              observation=obs,evidence_digest=digest(evidence)))


if __name__ == "__main__":
    export(json.loads(Path(sys.argv[1]).read_text()),sys.argv[2],Path(sys.argv[3]))
