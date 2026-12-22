#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cross-session skill evolution CLI for arvin-dev-skills.
Enables recording gotchas, capturing friction in EVOLUTION_INBOX.md, validating,
syncing across local agent clients, and committing/pushing ONLY inside the SSOT repo.
"""

from __future__ import annotations

import argparse
from collections import Counter
import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = REPO_ROOT / "skills"
INBOX_FILE = REPO_ROOT / "EVOLUTION_INBOX.md"
VALIDATE_SCRIPT = REPO_ROOT / "scripts" / "validate_skills.py"
SYNC_SCRIPT = REPO_ROOT / "scripts" / "sync_skills.py"


def run_cmd(cmd: list[str], cwd: Path = REPO_ROOT) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        cwd=str(cwd),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


def run_validate() -> tuple[bool, dict]:
    proc = run_cmd([sys.executable, "-X", "utf8", str(VALIDATE_SCRIPT)])
    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError:
        data = {"ok": False, "raw_stdout": proc.stdout, "raw_stderr": proc.stderr}
    return proc.returncode == 0 and bool(data.get("ok")), data


def run_sync() -> tuple[bool, dict]:
    proc = run_cmd([sys.executable, "-X", "utf8", str(SYNC_SCRIPT)])
    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError:
        data = {"ok": False, "raw_stdout": proc.stdout, "raw_stderr": proc.stderr}
    return proc.returncode == 0 and bool(data.get("ok")), data


def git_commit_and_optional_push(message: str, push: bool) -> dict:
    st = run_cmd(["git", "status", "--porcelain"])
    if not st.stdout.strip():
        return {"committed": False, "pushed": False, "note": "No changes to commit."}

    add_p = run_cmd(["git", "add", "-A"])
    if add_p.returncode != 0:
        return {"committed": False, "pushed": False, "error": add_p.stderr.strip()}

    cmt = run_cmd(["git", "commit", "-m", message])
    if cmt.returncode != 0:
        return {"committed": False, "pushed": False, "error": cmt.stderr.strip() or cmt.stdout.strip()}

    sha = run_cmd(["git", "rev-parse", "--short", "HEAD"]).stdout.strip()
    result: dict[str, object] = {"committed": True, "commit": sha, "pushed": False}

    if push:
        p = run_cmd(["git", "push"])
        if p.returncode == 0:
            result["pushed"] = True
        else:
            result["push_error"] = p.stderr.strip() or p.stdout.strip()
    return result


def cmd_status(_: argparse.Namespace) -> int:
    ok_val, val_report = run_validate()
    git_st = run_cmd(["git", "status", "--short"]).stdout.strip().splitlines()
    open_items: list[str] = []
    if INBOX_FILE.exists():
        in_open = False
        for line in INBOX_FILE.read_text(encoding="utf-8").splitlines():
            if line.startswith("## 待处理"):
                in_open = True
                continue
            if in_open and line.startswith("## "):
                break
            if in_open and line.strip().startswith("- "):
                open_items.append(line.strip())

    inbox_by_target = Counter()
    for item in open_items:
        match = re.match(r"^-\s+\[[^\]]+\]\s+`([^`]+)`", item)
        inbox_by_target[match.group(1) if match else "general"] += 1

    out = {
        "ok": ok_val,
        "repo": str(REPO_ROOT),
        "git_dirty_entries": git_st,
        "open_inbox_count": len(open_items),
        "open_inbox_items": open_items,
        "inbox_by_target": inbox_by_target,
        "repeated_targets": sorted(target for target, count in inbox_by_target.items() if count >= 2),
        "validation": val_report,
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0 if ok_val else 1


def cmd_inbox(args: argparse.Namespace) -> int:
    if not INBOX_FILE.exists():
        print(json.dumps({"ok": False, "error": f"Missing {INBOX_FILE}"}, ensure_ascii=False, indent=2))
        return 1

    today = dt.date.today().isoformat()
    entry = f"- [{today}] `{args.target}` ({args.project})：{args.note.strip()}"
    content = INBOX_FILE.read_text(encoding="utf-8")
    marker = "<!-- 新记录自动追加到此处下方 -->"
    if marker in content:
        updated = content.replace(marker, f"{marker}\n{entry}", 1)
    else:
        updated = content.rstrip() + "\n" + entry + "\n"
    INBOX_FILE.write_text(updated, encoding="utf-8")

    ok_val, val_report = run_validate()
    if not ok_val:
        INBOX_FILE.write_text(content, encoding="utf-8")
        print(json.dumps({"ok": False, "error": "Validation failed (reverted inbox edit).", "validation": val_report}, ensure_ascii=False, indent=2))
        return 1

    git_res = None
    if args.push:
        git_res = git_commit_and_optional_push(f"inbox({args.target}): {args.note.strip()[:60]}", push=True)

    print(json.dumps({"ok": True, "added": entry, "inbox": str(INBOX_FILE), "git": git_res}, ensure_ascii=False, indent=2))
    return 0


def cmd_add_gotcha(args: argparse.Namespace) -> int:
    skill_md = SKILLS_DIR / args.skill / "SKILL.md"
    if not skill_md.exists():
        valid = sorted(d.name for d in SKILLS_DIR.iterdir() if d.is_dir())
        print(json.dumps({"ok": False, "error": f"Unknown skill '{args.skill}'. Available: {valid}"}, ensure_ascii=False, indent=2))
        return 1

    original = skill_md.read_text(encoding="utf-8")
    bullet = f"- **{args.title.strip()}**：{args.detail.strip()}"
    if args.title.strip() in original:
        print(json.dumps({"ok": False, "error": f"A gotcha with title '{args.title.strip()}' already exists in {args.skill}."}, ensure_ascii=False, indent=2))
        return 1

    if "## Gotchas" in original:
        updated = original.rstrip() + "\n" + bullet + "\n"
    else:
        updated = original.rstrip() + "\n\n## Gotchas（踩坑清单）\n\n" + bullet + "\n"

    skill_md.write_text(updated, encoding="utf-8")
    ok_val, val_report = run_validate()
    if not ok_val:
        skill_md.write_text(original, encoding="utf-8")
        print(json.dumps({"ok": False, "error": "Validation failed (reverted edit).", "validation": val_report}, ensure_ascii=False, indent=2))
        return 1

    sync_res = None
    if args.sync or args.push:
        ok_sync, sync_res = run_sync()
        if not ok_sync:
            print(json.dumps({"ok": False, "error": "Sync failed.", "sync": sync_res}, ensure_ascii=False, indent=2))
            return 1

    git_res = None
    if args.commit or args.push:
        msg = f"gotcha({args.skill}): {args.title.strip()}"
        git_res = git_commit_and_optional_push(msg, push=args.push)

    print(
        json.dumps(
            {
                "ok": True,
                "skill": args.skill,
                "added": bullet,
                "sync": sync_res,
                "git": git_res,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


def cmd_release(args: argparse.Namespace) -> int:
    ok_val, val_report = run_validate()
    if not ok_val:
        print(json.dumps({"ok": False, "error": "Validation failed; aborting release.", "validation": val_report}, ensure_ascii=False, indent=2))
        return 1

    sync_res = None
    if args.sync:
        ok_sync, sync_res = run_sync()
        if not ok_sync:
            print(json.dumps({"ok": False, "error": "Sync failed; aborting release.", "sync": sync_res}, ensure_ascii=False, indent=2))
            return 1

    git_res = git_commit_and_optional_push(args.message, push=args.push)
    ok = not git_res.get("error") and not git_res.get("push_error")
    print(json.dumps({"ok": ok, "validation_ok": True, "sync": sync_res, "git": git_res}, ensure_ascii=False, indent=2))
    return 0 if ok else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Evolve arvin-dev-skills from any active project session.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_st = sub.add_parser("status", help="Validate skills and inspect EVOLUTION_INBOX.md")
    p_st.set_defaults(func=cmd_status)

    p_in = sub.add_parser("inbox", help="Capture a lightweight friction/idea into EVOLUTION_INBOX.md")
    p_in.add_argument("--target", default="general", help="Target skill name or 'general'")
    p_in.add_argument("--project", default="current-project", help="Short anonymized project context")
    p_in.add_argument("--note", required=True, help="One-sentence friction or improvement idea")
    p_in.add_argument("--push", action="store_true", help="Commit and push inbox update immediately")
    p_in.set_defaults(func=cmd_inbox)

    p_g = sub.add_parser("add-gotcha", help="Append a gotcha to a skill, validate, optionally sync and push")
    p_g.add_argument("--skill", required=True, help="Skill directory name")
    p_g.add_argument("--title", required=True, help="Short bold title for the gotcha")
    p_g.add_argument("--detail", required=True, help="Concrete failure trigger and prevention rule")
    p_g.add_argument("--sync", action="store_true", help="Sync updated skills across all local agent clients")
    p_g.add_argument("--commit", action="store_true", help="Commit inside arvin-dev-skills")
    p_g.add_argument("--push", action="store_true", help="Validate, sync, commit, and push to GitHub")
    p_g.set_defaults(func=cmd_add_gotcha)

    p_rel = sub.add_parser("release", help="Validate, optionally sync, commit, and optionally push manual edits")
    p_rel.add_argument("--message", required=True, help="Git commit message")
    p_rel.add_argument("--sync", action="store_true", help="Sync across local agent clients before committing")
    p_rel.add_argument("--push", action="store_true", help="Push commit to origin")
    p_rel.set_defaults(func=cmd_release)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
