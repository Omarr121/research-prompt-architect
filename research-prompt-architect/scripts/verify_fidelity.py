#!/usr/bin/env python3
"""Automated Semantic & Structural Fidelity Verifier.

Python 3 Standard Library ONLY. Compares config/fidelity_baseline.json against
the refactored research-prompt-architect skill tree to mathematically prove:
  1. Valid YAML frontmatter in SKILL.md with 100% preserved name & description.
  2. 100% preservation of all semantic anchors, laws, sub-modes, pillars,
     citations, and verbatim lock tags in their designated modular files.
  3. Zero broken relative file paths across SKILL.md, references/*.md, and
     config/routing_matrix.json.
  4. Single-source exclusivity (zero cross-file prose duplication of locked rules).
  5. Clean production skill tree (zero obsolete deep-mode.md, .bak/.tmp/.orig,
     or __pycache__/.pyc clutter).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional


SKILL_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_BASELINE_PATH = SKILL_ROOT / "config" / "fidelity_baseline.json"
DEFAULT_MATRIX_PATH = SKILL_ROOT / "config" / "routing_matrix.json"

MD_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)#]+)(?:#[^)]+)?\)")
CLUTTER_SUFFIXES = {".bak", ".tmp", ".orig", ".swp", ".pyc", ".pyo"}


def parse_simple_frontmatter(skill_md_text: str) -> Dict[str, str]:
    lines = skill_md_text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        return {}
    result: Dict[str, str] = {}
    current_key: Optional[str] = None
    for raw in lines[1:end_idx]:
        if ":" in raw and not raw.startswith((" ", "\t")):
            key, val = raw.split(":", 1)
            current_key = key.strip()
            result[current_key] = val.strip()
        elif current_key is not None and raw.strip():
            result[current_key] = (result[current_key] + " " + raw.strip()).strip()
    return result


def verify_skill_fidelity(
    skill_root: Path = SKILL_ROOT,
    baseline_path: Path = DEFAULT_BASELINE_PATH,
    matrix_path: Path = DEFAULT_MATRIX_PATH,
) -> Dict[str, Any]:
    baseline = json.loads(baseline_path.read_text(encoding="utf-8"))
    failures: List[Dict[str, Any]] = []

    # 1. Frontmatter check
    fm_spec = baseline["frontmatter_contract"]
    skill_md_path = skill_root / fm_spec["file"]
    frontmatter_ok = False
    if not skill_md_path.exists():
        failures.append({"type": "frontmatter", "detail": f"Missing {fm_spec['file']}"})
    else:
        fm = parse_simple_frontmatter(skill_md_path.read_text(encoding="utf-8"))
        if fm.get("name") != fm_spec["name"]:
            failures.append(
                {
                    "type": "frontmatter",
                    "detail": f"Frontmatter 'name' mismatch: expected {fm_spec['name']!r}, got {fm.get('name')!r}",
                }
            )
        elif fm.get("description") != fm_spec["description"]:
            failures.append(
                {
                    "type": "frontmatter",
                    "detail": "Frontmatter 'description' drifted from frozen baseline.",
                }
            )
        else:
            frontmatter_ok = True

    # 2. Semantic anchors check
    file_cache: Dict[str, str] = {}
    anchor_total = len(baseline["semantic_anchors"])
    phrases_total = 0
    phrases_passed = 0

    for anchor in baseline["semantic_anchors"]:
        rel_file = anchor["file"]
        target_path = skill_root / rel_file
        if rel_file not in file_cache:
            file_cache[rel_file] = (
                target_path.read_text(encoding="utf-8") if target_path.exists() else ""
            )
        content = file_cache[rel_file]
        if not content:
            for ph in anchor["phrases"]:
                phrases_total += 1
            failures.append(
                {
                    "type": "missing_file",
                    "anchor_id": anchor["id"],
                    "file": rel_file,
                    "detail": f"Target file '{rel_file}' does not exist.",
                }
            )
            continue

        missing_phrases: List[str] = []
        for phrase in anchor["phrases"]:
            phrases_total += 1
            if phrase in content:
                phrases_passed += 1
            else:
                missing_phrases.append(phrase)
        if missing_phrases:
            failures.append(
                {
                    "type": "missing_semantic_anchor",
                    "anchor_id": anchor["id"],
                    "category": anchor["category"],
                    "file": rel_file,
                    "missing_phrases": missing_phrases,
                }
            )

    # 3. Relative Markdown & JSON file links verification
    md_files = sorted(skill_root.rglob("*.md"))
    checked_links = 0
    for md_path in md_files:
        text = md_path.read_text(encoding="utf-8")
        for match in MD_LINK_RE.finditer(text):
            target = match.group(1).strip()
            if not target or "://" in target or target.startswith("mailto:"):
                continue
            checked_links += 1
            resolved = (md_path.parent / target).resolve()
            if not resolved.exists():
                failures.append(
                    {
                        "type": "broken_markdown_link",
                        "source": md_path.relative_to(skill_root).as_posix(),
                        "target": target,
                    }
                )

    if matrix_path.exists():
        matrix = json.loads(matrix_path.read_text(encoding="utf-8"))
        json_paths: List[str] = list(matrix.get("shared_files", {}).values())
        for d_meta in matrix.get("depth_modes", {}).values():
            if d_meta.get("prompt_skeleton"):
                json_paths.append(d_meta["prompt_skeleton"])
        for t_meta in matrix.get("task_modes", {}).values():
            if t_meta.get("reference_file"):
                json_paths.append(t_meta["reference_file"])
        ms_skel = matrix.get("multi_stage_handoffs", {}).get("skeleton_template")
        if ms_skel:
            json_paths.append(ms_skel)
        for rel_p in sorted(set(json_paths)):
            checked_links += 1
            if not (skill_root / rel_p).exists():
                failures.append(
                    {
                        "type": "broken_routing_matrix_path",
                        "source": matrix_path.relative_to(skill_root).as_posix(),
                        "target": rel_p,
                    }
                )
    else:
        failures.append({"type": "missing_routing_matrix", "detail": str(matrix_path)})

    # 4. Single-source exclusivity check (zero prose duplication across markdown files)
    all_md_rel = {
        p.relative_to(skill_root).as_posix(): p.read_text(encoding="utf-8")
        for p in md_files
    }
    for rule in baseline.get("single_source_exclusivity", []):
        phrase = rule["phrase"]
        allowed = set(rule["allowed_markdown_files"])
        found_in = [rel for rel, txt in all_md_rel.items() if phrase in txt]
        unexpected = [rel for rel in found_in if rel not in allowed]
        missing_expected = [rel for rel in allowed if rel not in found_in]
        if unexpected or missing_expected:
            failures.append(
                {
                    "type": "single_source_exclusivity",
                    "concept": rule["concept"],
                    "phrase": phrase,
                    "unexpected_files": unexpected,
                    "missing_expected_files": missing_expected,
                }
            )

    # 5. Obsolete & temporary clutter check
    for obs in baseline.get("obsolete_files_must_not_exist", []):
        if (skill_root / obs).exists():
            failures.append(
                {
                    "type": "obsolete_file_present",
                    "file": obs,
                }
            )

    clutter_found: List[str] = []
    for item in skill_root.rglob("*"):
        if item.name == "__pycache__" or item.suffix.lower() in CLUTTER_SUFFIXES:
            clutter_found.append(item.relative_to(skill_root).as_posix())
    if clutter_found:
        failures.append(
            {
                "type": "clutter_detected",
                "items": clutter_found,
            }
        )

    passed = len(failures) == 0
    return {
        "passed": passed,
        "skill_root": str(skill_root),
        "metrics": {
            "frontmatter_valid": frontmatter_ok,
            "semantic_anchors_checked": anchor_total,
            "semantic_phrases_checked": phrases_total,
            "semantic_phrases_preserved": phrases_passed,
            "preservation_rate_pct": round((phrases_passed / phrases_total) * 100.0, 2)
            if phrases_total
            else 100.0,
            "internal_paths_verified": checked_links,
            "markdown_files_scanned": len(md_files),
            "clutter_items_found": len(clutter_found),
            "failure_count": len(failures),
        },
        "failures": failures,
    }


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Verify 100% semantic and structural fidelity of research-prompt-architect."
    )
    parser.add_argument("--skill-root", default=str(SKILL_ROOT), help="Path to skill root directory.")
    parser.add_argument("--baseline", default=str(DEFAULT_BASELINE_PATH), help="Path to fidelity_baseline.json.")
    parser.add_argument("--matrix", default=str(DEFAULT_MATRIX_PATH), help="Path to routing_matrix.json.")
    parser.add_argument("--json", action="store_true", help="Emit full JSON report.")
    args = parser.parse_args(argv)

    report = verify_skill_fidelity(
        skill_root=Path(args.skill_root),
        baseline_path=Path(args.baseline),
        matrix_path=Path(args.matrix),
    )

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        status = "PASS (100% FIDELITY)" if report["passed"] else "FAIL"
        m = report["metrics"]
        print(f"=== Semantic & Structural Fidelity Report: {status} ===")
        print(f"  Frontmatter Valid         : {m['frontmatter_valid']}")
        print(f"  Semantic Anchors Checked  : {m['semantic_anchors_checked']}")
        print(f"  Exact Phrases Preserved   : {m['semantic_phrases_preserved']}/{m['semantic_phrases_checked']} ({m['preservation_rate_pct']}%)")
        print(f"  Internal Paths Verified   : {m['internal_paths_verified']}")
        print(f"  Markdown Files Scanned    : {m['markdown_files_scanned']}")
        print(f"  Clutter Items Found       : {m['clutter_items_found']}")
        if report["failures"]:
            print("\nFailures:")
            print(json.dumps(report["failures"], indent=2, ensure_ascii=False))

    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
