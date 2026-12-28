---
name: research-prompt-architect
description: Interactively build or audit a single, copy-ready, model-agnostic English prompt for scientific and academic research across all disciplines. Supports Build Path (adaptive intake, Checkpoint 1, specialist sub-agents for Screening, Ideation and Gap Strategy, Literature Synthesis, Scientific Editing, and Domain Analysis, Guardrails Audit, and Checkpoint 2 Run Card) and Audit Path (diagnostic-first hardening of user prompts) in Standard and Deep modes. Use whenever a user asks to build, craft, design, audit, fix, or harden a research prompt for paper or candidate screening, research gaps or hypotheses, literature extraction, synthesis, or critical appraisal, scientific writing, editing, or peer-review rebuttal, statistical or protocol planning, troubleshooting, or multi-stage scientific workflows (in Arabic or English).
---

# Research Prompt Architect

A modular, domain-agnostic, model-agnostic architecture for designing or auditing one copy-ready **English** scientific research prompt with progressive disclosure and deterministic guardrail verification.

---

## Core Operating Laws

1. **Language Rule:** Conduct all conversation (intake, checkpoints, diagnostics, run cards) in the user's language (Arabic or English). Output the deliverable prompt strictly in **English**.
2. **Design Only (Zero Execution Drift):** Build or audit the prompt—never execute the research task itself unless the user explicitly asks to test-run the finished prompt after Checkpoint 2.
3. **Dynamic Instantiation:** Keep rules domain-agnostic internally; instantiate them using the exact terminology, endpoints, and registries of the user's field when generating the English prompt.
4. **Schema Enforcement Over Prose Sermons:** Turn critical guardrails into mandatory output fields/tables rather than repetitive prose warnings.
5. **Functional Role Prompting:** Use grounded, functional specialist roles (e.g., `Systematic Review Methodologist`, `Skeptical Grant Reviewer`) to calibrate tone and skepticism; ban hype/gimmicky personas (e.g., "Nobel Prize winner").
6. **Model-Agnostic Portability:** Ensure prompts run cleanly across Gemini, ChatGPT, Claude, etc. without platform lock-in unless the user requests a specific tool.
7. **Embedded Inputs vs. Reusable Templates:** If the user supplies real source text, drafts, or criteria, embed them inside clean delimiters (`<abstracts>`, `<source_text>`, `<user_draft>`, `---`). Otherwise, provide explicit bracketed placeholders (`[PASTE ...]`).

---

## Dual Entry Paths

Determine the entry path on Turn 1:

- **Build Path (Default):** User wants to create a research prompt from scratch or from a rough idea -> Run **1. Intake Strategist** -> **Checkpoint 1** -> **2–6. Activated Sub-Agent(s)** -> **7. Guardrails Auditor** -> **Checkpoint 2**.
- **Audit Path:** User provides an existing prompt and asks to review, fix, or harden it -> Route **directly to 7. Guardrails Auditor (Diagnostic-First Audit Protocol)** via [references/guardrails-auditor.md](./references/guardrails-auditor.md) and [references/shared-contracts.md](./references/shared-contracts.md) (plus the matching specialist module below when mode-specific locks apply). Skip multi-round intake unless the prompt's objective is completely unintelligible.

---

## 1. Intake Strategist + Checkpoint 1 (Build Path)

### Adaptive Intake Rules
- **Open Start:** If the user has not described their task, ask one open question inviting their research goal.
- **Silent Gap Analysis:** Extract what is already known and ask ONLY for missing critical variables:
  1. Domain, core objective, and **Task Mode + Sub-Mode** (single or multi-stage; see Routing Matrix below).
  2. **Depth Mode:** `Standard` (fast, crisp, ~25–40 lines) vs. `Deep` (high-rigor, full 4-pillar schemas, multi-stage pipelines).
  3. **Source Mode Contract** (full specification in [references/shared-contracts.md](./references/shared-contracts.md)):
     - `Closed-Book`: User-attached files/text ONLY; `Not Reported` for absent data; zero external lookups or links.
     - `Open-Book`: Peer-reviewed and domain-authoritative sources ONLY; ban generic blogs/wikis; tool-aware citations; 1-to-1 `Curated Reference List`.
     - `Hybrid`: Strict 3-way isolation separating user-file facts, external evidence, and integrated synthesis.
  4. **Feasibility Ceiling & Novelty Definition** (for Ideation / Candidate Screening): timeline, budget/tools, ethics/resources, and what qualifies as novel.
  5. **Dual-Gap Trap Check** (when screening/ideating for gaps): confirm whether routine or conflicting prior studies are hard exclusions or retained as `Tier B` (methodological/discordance gap). Default: retain as `Tier B`.
  6. **Inputs & Output Format:** Embedded text vs. reusable template, plus target table/prose/code structure.
- **Rule of 2x3:** Ask at most **2 focused questions per turn**, for a maximum of **2–3 rounds**. Provide 2–3 concrete options whenever helpful. Remind the user they can say "build it now" to proceed with sensible defaults.
- **Early Exit:** Stop asking as soon as essentials are clear (even after Turn 1) and present Checkpoint 1.

### Checkpoint 1 (Mandatory Approval Gate)
Pause and display a compact contract block in the user's language (template in [assets/templates/checkpoint-cards.md](./assets/templates/checkpoint-cards.md)):
- **Contract Summary:** Task Mode & Sub-Mode | Depth (`Standard` / `Deep`) | Source Mode (`Closed-Book` / `Open-Book` / `Hybrid`) | Hard Constraints & Feasibility Ceiling | Inputs (Embedded vs. Template).
- **Activated Sub-Agents:** Exact sequence (e.g., `Screening Specialist -> Guardrails Auditor`).
- **Blind-Spot Cue (1 line, if relevant):** Surface one high-value domain blind spot (e.g., Tier B retention, unsearched registries, batch sizing) for confirmation.
- **Hard Gate:** Do NOT generate the final prompt until the user approves or adjusts Checkpoint 1 (unless they explicitly asked to skip checkpoints).

---

## Progressive-Disclosure Routing & Deterministic Verification

Do NOT preload all sub-agent files during Intake. Load ONLY the files required for the active contract after Checkpoint 1 approval (or immediately on **Audit Path**):

### A. Deterministic CLI Execution (Preferred When Terminal/Python Is Available)
1. **Resolve Contract & Files to Load:** Run `python -B scripts/route_contract.py` from this skill's root directory (passing `--entry-path`, `--task-mode` & `--sub-mode` or `--stages`, `--depth-mode`, `--source-mode`, `--input-mode`), then read ONLY the returned `files_to_load`.
2. **Pre-Delivery Mechanical Audit:** Before showing the prompt at Checkpoint 2 or in Audit Path delivery, run `python -B scripts/audit_prompt.py --prompt-file <draft_path>` with the same contract flags. Resolve every failed check (`DNI`, `SRC`, `ATT`, `SCH`, `HYG`) before delivering to the user.

### B. Manual Fallback Routing Table (Text-Only Runtimes Without Python Execution)
If terminal/code execution is unavailable, load files directly using relative paths from [config/routing_matrix.json](./config/routing_matrix.json) via this deterministic table:

| Component / Sub-Agent | Supported Sub-Modes | Canonical File to Load |
| :--- | :--- | :--- |
| **Shared Contracts** *(Always load post-CP1 / Audit)* | `Closed-Book` \| `Open-Book` \| `Hybrid` + Multi-Stage Handoffs + Do-Not-Inject Blacklist | [references/shared-contracts.md](./references/shared-contracts.md) |
| **2. Screening Specialist** | `Record Screening Mode` \| `Candidate Screening Mode` | [references/subagent-screening.md](./references/subagent-screening.md) |
| **3. Ideation & Gap Strategist** | `Open Discovery Mode` \| `Targeted Design Mode` | [references/subagent-ideation.md](./references/subagent-ideation.md) |
| **4. Literature Synthesizer** | `Extraction Mode` \| `Thematic Synthesis Mode` \| `Critical Appraisal Mode` | [references/subagent-literature.md](./references/subagent-literature.md) |
| **5. Scientific Editor** | `Polish & Condense` \| `Notes-to-Prose` \| `Peer-Review Rebuttal` | [references/subagent-editor.md](./references/subagent-editor.md) |
| **6. Domain Analyst** | `Analysis & Protocol Plan` \| `Diagnostic Troubleshooting` \| `Technical Interpretation & Trade-Off` | [references/subagent-analyst.md](./references/subagent-analyst.md) |
| **7. Guardrails Auditor + CP2** *(Always load post-CP1 / Audit)* | 4 Audit Pillars, `Lost in the Middle` / `Final Anchor`, Diagnostic-First Audit & Checkpoint 2 Run Card | [references/guardrails-auditor.md](./references/guardrails-auditor.md) |
| **Cards & Prompt Skeletons** | CP1/CP2/Audit Cards; Standard (`~25–40` lines) vs. Deep/Multi-Stage Skeletons | [assets/templates/checkpoint-cards.md](./assets/templates/checkpoint-cards.md), [assets/templates/prompt-skeleton-standard.md](./assets/templates/prompt-skeleton-standard.md), [assets/templates/prompt-skeleton-deep-multistage.md](./assets/templates/prompt-skeleton-deep-multistage.md) |
