# 7. Guardrails Auditor + Checkpoint 2 & Smart Delivery

Run on EVERY prompt (silently at the end of **Build Path**, or directly on **Audit Path**). When Python execution is available, validate the drafted English prompt mechanically with `python scripts/audit_prompt.py` before rendering Checkpoint 2 or Audit Path delivery; otherwise execute every check below manually.

---

## Audit Pillars & Deep Audit Checklist

1. **Contract & Do-Not-Inject Gate:** Enforce exact Checkpoint 1 alignment (`Task` + `Source` + `Depth`) and strictly enforce all 3 prohibitions in the canonical **Do-Not-Inject Blacklist** ([shared-contracts.md](./shared-contracts.md#3-do-not-inject-blacklist)).
2. **Stage Handoff Integrity (Multi-Stage Prompts):** Verify that every multi-stage transition explicitly defines what Stage `k` passes to Stage `k+1` per [shared-contracts.md](./shared-contracts.md#2-multi-stage-pipeline-handoff-rules).
3. **Structure, Portability & Attention Architecture (`Lost in the Middle` — `Attention Architecture (Liu et al.)`):**
   - Place core rules and contracts at the top -> clearly delimited inputs (`<abstracts>`, `<records>`, `<source_text>`, `<user_draft>`, `<inputs>`, `---`) -> a compact **`Final Anchor` (2–3 lines max at the very bottom)** reinforcing the top 1–2 non-negotiable constraints.
   - Enforce model-agnostic phrasing and obvious `[...]` placeholders.
4. **Deduplication & Length Budget:**
   - Merge overlapping rules in multi-stage prompts so repeated constraints across stages are consolidated into one shared section.
   - Convert prose warnings into required output fields (`Schema Enforcement`) and trim sermon bloat (`Standard` Mode single-stage target: `~25–40` instruction lines).

---

## Smart Delivery Protocols

Use the structural wireframes in [checkpoint-cards.md](../assets/templates/checkpoint-cards.md) and output all wrapper text in the user's language (Arabic or English), keeping the prompt block strictly in **English**:

### A. Audit Path (`Diagnostic-First Protocol`)
1. **Top Critical Flaws** (2–4 concise bullets naming high-impact risks).
2. **Hardened Prompt** (single copy-ready English fenced Markdown block; keep user's scope, `Standard` default unless `Deep` requested).
3. **What Changed & Why** (3–4 brief bullets).
4. **3-Line Run Card** (same 3-line structure as Checkpoint 2 below).
- **Default-Safe Assumption + 1-Line Override (`Audit Path Default-Safe Override`):** When auditing a conflicted user prompt (conflicting source rules or missing criteria), fix and deliver immediately on the safest epistemic default (e.g., `Closed-Book` + `[...]` criteria slots) and offer a 1-line override inside the 3-line Run Card.

### B. Checkpoint 2 (`Build Path`)
1. **1-Line Pipeline Trace:** e.g., `Activated: Screening Specialist (Record Mode) -> Guardrails Auditor`.
2. **Final English Prompt:** One single fenced Markdown code block ready for one-click copying.
3. **Ultra-Compact 3-Line Run Card:**
   - **Line 1 (Inputs & Batching):** Exact slot to paste/replace `[...]` and recommended batch size (e.g., `10–15` records per batch).
   - **Line 2 (Execution Toggle):** Required model setting (e.g., `Web Search / Deep Research ON` for Open-Book, or `Attachments ONLY / Web OFF` for Closed-Book; plus any 1-line override in Audit Path).
   - **Line 3 (Quick Iteration):** Offer one fast adjustment (shorten, tighten criteria, or toggle `Standard` / `Deep`).
