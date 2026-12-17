#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
Sync all skills from E:\develop\arvin-dev-skills\skills\* as real directories
(never Windows NTFS junctions) into local multi-agent skill roots, and optionally
install/update the lightweight global auto-routing & rework-evolution watcher rule
across Codex (~/.codex/AGENTS.md), Claude Code (~/.claude/CLAUDE.md), and
Antigravity / T3 Code plugins.

Only updates skills/plugin/delimited block owned by this repository; never modifies
or deletes unrelated personal skills or existing user rules.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import stat
import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = REPO_ROOT / "skills"
WATCHER_SRC = REPO_ROOT / "rules" / "dev-watcher.md"
HOME = Path.home()

BEGIN_MARKER = "<!-- BEGIN ARVIN-DEV-SKILLS WATCHER -->"
END_MARKER = "<!-- END ARVIN-DEV-SKILLS WATCHER -->"
PLUGIN_NAME = "arvin-dev-watcher"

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


def get_skill_target_roots() -> list[Path]:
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


def upsert_marked_block(target_file: Path, rule_text: str, dry_run: bool) -> str:
    block = f"{BEGIN_MARKER}\n{rule_text.strip()}\n{END_MARKER}"
    if target_file.exists():
        existing = target_file.read_text(encoding="utf-8")
        pattern = re.compile(
            re.escape(BEGIN_MARKER) + r".*?" + re.escape(END_MARKER),
            re.DOTALL,
        )
        if pattern.search(existing):
            updated = pattern.sub(lambda _: block, existing, count=1)
            action = "updated"
        else:
            sep = "\n\n" if existing.strip() else ""
            updated = existing.rstrip() + sep + block + "\n"
            action = "appended"
    else:
        updated = block + "\n"
        action = "created"

    if not dry_run:
        target_file.parent.mkdir(parents=True, exist_ok=True)
        target_file.write_text(updated, encoding="utf-8")
    return action


def discover_antigravity_plugin_roots() -> list[Path]:
    roots: list[Path] = [HOME / ".gemini" / "config" / "plugins"]
    t3_providers = Path(r"E:\develop\t3-code\data\t3\userdata\providers\antigravity")
    if t3_providers.exists() and t3_providers.is_dir():
        for child in sorted(t3_providers.iterdir()):
            cfg = child / "config"
            if cfg.is_dir():
                roots.append(cfg / "plugins")
    # Deduplicate by resolved path if existing, else string
    dedup: list[Path] = []
    seen: set[str] = set()
    for r in roots:
        key = str(r.resolve()) if r.exists() else str(r)
        if key not in seen:
            seen.add(key)
            dedup.append(r)
    return dedup


def sync_antigravity_plugin(plugin_root: Path, rule_text: str, dry_run: bool) -> str:
    plugin_dir = plugin_root / PLUGIN_NAME
    manifest = {
        "name": PLUGIN_NAME,
        "author": "Arvin Liu",
        "repository": "https://github.com/yuanZhang7777777/arvin-dev-skills",
    }
    if not dry_run:
        rules_dir = plugin_dir / "rules"
        rules_dir.mkdir(parents=True, exist_ok=True)
        (plugin_dir / "plugin.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        (rules_dir / "AGENTS.md").write_text(rule_text.strip() + "\n", encoding="utf-8")
    return str(plugin_dir)


def sync_watcher_everywhere(dry_run: bool) -> dict[str, object]:
    if not WATCHER_SRC.exists():
        return {"skipped": True, "reason": f"Missing {WATCHER_SRC}"}

    rule_text = WATCHER_SRC.read_text(encoding="utf-8")
    report: dict[str, object] = {"source": str(WATCHER_SRC), "markdown_targets": {}, "antigravity_plugins": []}

    md_targets: dict[str, str] = {}
    for md_path in [HOME / ".codex" / "AGENTS.md", HOME / ".claude" / "CLAUDE.md"]:
        if md_path.parent.exists():
            md_targets[str(md_path)] = upsert_marked_block(md_path, rule_text, dry_run=dry_run)
    report["markdown_targets"] = md_targets

    ag_plugins: list[str] = []
    for proot in discover_antigravity_plugin_roots():
        ag_plugins.append(sync_antigravity_plugin(proot, rule_text, dry_run=dry_run))
    report["antigravity_plugins"] = ag_plugins
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync arvin-dev-skills and watcher rule across local agent clients.")
    parser.add_argument("--dry-run", action="store_true", help="Report planned targets without writing files")
    parser.add_argument("--no-watcher", action="store_true", help="Sync only skills/* without updating global watcher rules")
    args = parser.parse_args()

    skills = discover_repo_skills()
    targets = get_skill_target_roots()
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

    watcher_report = None if args.no_watcher else sync_watcher_everywhere(dry_run=args.dry_run)

    print(
        json.dumps(
            {
                "ok": True,
                "dry_run": args.dry_run,
                "source_repo": str(REPO_ROOT),
                "skill_count": len(skills),
                "skills": [s.name for s in skills],
                "targets": synced,
                "watcher": watcher_report,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
