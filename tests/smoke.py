"""Exercise the real CLI with a temporary Git repository and synthetic evidence."""

import hashlib
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[1]


def run(*command, code=0):
    result = subprocess.run(command, capture_output=True, encoding="utf-8", errors="replace", check=False)
    if result.returncode != code:
        raise AssertionError(f"{command[0]} returned {result.returncode} (expected {code})\n{result.stdout}{result.stderr}")
    return (result.stdout + result.stderr).strip()


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")


def smoke(work):
    repo = work / "source repo"
    repo.mkdir()
    source = "src/main/Order Controller.java"
    migration = "src/main/V1__orders.sql"
    (repo / source).parent.mkdir(parents=True)
    (repo / source).write_text('@RestController\nclass Controller {\n  @PostMapping("/orders")\n'
                               '  @Transactional\n  void create() { throw new IllegalStateException(); }\n}\n', encoding="utf-8")
    (repo / migration).write_text("create table ORDERS (id int primary key);\n", encoding="utf-8")
    run("git", "-C", str(repo), "init", "-q")
    git = ("git", "-C", str(repo), "-c", "user.name=KB Smoke", "-c", "user.email=smoke@example.invalid",
           "-c", "commit.gpgsign=false", "-c", "core.hooksPath=.git/no-hooks")
    run(*git, "add", ".")
    run(*git, "commit", "-qm", "baseline")
    sha = run(*git, "rev-parse", "HEAD")
    renamed = "src/main/New Controller.java"
    run(*git, "mv", source, renamed)
    run(*git, "commit", "-qm", "rename")
    (repo / renamed).write_text("uncommitted change\n", encoding="utf-8")

    scope = work / "scope.json"
    write_json(scope, {"paths": ["src/main"]})
    cli = (sys.executable, str(ROOT / "kb.py"))
    scan, delta = work / "scan.json", work / "delta.json"
    feature = work / "feature"
    print(run(*cli, "scan", "--repo", str(repo), "--ref", sha, "--scope", str(scope), "--out", str(scan)))
    candidates = json.loads(scan.read_text(encoding="utf-8"))["candidates"]
    assert {"path": source, "line": 3, "kinds": ["entry"]} in candidates
    assert {"path": migration, "line": 1, "kinds": ["migration"]} in candidates
    print(run(*cli, "delta", "--repo", str(repo), "--base", sha, "--target", "HEAD", "--out", str(delta)))
    assert json.loads(delta.read_text(encoding="utf-8"))["changes"] == [
        {"status": "R100", "path": renamed, "old_path": source}
    ]
    print(run(*cli, "init", "--repo", str(repo), "--ref", sha, "--feature", str(feature)))
    assert "already exists" in run(*cli, "init", "--repo", str(repo), "--ref", sha, "--feature", str(feature), code=1).lower()

    (feature / "dd.md").write_text("# Orders\n\n<!-- claim: C-01 -->\nThe source declares POST /orders.\n"
                                   "\n<!-- claim: C-02 -->\nThe sample schema has ORDERS.\n", encoding="utf-8")
    snapshot = feature / "schema.jsonl"
    snapshot.write_text('{"kind":"table","table":"ORDERS"}\n', encoding="utf-8")
    facts = {"commit": sha, "claims": [
        {"id": "C-01", "level": "critical", "status": "verified", "evidence": [
            {"kind": "source", "commit": sha, "path": source, "start": 3, "end": 3}]},
        {"id": "C-02", "level": "normal", "status": "verified", "evidence": [
            {"kind": "schema", "path": "schema.jsonl", "locator": "table ORDERS",
             "sha256": hashlib.sha256(snapshot.read_bytes()).hexdigest()}]},
    ]}
    manifest = feature / "feature.json"
    write_json(manifest, facts)
    gate = (*cli, "gate", "--repo", str(repo), "--feature", str(feature))
    print(run(*gate))
    facts["claims"][0]["evidence"][0]["end"] = 100
    snapshot.write_text("changed\n", encoding="utf-8")
    write_json(manifest, facts)
    output = run(*gate, code=1)
    assert "Invalid source line range" in output and "Artifact SHA-256 mismatch" in output
    facts["claims"][0] = {"id": "C-01", "level": "critical", "status": "unknown", "reason": "No evidence"}
    facts["claims"].pop()
    write_json(manifest, facts)
    output = run(*gate, code=1)
    assert "cannot be critical" in output and "Claim markers" in output
    print("PASS: negative checks rejected invalid range, changed artifact, critical unknown and missing claim")


if __name__ == "__main__":
    with TemporaryDirectory(prefix="engineering-kb-") as directory:
        smoke(Path(directory))
