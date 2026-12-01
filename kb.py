"""Read-only evidence collection and structural checks for Engineering KB."""

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path, PurePosixPath


RULES = {
    "entry": r"@(RequestMapping|GetMapping|PostMapping|PutMapping|PatchMapping|DeleteMapping|KafkaListener|RabbitListener|JmsListener|Scheduled|EventListener|TransactionalEventListener)\b|RouterFunctions\.|implements[[:space:]]+(ApplicationRunner|CommandLineRunner)\b",
    "data": r"@(Entity|Table|Column|Query|Modifying|NamedQuery|NamedNativeQuery)\b|JpaRepository|JdbcTemplate|JdbcClient|EntityManager|<(select|insert|update|delete)[[:space:]]",
    "transaction": r"@(Transactional|TransactionalEventListener|Lock|Version|Async|Retryable)\b|TransactionTemplate|FOR[[:space:]]+UPDATE",
    "error": r"@(ControllerAdvice|RestControllerAdvice|ExceptionHandler)\b|throw[[:space:]]+new[[:space:]]",
    "integration": r"KafkaTemplate|RabbitTemplate|WebClient|RestClient|RestTemplate|@FeignClient\b|publishEvent\(",
    "migration": r"(CREATE|ALTER|DROP)[[:space:]]+(TABLE|INDEX|VIEW|TRIGGER|FUNCTION|PROCEDURE)|<(changeSet|createTable|addColumn|addForeignKeyConstraint)[[:space:]]",
    "test": r"@(Test|ParameterizedTest|RepeatedTest|SpringBootTest|DataJpaTest|WebMvcTest|Testcontainers)\b",
}
SOURCE_SUFFIXES = (".java", ".kt", ".sql", ".xml", ".yaml", ".yml", ".properties")
CLAIM_ID = re.compile(r"C-[A-Z0-9]+(?:-[A-Z0-9]+)*\Z")
CLAIM_MARKER = re.compile(r"<!--\s*claim:\s*(C-[A-Z0-9]+(?:-[A-Z0-9]+)*)\s*-->")


def git(repo, *args, allowed=(0,)):
    result = subprocess.run(
        ["git", "-C", str(repo), *args], capture_output=True, check=False
    )
    if result.returncode not in allowed:
        raise ValueError(result.stderr.decode("utf-8", errors="replace").strip() or "Git failed")
    return result.stdout


def commit(repo, ref):
    return git(repo, "rev-parse", "--verify", "--end-of-options", f"{ref}^{{commit}}").decode().strip()


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def write_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def source_path(value):
    if not isinstance(value, str) or not value or "\\" in value or ":" in value or "\0" in value:
        raise ValueError(f"Invalid repo-relative path: {value!r}")
    path = PurePosixPath(value)
    if path.is_absolute() or ".." in path.parts or path.as_posix() != value:
        raise ValueError(f"Invalid repo-relative path: {value!r}")
    return value


def scan(args):
    sha = commit(args.repo, args.ref)
    configured = read_json(args.scope)
    if not isinstance(configured, dict):
        raise ValueError("Scope must be a JSON object")
    paths = configured.get("paths", [])
    if not isinstance(paths, list) or not paths:
        raise ValueError("Scope must contain a nonempty paths list")
    pathspecs = [f":(top,literal){source_path(path)}" for path in paths]
    listing = git(args.repo, "ls-tree", "-r", "-z", "--name-only", sha, "--", *pathspecs)
    files = [item.decode("utf-8") for item in listing.split(b"\0") if item]
    for path in paths:
        if not any(file == path or file.startswith(path + "/") for file in files):
            raise ValueError(f"Scope path absent at {sha}: {path}")
    pattern = "|".join(f"({rule})" for rule in RULES.values())
    rows = git(args.repo, "-c", "grep.extendedRegexp=true", "grep", "--full-name", "--no-color",
               "-n", "-I", "-z", "-i", "-E", "-e", pattern, sha, "--", *pathspecs, allowed=(0, 1))
    candidates = []
    python_rules = {key: re.compile(rule.replace("[[:space:]]", r"\s"), re.IGNORECASE)
                    for key, rule in RULES.items()}
    for match in re.finditer(rb"([^\x00]+)\x00([0-9]+)\x00([^\n]*)\n", rows):
        path = match[1].decode("utf-8").removeprefix(sha + ":")
        if not path.lower().endswith(SOURCE_SUFFIXES):
            continue
        line = match[3].decode("utf-8", errors="replace")
        kinds = [key for key, rule in python_rules.items() if rule.search(line)]
        if kinds:
            candidates.append({"path": path, "line": int(match[2]), "kinds": kinds})
    write_json(args.out, {"commit": sha, "scope": paths, "files": files, "candidates": candidates})
    print(f"{sha}: {len(files)} paths, {len(candidates)} candidate locations -> {args.out}")


def delta(args):
    base, target = commit(args.repo, args.base), commit(args.repo, args.target)
    raw = git(args.repo, "diff", "--no-ext-diff", "--name-status", "-z", "--find-renames", base, target, "--")
    fields = iter(raw.decode("utf-8").split("\0")[:-1])
    changes = []
    for status in fields:
        change = {"status": status, "path": next(fields)}
        if status.startswith(("R", "C")):
            change["old_path"], change["path"] = change["path"], next(fields)
        changes.append(change)
    write_json(args.out, {"base": base, "target": target, "changes": changes})
    print(f"{len(changes)} changed paths -> {args.out}")


def init_feature(args):
    sha = commit(args.repo, args.ref)
    root = Path(args.feature)
    template = Path(__file__).resolve().parent / "templates" / "dd.md"
    body = template.read_text(encoding="utf-8")
    root.mkdir(parents=True)
    (root / "dd.md").write_text(body, encoding="utf-8")
    write_json(root / "feature.json", {"commit": sha, "claims": []})
    print(f"Draft initialized at {root} for {sha}")


def artifact_path(root, path):
    resolved = (root / source_path(path)).resolve()
    if not resolved.is_relative_to(root):
        raise ValueError(f"Artifact path leaves feature directory: {path}")
    return resolved


def validate_ref(repo, sha, root, evidence, blobs):
    if not isinstance(evidence, dict):
        raise ValueError("Evidence must be an object")
    kind = evidence.get("kind")
    if kind == "source":
        if evidence.get("commit") != sha:
            raise ValueError("Source reference must use the full baseline SHA")
        path = source_path(evidence.get("path"))
        if path not in blobs:
            raw = git(repo, "cat-file", "blob", f"{sha}:{path}")
            if b"\0" in raw:
                raise ValueError(f"Source reference is binary: {path}")
            blobs[path] = len(raw.split(b"\n")) - int(raw.endswith(b"\n") or not raw)
        start, end = evidence.get("start"), evidence.get("end")
        if type(start) is not int or type(end) is not int or not 1 <= start <= end <= blobs[path]:
            raise ValueError(f"Invalid source line range: {path}:{start}-{end}")
    elif kind in ("schema", "test-run", "trace", "ba", "release"):
        file = artifact_path(root, evidence.get("path"))
        with file.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        if digest != evidence.get("sha256"):
            raise ValueError(f"Artifact SHA-256 mismatch: {file.name}")
        if not isinstance(evidence.get("locator"), str) or not evidence["locator"].strip():
            raise ValueError(f"Missing artifact locator: {file.name}")
    else:
        raise ValueError(f"Unsupported evidence kind: {kind!r}")


def gate(args):
    root = Path(args.feature).resolve()
    feature = read_json(root / "feature.json")
    if not isinstance(feature, dict):
        raise ValueError("feature.json must contain a JSON object")
    sha = commit(args.repo, feature["commit"])
    if feature["commit"] != sha:
        raise ValueError("feature.json must pin the full commit SHA")
    doc = root / "dd.md"
    ids = CLAIM_MARKER.findall(doc.read_text(encoding="utf-8-sig"))
    claims = feature.get("claims")
    if not isinstance(claims, list) or not claims or not ids:
        raise ValueError("Declare at least one claim in feature.json and dd.md")
    errors = []
    listed = set()
    blobs = {}
    for claim in claims:
        if not isinstance(claim, dict) or not CLAIM_ID.fullmatch(str(claim.get("id", ""))):
            raise ValueError("Invalid claim record or claim ID")
        claim_id = claim["id"]
        if claim_id in listed:
            errors.append(f"{claim_id}: duplicate claim")
        listed.add(claim_id)
        level = claim.get("level")
        if level not in ("critical", "normal"):
            errors.append(f"{claim_id}: level must be critical or normal")
        state = claim.get("status")
        evidence = claim.get("evidence", [])
        if not isinstance(evidence, list):
            raise ValueError(f"{claim_id}: evidence must be an array")
        if state == "verified":
            if not evidence:
                errors.append(f"{claim_id}: verified claim requires evidence")
        elif state == "unknown":
            reason = claim.get("reason")
            if not isinstance(reason, str) or not reason.strip() or level == "critical":
                errors.append(f"{claim_id}: unknown requires a reason and cannot be critical")
        else:
            errors.append(f"{claim_id}: status must be verified or unknown")
        for item in evidence:
            try:
                validate_ref(args.repo, sha, root, item, blobs)
            except (ValueError, OSError) as error:
                errors.append(f"{claim_id}: {error}")
    if set(ids) != listed or len(ids) != len(set(ids)):
        errors.append("Claim markers in dd.md must match feature.json exactly and appear once")
    if errors:
        raise ValueError("\n".join(errors))
    print(f"PASS: {len(claims)} claim records and evidence references structurally checked at {sha}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name, help_text, action in (
        ("init", "Create a DD draft pinned to a Git commit", init_feature),
        ("scan", "Index candidate locations at a Git commit", scan),
        ("delta", "List paths changed between two commits", delta),
        ("gate", "Validate DD claims and evidence references", gate),
    ):
        command = commands.add_parser(name, help=help_text)
        command.add_argument("--repo", type=Path, required=True)
        command.set_defaults(action=action)
        if name in ("scan", "init"):
            command.add_argument("--ref", required=True)
        if name == "scan":
            command.add_argument("--scope", required=True)
        if name == "delta":
            command.add_argument("--base", required=True)
            command.add_argument("--target", required=True)
        if name in ("gate", "init"):
            command.add_argument("--feature", required=True)
        else:
            command.add_argument("--out", required=True)
    args = parser.parse_args()
    try:
        args.action(args)
    except (OSError, UnicodeError, ValueError, KeyError, TypeError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
