#!/usr/bin/env python3
"""Validate the GAIA/NEXUS JSON backlog and its generated CSV projection."""
from __future__ import annotations

import argparse
import csv
import json
import pathlib
import re
import sys
from datetime import date
from urllib.parse import urlparse

ROOT = pathlib.Path(__file__).resolve().parents[1]
JSON_PATH = ROOT / "backlog" / "tasks.json"
CSV_PATH = ROOT / "backlog" / "tasks.csv"
STATUSES = {"PROPOSED", "READY", "CLAIMED", "IN_PROGRESS", "REVIEW", "VERIFIED", "DONE", "BLOCKED", "REJECTED", "REVERTED"}
CSV_FIELDS = ["id", "workstream", "phase", "title", "status", "dependencies", "owner", "human_approval_required", "acceptance_criteria", "evidence"]
TOP_LEVEL_FIELDS = {"project", "version", "generated_on", "host_repo", "source_of_truth", "statuses", "completion_rule", "tasks"}
TASK_FIELDS = {"id", "workstream", "phase", "title", "acceptance_criteria", "status", "dependencies", "human_approval_required", "owner", "evidence", "issue", "pull_request"}
TASK_ID = re.compile(r"^[A-Z]{2,5}-[0-9]{3}$")
WORKSTREAM = re.compile(r"^[A-Z]{2,5}$")


def validate(data: dict) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["backlog root must be an object"]
    unknown = set(data) - TOP_LEVEL_FIELDS
    missing = TOP_LEVEL_FIELDS - set(data)
    if unknown:
        errors.append("unknown top-level fields: " + ", ".join(sorted(unknown)))
    if missing:
        errors.append("missing top-level fields: " + ", ".join(sorted(missing)))
    if data.get("project") != "GAIA / NEXUS":
        errors.append("project must be 'GAIA / NEXUS'")
    if not isinstance(data.get("version"), str) or not data["version"].strip():
        errors.append("version must be a nonempty string")
    if data.get("host_repo") != "machackabook/ideal-enigma":
        errors.append("host_repo must be 'machackabook/ideal-enigma'")
    for field in ("source_of_truth", "completion_rule"):
        if not isinstance(data.get(field), str) or not data[field].strip():
            errors.append(f"{field} must be a nonempty string")
    try:
        date.fromisoformat(data.get("generated_on", ""))
    except (TypeError, ValueError):
        errors.append("generated_on must be an ISO date")
    statuses = data.get("statuses")
    if not isinstance(statuses, list) or len(statuses) != len(set(statuses or [])) or set(statuses or []) != STATUSES:
        errors.append("statuses must contain each supported status exactly once")

    tasks = data.get("tasks")
    if not isinstance(tasks, list) or not tasks:
        return errors + ["tasks must be a nonempty array"]

    by_id: dict[str, dict] = {}
    for index, task in enumerate(tasks):
        if not isinstance(task, dict):
            errors.append(f"tasks[{index}] must be an object")
            continue
        extra = set(task) - TASK_FIELDS
        missing_task = {"id", "workstream", "phase", "title", "acceptance_criteria", "status", "dependencies", "human_approval_required"} - set(task)
        if extra:
            errors.append(f"tasks[{index}] has unknown fields: " + ", ".join(sorted(extra)))
        if missing_task:
            errors.append(f"tasks[{index}] missing fields: " + ", ".join(sorted(missing_task)))
        task_id = task.get("id")
        if not isinstance(task_id, str) or not TASK_ID.fullmatch(task_id):
            errors.append(f"tasks[{index}] id must match WORKSTREAM-NNN")
            continue
        if task_id in by_id:
            errors.append(f"duplicate task id: {task_id}")
        by_id[task_id] = task
        if not isinstance(task.get("workstream"), str) or not WORKSTREAM.fullmatch(task["workstream"]):
            errors.append(f"{task_id}: invalid workstream code")
        if not isinstance(task.get("phase"), str) or not task["phase"].strip():
            errors.append(f"{task_id}: phase must be a nonempty string")
        if task.get("status") not in STATUSES:
            errors.append(f"{task_id}: unsupported status {task.get('status')!r}")
        if not isinstance(task.get("title"), str) or len(task["title"].strip()) < 5:
            errors.append(f"{task_id}: title must contain at least 5 characters")
        if not isinstance(task.get("acceptance_criteria"), str) or len(task["acceptance_criteria"].strip()) < 10:
            errors.append(f"{task_id}: acceptance_criteria must be specific")
        deps = task.get("dependencies")
        if not isinstance(deps, list) or any(not isinstance(dep, str) or not TASK_ID.fullmatch(dep) for dep in deps) or len(deps) != len(set(deps or [])):
            errors.append(f"{task_id}: dependencies must be unique WORKSTREAM-NNN identifiers")
        if type(task.get("human_approval_required")) is not bool:
            errors.append(f"{task_id}: human_approval_required must be boolean")
        owner = task.get("owner")
        if owner is not None and (not isinstance(owner, str) or not owner.strip()):
            errors.append(f"{task_id}: owner must be a nonempty string or null")
        evidence = task.get("evidence", [])
        if not isinstance(evidence, list) or any(not isinstance(item, str) or not item.strip() for item in evidence):
            errors.append(f"{task_id}: evidence must be an array of nonempty strings")
        if task.get("status") in {"VERIFIED", "DONE"} and not evidence:
            errors.append(f"{task_id}: {task.get('status')} requires linked evidence")
        if task.get("status") == "READY" and owner:
            errors.append(f"{task_id}: READY tasks must not already have an owner claim")
        for field in ("issue", "pull_request"):
            value = task.get(field)
            if value is not None and (not isinstance(value, str) or urlparse(value).scheme != "https" or not urlparse(value).netloc):
                errors.append(f"{task_id}: {field} must be an HTTPS URL")

    for task_id, task in by_id.items():
        deps = task.get("dependencies", [])
        if not isinstance(deps, list):
            continue
        for dep in deps:
            if dep == task_id:
                errors.append(f"{task_id}: task cannot depend on itself")
            elif dep not in by_id:
                errors.append(f"{task_id}: unknown dependency {dep}")
            elif task.get("status") == "READY" and by_id[dep].get("status") != "DONE":
                errors.append(f"{task_id}: READY dependency {dep} is not DONE")

    # Three-color DFS detects cycles without mutating the ledger.
    colors: dict[str, int] = {}
    def visit(task_id: str) -> None:
        color = colors.get(task_id, 0)
        if color == 1:
            errors.append(f"dependency cycle includes {task_id}")
            return
        if color == 2:
            return
        colors[task_id] = 1
        for dep in by_id[task_id].get("dependencies", []):
            if dep in by_id:
                visit(dep)
        colors[task_id] = 2
    for task_id in by_id:
        if colors.get(task_id, 0) == 0:
            visit(task_id)
    return errors


def csv_text(tasks: list[dict]) -> str:
    from io import StringIO
    output = StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=CSV_FIELDS, lineterminator="\n")
    writer.writeheader()
    for task in tasks:
        row = {key: task.get(key, "") for key in CSV_FIELDS}
        row["dependencies"] = ";".join(task.get("dependencies", []))
        row["evidence"] = ";".join(task.get("evidence", []))
        row["human_approval_required"] = str(task.get("human_approval_required", False)).lower()
        writer.writerow(row)
    return output.getvalue()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-csv", action="store_true", help="regenerate tasks.csv from the validated JSON source")
    args = parser.parse_args()
    try:
        data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        errors = validate(data)
        if errors:
            for error in errors:
                print("ERROR:", error, file=sys.stderr)
            return 1
        expected = csv_text(data["tasks"])
        if args.write_csv:
            CSV_PATH.write_text(expected, encoding="utf-8", newline="")
            print(f"Wrote {CSV_PATH.relative_to(ROOT)} ({len(data['tasks'])} tasks)")
        elif not CSV_PATH.exists() or CSV_PATH.read_text(encoding="utf-8") != expected:
            print("ERROR: tasks.csv is missing or stale; run python3 gaia-nexus-execution/tools/validate_backlog.py --write-csv", file=sys.stderr)
            return 1
        print(f"Backlog valid: {len(data['tasks'])} tasks; dependency graph acyclic; readiness and evidence gates satisfied.")
        return 0
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: unable to read backlog: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
