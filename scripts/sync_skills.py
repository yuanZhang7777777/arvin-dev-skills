#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
Sync all skills from E:\develop\arvin-dev-skills\skills\* as real directories
(never Windows NTFS junctions) into local multi-agent skill roots:
- E:\develop\Skills (if present, keeping harmony with local skill hub)
- ~/.agents/skills (Codex / cross-agent standard)
- ~/.claude/skills (Claude Code)
- ~/.gemini/config/skills (Antigravity / T3 Code)

Only updates skills owned by this repository; never modifies or deletes unrelated personal skills.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import stat
import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = REPO_ROOT / "skills"
HOME = Path.home()

IGNORE_PATTERNS = shutil.ignore_patterns(
    "__pycache__", "*.pyc", ".DS_Store", "Thumbs.db", ".git", "node_modules", ".venv", "venv"
)


def is_reparse_or_link(path: Path) -> bool:
    try:
        st = os.lstat(path)
        return bool(getattr(st, "st_reparse_tag", 0)) or stat.S_ISLNK(st.st_mode)
    except FileNotFoundError:
        return False


def remove_safely(path: Path) -> None:
    if not path.exists() and not path.is_symlink() and not is_reparse_or_link(path):
        return
    if is_reparse_or_link(path):
        if os.name == "nt":
            subprocess.run(["cmd", "/c", "rmdir", str(path)], check=True, capture_output=True)
        else:
            path.unlink()
    elif path.is_dir():
        shutil.rmtree(path)
    else:
        path.unlink()


def get_target_roots() -> list[Path]:
    targets = [
        HOME / ".agents" / "skills",
        HOME / ".claude" / "skills",
        HOME / ".gemini" / "config" / "skills",
    ]
    local_hub = Path(r"E:\develop\Skills")
    if local_hub.exists() and local_hub.is_dir():
        targets.insert(0, local_hub)
    return targets


def discover_repo_skills() -> list[Path]:
    if not SKILLS_DIR.exists():
        return []
    return sorted(
        d for d in SKILLS_DIR.iterdir()
        if d.is_dir() and not d.name.startswith(".") and (d / "SKILL.md").exists()
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync arvin-dev-skills across local agent clients.")
    parser.add_argument("--dry-run", action="store_true", help="Report planned targets without copying files")
    args = parser.parse_args()

    skills = discover_repo_skills()
    targets = get_target_roots()
    synced: dict[str, list[str]] = {}

    for root in targets:
        names: list[str] = []
        if not args.dry_run:
            root.mkdir(parents=True, exist_ok=True)
        for src in skills:
            dst = root / src.name
            if not args.dry_run:
                remove_safely(dst)
                shutil.copytree(src, dst, ignore=IGNORE_PATTERNS)
            names.append(src.name)
        synced[str(root)] = names

    print(
        json.dumps(
            {
                "ok": True,
                "dry_run": args.dry_run,
                "source_repo": str(REPO_ROOT),
                "skill_count": len(skills),
                "skills": [s.name for s in skills],
                "targets": synced,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
