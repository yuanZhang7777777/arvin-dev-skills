#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
Sync all skills from E:\develop\arvin-dev-skills\skills\* as real directories
(never Windows NTFS junctions) into local multi-agent skill roots, and distribute
target-specific global rules without cross-contaminating orchestrator vs child roles:
- rules/dev-watcher.md        -> Codex (~/.codex/AGENTS.md), Claude (~/.claude/CLAUDE.md),
                                 and Antigravity/T3 plugin `arvin-dev-watcher`
- rules/orchestrator-gemini.md -> ONLY Antigravity/T3 plugin `arvin-dev-orchestrator`
                                 (never pushed to Codex, avoiding recursive delegation!)
- rules/codex-child.md        -> ONLY Codex (~/.codex/AGENTS.md) delimited block

Only updates skills/plugins/delimited blocks owned by this repository; never modifies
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
RULES_DIR = REPO_ROOT / "rules"
WATCHER_SRC = RULES_DIR / "dev-watcher.md"
ORCHESTRATOR_SRC = RULES_DIR / "orchestrator-gemini.md"
CODEX_CHILD_SRC = RULES_DIR / "codex-child.md"
HOME = Path.home()

WATCHER_BEGIN = "<!-- BEGIN ARVIN-DEV-SKILLS WATCHER -->"
WATCHER_END = "<!-- END ARVIN-DEV-SKILLS WATCHER -->"
CODEX_CHILD_BEGIN = "<!-- BEGIN ARVIN-CODEX-CHILD -->"
CODEX_CHILD_END = "<!-- END ARVIN-CODEX-CHILD -->"

WATCHER_PLUGIN_NAME = "arvin-dev-watcher"
ORCHESTRATOR_PLUGIN_NAME = "arvin-dev-orchestrator"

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


def upsert_marked_block(
    target_file: Path,
    rule_text: str,
    begin_marker: str,
    end_marker: str,
    dry_run: bool,
) -> str:
    block = f"{begin_marker}\n{rule_text.strip()}\n{end_marker}"
    if target_file.exists():
        existing = target_file.read_text(encoding="utf-8")
        pattern = re.compile(
            re.escape(begin_marker) + r".*?" + re.escape(end_marker),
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
    dedup: list[Path] = []
    seen: set[str] = set()
    for r in roots:
        key = str(r.resolve()) if r.exists() else str(r)
        if key not in seen:
            seen.add(key)
            dedup.append(r)
    return dedup


def sync_antigravity_plugin(plugin_root: Path, plugin_name: str, rule_text: str, dry_run: bool) -> str:
    plugin_dir = plugin_root / plugin_name
    manifest = {
        "name": plugin_name,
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


def sync_rules_everywhere(dry_run: bool) -> dict[str, object]:
    report: dict[str, object] = {
        "watcher_markdown_targets": {},
        "watcher_antigravity_plugins": [],
        "orchestrator_antigravity_plugins": [],
        "codex_child_targets": {},
    }
    ag_roots = discover_antigravity_plugin_roots()

    # 1. Shared dev-watcher rule -> Codex / Claude / Antigravity
    if WATCHER_SRC.exists():
        watcher_text = WATCHER_SRC.read_text(encoding="utf-8")
        md_targets: dict[str, str] = {}
        for md_path in [HOME / ".codex" / "AGENTS.md", HOME / ".claude" / "CLAUDE.md"]:
            if md_path.parent.exists():
                md_targets[str(md_path)] = upsert_marked_block(
                    md_path, watcher_text, WATCHER_BEGIN, WATCHER_END, dry_run=dry_run
                )
        report["watcher_markdown_targets"] = md_targets
        report["watcher_antigravity_plugins"] = [
            sync_antigravity_plugin(proot, WATCHER_PLUGIN_NAME, watcher_text, dry_run=dry_run)
            for proot in ag_roots
        ]

    # 2. Gemini orchestrator rule -> ONLY Antigravity / T3 Code plugins (NEVER Codex)
    if ORCHESTRATOR_SRC.exists():
        orch_text = ORCHESTRATOR_SRC.read_text(encoding="utf-8")
        report["orchestrator_antigravity_plugins"] = [
            sync_antigravity_plugin(proot, ORCHESTRATOR_PLUGIN_NAME, orch_text, dry_run=dry_run)
            for proot in ag_roots
        ]

    # 3. Codex child isolation rule -> ONLY ~/.codex/AGENTS.md
    if CODEX_CHILD_SRC.exists():
        codex_md = HOME / ".codex" / "AGENTS.md"
        if codex_md.parent.exists():
            child_text = CODEX_CHILD_SRC.read_text(encoding="utf-8")
            report["codex_child_targets"] = {
                str(codex_md): upsert_marked_block(
                    codex_md, child_text, CODEX_CHILD_BEGIN, CODEX_CHILD_END, dry_run=dry_run
                )
            }

    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync arvin-dev-skills and target-specific global rules across local agent clients.")
    parser.add_argument("--dry-run", action="store_true", help="Report planned targets without writing files")
    parser.add_argument("--no-watcher", action="store_true", help="Sync only skills/* without updating global rules")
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

    rules_report = None if args.no_watcher else sync_rules_everywhere(dry_run=args.dry_run)

    print(
        json.dumps(
            {
                "ok": True,
                "dry_run": args.dry_run,
                "source_repo": str(REPO_ROOT),
                "skill_count": len(skills),
                "skills": [s.name for s in skills],
                "targets": synced,
                "rules": rules_report,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
