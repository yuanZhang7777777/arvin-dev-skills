#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Validate all skills and rules in arvin-dev-skills against Anthropic's Agent Skills specification:
- Standard YAML frontmatter (strictly 'name' and 'description' only for maximum cross-client portability)
- Valid kebab-case name matching folder name (<= 64 chars, no reserved words)
- Description <= 1024 chars
- SKILL.md <= 500 lines (Progressive Disclosure discipline)
- Presence of Gotchas section
- All local relative Markdown links resolve to existing files
- All bundled Python scripts compile cleanly
- Rule files exist and stay well below Antigravity's 24 KB per-file cap (<= 20,000 bytes each)
- Zero hardcoded secrets / private credentials across the repository
- Valid trigger_evals.json and task_evals.json with positive & negative coverage for every skill
"""

from __future__ import annotations

import json
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = REPO_ROOT / "skills"
RULES_DIR = REPO_ROOT / "rules"
EVALS_DIR = REPO_ROOT / "evals"

NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")

RULE_MAX_BYTES = 20_000  # Leave 4 KB safety headroom under Antigravity's 24,000-byte per-file cap
ORCHESTRATOR_WARN_BYTES = 4_000
RETIRED_MODELS = ("gpt-6.2-astra", "gpt-6-astra")
MODEL_RE = re.compile(r"\b(?:gpt|gemini|claude)-[a-z0-9]+(?:[.-][a-z0-9]+)*\b")
PROVIDER_INSTANCE_RE = re.compile(r"\bclaudeAgent_\d+\b")
REQUIRED_RULES = [
    ("dev-watcher.md", 80),
    ("orchestrator-gemini.md", 80),
    ("codex-child.md", 50),
]

SECRET_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("private-key-block", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY-----")),
    ("openai-or-anthropic-key", re.compile(r"\bsk-(?:ant-|proj-)?[A-Za-z0-9_-]{20,}\b")),
    ("github-token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b")),
    ("aws-access-key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("gitlab-token", re.compile(r"\bglpat-[A-Za-z0-9_-]{20,}\b")),
    ("china-mobile", re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)")),
]


def parse_frontmatter(text: str) -> tuple[dict[str, str], str, list[str]]:
    errors: list[str] = []
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, text, ["Missing opening YAML frontmatter delimiter '---'."]

    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        return {}, text, ["Missing closing YAML frontmatter delimiter '---'."]

    fm_lines = lines[1:end_idx]
    body = "\n".join(lines[end_idx + 1 :])
    data: dict[str, str] = {}

    i = 0
    while i < len(fm_lines):
        raw = fm_lines[i]
        if not raw.strip() or raw.strip().startswith("#"):
            i += 1
            continue
        m = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$", raw)
        if not m:
            errors.append(f"Unparseable frontmatter line {i + 2}: {raw!r}")
            i += 1
            continue
        key, val = m.group(1), m.group(2).strip()
        if val in {">-", ">", "|-", "|"}:
            block: list[str] = []
            i += 1
            while i < len(fm_lines) and (fm_lines[i].startswith("  ") or fm_lines[i].startswith("\t") or not fm_lines[i].strip()):
                block.append(fm_lines[i].strip())
                i += 1
            joiner = " " if val.startswith(">") else "\n"
            data[key] = joiner.join(b for b in block if b).strip()
        else:
            if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
                val = val[1:-1]
            data[key] = val
            i += 1

    return data, body, errors


def check_python(path: Path, errors: list[str]) -> None:
    try:
        compile(path.read_bytes(), str(path), "exec", dont_inherit=True)
    except (SyntaxError, ValueError) as exc:
        errors.append(f"{path.relative_to(REPO_ROOT)}: Python syntax error: {exc}")


def check_links(path: Path, text: str, errors: list[str]) -> None:
    for target in LINK_RE.findall(text):
        if target.startswith(("http://", "https://", "mailto:", "#", "file://")):
            continue
        clean = target.split("#", 1)[0].strip()
        if clean and not (path.parent / clean).exists():
            errors.append(f"{path.relative_to(REPO_ROOT)}: Broken relative link '{target}'.")


def validate_skill(skill_dir: Path) -> tuple[list[str], list[str], dict[str, object]]:
    errors: list[str] = []
    warnings: list[str] = []
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        return [f"{skill_dir.name}: Missing SKILL.md"], warnings, {}

    text = skill_md.read_text(encoding="utf-8")
    line_count = len(text.splitlines())
    fm, body, fm_errors = parse_frontmatter(text)
    errors.extend(f"{skill_dir.name}: {e}" for e in fm_errors)

    allowed_keys = {"name", "description"}
    extra_keys = set(fm.keys()) - allowed_keys
    if extra_keys:
        errors.append(f"{skill_dir.name}: Non-standard frontmatter keys {sorted(extra_keys)} (keep only name & description for portability).")

    name = fm.get("name", "")
    desc = fm.get("description", "")
    if not name:
        errors.append(f"{skill_dir.name}: Missing required frontmatter field 'name'.")
    else:
        if name != skill_dir.name:
            errors.append(f"{skill_dir.name}: Frontmatter name '{name}' does not match directory name '{skill_dir.name}'.")
        if len(name) > 64 or not NAME_RE.match(name):
            errors.append(f"{skill_dir.name}: Invalid skill name '{name}' (must be kebab-case <= 64 chars).")
        if "anthropic" in name or "claude" in name:
            errors.append(f"{skill_dir.name}: Reserved word in skill name '{name}'.")

    if not desc:
        errors.append(f"{skill_dir.name}: Missing required frontmatter field 'description'.")
    else:
        if len(desc) > 1024:
            errors.append(f"{skill_dir.name}: Description length {len(desc)} exceeds 1024-char limit.")
        if len(desc) < 60:
            warnings.append(f"{skill_dir.name}: Description is very short ({len(desc)} chars); may under-trigger.")

    if line_count > 500:
        errors.append(f"{skill_dir.name}: SKILL.md has {line_count} lines (exceeds 500-line progressive disclosure limit).")
    elif line_count > 260:
        warnings.append(f"{skill_dir.name}: SKILL.md has {line_count} lines; consider offloading detail to references/.")

    if "## Gotchas" not in body:
        warnings.append(f"{skill_dir.name}: Missing '## Gotchas' section.")

    check_links(skill_md, body, errors)
    references = list((skill_dir / "references").glob("*.md"))
    for ref in references:
        check_links(ref, ref.read_text(encoding="utf-8"), errors)

    # Compile any bundled python scripts
    for py_file in skill_dir.rglob("*.py"):
        check_python(py_file, errors)

    gotcha_count = 0
    in_gotchas = False
    for line in body.splitlines():
        if line.startswith("## Gotchas"):
            in_gotchas = True
            continue
        if in_gotchas and line.startswith("## "):
            break
        if in_gotchas and line.lstrip().startswith("- "):
            gotcha_count += 1

    meta = {
        "name": skill_dir.name,
        "lines": line_count,
        "description_chars": len(desc),
        "gotchas": gotcha_count,
        "references": len(references),
        "scripts": len(list((skill_dir / "scripts").glob("*.py"))) if (skill_dir / "scripts").exists() else 0,
    }
    return errors, warnings, meta


def validate_models() -> list[str]:
    errors: list[str] = []
    orchestrate = SKILLS_DIR / "dev-orchestrate"
    rule = RULES_DIR / "orchestrator-gemini.md"
    matrix = orchestrate / "references" / "model-matrix.md"
    for root in (RULES_DIR, orchestrate):
        for path in root.rglob("*.md"):
            text = path.read_text(encoding="utf-8")
            for model in RETIRED_MODELS:
                if model in text:
                    errors.append(f"{path.relative_to(REPO_ROOT)}: Retired model ID '{model}'.")

    if not matrix.is_file():
        errors.append(f"Missing {matrix.relative_to(REPO_ROOT)}")
    elif rule.is_file():
        # 只对照参数表中的主模型，降级链允许使用其他 ID。
        rule_text = rule.read_text(encoding="utf-8")
        rows = [line for line in matrix.read_text(encoding="utf-8").splitlines() if line.startswith("|")]
        rows_text = "\n".join(rows)
        expected = set(MODEL_RE.findall(rows_text))
        actual = set(MODEL_RE.findall(rule_text))
        for prefix in ("gemini-", "gpt-", "claude-"):
            ids = sorted(m for m in expected if m.startswith(prefix))
            used = sorted(m for m in actual if m.startswith(prefix))
            if not ids or ids != used:
                errors.append(f"Primary model mismatch: {rule.name} {used} vs {matrix.name} {ids}.")
        exp_providers = sorted(set(PROVIDER_INSTANCE_RE.findall(rows_text)))
        act_providers = sorted(set(PROVIDER_INSTANCE_RE.findall(rule_text)))
        if exp_providers != act_providers:
            errors.append(f"Provider instance mismatch: {rule.name} {act_providers} vs {matrix.name} {exp_providers}.")
    return errors


def validate_rules() -> tuple[list[str], list[str], dict[str, dict[str, int]]]:
    errors: list[str] = []
    warnings: list[str] = []
    stats: dict[str, dict[str, int]] = {}

    for fname, max_lines in REQUIRED_RULES:
        fpath = RULES_DIR / fname
        if not fpath.exists():
            errors.append(f"Missing rules/{fname}")
            continue
        raw = fpath.read_bytes()
        text = raw.decode("utf-8")
        byte_len = len(raw)
        line_len = len(text.splitlines())
        stats[fname] = {"bytes": byte_len, "lines": line_len}
        if byte_len > RULE_MAX_BYTES:
            errors.append(f"rules/{fname} is {byte_len} bytes (exceeds {RULE_MAX_BYTES}-byte safety limit below Antigravity's 24 KB cap).")
        elif fname == "orchestrator-gemini.md" and byte_len > ORCHESTRATOR_WARN_BYTES:
            warnings.append(f"rules/{fname} is {byte_len} bytes; move details to references/ (aim for <= {ORCHESTRATOR_WARN_BYTES} bytes).")
        if line_len > max_lines:
            warnings.append(f"rules/{fname} has {line_len} lines; keep always-on rule lean (<= {max_lines} lines).")

    return errors, warnings, stats


def validate_repo_secrets() -> list[str]:
    errors: list[str] = []
    skip_dirs = {".git", "__pycache__", ".venv", "venv"}
    for path in REPO_ROOT.rglob("*"):
        if any(part in skip_dirs for part in path.parts) or not path.is_file():
            continue
        if path.suffix.lower() not in {".md", ".py", ".json", ".yml", ".yaml", ".txt"}:
            continue
        if path.name in {"validate_skills.py", "preflight_check.py"}:
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        rel = path.relative_to(REPO_ROOT).as_posix()
        for idx, line in enumerate(text.splitlines(), start=1):
            for rule, pattern in SECRET_PATTERNS:
                if pattern.search(line):
                    errors.append(f"Potential secret/PII ({rule}) in {rel}:{idx}")
    return errors


def validate_evals(skill_names: list[str]) -> list[str]:
    errors: list[str] = []
    trigger_path = EVALS_DIR / "trigger_evals.json"
    task_path = EVALS_DIR / "task_evals.json"

    if not trigger_path.exists():
        errors.append("Missing evals/trigger_evals.json")
    else:
        try:
            tdata = json.loads(trigger_path.read_text(encoding="utf-8"))
            cases = tdata.get("cases", [])
            for s in skill_names:
                pos = [c for c in cases if c.get("skill") == s and c.get("should_trigger") is True]
                neg = [c for c in cases if c.get("skill") == s and c.get("should_trigger") is False]
                if not pos:
                    errors.append(f"evals/trigger_evals.json: Missing positive trigger case for '{s}'.")
                if not neg:
                    errors.append(f"evals/trigger_evals.json: Missing negative trigger case for '{s}'.")
        except json.JSONDecodeError as exc:
            errors.append(f"Invalid JSON in evals/trigger_evals.json: {exc}")

    if not task_path.exists():
        errors.append("Missing evals/task_evals.json")
    else:
        try:
            sdata = json.loads(task_path.read_text(encoding="utf-8"))
            covered = {sc.get("skill") for sc in sdata.get("scenarios", [])}
            for s in skill_names:
                if s not in covered:
                    errors.append(f"evals/task_evals.json: Missing task eval scenario for '{s}'.")
        except json.JSONDecodeError as exc:
            errors.append(f"Invalid JSON in evals/task_evals.json: {exc}")

    return errors


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []
    skills_report: list[dict[str, object]] = []

    if not SKILLS_DIR.exists():
        print(json.dumps({"ok": False, "errors": ["Missing skills/ directory"]}, ensure_ascii=False, indent=2))
        return 1

    skill_dirs = sorted(d for d in SKILLS_DIR.iterdir() if d.is_dir() and not d.name.startswith("."))
    for sdir in skill_dirs:
        e, w, meta = validate_skill(sdir)
        errors.extend(e)
        warnings.extend(w)
        if meta:
            skills_report.append(meta)

    for folder in ("scripts", "tests"):
        for py_file in (REPO_ROOT / folder).glob("*.py"):
            check_python(py_file, errors)

    r_errors, r_warnings, rule_stats = validate_rules()
    errors.extend(r_errors)
    errors.extend(validate_models())
    warnings.extend(r_warnings)
    errors.extend(validate_evals([d.name for d in skill_dirs]))
    errors.extend(validate_repo_secrets())

    report = {
        "ok": len(errors) == 0,
        "skill_count": len(skill_dirs),
        "rules": rule_stats,
        "skills": skills_report,
        "warnings": warnings,
        "errors": errors,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
