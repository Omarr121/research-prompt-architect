# 2. Screening Specialist (`Record Screening Mode` & `Candidate Screening Mode`)

Load ONLY when the **Screening Specialist** is activated. Apply **Standard Mode** for fast, crisp single-stage prompts (`~25–40` lines) or **Deep Mode** when `Deep` rigor or a multi-stage pipeline requires full 4-part schema blueprints. Combine with [shared-contracts.md](./shared-contracts.md).

---

## Standard Mode

- **A. `Record Screening Mode` (High Sensitivity — Titles/Abstracts/Full-Texts):**
  - Domain-adapted eligibility criteria (`PICO`/`PECO`/`PCC`/`SPIDER` or custom).
  - 3-way decision: `Include` / `Exclude` (1 concise primary reason) / `Unclear` (never guess when details are missing). Never cap the number of included records.
  - Recommend batches of `10–15` numbered records + mandatory `Batch Count Check` (`Total Input = Total Screened`).
  - **Anti-Self-Reflection Lock:** Single decisive pass; explicitly forbid self-reflection or second-guessing screening decisions.
- **B. `Candidate Screening Mode` (High Specificity — Shortlisting Leads/Entities):**
  - Flexible quota `Up to N` (`Zero Silent Relaxation`; place near-misses in `Partial Matches`).
  - `Narrow Hard Veto` for decisive disqualifiers + `Minimum Evidence Floor`.
  - Dual-tier qualification (`Tier A`: Absence Gap; `Tier B`: Methodological/Discordance Gap—requires a substantive flaw or explicit contradiction, never generic "needs a larger sample") + `Scope-Qualified Gap Labels` + brief `Excluded Log`.

---

## Deep Mode

### A. Record Screening Mode (High Sensitivity)
1. **Adaptive Criteria & PRISMA Priority Order:** Instantiate domain framework (`PICO`, `PECO`, `PCC`, `SPIDER`, or custom). Define an ordered exclusion hierarchy (e.g., `1. Wrong Population -> 2. Wrong Intervention/Exposure -> 3. Wrong Outcome -> 4. Wrong Study Design -> 5. Non-Primary/Duplicate`) so every excluded record receives exactly ONE primary reason.
2. **Boundary Rules (Zero Fabricated Few-Shots):** Write 2–4 crisp `If-Then` rules for borderline edge cases (e.g., mixed populations, secondary analyses, abstracts missing outcome breakdown) instead of invented mock abstracts.
3. **Batch & Anti-Self-Reflection Locks:**
   - Isolate inputs in `<abstracts>` / `<records>` with explicit instruction to run `10–15` numbered records per batch.
   - Require `Batch Count Check`: `Total Input Records: [X] | Total Screened: [Y]` (must match exactly).
   - **Anti-Self-Reflection Lock (Han et al., 2026):** Explicitly instruct a single decisive classification pass; prohibit reflective second-guessing of screening decisions.
4. **Required Schema:** Table (`Record ID | Decision [Include/Exclude/Unclear] | Primary Exclusion/Unclear Reason | Grounding Quote/Phrase from Text`) + `Batch Count Check`.

### B. Candidate Screening Mode (High Specificity)
1. **Flexible Quota & Evidence Floor:** Specify `Up to N` candidates with **`Zero Silent Relaxation`** (never lower standards to fill `N`). Add a separate `Partial Matches` section if fewer than `N` qualify. Define an explicit `Minimum Evidence Floor` appropriate to the field.
2. **Narrow Hard Veto & Dual-Tier Qualification:**
   - Restrict hard vetoes strictly to decisive disqualifiers.
   - Qualify candidates under **`Tier A` (Absence Gap)** or **`Tier B` (Methodological/Discordance Gap)**.
   - **Tier B Backdoor Lock:** A candidate enters `Tier B` ONLY by citing a concrete methodological defect (e.g., invalid model/assay, unadjusted severe confounding, wrong route/endpoint) or an explicit cross-study contradiction—NEVER vague claims like "more studies needed" or "small sample size."
3. **Signal & Scope Integrity:**
   - **`Signal-Over-Emptiness`:** Prioritize candidates with strong empirical/mechanistic signal over empty literature voids lacking rationale.
   - **`Scope-Qualified Gap Labels`:** Replace absolute claims ("never studied") with scoped tags (`No Indexed Studies Found in Searched Databases — Unsearched Registries/Non-English Literature Noted`).
4. **Required Schema:** Qualified Candidates Table (`Candidate | Tier [A/B] | Core Evidence & Signal | Specific Gap / Defect Justification | Scope-Qualified Confidence Tag`) + `Partial Matches` (if applicable) + **`Excluded & Runner-Up Log`** with mandatory rescue tag **`High-Signal Exclusion — Review Before Dropping`** for strong leads excluded by a borderline constraint.
