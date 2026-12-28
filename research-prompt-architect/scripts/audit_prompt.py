#!/usr/bin/env python3
"""Deterministic Pre-Delivery Guardrails Auditor Linter for Research Prompts.

Python 3 Standard Library ONLY. Inspects a drafted English research prompt
against the active Checkpoint 1 contract and returns a structured JSON Pass/Fail
report covering:
  - DNI: Do-Not-Inject Blacklist violations (polarity-aware clause scanning)
  - SRC: Source Mode compliance (Closed-Book, Open-Book, Hybrid)
  - ATT: Attention Architecture (Lost in the Middle delimiters, placeholders,
         model-agnostic portability, functional role, compact 2-3 line Final Anchor)
  - SCH: Mode-Specific Schema Enforcement across all 5 sub-agents / 13 sub-modes
         + multi-stage handoffs + English deliverable rule
  - HYG: Length, token telemetry, Standard Mode bloat, and duplicated blocks
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from route_contract import (  # noqa: E402
    DEFAULT_MATRIX_PATH,
    load_contract_from_args,
    load_routing_matrix,
    resolve_contract,
)


PAYLOAD_TAGS = (
    "abstracts",
    "records",
    "source_text",
    "user_draft",
    "inputs",
    "papers",
    "notes",
    "reviewer_comments",
)

NEGATION_RE = re.compile(
    r"((?<![/-])\bno\b(?![-])|\bnot\b|\bnever\b|\bzero\b|\bwithout\b|\bneither\b|\bnor\b|"
    r"\banti[- ]\w+|\bnon[- ]\w+|\bforbid\w*|\bprohibit\w*|\bban\b|\bbanned\b|\bbanning\b|"
    r"\bavoid\w*|\bdo\s+not\b|\bdon't\b|\bmust\s+not\b|\bmustn't\b|\bcannot\b|\bcan't\b|"
    r"\brefrain\s+from\b|\bstrictly\s+prohibited\b|\bexplicitly\s+forbid\w*|\bfree\s+of\b)",
    re.IGNORECASE,
)

DOUBLE_NEGATION_RE = re.compile(
    r"\b(never|do\s+not|don't|must\s+not)\s+(skip|omit|forget|neglect|bypass|ignore)\b",
    re.IGNORECASE,
)


PAYLOAD_BLOCK_RE = re.compile(
    r"(?m)^\s*(<(?P<tag>"
    + "|".join(PAYLOAD_TAGS)
    + r")\b[^>]*>)(?P<body>(?:(?!<(?P=tag)\b).)*?)(</(?P=tag)>)\s*$",
    re.IGNORECASE | re.DOTALL,
)


def strip_embedded_payloads(prompt_text: str) -> str:
    """Replace contents inside block-delimited input payload tags with a single placeholder line
    so instruction checks and line budgets do not penalize embedded user data."""

    def _repl(match: re.Match[str]) -> str:
        body = match.group("body").strip()
        first_line = body.splitlines()[0].strip() if body else "[EMBEDDED_PAYLOAD]"
        if len(first_line) > 100:
            first_line = first_line[:100] + "..."
        return f"{match.group(1)}\n{first_line}\n{match.group(4)}"

    return PAYLOAD_BLOCK_RE.sub(_repl, prompt_text)


def split_clauses(text: str) -> List[str]:
    """Split instruction text into sentence/semicolon clauses for polarity analysis."""
    clauses: List[str] = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        # Split on sentence-ending periods or semicolons, keeping commas intact so
        # leading negation ("Do not X, Y, or Z") distributes across coordinated items.
        parts = re.split(r"(?<=[.!?;])\s+|;\s*", line)
        for part in parts:
            cleaned = part.strip()
            if cleaned:
                clauses.append(cleaned)
    return clauses


def is_negated_clause(clause: str, match_start: int = -1) -> bool:
    """Return True if the clause carries prohibitive polarity without double negation."""
    if DOUBLE_NEGATION_RE.search(clause):
        return False
    # Check full clause (or prefix + immediate surroundings) for negation markers
    window = clause if match_start < 0 else clause[: max(len(clause), match_start + 35)]
    return bool(NEGATION_RE.search(window))


def find_unnegated_matches(clauses: List[str], patterns: List[re.Pattern[str]]) -> List[str]:
    hits: List[str] = []
    for clause in clauses:
        for pat in patterns:
            m = pat.search(clause)
            if m and not is_negated_clause(clause, m.start()):
                hits.append(clause)
                break
    return hits


def make_check(
    check_id: str,
    category: str,
    severity: str,
    passed: bool,
    message: str,
    evidence: Optional[List[str]] = None,
) -> Dict[str, Any]:
    return {
        "id": check_id,
        "category": category,
        "severity": severity,  # "ERROR" or "WARN"
        "passed": passed,
        "message": message,
        "evidence": evidence or [],
    }


def check_do_not_inject(
    instruction_text: str,
    clauses: List[str],
    contract: Dict[str, Any],
) -> List[Dict[str, Any]]:
    checks: List[Dict[str, Any]] = []
    stages = contract["stages"]
    source_mode = contract["source_mode"]

    has_record_screening = any(st["sub_mode"] == "record_screening" for st in stages)
    has_ideation = any(st["task_mode"] == "ideation" for st in stages)

    # DNI-01: Record Screening Anti-Self-Reflection
    if has_record_screening:
        violation_patterns = [
            re.compile(r"\bself[- ]reflect\w*\b", re.IGNORECASE),
            re.compile(r"\bsecond[- ]guess\w*\b", re.IGNORECASE),
            re.compile(r"\b(second|reflective|verification|double[- ]check)\s+pass\b", re.IGNORECASE),
            re.compile(
                r"\b(re-evaluate|reassess|reconsider|double[- ]check|re-verify|critique)\s+"
                r"(your|each|every|the|initial|preliminary)\s+(screening\s+|initial\s+)?"
                r"(decision\w*|classification\w*|judgment\w*|choice\w*)\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"\breflect\s+on\s+(your|each|every|the)\s+(screening\s+)?(decision\w*|classification\w*)\b",
                re.IGNORECASE,
            ),
        ]
        violations = find_unnegated_matches(clauses, violation_patterns)
        has_single_pass_lock = bool(
            re.search(
                r"(single\s+(decisive\s+)?(classification\s+)?pass|"
                r"(no|not|never|forbid\w*|prohibit\w*|without)[^.\n;]{0,80}(self[- ]reflect\w*|second[- ]guess\w*))",
                instruction_text,
                re.IGNORECASE,
            )
        )
        if violations:
            checks.append(
                make_check(
                    "DNI-01",
                    "Do-Not-Inject",
                    "ERROR",
                    False,
                    "Record Screening VIOLATION: Affirmative self-reflection / second-guessing instruction detected (prohibited by Anti-Self-Reflection Lock).",
                    violations[:3],
                )
            )
        elif not has_single_pass_lock:
            checks.append(
                make_check(
                    "DNI-01",
                    "Do-Not-Inject",
                    "ERROR",
                    False,
                    "Record Screening missing explicit Anti-Self-Reflection Lock (must enforce a single decisive pass and forbid self-reflection/second-guessing).",
                )
            )
        else:
            checks.append(
                make_check(
                    "DNI-01",
                    "Do-Not-Inject",
                    "ERROR",
                    True,
                    "Record Screening Anti-Self-Reflection Lock verified (zero affirmative self-reflection; single-pass lock present).",
                )
            )

    # DNI-02: Closed-Book External Lookup Ban
    if source_mode == "closed_book":
        cb_patterns = [
            re.compile(
                r"\b(use|enable|run|perform|conduct|query|execute)\s+"
                r"(live\s+|external\s+|online\s+)?(web\s+search\w*|internet\s+search\w*|deep\s+research|"
                r"pubmed|google\s+scholar|external\s+databases?|online\s+lookup\w*)\b",
                re.IGNORECASE,
            ),
            re.compile(r"\bsearch\s+the\s+(web|internet|external\s+literature|online\s+databases?)\b", re.IGNORECASE),
            re.compile(
                r"\b(browse|fetch|retrieve|look\s+up)\s+(live\s+|external\s+)?(urls?|dois?|web\s+pages?|external\s+sources?)\b",
                re.IGNORECASE,
            ),
            re.compile(r"\bcurated\s+reference\s+list\b", re.IGNORECASE),
            re.compile(
                r"\b(cite|include|provide|append)\s+(live\s+|retrieved\s+|external\s+|verified\s+)(urls?|dois?|web\s+links?)\b",
                re.IGNORECASE,
            ),
            re.compile(r"https?://\S+", re.IGNORECASE),
        ]
        violations = find_unnegated_matches(clauses, cb_patterns)
        if violations:
            checks.append(
                make_check(
                    "DNI-02",
                    "Do-Not-Inject",
                    "ERROR",
                    False,
                    "Closed-Book VIOLATION: External web search, URL/DOI retrieval, or external reference-list instruction injected into Closed-Book prompt.",
                    violations[:3],
                )
            )
        else:
            checks.append(
                make_check(
                    "DNI-02",
                    "Do-Not-Inject",
                    "ERROR",
                    True,
                    "Closed-Book External Lookup Ban verified (zero external web/URL/DOI instructions).",
                )
            )

    # DNI-03: Ideation Design-Not-Elimination Lock
    if has_ideation:
        anchor_re = re.compile(
            r"\b(go\s*/\s*no[- ]go|scale[- ]to[- ]endpoint|kill[- ]shot\w*)\b",
            re.IGNORECASE,
        )
        elim_re = re.compile(
            r"\b(eliminat\w*|discard\w*|drop|dropping|filter\s+out|reject\w*|veto\w*|exclude\w*|remove|prune)\b",
            re.IGNORECASE,
        )
        violations: List[str] = []
        for clause in clauses:
            if anchor_re.search(clause):
                m = elim_re.search(clause)
                if m and not is_negated_clause(clause, m.start()):
                    violations.append(clause)
        if violations:
            checks.append(
                make_check(
                    "DNI-03",
                    "Do-Not-Inject",
                    "ERROR",
                    False,
                    "Ideation VIOLATION: Go/No-Go, Scale-to-Endpoint, or Kill-Shot check converted into a candidate-elimination veto (violates Design-Not-Elimination Lock).",
                    violations[:3],
                )
            )
        else:
            checks.append(
                make_check(
                    "DNI-03",
                    "Do-Not-Inject",
                    "ERROR",
                    True,
                    "Ideation Design-Not-Elimination Lock verified (stress-tests do not eliminate viable candidates).",
                )
            )

    return checks


def check_source_mode(instruction_text: str, contract: Dict[str, Any]) -> List[Dict[str, Any]]:
    source_mode = contract["source_mode"]
    checks: List[Dict[str, Any]] = []

    if source_mode == "closed_book":
        has_not_reported = bool(re.search(r"\bnot\s+reported\b", instruction_text, re.IGNORECASE))
        # Scientific Editor Closed-Book prompts may alternatively use [AUTHOR QUERY / [AUTHOR TO INSERT for missing data;
        # check if 'Not Reported' is explicitly stated OR (only editor stage and [AUTHOR QUERY + strict source restriction).
        # Wait: our requirement explicitly says: "Verifies Not Reported enforcement in Closed-Book".
        # So enforce 'Not Reported' across ALL Closed-Book prompts!
        bound_nouns = r"(provided|attached|embedded|supplied|delimited|input\w*|source\w*|user_draft|draft|records|abstracts|notes|user)"
        has_strict_bound = bool(
            re.search(
                rf"(\b(only|strictly|exclusively|solely)\b[^.\n]{{0,90}}\b{bound_nouns}\b|\b{bound_nouns}\b[^.\n]{{0,60}}\b(only|strictly|exclusively|solely)\b)",
                instruction_text,
                re.IGNORECASE,
            )
        )
        missing: List[str] = []
        if not has_not_reported:
            missing.append("explicit 'Not Reported' rule for absent/missing fields")
        if not has_strict_bound:
            missing.append("explicit restriction to provided/attached/delimited user material ONLY")
        checks.append(
            make_check(
                "SRC-01",
                "Source Mode",
                "ERROR",
                len(missing) == 0,
                "Closed-Book contract verified ('Not Reported' + strict user-source restriction)."
                if not missing
                else f"Closed-Book compliance missing: {'; '.join(missing)}.",
            )
        )

    elif source_mode == "open_book":
        has_ref_list = bool(re.search(r"\bcurated\s+reference\s+list\b", instruction_text, re.IGNORECASE))
        has_auth_filter = bool(
            re.search(
                r"\b(peer[- ]reviewed|authoritative|official\s+registr\w*|academic\s+databases?)\b",
                instruction_text,
                re.IGNORECASE,
            )
        )
        has_anti_fab = bool(
            re.search(
                r"\b(tool[- ]aware|never\s+fabricat\w*|do\s+not\s+fabricat\w*|zero\s+fabricat\w*|"
                r"never\s+invent\w*|from\s+memory|live\s+retrieved)\b",
                instruction_text,
                re.IGNORECASE,
            )
        )
        missing = []
        if not has_ref_list:
            missing.append("'Curated Reference List' requirement")
        if not has_auth_filter:
            missing.append("peer-reviewed / domain-authoritative source restriction")
        if not has_anti_fab:
            missing.append("Tool-Aware Citation / anti-fabrication rule (no invented DOIs/URLs from memory)")
        checks.append(
            make_check(
                "SRC-02",
                "Source Mode",
                "ERROR",
                len(missing) == 0,
                "Open-Book contract verified (authoritative sources + Tool-Aware Citation + Curated Reference List)."
                if not missing
                else f"Open-Book compliance missing: {'; '.join(missing)}.",
            )
        )

    elif source_mode == "hybrid":
        has_user_bucket = bool(
            re.search(r"\buser[- ](source|file)\s+facts\b", instruction_text, re.IGNORECASE)
        )
        has_ext_bucket = bool(
            re.search(r"\bexternal\s+evidence\b", instruction_text, re.IGNORECASE)
        )
        has_syn_bucket = bool(
            re.search(r"\bintegrated\s+synthesis\b", instruction_text, re.IGNORECASE)
        )
        missing = []
        if not has_user_bucket:
            missing.append("'User-Source Facts' bucket")
        if not has_ext_bucket:
            missing.append("'External Evidence' bucket")
        if not has_syn_bucket:
            missing.append("'Integrated Synthesis' bucket")
        checks.append(
            make_check(
                "SRC-03",
                "Source Mode",
                "ERROR",
                len(missing) == 0,
                "Hybrid 3-Way Isolation verified (User-Source Facts / External Evidence / Integrated Synthesis)."
                if not missing
                else f"Hybrid 3-Way Isolation missing: {', '.join(missing)}.",
            )
        )

    return checks


def check_attention_and_portability(
    full_prompt: str,
    instruction_text: str,
    contract: Dict[str, Any],
    allow_platform_specific: bool = False,
) -> List[Dict[str, Any]]:
    checks: List[Dict[str, Any]] = []

    # ATT-01: Input delimiters
    hr_delim_re = re.compile(r"(?m)^---+\s*$")
    has_delimiters = bool(PAYLOAD_BLOCK_RE.search(full_prompt) or len(hr_delim_re.findall(full_prompt)) >= 2)
    checks.append(
        make_check(
            "ATT-01",
            "Attention Architecture",
            "ERROR",
            has_delimiters,
            "Clean input delimiters verified."
            if has_delimiters
            else "Missing clean input delimiters (wrap input slot in <abstracts>, <records>, <source_text>, <user_draft>, <inputs>, or --- ... ---).",
        )
    )

    # ATT-02: Obvious [...] placeholder syntax in template mode
    if contract["input_mode"] == "template":
        placeholder_re = re.compile(
            r"\[(?:\.\.\.|PASTE[^\]]*|INSERT[^\]]*|ENTER[^\]]*|PROVIDE[^\]]*|SUPPLY[^\]]*|"
            r"ATTACH[^\]]*|YOUR[ _][^\]]*|USER[ _][^\]]*|TARGET[ _][^\]]*)\]",
            re.IGNORECASE,
        )
        has_placeholder = bool(placeholder_re.search(full_prompt))
        checks.append(
            make_check(
                "ATT-02",
                "Attention Architecture",
                "ERROR",
                has_placeholder,
                "Explicit bracketed user input placeholder ([PASTE ...] / [...]) verified."
                if has_placeholder
                else "Template mode requires an obvious bracketed paste placeholder (e.g., [PASTE ABSTRACTS HERE] or [...]).",
            )
        )

    # ATT-03: Model-Agnostic Portability (Law 6)
    if not allow_platform_specific:
        lockin_re = re.compile(
            r"\b(as\s+chatgpt|use\s+chatgpt|claude\s+artifacts?|gemini\s+canvas|"
            r"openai\s+browsing\s+plugin|custom\s+gpt|anthropic\s+console)\b",
            re.IGNORECASE,
        )
        lockin_hits = [m.group(0) for m in lockin_re.finditer(instruction_text)]
        checks.append(
            make_check(
                "ATT-03",
                "Attention Architecture",
                "ERROR",
                len(lockin_hits) == 0,
                "Model-agnostic portability verified (zero accidental platform lock-in phrasing)."
                if not lockin_hits
                else "Accidental platform lock-in phrasing detected (violates Law 6 Model-Agnostic Portability).",
                lockin_hits[:3],
            )
        )

    # ATT-04: Compact Final Anchor (2-3 lines max at the very bottom)
    lines = [ln.rstrip() for ln in full_prompt.strip().splitlines()]
    anchor_heading_idx: Optional[int] = None
    inline_anchor_idx: Optional[int] = None
    heading_re = re.compile(r"^\s*(?:#{1,4}\s*|\*\*)?final\s+anchor(?:\*\*)?\s*:?\s*$", re.IGNORECASE)
    inline_re = re.compile(r"^\s*(?:#{1,4}\s*)?(?:\*\*)?final\s+anchor(?:\*\*)?\s*:\s*\S+", re.IGNORECASE)

    # Search within the last 10 lines of the prompt so it MUST be at the very bottom
    tail_start = max(0, len(lines) - 10)
    for idx in range(tail_start, len(lines)):
        if heading_re.match(lines[idx]):
            anchor_heading_idx = idx
        elif inline_re.match(lines[idx]):
            inline_anchor_idx = idx

    if anchor_heading_idx is not None:
        body_lines = [ln for ln in lines[anchor_heading_idx + 1 :] if ln.strip()]
        # Check no subsequent unrelated markdown header appears after Final Anchor
        extra_headers = [ln for ln in body_lines if re.match(r"^#{1,4}\s+\S+", ln)]
        if extra_headers:
            checks.append(
                make_check(
                    "ATT-04",
                    "Attention Architecture",
                    "ERROR",
                    False,
                    "Final Anchor must be at the very bottom of the prompt (found trailing section heading after Final Anchor).",
                    extra_headers,
                )
            )
        elif 1 <= len(body_lines) <= 3:
            checks.append(
                make_check(
                    "ATT-04",
                    "Attention Architecture",
                    "ERROR",
                    True,
                    f"Compact Final Anchor verified at bottom ({len(body_lines)} line(s), within 2-3 lines max budget).",
                )
            )
        else:
            checks.append(
                make_check(
                    "ATT-04",
                    "Attention Architecture",
                    "ERROR",
                    False,
                    f"Final Anchor length violation: found {len(body_lines)} non-empty line(s) under Final Anchor (must be 1-3 lines max).",
                    body_lines[:5],
                )
            )
    elif inline_anchor_idx is not None:
        block_lines = [ln for ln in lines[inline_anchor_idx:] if ln.strip()]
        if 1 <= len(block_lines) <= 3:
            checks.append(
                make_check(
                    "ATT-04",
                    "Attention Architecture",
                    "ERROR",
                    True,
                    f"Compact inline Final Anchor verified at bottom ({len(block_lines)} line(s), within 2-3 lines max budget).",
                )
            )
        else:
            checks.append(
                make_check(
                    "ATT-04",
                    "Attention Architecture",
                    "ERROR",
                    False,
                    f"Inline Final Anchor length violation: found {len(block_lines)} non-empty lines at bottom (must be 2-3 lines max).",
                    block_lines[:5],
                )
            )
    else:
        checks.append(
            make_check(
                "ATT-04",
                "Attention Architecture",
                "ERROR",
                False,
                "Missing compact 'Final Anchor' (2-3 lines max) at the very bottom of the prompt (Lost in the Middle safeguard).",
            )
        )

    # ATT-05: Functional Role Prompting / Anti-Hype Persona (Law 5)
    hype_re = re.compile(
        r"\b(nobel\s+prize|nobel\s+laureate|iq\s+of?\s*\d{3}|world'?s\s+(greatest|smartest)\s+genius)\b",
        re.IGNORECASE,
    )
    hype_hits = [m.group(0) for m in hype_re.finditer(instruction_text)]
    checks.append(
        make_check(
            "ATT-05",
            "Attention Architecture",
            "ERROR",
            len(hype_hits) == 0,
            "Functional Role Prompting verified (zero gimmicky/hype personas)."
            if not hype_hits
            else "Gimmicky/hype persona detected (violates Law 5 Functional Role Prompting).",
            hype_hits,
        )
    )

    return checks


def _missing_patterns(text: str, requirements: List[Tuple[str, str]]) -> List[str]:
    missing: List[str] = []
    for label, regex in requirements:
        if not re.search(regex, text, re.IGNORECASE | re.DOTALL):
            missing.append(label)
    return missing


def check_stage_schemas(instruction_text: str, contract: Dict[str, Any]) -> List[Dict[str, Any]]:
    checks: List[Dict[str, Any]] = []
    depth = contract["depth_mode"]
    stages = contract["stages"]

    for idx, st in enumerate(stages, start=1):
        sub = st["sub_mode"]
        reqs: List[Tuple[str, str]] = []

        if sub == "record_screening":
            reqs.extend(
                [
                    ("3-way decision labels (Include / Exclude / Unclear)", r"\binclude\b.*\bexclude\b.*\bunclear\b"),
                    ("Batch Count Check", r"\b(batch\s+count\s+check|total\s+input[^.\n]{0,40}total\s+screened)\b"),
                    ("10-15 records batching guidance", r"\b10\s*[–-]\s*15\b"),
                ]
            )
            if depth == "deep":
                reqs.extend(
                    [
                        ("Grounding Quote/Phrase column", r"\bgrounding\s+quote\b"),
                        ("Ordered exclusion priority hierarchy", r"\b(priority\s+order|exclusion\s+hierarchy|prisma|1\.\s*wrong)\b"),
                    ]
                )

        elif sub == "candidate_screening":
            reqs.extend(
                [
                    ("Flexible quota ('Up to' / Zero Silent Relaxation)", r"\b(up\s+to\s+\w+|zero\s+silent\s+relaxation)\b"),
                    ("Dual-tier qualification (Tier A and Tier B)", r"\btier\s+a\b.*\btier\s+b\b"),
                    ("Partial Matches section", r"\bpartial\s+matches\b"),
                    ("Excluded log", r"\bexcluded\s+(&\s*runner[- ]up\s+)?log\b"),
                ]
            )
            if depth == "deep":
                reqs.extend(
                    [
                        ("Mandatory rescue tag 'High-Signal Exclusion — Review Before Dropping'", r"high[- ]signal\s+exclusion"),
                        ("Scope-Qualified Gap/Confidence Tag", r"scope[- ]qualified"),
                    ]
                )

        elif sub in ("open_discovery", "targeted_design"):
            reqs.extend(
                [
                    ("Gap/Mechanism bridge (Step-Back or Bottleneck)", r"\b(step[- ]back|bottleneck)\b"),
                    ("Feasibility Ceiling & Design-to-Claim/Scale alignment", r"\bfeasibility\b.*\b(scale|causal|claim|endpoint)\b"),
                    ("Scope-qualified novelty / unsearched domain registries", r"\b(registr\w*|novelty|blind[- ]spot)\b"),
                    ("2 risks/objections with mitigations", r"\b(objections?|kill[- ]shot|failure\s+modes?|risks?)\b.*\bmitigations?\b"),
                ]
            )
            if sub == "targeted_design":
                reqs.append(
                    ("Pre-qualified leads scope lock", r"\b(pre[- ]qualified|qualified\s+leads|stage\s+1)\b")
                )
            if depth == "deep":
                reqs.extend(
                    [
                        ("Rejected Ideas / Approaches Log", r"\brejected\s+(ideas|approaches)"),
                        (
                            "Paradigm-Adaptive Rigor (Comparator / Balancing Trade-Off Metric OR Observational rigor)",
                            r"\b(balancing|trade[- ]off\s+metric|comparator|triangulation|data\s+saturation)\b",
                        ),
                    ]
                )

        elif sub in ("extraction", "thematic_synthesis", "critical_appraisal"):
            reqs.extend(
                [
                    ("'Not Reported' rule for missing fields", r"\bnot\s+reported\b"),
                    ("Primary-Only / Results-Over-Abstract spin check", r"\b(primary[- ]only|results[- ]over[- ]abstract|spin\s+detected|results\s+and\s+tables)\b"),
                    ("Evidence Weight / Bias Risk assessment", r"\b(evidence\s+weight|bias\s+risk)\b"),
                    ("Claim-Level Pinpoint Attribution (Section/Table)", r"\b(pinpoint|results/table|section/table)\b"),
                ]
            )
            if sub == "thematic_synthesis":
                reqs.extend(
                    [
                        ("Non-Comparable Endpoints separation", r"\bnon[- ]comparable\s+endpoints?\b"),
                        ("No Raw Vote-Counting rule", r"\b(vote[- ]counting|weight\w*\s+(conclusions\s+)?by\s+study\s+design)\b"),
                    ]
                )
            if sub == "critical_appraisal":
                reqs.append(
                    ("Internal/External validity & practical/clinical relevance", r"\bvalidity\b.*\b(practical|clinical)\b")
                )

        elif sub in ("polish_condense", "notes_to_prose", "peer_review_rebuttal"):
            reqs.extend(
                [
                    ("Fidelity Locks (Data/Numbers, Causal/Hedging, Terminology, Citations/Tags)", r"\b(data\s+lock|numerical)\b.*\b(causal|hedg\w*)\b"),
                    ("[AUTHOR QUERY] or [AUTHOR TO INSERT] gap tag", r"\[author\s+(query|to\s+insert)"),
                    ("Change & Deletion Log", r"\b(change\s+(&|and)\s+deletion\s+log|deletion\s+log)\b"),
                    ("Author Queries Box", r"\bauthor\s+queries\b"),
                ]
            )
            if sub == "polish_condense":
                reqs.append(("90-95% word-ceiling buffer", r"\b90\s*[–-]\s*95\s*%"))
            if sub == "peer_review_rebuttal":
                reqs.extend(
                    [
                        ("Point-by-point Reviewer Comment / Author Response / Manuscript Revision schema", r"\breviewer\s+comment\b.*\bauthor\s+response\b"),
                        ("Ban on unperformed promises / unwarranted concessions", r"\b(unperformed|unwarranted)\b"),
                    ]
                )

        elif sub in ("analysis_protocol_plan", "diagnostic_troubleshooting", "technical_interpretation_tradeoff"):
            reqs.extend(
                [
                    ("[MISSING PARAMETER] tag", r"\[missing\s+parameter"),
                    ("Anti-anchoring / no P-hacking or Data Dredging lock", r"\b(p[- ]hacking|data\s+dredging)\b"),
                    ("Explicit formulas / unit conversions / reproducible code (no black-box math)", r"\b(formula\w*|reproducible|black[- ]box|unit\s+conversions?)\b"),
                    ("Non-destructive / control-first priority", r"\b(non[- ]destructive|control[- ]first|positive\s+controls?|raw\s+backups?)\b"),
                ]
            )
            if sub == "analysis_protocol_plan":
                reqs.append(("Assumption -> Check -> Fallback branching logic", r"\bassumption\b.*\bcheck\b.*\bfallback\b"))
            elif sub == "diagnostic_troubleshooting":
                reqs.append(("Ranked Causes -> Discriminating Check -> One-Factor-at-a-Time Fix", r"\branked\b.*\bdiscriminating\b.*\bone[- ]factor[- ]at[- ]a[- ]time\b"))
            elif sub == "technical_interpretation_tradeoff":
                reqs.append(("Weighted Trade-Off Matrix", r"\bweighted\s+trade[- ]off\s+matrix\b"))

            if depth == "deep":
                reqs.extend(
                    [
                        ("Cutoff Verification Tag (datasheet / SOP / documentation)", r"\b(datasheet|sop|package\s+documentation)\b"),
                        ("Pre-Run Verification Checklist", r"\bpre[- ]run\s+verification\s+checklist\b"),
                    ]
                )

        missing = _missing_patterns(instruction_text, reqs)
        checks.append(
            make_check(
                f"SCH-S{idx}",
                "Schema Enforcement",
                "ERROR",
                len(missing) == 0,
                f"Stage {idx} ({st['sub_label']}, {depth}) schema verified."
                if not missing
                else f"Stage {idx} ({st['sub_label']}, {depth}) missing required schema elements: {'; '.join(missing)}.",
            )
        )

    # Multi-Stage Handoff Integrity check
    if contract["is_multi_stage"]:
        missing_stages = [
            f"Stage {i}"
            for i in range(1, len(stages) + 1)
            if not re.search(rf"\bstage\s+{i}\b", instruction_text, re.IGNORECASE)
        ]
        has_handoff = bool(
            re.search(
                r"\b(handoff|stage\s+1'?s?\s+(qualified|verified|include|output)|only\s+`?include`?\s+records|from\s+stage\s+1)\b",
                instruction_text,
                re.IGNORECASE,
            )
        )
        if missing_stages or not has_handoff:
            problems = []
            if missing_stages:
                problems.append(f"missing explicit numbered headings for {', '.join(missing_stages)}")
            if not has_handoff:
                problems.append("missing explicit Stage k -> Stage k+1 handoff constraint")
            checks.append(
                make_check(
                    "SCH-HND",
                    "Schema Enforcement",
                    "ERROR",
                    False,
                    f"Multi-stage handoff integrity failed: {'; '.join(problems)}.",
                )
            )
        else:
            checks.append(
                make_check(
                    "SCH-HND",
                    "Schema Enforcement",
                    "ERROR",
                    True,
                    "Multi-stage numbered boundaries and stage-to-stage handoff integrity verified.",
                )
            )

    # Law 1: English Deliverable Prompt check (on instruction_text outside embedded user material)
    arabic_chars = re.findall(r"[\u0600-\u06FF]+", instruction_text)
    checks.append(
        make_check(
            "SCH-LANG",
            "Schema Enforcement",
            "ERROR",
            len(arabic_chars) == 0,
            "Deliverable prompt language verified (strictly English)."
            if not arabic_chars
            else "Non-English (Arabic) script detected inside deliverable prompt instructions (violates Law 1: deliverable prompt must be strictly in English).",
            arabic_chars[:5],
        )
    )

    return checks


def check_hygiene_and_telemetry(
    full_prompt: str,
    instruction_text: str,
    contract: Dict[str, Any],
    matrix: Dict[str, Any],
) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
    total_lines = len(full_prompt.splitlines())
    non_empty_lines = sum(1 for ln in full_prompt.splitlines() if ln.strip())
    inst_lines = len(instruction_text.splitlines())
    inst_non_empty = sum(1 for ln in instruction_text.splitlines() if ln.strip())
    words = len(full_prompt.split())
    chars = len(full_prompt)
    est_tokens = max(1, math.ceil(chars / 4))

    standard_bloat_flagged = False
    checks: List[Dict[str, Any]] = []

    # HYG-01: Standard Mode Line Budget (~25-40 lines for single-stage standard)
    if contract["depth_mode"] == "standard" and not contract["is_multi_stage"]:
        std_cfg = matrix["depth_modes"]["standard"]
        target_lo, target_hi = std_cfg["target_instruction_lines"]
        soft_lo, soft_hi = std_cfg["acceptable_instruction_lines"]
        hard_hi = std_cfg["hard_max_instruction_lines"]

        if inst_lines > hard_hi:
            standard_bloat_flagged = True
            checks.append(
                make_check(
                    "HYG-01",
                    "Length & Hygiene",
                    "ERROR",
                    False,
                    f"Standard Mode bloat FAIL: {inst_lines} instruction lines exceeds hard ceiling ({hard_hi}; target ~{target_lo}-{target_hi} lines). Trim prose sermons into schema fields.",
                )
            )
        elif inst_lines > target_hi or inst_lines < soft_lo:
            standard_bloat_flagged = inst_lines > target_hi
            checks.append(
                make_check(
                    "HYG-01",
                    "Length & Hygiene",
                    "WARN",
                    True,
                    f"Standard Mode length advisory: {inst_lines} instruction lines is slightly outside the ~{target_lo}-{target_hi} line target (acceptable soft window {soft_lo}-{soft_hi}).",
                )
            )
        else:
            checks.append(
                make_check(
                    "HYG-01",
                    "Length & Hygiene",
                    "WARN",
                    True,
                    f"Standard Mode line budget verified ({inst_lines} instruction lines, within ~{target_lo}-{target_hi} target).",
                )
            )

    # HYG-02: Duplicated constraint blocks
    seen: Dict[str, int] = {}
    duplicates: List[str] = []
    for raw_ln in instruction_text.splitlines():
        norm = " ".join(raw_ln.strip().lower().split())
        # Ignore short headings, markdown table dividers, and closing tags
        if len(norm) < 42 or set(norm) <= {"|", "-", ":", " "} or norm.startswith("</"):
            continue
        seen[norm] = seen.get(norm, 0) + 1
        if seen[norm] == 2:
            duplicates.append(raw_ln.strip())

    checks.append(
        make_check(
            "HYG-02",
            "Length & Hygiene",
            "ERROR",
            len(duplicates) == 0,
            "Deduplication verified (zero duplicated constraint blocks)."
            if not duplicates
            else f"Detected {len(duplicates)} duplicated constraint line(s)/block(s) — consolidate shared rules.",
            duplicates[:4],
        )
    )

    telemetry = {
        "total_lines": total_lines,
        "non_empty_lines": non_empty_lines,
        "instruction_lines": inst_lines,
        "instruction_non_empty_lines": inst_non_empty,
        "word_count": words,
        "char_count": chars,
        "estimated_tokens": est_tokens,
        "standard_bloat_flagged": standard_bloat_flagged,
        "duplicated_block_count": len(duplicates),
    }
    return telemetry, checks


def audit_prompt(
    prompt_text: str,
    raw_contract: Dict[str, Any],
    matrix: Optional[Dict[str, Any]] = None,
    allow_platform_specific: bool = False,
) -> Dict[str, Any]:
    if matrix is None:
        matrix = load_routing_matrix()

    routed = resolve_contract(raw_contract, matrix)
    if not routed.get("valid"):
        return {
            "passed": False,
            "contract_valid": False,
            "errors": routed.get("errors", []),
        }

    if not prompt_text or not prompt_text.strip():
        return {
            "passed": False,
            "contract_valid": True,
            "errors": ["Drafted prompt text is empty."],
        }

    contract = routed["normalized_contract"]
    instruction_text = strip_embedded_payloads(prompt_text)
    clauses = split_clauses(instruction_text)

    all_checks: List[Dict[str, Any]] = []
    all_checks.extend(check_do_not_inject(instruction_text, clauses, contract))
    all_checks.extend(check_source_mode(instruction_text, contract))
    all_checks.extend(
        check_attention_and_portability(
            prompt_text, instruction_text, contract, allow_platform_specific=allow_platform_specific
        )
    )
    all_checks.extend(check_stage_schemas(instruction_text, contract))
    telemetry, hyg_checks = check_hygiene_and_telemetry(prompt_text, instruction_text, contract, matrix)
    all_checks.extend(hyg_checks)

    failed_errors = [c for c in all_checks if not c["passed"] and c["severity"] == "ERROR"]
    warnings = [c for c in all_checks if (not c["passed"] and c["severity"] == "WARN") or (c["severity"] == "WARN" and "advisory" in c["message"])]

    return {
        "passed": len(failed_errors) == 0,
        "contract_valid": True,
        "normalized_contract": contract,
        "summary": {
            "total_checks": len(all_checks),
            "passed_checks": sum(1 for c in all_checks if c["passed"]),
            "failed_error_count": len(failed_errors),
            "warning_count": len(warnings) + len(routed.get("warnings", [])),
            "failed_check_ids": [c["id"] for c in failed_errors],
        },
        "telemetry": telemetry,
        "checks": all_checks,
        "contract_warnings": routed.get("warnings", []),
    }


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Deterministic Guardrails Auditor linter for drafted English research prompts."
    )
    src_group = parser.add_mutually_exclusive_group(required=True)
    src_group.add_argument("--prompt-file", help="Path to drafted English prompt Markdown/text file.")
    src_group.add_argument("--prompt-stdin", action="store_true", help="Read drafted prompt from stdin.")

    parser.add_argument("--contract-json", help="JSON string representing the Checkpoint 1 contract.")
    parser.add_argument("--contract-file", help="Path to a JSON file containing the Checkpoint 1 contract.")
    parser.add_argument("--entry-path", default="build", help="Entry path: 'build' or 'audit'.")
    parser.add_argument("--task-mode", help="Single-stage task_mode.")
    parser.add_argument("--sub-mode", help="Single-stage sub_mode.")
    parser.add_argument("--stages", help="Comma-separated multi-stage pipeline ('task1:sub1,task2:sub2').")
    parser.add_argument("--depth-mode", help="Depth mode: 'standard' or 'deep'.")
    parser.add_argument("--source-mode", help="Source mode: 'closed_book', 'open_book', or 'hybrid'.")
    parser.add_argument("--input-mode", default="template", help="Input mode: 'template' or 'embedded'.")
    parser.add_argument(
        "--allow-platform-specific",
        action="store_true",
        help="Allow platform-specific tool names when explicitly requested by the user (Law 6 exception).",
    )
    parser.add_argument("--matrix-file", default=str(DEFAULT_MATRIX_PATH), help="Optional custom routing_matrix.json path.")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    try:
        prompt_text = (
            sys.stdin.read()
            if args.prompt_stdin
            else Path(args.prompt_file).read_text(encoding="utf-8")
        )
        matrix = load_routing_matrix(Path(args.matrix_file))
        contract_payload = load_contract_from_args(args)
    except Exception as exc:
        print(json.dumps({"passed": False, "contract_valid": False, "errors": [str(exc)]}, indent=2))
        return 2

    report = audit_prompt(
        prompt_text=prompt_text,
        raw_contract=contract_payload,
        matrix=matrix,
        allow_platform_specific=args.allow_platform_specific,
    )
    print(json.dumps(report, indent=2, ensure_ascii=False))
    if not report.get("contract_valid"):
        return 2
    return 0 if report.get("passed") else 1


if __name__ == "__main__":
    sys.exit(main())
