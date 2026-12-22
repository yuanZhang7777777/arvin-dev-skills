#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Deterministic pre-release preflight checker for dev-ops-ship.
Inspects Git branch, dirty state, tracked sensitive files, hardcoded secret patterns
in current diffs/untracked files (without echoing secret values), Python syntax, and shell script line endings.
Zero external dependencies; works identically on Windows, macOS, and Linux.
"""

from __future__ import annotations

import argparse
import json
import py_compile
import re
import subprocess
import sys
from pathlib import Path

SENSITIVE_FILE_PATTERNS = [
    re.compile(r"(^|/)\.env($|\.(?!example$|sample$|template$).+)", re.IGNORECASE),
    re.compile(r"\.(pem|key|p12|pfx|jks|kdbx)$", re.IGNORECASE),
    re.compile(r"(^|/)(id_rsa|id_ed25519|credentials\.json|service[-_]?account.*\.json)$", re.IGNORECASE),
]

SECRET_REGEXES: list[tuple[str, re.Pattern[str]]] = [
    ("private-key-block", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY-----")),
    ("openai-or-anthropic-key", re.compile(r"\bsk-(?:ant-|proj-)?[A-Za-z0-9_-]{20,}\b")),
    ("github-token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b")),
    ("aws-access-key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("gitlab-token", re.compile(r"\bglpat-[A-Za-z0-9_-]{20,}\b")),
    ("slack-token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b")),
    (
        "generic-secret-assignment",
        re.compile(
            r"""(?i)\b(?:api[_-]?key|secret[_-]?key|access[_-]?token|auth[_-]?token|db[_-]?password|passwd)\b\s*[:=]\s*["'](?!<|YOUR_|CHANGE_ME|EXAMPLE|DUMMY|TEST|xxx|\$\{)([A-Za-z0-9_/\-+=\.]{16,})["']"""
        ),
    ),
]

TEXT_EXTENSIONS = {
    ".py", ".js", ".ts", ".tsx", ".jsx", ".vue", ".json", ".yml", ".yaml",
    ".toml", ".ini", ".cfg", ".conf", ".env", ".sh", ".ps1", ".md", ".sql",
    ".html", ".css", ".scss", ".txt", ".dockerfile",
}


def run_git(repo: Path, args: list[str]) -> tuple[int, str, str]:
    proc = subprocess.run(
        ["git", "-c", "core.quotepath=off", *args],
        cwd=str(repo),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return proc.returncode, proc.stdout.rstrip("\n"), proc.stderr.strip()


def is_sensitive_filename(rel_path: str) -> bool:
    norm = rel_path.replace("\\", "/")
    return any(p.search(norm) for p in SENSITIVE_FILE_PATTERNS)


def scan_text_for_secrets(rel_path: str, content: str) -> list[dict[str, object]]:
    findings: list[dict[str, object]] = []
    for idx, line in enumerate(content.splitlines(), start=1):
        for rule_name, pattern in SECRET_REGEXES:
            if pattern.search(line):
                findings.append(
                    {
                        "file": rel_path.replace("\\", "/"),
                        "line": idx,
                        "rule": rule_name,
                    }
                )
    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description="Run deterministic pre-release preflight checks.")
    parser.add_argument("--repo", default=".", help="Path to target git repository")
    parser.add_argument("--scan-all-tracked", action="store_true", help="Scan all tracked text files instead of only changed files")
    args = parser.parse_args()

    repo = Path(args.repo).resolve()
    if not repo.exists():
        print(json.dumps({"ok": False, "error": f"Path not found: {repo}"}, ensure_ascii=False, indent=2))
        return 2

    rc, top, err = run_git(repo, ["rev-parse", "--show-toplevel"])
    if rc != 0:
        print(json.dumps({"ok": False, "error": f"Not a git repository: {err}"}, ensure_ascii=False, indent=2))
        return 2
    repo = Path(top)

    _, branch, _ = run_git(repo, ["branch", "--show-current"])
    _, head_sha, _ = run_git(repo, ["rev-parse", "--short", "HEAD"])
    _, porcelain, _ = run_git(repo, ["status", "--porcelain"])
    dirty_files = [line for line in porcelain.splitlines() if line.strip()]

    blockers: list[str] = []
    warnings: list[str] = []

    def git_lines(*args: str) -> list[str]:
        rc, output, err = run_git(repo, list(args))
        if rc:
            blockers.append(f"git {' '.join(args)} failed: {err}")
            return []
        return output.splitlines()

    tracked_files = git_lines("ls-files")
    tracked_sensitive = [f for f in tracked_files if is_sensitive_filename(f)]
    untracked_files = git_lines("ls-files", "--others", "--exclude-standard")

    if args.scan_all_tracked:
        files_to_scan = list(dict.fromkeys(tracked_files + untracked_files))
    else:
        changed = git_lines("diff", "--name-only") + git_lines("diff", "--cached", "--name-only")
        if run_git(repo, ["rev-parse", "--verify", "--quiet", "@{u}"])[0] == 0:
            changed.extend(git_lines("diff", "--name-only", "@{u}...HEAD"))
        files_to_scan = list(dict.fromkeys(changed + untracked_files))

    if not files_to_scan:
        warnings.append("未扫描任何变更文件，建议确认分支或使用 --scan-all-tracked")

    shell_eol = {}
    if any(rel.lower().endswith(".sh") for rel in files_to_scan):
        for line in git_lines("ls-files", "--eol", "--", ":(icase)*.sh"):
            info, _, path = line.partition("\t")
            shell_eol[path] = info.split()[:2]

    secret_findings: list[dict[str, object]] = []
    syntax_errors: list[dict[str, str]] = []
    crlf_shell_scripts: list[str] = []

    for rel in files_to_scan:
        fpath = repo / rel
        if rel in shell_eol:
            index, worktree = shell_eol[rel]
            if index in {"i/crlf", "i/mixed"}:
                crlf_shell_scripts.append(rel)
            elif worktree in {"w/crlf", "w/mixed"}:
                warnings.append(f"{rel} 仅工作区含 CRLF，仅影响从本地目录 docker build 或 scp。")
        if not fpath.is_file():
            continue
        suffix = fpath.suffix.lower()
        if suffix == ".sh" and rel not in shell_eol:
            try:
                with fpath.open("rb") as script:
                    if any(line.endswith(b"\r\n") for line in script):
                        crlf_shell_scripts.append(rel.replace("\\", "/"))
            except OSError as exc:
                blockers.append(f"Cannot check shell script line endings in {rel}: {exc}")
                continue
        if fpath.stat().st_size > 2 * 1024 * 1024:
            continue
        name_lower = fpath.name.lower()
        if suffix in TEXT_EXTENSIONS or name_lower in {"dockerfile", "makefile", ".env"}:
            try:
                text = fpath.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            secret_findings.extend(scan_text_for_secrets(rel, text))

        if suffix == ".py":
            try:
                py_compile.compile(str(fpath), doraise=True)
            except py_compile.PyCompileError as exc:
                syntax_errors.append({"file": rel.replace("\\", "/"), "error": str(exc.msg)})

    if not branch:
        warnings.append("Repository is in detached HEAD state.")
    elif branch in {"main", "master"}:
        warnings.append(f"Currently on default branch '{branch}'. Verify whether a feature branch/PR is preferred.")
    if dirty_files:
        warnings.append(f"Working tree has {len(dirty_files)} uncommitted/untracked entries.")

    if tracked_sensitive:
        blockers.append(f"Tracked sensitive files detected: {tracked_sensitive}")
    if secret_findings:
        blockers.append(f"{len(secret_findings)} potential hardcoded secret(s) detected in scanned files.")
    if syntax_errors:
        blockers.append(f"{len(syntax_errors)} Python syntax error(s) detected.")
    if crlf_shell_scripts:
        blockers.append(
            f"CRLF detected in {len(crlf_shell_scripts)} shell script(s). "
            "Convert to LF, add '*.sh text eol=lf' to .gitattributes, then run git add --renormalize ."
        )

    report = {
        "ok": len(blockers) == 0,
        "repo": str(repo),
        "branch": branch or "(detached)",
        "head": head_sha or "(no-commits)",
        "dirty_count": len(dirty_files),
        "scanned_file_count": len(files_to_scan),
        "tracked_sensitive_files": tracked_sensitive,
        "secret_findings": secret_findings,
        "python_syntax_errors": syntax_errors,
        "crlf_shell_scripts": crlf_shell_scripts,
        "warnings": warnings,
        "blockers": blockers,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
