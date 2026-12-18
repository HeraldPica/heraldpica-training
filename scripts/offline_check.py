"""Check model entry points in adjacent repositories without launching jobs."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = ROOT.parent
def _run(command: list[str], cwd: Path, timeout: int = 45) -> dict:
    try:
        result = subprocess.run(
            command, cwd=str(cwd), capture_output=True, text=True, encoding="utf-8",
            errors="replace", timeout=timeout,
        )
        return {
            "command": command,
            "cwd": str(cwd),
            "returncode": result.returncode,
            "stdout_head": (result.stdout or "").strip().splitlines()[:2],
            "stderr_head": (result.stderr or "").strip().splitlines()[:2],
        }
    except (OSError, subprocess.TimeoutExpired) as error:
        return {"command": command, "cwd": str(cwd), "error": f"{type(error).__name__}: {error}"}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", help="Optional JSON path (otherwise stdout only)")
    args = parser.parse_args(argv)
    report: dict = {
        "schemaVersion": "heraldpica-training-offline-check-v1",
        "model_adapters": [],
        "job_submitted": False,
        "network_used": False,
        "all_ok": True,
    }
    adapters = json.loads((ROOT / "configs" / "model-adapters.json").read_text(encoding="utf-8"))
    for adapter in adapters["adapters"]:
        repo = WORKSPACE / adapter["repository"]
        entrypoint = repo / adapter["entrypoint"]
        entry = {
            "id": adapter["id"],
            "repository": adapter["repository"],
            "entrypoint": str(entrypoint),
            "exists": entrypoint.is_file(),
            "scheduler_required": adapter.get("scheduler_required"),
            "adaptation_status": adapter.get("adaptation_status"),
        }
        if adapter["entrypoint"].endswith(".py") and adapter.get("adaptation_status", "").startswith("verified"):
            help_run = _run(
                [sys.executable, "-I", "-B", str(entrypoint), "--help"], repo, timeout=45
            )
            entry["help_check"] = help_run
            entry["help_ok"] = help_run.get("returncode") == 0
            if not entry["help_ok"]:
                report["all_ok"] = False
        if not entry["exists"]:
            report["all_ok"] = False
        report["model_adapters"].append(entry)
    payload = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        output = Path(args.output)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(payload, encoding="utf-8", newline="\n")
    print(json.dumps({
        "all_ok": report["all_ok"],
        "adapters": [
            (row["id"], row["exists"], row.get("help_ok"))
            for row in report["model_adapters"]
        ],
        "job_submitted": False,
        "network_used": False,
    }, ensure_ascii=False))
    return 0 if report["all_ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
