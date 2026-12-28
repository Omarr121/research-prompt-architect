# Shared Contracts — Source Modes, Multi-Stage Handoffs & Do-Not-Inject Blacklist

Single canonical specification for cross-cutting epistemic contracts, multi-stage stage transitions, and hard prohibitions referenced across all specialist sub-agents and the Guardrails Auditor.

---

## 1. Source Mode Contracts

- **`Closed-Book`:**
  - Restrict all claims strictly to embedded/attached user material inside delimiters (user-attached files/text ONLY).
  - Missing fields MUST be written as `Not Reported` for absent data (never inferred or completed from memory).
  - External search, external links, and unprovided citations are strictly prohibited (zero external lookups or links).
- **`Open-Book`:**
  - Restrict sources to peer-reviewed journals, clinical/technical guidelines, official registries, and recognized academic databases for the user's discipline ONLY. Explicitly ban generic blogs, wikis, promotional sites, and generic encyclopedias.
  - Use **Tool-Aware Citation**: cite live retrieved URLs/DOIs when web search is active; never fabricate DOIs, URLs, or author years from memory.
  - Require a 1-to-1 **`Curated Reference List`** mapping every in-text citation to a verified entry (zero uncited padding, zero orphan citations).
- **`Hybrid`:**
  - Enforce **Strict 3-Way Isolation** in the output schema separating user-file facts, external evidence, and integrated synthesis: (1) `User-Source Facts` (strictly Closed-Book), (2) `External Evidence` (Open-Book verified), and (3) `Integrated Synthesis` (explicitly attributing every claim to its bucket).

---

## 2. Multi-Stage Pipeline Handoff Rules

Merge all activated stages into **one single, cohesive English prompt** using numbered stages and `Schema Enforcement` (mandatory fields/tables instead of prose lectures). When chaining 2+ sub-agents in one prompt, enforce explicit stage boundaries (`Stage 1 -> Stage 2 -> ...`) and deduplicate shared rules:

- **`Candidate Screening -> Targeted Design Ideation`:** Stage 1 outputs `Up to N` qualified leads (`Tier A` / `Tier B`) + `Excluded & Runner-Up Log`; Stage 2 accepts ONLY Stage 1's qualified leads (never invents side topics).
- **`Record Screening -> Thematic Synthesis`:** Stage 1 screens all records with `Count Check` and NO self-reflection; Stage 2 extracts and synthesizes ONLY `Include` records.
- **`Literature Synthesis -> Open Discovery Ideation`:** Stage 1 produces the evidence-weighted matrix and contradiction map; Stage 2 maps bottlenecks directly from Stage 1's verified gaps.
- **`Domain Analysis -> Scientific Editor`:** Stage 1 resolves statistical/methodological logic; Stage 2 converts verified outputs into journal-ready prose with `[AUTHOR QUERY]` tags for any unresolved values.
- **Custom Multi-Stage Chains:** For any other 2+ sub-agent sequence, explicitly define the verified artifact Stage `k` passes to Stage `k+1` and forbid Stage `k+1` from bypassing Stage `k`'s filter or constraints.

---

## 3. Do-Not-Inject Blacklist

Enforce these hard prohibitions across every prompt build and audit:

1. **Record Screening Self-Reflection Ban:** NEVER inject `Self-Reflection` (or reflective second-guessing / multi-pass re-evaluation) into `Record Screening`.
2. **Closed-Book External Lookup Ban:** NEVER inject external web search, external lookup, or external reference/citation rules into `Closed-Book`.
3. **Ideation Elimination-Veto Ban:** NEVER convert Ideation's `Go/No-Go`, `Scale-to-Endpoint`, or `Kill-Shot` checks into candidate-elimination vetoes.
