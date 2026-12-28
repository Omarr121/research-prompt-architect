#!/usr/bin/env python3
"""Deterministic Checkpoint 1 Contract Validator & Progressive-Disclosure Router.

Python 3 Standard Library ONLY. Validates single-stage or multi-stage contracts
against config/routing_matrix.json and emits the exact modular files to load,
required output schema elements, active Do-Not-Inject prohibitions, and stage
handoff contracts.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


SKILL_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_MATRIX_PATH = SKILL_ROOT / "config" / "routing_matrix.json"


def load_routing_matrix(matrix_path: Path = DEFAULT_MATRIX_PATH) -> Dict[str, Any]:
    with matrix_path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def _normalize_token(value: str) -> str:
    return " ".join(value.strip().lower().replace("-", " ").replace("_", " ").split())


def _resolve_alias(
    raw_value: Optional[str],
    registry: Dict[str, Any],
    field_name: str,
) -> Tuple[Optional[str], Optional[str]]:
    if raw_value is None or not str(raw_value).strip():
        return None, f"Missing required contract field '{field_name}'."
    norm = _normalize_token(str(raw_value))
    for canonical_id, meta in registry.items():
        if norm == _normalize_token(canonical_id):
            return canonical_id, None
        for alias in meta.get("aliases", []):
            if norm == _normalize_token(alias):
                return canonical_id, None
    valid_ids = ", ".join(sorted(registry.keys()))
    return None, f"Invalid {field_name} '{raw_value}'. Valid options: {valid_ids}."


def _resolve_stage(
    raw_task: Optional[str],
    raw_sub: Optional[str],
    task_registry: Dict[str, Any],
) -> Tuple[Optional[Dict[str, str]], List[str]]:
    errors: List[str] = []
    # Allow sub-mode-only inference if unambiguous, or strict task+sub validation
    task_id: Optional[str] = None
    if raw_task and str(raw_task).strip():
        task_id, err = _resolve_alias(raw_task, task_registry, "task_mode")
        if err:
            errors.append(err)
            return None, errors

    if not raw_sub or not str(raw_sub).strip():
        errors.append("Missing required stage 'sub_mode'.")
        return None, errors

    if task_id is not None:
        sub_registry = task_registry[task_id]["sub_modes"]
        sub_id, err = _resolve_alias(raw_sub, sub_registry, f"sub_mode (for task_mode='{task_id}')")
        if err:
            errors.append(err)
            return None, errors
        return {
            "task_mode": task_id,
            "task_label": task_registry[task_id]["label"],
            "sub_mode": sub_id,
            "sub_label": sub_registry[sub_id]["label"],
        }, []

    # Infer task_mode if only sub_mode was provided
    norm_sub = _normalize_token(str(raw_sub))
    for candidate_task_id, task_meta in task_registry.items():
        for candidate_sub_id, sub_meta in task_meta["sub_modes"].items():
            aliases = [candidate_sub_id] + sub_meta.get("aliases", [])
            if any(norm_sub == _normalize_token(a) for a in aliases):
                return {
                    "task_mode": candidate_task_id,
                    "task_label": task_meta["label"],
                    "sub_mode": candidate_sub_id,
                    "sub_label": sub_meta["label"],
                }, []

    errors.append(f"Unrecognized sub_mode '{raw_sub}' across all specialist sub-agents.")
    return None, errors


def parse_stages_spec(
    contract: Dict[str, Any],
    task_registry: Dict[str, Any],
) -> Tuple[List[Dict[str, str]], List[str]]:
    errors: List[str] = []
    resolved_stages: List[Dict[str, str]] = []

    raw_stages = contract.get("stages")
    if raw_stages:
        if isinstance(raw_stages, str):
            # Format: "screening:candidate_screening,ideation:targeted_design"
            items = [part.strip() for part in raw_stages.split(",") if part.strip()]
            for idx, item in enumerate(items, start=1):
                if ":" in item:
                    t_part, s_part = item.split(":", 1)
                else:
                    t_part, s_part = None, item
                st, errs = _resolve_stage(t_part, s_part, task_registry)
                if errs:
                    errors.extend([f"Stage {idx}: {e}" for e in errs])
                elif st:
                    resolved_stages.append(st)
        elif isinstance(raw_stages, list):
            for idx, item in enumerate(raw_stages, start=1):
                if isinstance(item, dict):
                    st, errs = _resolve_stage(
                        item.get("task_mode"), item.get("sub_mode"), task_registry
                    )
                elif isinstance(item, str):
                    t_part, s_part = item.split(":", 1) if ":" in item else (None, item)
                    st, errs = _resolve_stage(t_part, s_part, task_registry)
                else:
                    st, errs = None, [f"Unsupported stage item format: {item!r}"]
                if errs:
                    errors.extend([f"Stage {idx}: {e}" for e in errs])
                elif st:
                    resolved_stages.append(st)
        else:
            errors.append("Field 'stages' must be a list or comma-separated 'task:sub_mode' string.")
    else:
        st, errs = _resolve_stage(
            contract.get("task_mode"), contract.get("sub_mode"), task_registry
        )
        if errs:
            errors.extend(errs)
        elif st:
            resolved_stages.append(st)

    if not resolved_stages and not errors:
        errors.append("At least one (task_mode, sub_mode) stage must be specified.")

    return resolved_stages, errors


def resolve_contract(
    raw_contract: Dict[str, Any],
    matrix: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    if matrix is None:
        matrix = load_routing_matrix()

    errors: List[str] = []
    warnings: List[str] = []

    raw_entry = raw_contract.get("entry_path", "build")
    entry_id, err = _resolve_alias(raw_entry, matrix["entry_paths"], "entry_path")
    if err:
        errors.append(err)

    stages, stage_errors = parse_stages_spec(raw_contract, matrix["task_modes"])
    errors.extend(stage_errors)

    # Default depth_mode for audit path is standard if omitted
    raw_depth = raw_contract.get("depth_mode")
    if (raw_depth is None or not str(raw_depth).strip()) and entry_id == "audit":
        raw_depth = matrix["entry_paths"]["audit"]["default_depth_mode"]
        warnings.append("Audit Path defaulted depth_mode to 'standard' (no Deep override specified).")
    depth_id, err = _resolve_alias(raw_depth, matrix["depth_modes"], "depth_mode")
    if err:
        errors.append(err)

    # Default source_mode for audit path or editor if omitted only when explicitly audit
    raw_source = raw_contract.get("source_mode")
    if (raw_source is None or not str(raw_source).strip()) and entry_id == "audit":
        raw_source = matrix["entry_paths"]["audit"]["default_safe_source_mode"]
        warnings.append(
            "Audit Path applied Default-Safe Assumption source_mode='closed_book' (include 1-line override in Run Card)."
        )
    source_id, err = _resolve_alias(raw_source, matrix["source_modes"], "source_mode")
    if err:
        errors.append(err)

    raw_input = raw_contract.get("input_mode", "template")
    input_id, err = _resolve_alias(raw_input, matrix["input_modes"], "input_mode")
    if err:
        errors.append(err)

    if errors or entry_id is None or depth_id is None or source_id is None or input_id is None:
        return {
            "valid": False,
            "errors": errors,
            "warnings": warnings,
        }

    is_multi_stage = len(stages) >= 2
    if is_multi_stage and depth_id == "standard":
        warnings.append(
            "Multi-stage pipeline selected with depth_mode='standard': loading multi-stage skeleton and Stage Handoff Rules while keeping per-stage schemas compact."
        )

    for st in stages:
        if st["task_mode"] == "editor" and source_id != "closed_book":
            warnings.append(
                f"Scientific Editor ({st['sub_label']}) defaults to 'Closed-Book'; active source_mode is '{matrix['source_modes'][source_id]['label']}' — confirm external citations are genuinely intended."
            )

    # Progressive-disclosure ordered file manifest (deduplicated)
    files_to_load: List[str] = [matrix["shared_files"]["shared_contracts"]]
    for st in stages:
        ref_file = matrix["task_modes"][st["task_mode"]]["reference_file"]
        if ref_file not in files_to_load:
            files_to_load.append(ref_file)
    files_to_load.append(matrix["shared_files"]["guardrails_auditor"])
    files_to_load.append(matrix["shared_files"]["checkpoint_cards"])

    skeleton = (
        matrix["multi_stage_handoffs"]["skeleton_template"]
        if is_multi_stage
        else matrix["depth_modes"][depth_id]["prompt_skeleton"]
    )
    if skeleton not in files_to_load:
        files_to_load.append(skeleton)

    # Active Do-Not-Inject Blacklist rules
    dni_ids: List[str] = []
    for dni_id in matrix["source_modes"][source_id].get("do_not_inject_ids", []):
        if dni_id not in dni_ids:
            dni_ids.append(dni_id)
    for st in stages:
        t_meta = matrix["task_modes"][st["task_mode"]]
        s_meta = t_meta["sub_modes"][st["sub_mode"]]
        for dni_id in t_meta.get("do_not_inject_ids", []) + s_meta.get("do_not_inject_ids", []):
            if dni_id not in dni_ids:
                dni_ids.append(dni_id)

    active_dni = [matrix["do_not_inject_blacklist"][i] for i in dni_ids]

    # Required schema per stage + source mode
    stage_schemas: List[Dict[str, Any]] = []
    for idx, st in enumerate(stages, start=1):
        s_meta = matrix["task_modes"][st["task_mode"]]["sub_modes"][st["sub_mode"]]
        stage_schemas.append(
            {
                "stage": idx,
                "task_mode": st["task_mode"],
                "task_label": st["task_label"],
                "sub_mode": st["sub_mode"],
                "sub_label": st["sub_label"],
                "required_elements": s_meta["required_schema"][depth_id],
            }
        )

    # Multi-stage handoff contracts
    handoff_contracts: List[Dict[str, Any]] = []
    if is_multi_stage:
        transitions = matrix["multi_stage_handoffs"]["canonical_transitions"]
        generic_tpl = matrix["multi_stage_handoffs"]["generic_transition_contract"]
        for idx in range(len(stages) - 1):
            cur_st = stages[idx]
            nxt_st = stages[idx + 1]
            matched = None
            for tr in transitions:
                if (
                    cur_st["task_mode"] == tr["from_task"]
                    and cur_st["sub_mode"] in tr["from_sub_modes"]
                    and nxt_st["task_mode"] == tr["to_task"]
                    and nxt_st["sub_mode"] in tr["to_sub_modes"]
                ):
                    matched = tr
                    break
            if matched:
                handoff_contracts.append(
                    {
                        "transition": f"Stage {idx + 1} -> Stage {idx + 2}",
                        "id": matched["id"],
                        "name": matched["name"],
                        "canonical": True,
                        "contract": matched["contract"],
                    }
                )
            else:
                handoff_contracts.append(
                    {
                        "transition": f"Stage {idx + 1} -> Stage {idx + 2}",
                        "id": "HND-CUSTOM",
                        "name": f"{cur_st['sub_label']} -> {nxt_st['sub_label']}",
                        "canonical": False,
                        "contract": generic_tpl.format(
                            from_idx=idx + 1,
                            from_label=cur_st["sub_label"],
                            to_idx=idx + 2,
                            to_label=nxt_st["sub_label"],
                        ),
                    }
                )

    pipeline_trace = " -> ".join(
        [f"{st['task_label']} ({st['sub_label']})" for st in stages] + ["Guardrails Auditor"]
    )

    return {
        "valid": True,
        "normalized_contract": {
            "entry_path": entry_id,
            "entry_label": matrix["entry_paths"][entry_id]["label"],
            "stages": stages,
            "is_multi_stage": is_multi_stage,
            "depth_mode": depth_id,
            "depth_label": matrix["depth_modes"][depth_id]["label"],
            "source_mode": source_id,
            "source_label": matrix["source_modes"][source_id]["label"],
            "input_mode": input_id,
            "pipeline_trace": pipeline_trace,
        },
        "files_to_load": files_to_load,
        "required_schema": {
            "source_contract_elements": matrix["source_modes"][source_id]["required_schema_elements"],
            "stages": stage_schemas,
            "attention_architecture": [
                "Core rules & epistemic contract at top",
                "Clean input delimiters (<abstracts>, <records>, <source_text>, <user_draft>, <inputs>, or ---)",
                "Compact Final Anchor (2-3 lines max) at the very bottom reinforcing top 1-2 non-negotiable constraints",
            ],
        },
        "active_do_not_inject_rules": active_dni,
        "handoff_contracts": handoff_contracts,
        "run_card_defaults": {
            "execution_toggle": matrix["source_modes"][source_id]["execution_toggle"],
            "delivery_protocol": matrix["entry_paths"][entry_id]["delivery_protocol"],
        },
        "warnings": warnings,
        "errors": [],
    }


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Validate a Research Prompt Architect Checkpoint 1 contract and output progressive-disclosure routing."
    )
    parser.add_argument("--contract-json", help="JSON string representing the Checkpoint 1 contract.")
    parser.add_argument("--contract-file", help="Path to a JSON file containing the Checkpoint 1 contract.")
    parser.add_argument("--entry-path", default="build", help="Entry path: 'build' (default) or 'audit'.")
    parser.add_argument("--task-mode", help="Single-stage specialist task_mode (screening, ideation, literature, editor, analyst).")
    parser.add_argument("--sub-mode", help="Single-stage sub_mode (e.g., record_screening, open_discovery, thematic_synthesis, polish_condense, analysis_protocol_plan).")
    parser.add_argument(
        "--stages",
        help="Comma-separated multi-stage pipeline (e.g. 'screening:candidate_screening,ideation:targeted_design').",
    )
    parser.add_argument("--depth-mode", help="Depth mode: 'standard' or 'deep'.")
    parser.add_argument("--source-mode", help="Source mode: 'closed_book', 'open_book', or 'hybrid'.")
    parser.add_argument("--input-mode", default="template", help="Input mode: 'template' (default) or 'embedded'.")
    parser.add_argument("--matrix-file", default=str(DEFAULT_MATRIX_PATH), help="Optional custom path to routing_matrix.json.")
    return parser


def load_contract_from_args(args: argparse.Namespace) -> Dict[str, Any]:
    if args.contract_json:
        payload = json.loads(args.contract_json)
    elif args.contract_file:
        payload = json.loads(Path(args.contract_file).read_text(encoding="utf-8"))
    else:
        payload = {}

    # CLI flags override JSON fields if explicitly supplied
    if args.entry_path and ("entry_path" not in payload or args.entry_path != "build"):
        payload.setdefault("entry_path", args.entry_path)
        if args.entry_path != "build":
            payload["entry_path"] = args.entry_path
    else:
        payload.setdefault("entry_path", "build")

    if args.stages:
        payload["stages"] = args.stages
    if args.task_mode:
        payload["task_mode"] = args.task_mode
    if args.sub_mode:
        payload["sub_mode"] = args.sub_mode
    if args.depth_mode:
        payload["depth_mode"] = args.depth_mode
    if args.source_mode:
        payload["source_mode"] = args.source_mode
    if args.input_mode and ("input_mode" not in payload or args.input_mode != "template"):
        payload["input_mode"] = args.input_mode
    else:
        payload.setdefault("input_mode", "template")

    return payload


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)
    try:
        matrix = load_routing_matrix(Path(args.matrix_file))
        contract_payload = load_contract_from_args(args)
    except Exception as exc:
        print(json.dumps({"valid": False, "errors": [f"Failed to parse contract/matrix: {exc}"]}, indent=2))
        return 2

    result = resolve_contract(contract_payload, matrix)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result.get("valid") else 2


if __name__ == "__main__":
    sys.exit(main())
