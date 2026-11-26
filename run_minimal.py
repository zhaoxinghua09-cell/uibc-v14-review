#!/usr/bin/env python3
"""Run the six-command UIBC v1.4 review suite and write a receipt.

This runner deliberately does not fill in an operator identity. A reviewer who
wants the run counted as independent must set UIBC_REVIEWER, UIBC_AFFILIATION,
and UIBC_INDEPENDENT=1, or edit the generated receipt.

It copies the packet to work/ and runs there, so the committed packet stays
byte-identical to PACKET_MANIFEST.sha256.
"""

from __future__ import annotations

import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PACKET = ROOT / "packet"
MANIFEST = ROOT / "PACKET_MANIFEST.sha256"
PACKET_ZIP_SHA256 = "e797e0c0c872b3544440d317432300c712d228a19f9f7e492b78a581798d4690"

COMMANDS = [
    ("history", [sys.executable, "history_lint.py"], ["11/11 checks passed"]),
    ("checkpoint", [sys.executable, "checkpoint_lint.py"], ["15/15"]),
    ("gate", [sys.executable, "uibc_gate.py", "--selftest"], ["6/6"]),
    ("competitive", [sys.executable, "competitive_lint.py"], ["9/9"]),
    ("regression", [sys.executable, "regression_pack.py"], ["6/6"]),
    ("tsa", [sys.executable, "verify_tsa.py"], ["imprint True", "signature True", "chain True"]),
]

ARTIFACTS = {
    "history": "history_validation.json",
    "checkpoint": "anchor_validation.json",
    "gate": "gate_result.json",
    "competitive": "competitive_validation.json",
    "regression": "regression_pack_result.json",
    "tsa": "external_anchor_submission.json",
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def read_manifest() -> tuple[dict[str, str], list[str]]:
    expected: dict[str, str] = {}
    errors: list[str] = []
    if not MANIFEST.exists():
        return expected, ["PACKET_MANIFEST.sha256 is missing"]
    for line in MANIFEST.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        parts = line.split(None, 1)
        if len(parts) != 2 or len(parts[0]) != 64:
            errors.append(f"bad manifest line: {line[:80]}")
            continue
        expected[parts[1].strip()] = parts[0].lower()
    return expected, errors


def verify_packet() -> dict:
    expected, errors = read_manifest()
    actual: dict[str, str] = {}
    for path in sorted(PACKET.rglob("*")):
        if path.is_file():
            rel = path.relative_to(PACKET).as_posix()
            actual[rel] = sha256_file(path)
    missing = sorted(set(expected) - set(actual))
    extra = sorted(set(actual) - set(expected))
    mismatch = sorted(rel for rel in set(expected) & set(actual) if expected[rel] != actual[rel])
    return {
        "expected_files": len(expected),
        "actual_files": len(actual),
        "missing": missing,
        "extra": extra,
        "mismatch": mismatch,
        "manifest_sha256": sha256_file(MANIFEST) if MANIFEST.exists() else "",
        "errors": errors,
        "ok": not (missing or extra or mismatch or errors),
    }


def run_command(name: str, argv: list[str], cwd: Path) -> dict:
    started = time.perf_counter()
    try:
        proc = subprocess.run(
            argv,
            cwd=str(cwd),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=600,
        )
        stdout, stderr, code = proc.stdout, proc.stderr, proc.returncode
        timed_out = False
    except subprocess.TimeoutExpired as exc:
        stdout = (exc.stdout or "") if isinstance(exc.stdout, str) else ""
        stderr = (exc.stderr or "") + "\nTIMEOUT after 600s"
        code = 124
        timed_out = True
    duration_ms = int((time.perf_counter() - started) * 1000)

    artifact_path = cwd / ARTIFACTS[name]
    artifact = {
        "path": ARTIFACTS[name],
        "exists": artifact_path.exists(),
        "bytes": artifact_path.stat().st_size if artifact_path.exists() else 0,
        "sha256": sha256_file(artifact_path) if artifact_path.exists() else "",
    }

    return {
        "name": name,
        "argv": argv[1:],
        "exit_code": code,
        "duration_ms": duration_ms,
        "timed_out": timed_out,
        "stdout": stdout,
        "stderr": stderr,
        "stdout_bytes": len(stdout.encode("utf-8")),
        "stderr_bytes": len(stderr.encode("utf-8")),
        "artifact": artifact,
    }


def check_regression(stdout: str) -> list[dict]:
    checks: list[dict] = []
    brace = stdout.find("{")
    try:
        doc = json.loads(stdout[brace:]) if brace >= 0 else json.loads(stdout)
    except json.JSONDecodeError:
        return [{"check": "regression JSON parses", "expected": "valid JSON", "pass": False}]
    checks.append({"check": "cases", "expected": 12, "actual": doc.get("cases"), "pass": doc.get("cases") == 12})
    checks.append(
        {
            "check": "selftest",
            "expected": "PASS",
            "actual": doc.get("selftest"),
            "pass": doc.get("selftest") == "PASS",
        }
    )
    checks.append(
        {
            "check": "can_change_current_status",
            "expected": False,
            "actual": doc.get("can_change_current_status"),
            "pass": doc.get("can_change_current_status") is False,
        }
    )
    return checks


def main() -> int:
    integrity = verify_packet()
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    work = ROOT / "work" / f"run_{stamp}"
    work.parent.mkdir(parents=True, exist_ok=True)
    if work.exists():
        shutil.rmtree(work)
    shutil.copytree(PACKET, work)

    results: list[dict] = []
    assertions: list[dict] = []
    for name, argv, needles in COMMANDS:
        result = run_command(name, argv, work)
        results.append(result)
        for needle in needles:
            assertions.append(
                {
                    "command": name,
                    "check": f"stdout contains {needle!r}",
                    "pass": needle in result["stdout"],
                }
            )
        if name == "regression":
            assertions.extend({**c, "command": name} for c in check_regression(result["stdout"]))

    all_exit_zero = all(r["exit_code"] == 0 for r in results)
    all_assertions = all(a["pass"] for a in assertions)
    overall = bool(integrity["ok"] and all_exit_zero and all_assertions)

    git_commit = ""
    git = shutil.which("git")
    if git:
        try:
            git_commit = subprocess.run(
                [git, "rev-parse", "HEAD"],
                cwd=str(ROOT),
                capture_output=True,
                text=True,
                timeout=10,
            ).stdout.strip()
        except Exception:
            git_commit = ""

    independent_env = os.environ.get("UIBC_INDEPENDENT", "").strip().lower()
    independent = True if independent_env in {"1", "true", "yes"} else None

    receipt = {
        "receipt_schema": "uibc-external-minrun-receipt/1",
        "review_id": "UIBC-EXT-20261126-01",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "git_commit": git_commit,
        "packet_snapshot_zip_sha256": PACKET_ZIP_SHA256,
        "packet_manifest_sha256": integrity["manifest_sha256"],
        "packet_integrity": integrity,
        "operator": {
            "name": os.environ.get("UIBC_REVIEWER", ""),
            "affiliation": os.environ.get("UIBC_AFFILIATION", ""),
            "independent_of_author": independent,
            "same_operator": None,
            "note": "The runner leaves identity empty unless the reviewer sets it. A run by the author is portability evidence, not E2.",
        },
        "environment": {
            "platform": platform.platform(),
            "machine": platform.machine(),
            "python": sys.version.split()[0],
            "executable": sys.executable,
        },
        "commands": results,
        "assertions": assertions,
        "overall_pass": overall,
        "claim_boundary": (
            "This receipt records only the six commands this operator ran on this packet. "
            "It does not certify, validate, or endorse UIBC, and it does not cover claims "
            "outside these six commands."
        ),
    }

    out = ROOT / "receipt.json"
    out.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"packet_integrity={integrity['ok']} files={integrity['actual_files']}")
    for result in results:
        print(
            f"{result['name']}: exit={result['exit_code']} ms={result['duration_ms']} "
            f"stdout_bytes={result['stdout_bytes']} artifact={result['artifact']['path']} "
            f"artifact_bytes={result['artifact']['bytes']}"
        )
    failed = [a for a in assertions if not a["pass"]]
    if failed:
        print(f"assertion_failures={len(failed)}")
        for item in failed[:10]:
            print(f"  FAIL {item}")
    print(f"overall_pass={overall}")
    print(f"receipt={out}")
    return 0 if overall else 1


if __name__ == "__main__":
    raise SystemExit(main())
