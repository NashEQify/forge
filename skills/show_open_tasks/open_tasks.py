#!/usr/bin/env python3
"""Print a project's open tasks in the order of its plan, one tab-separated row each. Read-only.

Run it in the project's root. Columns: place, ID, title, status, open tasks it waits for, text for a description.
Used by skills/show_open_tasks/SKILL.md, which turns the rows into the table the user sees.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ENGINE = Path(__file__).resolve().parents[2] / "scripts/plan_engine.py"
TASKS = Path("docs/tasks")
CLOSED = {"done", "superseded", "wontfix", "absorbed"}  # framework/task-schema.yaml, terminal_status
ALIAS = {"mid": "medium", "med": "medium", "normal": "medium", "hi": "high", "lo": "low"}  # same file, priority
RANK = {"high": 0, "medium": 1, "low": 2}


def field(path: Path, key: str) -> str:
    """One single-line value of a task file; the plan engine's output holds neither priority nor created."""
    hit = re.search(rf"^{key}:[ \t]*['\"]?([\w-]+)", path.read_text(encoding="utf-8"), re.M)
    return hit.group(1).lower() if hit else ""


def about(task: dict, path: Path) -> str:
    if task.get("summary"):
        return " ".join(task["summary"].split())
    note = path.with_suffix(".md")
    lines = note.read_text(encoding="utf-8").splitlines() if note.exists() else []
    return next((line.strip()[:300] for line in lines if line.strip() and line.strip()[0] not in "#>|<-`"), "")


def main() -> int:
    run = subprocess.run([sys.executable, str(ENGINE), "--project-root", ".", "--dashboard-json"],
                         capture_output=True, text=True, check=False)
    if run.returncode or "PLAN_PARSE_FAIL" in run.stderr:  # an unreadable plan is only a warning there
        print(run.stderr.strip(), file=sys.stderr)
        return run.returncode or 1
    data = json.loads(run.stdout)
    files = {int(p.stem): p for p in TASKS.glob("[0-9]*.yaml") if p.stem.isdigit()}
    rows = [t for t in data["tasks"] if t["id"] in files and t["status"] not in CLOSED]
    path = {task: i for i, task in enumerate(data["critical_path"]["path"])}
    ready = {action["id"]: i for i, action in enumerate(data["next_actions"])}
    stones = {stone["key"]: i for i, stone in enumerate(data["milestones"])}
    planned = Path("docs/plan.yaml").exists()

    def place(task: dict) -> tuple[int, ...]:
        priority = field(files[task["id"]], "priority")
        rank = RANK.get(ALIAS.get(priority, priority), 3)
        if not planned:
            return (rank,)
        if task["status"] == "in_progress":
            return (0, rank)
        if task["id"] in path:
            return (1, path[task["id"]])
        if task["id"] in ready:
            return (2, ready[task["id"]])
        return (3, stones.get(task["milestone"], len(stones)), rank)

    rows.sort(key=lambda t: field(files[t["id"]], "created"), reverse=True)
    rows.sort(key=place)
    still_open = {t["id"] for t in rows}
    for number, t in enumerate(rows, 1):
        waits = ", ".join(str(b) for b in t["blocked_by"] if b in still_open) or "-"
        print(number, t["id"], t["title"], t["status"], waits, about(t, files[t["id"]]), sep="\t")
    print(f"{len(rows)} open")
    lost = sorted(set(files) - {t["id"] for t in data["tasks"]})
    if lost:
        print("NOT READ:", ", ".join(str(files[i]) for i in lost))
    order = (data.get("operational_intent") or {}).get("current_assignment")
    if order:
        print("AGREED ORDER:", " ".join(str(order).split()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
