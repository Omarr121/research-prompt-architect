# Research Prompt Architect

A modular, domain-agnostic, model-agnostic agent skill for interactively designing or auditing **one copy-ready, high-rigor English prompt** for scientific and academic research across all disciplines.

Built with **progressive disclosure**, **two-stage human checkpoints**, **five specialist sub-agents (13 sub-modes)**, and **deterministic Python 3 verification tooling** (zero external dependencies).

---

## Key Features

- **Bilingual Interaction, English Deliverable:** Conducts all intake, checkpoints, diagnostics, and run cards in **English or Arabic**, while outputting the final prompt strictly in **English**.
- **Dual Entry Paths:**
  - **Build Path:** Adaptive intake → Checkpoint 1 approval → Specialist Sub-Agent(s) → Guardrails Audit → Checkpoint 2 Run Card.
  - **Audit Path:** Routes an existing user prompt directly to the **Guardrails Auditor** for diagnostic-first hardening.
- **Design Only (Zero Execution Drift):** Builds or audits the research prompt without prematurely executing the research task itself (unless explicitly requested after Checkpoint 2).
- **Model-Agnostic Portability:** Produces prompts that run cleanly across **Gemini, ChatGPT, Claude**, and other LLMs without platform lock-in.
- **Progressive Disclosure Architecture:** Loads only the specialist reference modules and templates needed for the active contract, keeping context lean.
- **Deterministic Mechanical Verification:** Ships with stdlib-only Python scripts to validate contracts, lint drafted prompts across 5 guardrail categories, and verify 100% structural and semantic fidelity.

---

## Core Operating Laws

1. **Language Rule:** Conversation happens in the user's language (Arabic or English); the final deliverable prompt is always in **English**.
2. **Design Only (Zero Execution Drift):** Never execute the underlying research task while building or auditing the prompt.
3. **Dynamic Instantiation:** Internal rules stay domain-agnostic and are dynamically instantiated with the exact terminology, endpoints, and registries of the user's discipline.
4. **Schema Enforcement Over Prose Sermons:** Critical guardrails are enforced via mandatory output fields and tables rather than repetitive prose warnings.
5. **Functional Role Prompting:** Uses grounded specialist roles (e.g., `Systematic Review Methodologist`, `Skeptical Grant Reviewer`) and bans gimmicky hype personas.
6. **Model-Agnostic Portability:** No platform-specific tool lock-in unless explicitly requested by the user.
7. **Embedded Inputs vs. Reusable Templates:** Wraps user-supplied text/criteria in clean delimiters (`<abstracts>`, `<source_text>`, `<user_draft>`, `---`), or emits explicit bracketed placeholders (`[PASTE ...]`) for reusable templates.

---

## Workflow Overview

### 1. Build Path (Default)

1. **Intake Strategist:** Performs silent gap analysis and asks at most **2 focused questions per turn** (up to 2–3 rounds) to lock in domain, task mode/sub-mode, depth mode, source mode, feasibility ceiling, novelty definition, and input/output format.
2. **Checkpoint 1 (Mandatory Approval Gate):** Displays a compact contract summary, the exact sub-agent sequence, and a domain blind-spot cue. Waits for user approval before generating the prompt.
3. **Specialist Sub-Agent(s):** Loads only the required module(s) for single-stage or multi-stage pipelines.
4. **Guardrails Auditor:** Runs deterministic mechanical checks (`DNI`, `SRC`, `ATT`, `SCH`, `HYG`) and attention-architecture optimization (`Lost in the Middle` protection + compact `Final Anchor`).
5. **Checkpoint 2 (Delivery + Run Card):** Delivers the single copy-ready English prompt along with a concise Run Card.

### 2. Audit Path (Existing Prompt Hardening)

When a user supplies an existing prompt to review, fix, or harden, the skill skips multi-round intake (unless the objective is unintelligible) and routes directly to **7. Guardrails Auditor** plus any matching specialist module.

---

## Specialist Sub-Agents & Routing Matrix

| Sub-Agent | Supported Sub-Modes | Reference Module |
| :--- | :--- | :--- |
| **Shared Contracts** *(Always loaded post-CP1 / Audit)* | `Closed-Book`, `Open-Book`, `Hybrid`, Multi-Stage Handoffs, Do-Not-Inject Blacklist | `references/shared-contracts.md` |
| **2. Screening Specialist** | `Record Screening Mode` \| `Candidate Screening Mode` | `references/subagent-screening.md` |
| **3. Ideation & Gap Strategist** | `Open Discovery Mode` \| `Targeted Design Mode` | `references/subagent-ideation.md` |
| **4. Literature Synthesizer** | `Extraction Mode` \| `Thematic Synthesis Mode` \| `Critical Appraisal Mode` | `references/subagent-literature.md` |
| **5. Scientific Editor** | `Polish & Condense` \| `Notes-to-Prose` \| `Peer-Review Rebuttal` | `references/subagent-editor.md` |
| **6. Domain Analyst** | `Analysis & Protocol Plan` \| `Diagnostic Troubleshooting` \| `Technical Interpretation & Trade-Off` | `references/subagent-analyst.md` |
| **7. Guardrails Auditor + CP2** *(Always loaded post-CP1 / Audit)* | 4 Audit Pillars, Attention Architecture, Diagnostic-First Audit, Checkpoint 2 Run Card | `references/guardrails-auditor.md` |

---

## Depth Modes & Source Mode Contracts

### Depth Modes
- **`Standard`:** Fast, crisp, ~25–40 line prompts for focused single-stage tasks.
- **`Deep`:** High-rigor prompts with full 4-pillar schemas and multi-stage handoff pipelines.

### Source Mode Contracts
- **`Closed-Book`:** Restricts the model strictly to user-attached files/text. Requires `Not Reported` for absent data; prohibits external lookups or links.
- **`Open-Book`:** Restricts evidence to peer-reviewed and domain-authoritative sources. Bans generic blogs/wikis, enforces tool-aware citations, and requires a 1-to-1 `Curated Reference List`.
- **`Hybrid`:** Enforces strict 3-way isolation separating (1) user-file facts, (2) external evidence, and (3) integrated synthesis.

---

## Repository Structure

```text
research-prompt-architect/
├── SKILL.md                                     # Core skill manifest, laws, intake & routing
├── assets/
│   └── templates/
│       ├── checkpoint-cards.md                  # CP1, CP2, and Audit card templates
│       ├── prompt-skeleton-standard.md          # Standard mode prompt skeleton (~25-40 lines)
│       └── prompt-skeleton-deep-multistage.md   # Deep & multi-stage pipeline skeleton
├── config/
│   ├── routing_matrix.json                      # Canonical routing & contract schema
│   └── fidelity_baseline.json                   # Semantic & structural fidelity baseline
├── references/
│   ├── shared-contracts.md                      # Source modes, handoffs, Do-Not-Inject blacklist
│   ├── guardrails-auditor.md                    # 4 audit pillars, attention rules, CP2 Run Card
│   ├── subagent-screening.md                    # Record & Candidate Screening rules
│   ├── subagent-ideation.md                     # Open Discovery & Targeted Design rules
│   ├── subagent-literature.md                   # Extraction, Thematic Synthesis, Critical Appraisal
│   ├── subagent-editor.md                       # Polish & Condense, Notes-to-Prose, Rebuttal
│   └── subagent-analyst.md                      # Protocol Plan, Troubleshooting, Trade-Offs
├── scripts/
│   ├── route_contract.py                        # Contract validator & progressive-disclosure router
│   ├── audit_prompt.py                          # Pre-delivery deterministic guardrails linter
│   └── verify_fidelity.py                       # Semantic & structural fidelity verifier
└── tests/
    └── test_skill_tooling.py                    # End-to-end unittest suite (156+ combinations)
```

---

## Installation & Usage

### Using as an Agent Skill
1. Download or clone this repository.
2. Import the `research-prompt-architect/` folder (or upload the `.zip` archive) into your compatible AI assistant's Skills / Extensions manager.
3. Trigger the skill naturally in **English** or **Arabic**.

### Example Prompts

**Build Path (English):**
> "Help me build a deep research prompt to screen clinical trial abstracts and identify methodological gaps in oncology."

**Build Path (Arabic):**
> "ساعدني في بناء برومبت بحثي عميق لاستخراج البيانات وتقييم جودة الدراسات السريرية من ملفات PDF مرفقة فقط."

**Audit Path:**
> "Audit and harden this literature review prompt so it stops hallucinating citations and enforces a strict extraction table: [paste your prompt]"

---

## Deterministic CLI Tooling & Verification

All scripts use **Python 3 Standard Library only** (no `pip install` required). Run commands from inside the `research-prompt-architect/` directory using `python3 -B` to keep the tree free of `__pycache__`.

### 1. Validate a Contract & Resolve Files to Load
```bash
python3 -B scripts/route_contract.py \
  --entry-path build \
  --task-mode screening \
  --sub-mode record_screening \
  --depth-mode deep \
  --source-mode closed_book \
  --input-mode template
```

For a **multi-stage pipeline**, pass `--stages`:
```bash
python3 -B scripts/route_contract.py \
  --entry-path build \
  --stages "screening:candidate_screening,ideation:targeted_design" \
  --depth-mode deep \
  --source-mode hybrid \
  --input-mode embedded
```

### 2. Run Pre-Delivery Guardrails Audit
Lints a drafted English prompt against the active contract and outputs a structured JSON Pass/Fail report:
```bash
python3 -B scripts/audit_prompt.py \
  --prompt-file path/to/draft_prompt.md \
  --entry-path build \
  --task-mode literature \
  --sub-mode critical_appraisal \
  --depth-mode deep \
  --source-mode open_book \
  --input-mode template
```

**Automated Audit Categories:**
- **`DNI`** — Do-Not-Inject Blacklist violations (polarity-aware clause scanning).
- **`SRC`** — Source Mode compliance (`Closed-Book`, `Open-Book`, `Hybrid`).
- **`ATT`** — Attention Architecture (`Lost in the Middle` delimiters, placeholders, model-agnostic portability, functional role, compact 2–3 line `Final Anchor`).
- **`SCH`** — Mode-specific schema enforcement across all 5 sub-agents / 13 sub-modes, multi-stage handoffs, and English deliverable compliance.
- **`HYG`** — Length, token telemetry, Standard Mode bloat detection, and duplicate-block checks.

### 3. Verify Skill Fidelity
Proves valid YAML frontmatter, 100% preservation of semantic anchors and lock tags, zero broken internal links, and a clutter-free skill tree:
```bash
python3 -B scripts/verify_fidelity.py
```

### 4. Run the Full Test Suite
Covers all 156 single-stage routing combinations, canonical multi-stage pipelines, passing/sabotaged prompt audits, and fidelity checks:
```bash
python3 -B -m unittest discover -s tests -p "test_*.py" -v
```

---

## Requirements

- **Runtime:** Any LLM/agent platform supporting `SKILL.md` skills (works in both tool-enabled and text-only runtimes via the manual fallback routing table).
- **Optional Local Verification:** Python 3.8+ (Standard Library only).

---

## License

Add your preferred license (e.g., MIT) here.
