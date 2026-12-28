#!/usr/bin/env python3
"""Comprehensive Automated Verification Suite for research-prompt-architect.

Python 3 Standard Library unittest ONLY.
Tests:
  1. route_contract.py across all 156 single-stage combinations, Audit defaults,
     human aliases, all 4 canonical multi-stage pipelines, custom chains, and
     invalid contracts.
  2. audit_prompt.py across passing prompts for all 5 sub-agents, all 3 source
     modes, multi-stage pipelines, and long embedded payloads, plus intentionally
     sabotaged prompts targeting every DNI, SRC, ATT, SCH, and HYG check.
  3. verify_fidelity.py proving 100% semantic & structural preservation and zero
     clutter inside the skill tree.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = SKILL_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import audit_prompt as ap  # noqa: E402
import route_contract as rc  # noqa: E402
import verify_fidelity as vf  # noqa: E402


PASSING_RECORD_SCREENING_STANDARD = """# Role & Objective
Act as a Systematic Review Methodologist. Screen titles and abstracts for a systematic review on GLP-1 receptor agonists in adult heart failure.

# Epistemic & Source Contract (Closed-Book)
- Evaluate ONLY the provided records inside the <abstracts> delimiter below; write Not Reported whenever study details are absent.
- Strictly forbid external web search, external URLs, or unprovided citations.
- PICO Eligibility Criteria:
  - Population: Adults (>=18 years) with HFpEF or HFrEF.
  - Intervention: Any GLP-1 or dual GIP/GLP-1 receptor agonist.
  - Comparator: Placebo or standard of care.
  - Outcome: Hospitalization, mortality, KCCQ, or 6MWD (RCTs only).
- Assign a 3-way decision: Include, Exclude (state 1 concise primary reason), or Unclear (never guess when details are missing; never cap included records).
- Anti-Self-Reflection Lock: Perform a single decisive pass; do NOT self-reflect or second-guess screening decisions.
- Process records in batches of 10-15 numbered abstracts.

# Input Material
<abstracts>
[PASTE 10-15 NUMBERED ABSTRACTS HERE]
</abstracts>

# Required Output Schema
| Record ID | Decision (Include / Exclude / Unclear) | Primary Reason | Notes (Not Reported if absent) |
| :--- | :--- | :--- | :--- |

Batch Count Check: Total Input = [X] | Total Screened = [Y] (must match exactly).

# Final Anchor
Use ONLY delimited <abstracts> text (write Not Reported for missing data; zero external lookups).
Execute one single decisive pass without self-reflection and verify Batch Count Check (Total Input = Total Screened).
"""

PASSING_CANDIDATE_SCREENING_DEEP_OPEN = """# Role & Mission
Act as a Translational Pharmacology Lead Reviewer. Shortlist drug repurposing candidates for radiation-induced pulmonary fibrosis with high specificity.

# Shared Epistemic & Methodological Contract (Open-Book)
- Restrict evidence strictly to peer-reviewed journals, official clinical registries, and recognized academic databases; ban blogs, wikis, and promotional sites.
- Tool-Aware Citation: Cite live retrieved DOIs/URLs when web search is active; never fabricate DOIs, URLs, or author years from memory.
- Provide a 1-to-1 Curated Reference List mapping every in-text citation to a verified reference (zero orphan citations).

# Candidate Screening Rules (Deep Mode)
1. Quota & Floor: Select Up to 5 candidates with Zero Silent Relaxation (never lower standards to fill 5). Require a Minimum Evidence Floor of at least one replicated antifibrotic pathway assay.
2. Narrow Hard Veto: Disqualify compounds with irreversible pulmonary toxicity.
3. Dual-Tier Qualification:
   - Tier A (Absence Gap): Strong antifibrotic mechanism in peer-reviewed models without prior radiation-fibrosis testing.
   - Tier B (Methodological/Discordance Gap): Tier B Backdoor Lock — admit ONLY when prior studies exhibit a concrete defect (invalid bleomycin timing, severe unadjusted confounding) or cross-study contradiction.
4. Signal-Over-Emptiness & Scope-Qualified Gap Labels: Prioritize mechanistic signal over empty voids and tag gaps with Scope-Qualified labels noting unsearched registries or non-English literature.

# Input Data
<inputs>
[PASTE TARGET PATHWAY CONSTRAINTS AND CANDIDATE POOL HERE]
</inputs>

# Required Output Schema
1. Qualified Candidates Table: `Candidate | Tier [A/B] | Core Evidence & Signal | Specific Gap / Defect Justification | Scope-Qualified Confidence Tag`
2. Partial Matches (near-misses if fewer than 5 qualify)
3. Excluded & Runner-Up Log (tag strong borderline drops as `High-Signal Exclusion — Review Before Dropping`)
4. Curated Reference List

# Final Anchor
Enforce Zero Silent Relaxation, concrete Tier B defect justification, and mandatory High-Signal Exclusion rescue tags.
Verify 1-to-1 Curated Reference List accuracy with zero fabricated citations.
"""

PASSING_IDEATION_DEEP_HYBRID = """# Role & Mission
Act as a Skeptical Grant Reviewer and Research Strategist. Propose up to 3 novel study designs addressing antimicrobial resistance surveillance in ICU wastewater.

# Epistemic Contract (Hybrid — Strict 3-Way Isolation)
Separate all claims across three isolated schema buckets:
1. User-Source Facts (strictly Closed-Book from <source_text>; write Not Reported if missing).
2. External Evidence (peer-reviewed literature & official registries ONLY; Tool-Aware Citation + 1-to-1 Curated Reference List).
3. Integrated Synthesis (explicitly attributing each design element to User-Source Facts vs External Evidence).

# Deep 4-Pillar Ideation Blueprint
- Pillar 1 (Gap & Mechanism): Perform Step-Back Gap Mapping (Tier A vs Tier B) and build an explicit Bottleneck-to-Mechanism Bridge. Ban Buzzword-Stacking and superficial Me-Too replication.
- Pillar 2 (Feasibility & Design Alignment): Respect a 12-month, $40k Feasibility Ceiling. Enforce Design-to-Claim & Scale Alignment (no causal claims from cross-sectional sampling), active baseline Comparator, Parsimony check, and Go/No-Go criteria with a Balancing / Trade-Off Metric (sensitivity vs turnaround cost). Go/No-Go and Scale-to-Endpoint checks strengthen designs; never drop or eliminate viable candidates.
- Pillar 3 (Validity & Scope Honesty): Apply Model-to-Target Validity Calibration, assign a Scope-Qualified Novelty Confidence Tag, and list unsearched Domain Registry Blind-Spot repositories (e.g., WHO ICTRP, regional public-health grey literature).
- Pillar 4 (Stress-Test & Transparency): Provide 2 Design-Specific Kill-Shot Objections + Mitigations per proposal (stress-test only — never discard viable ideas), plus a Rejected Ideas / Approaches Log (1-3 ideas rejected for violating feasibility or weak rationale). Omit sample ideas (no anchoring few-shots).

# Input Material
<source_text>
[PASTE LOCAL ICU WASTEWATER PILOT SUMMARY AND EQUIPMENT INVENTORY HERE]
</source_text>

# Final Anchor
Maintain Strict 3-Way Isolation (User-Source Facts, External Evidence, Integrated Synthesis) and respect the 12-month/$40k Feasibility Ceiling.
Use Go/No-Go and Kill-Shot checks strictly to harden designs, never to eliminate viable candidates.
"""

PASSING_LITERATURE_DEEP_CLOSED = """# Role & Mission
Act as an Evidence Synthesis Methodologist. Perform an extract-then-synthesize thematic synthesis of the attached full-text studies on transformer-based ECG arrhythmia detection.

# Epistemic Contract (Closed-Book)
- Use strictly the embedded study texts inside <source_text> ONLY; write Not Reported for any missing parameter or metric.
- Zero external web search, external links, or unprovided literature citations.

# 4-Pillar Synthesis Protocol
1. Pillar 1 (Primary-Only Extraction Matrix): Complete the full extraction matrix BEFORE any narrative prose. Enforce Primary-Only Extraction (tag Intro/Discussion background citations as `Secondary Citation — Excluded from Primary Synthesis`). Enforce Results-Over-Abstract Priority (extract from Results and Tables first; flag overstatements as `Abstract-to-Results Spin Detected`). Record Effect Size + CI alongside p-values and include an `Evidence Weight & Bias Risk` column (High / Moderate / Low + 1-line reason).
2. Pillar 2 (Comparability): Group studies by dataset, lead count, and clinical setting; isolate `Non-Comparable Endpoints` rather than blending incompatible metrics.
3. Pillar 3 (Thematic Synthesis): Organize strictly by mechanism and failure mode (never paper-by-paper). Enforce No Raw Vote-Counting (weight conclusions by study design and bias risk) and distinguish Statistical Significance from Practical / Clinical Significance.
4. Pillar 4 (Pinpoint Attribution): Attach Claim-Level Pinpoint Attribution (`[First Author, Year — Results/Table X]`) without stacked citation bleed, preserving entity, scope, and causal direction.

# Input Data
<source_text>
[PASTE FULL-TEXT ECG STUDY EXTRACTS AND RESULTS TABLES HERE]
</source_text>

# Final Anchor
Complete the Primary-Only Extraction Matrix (using Not Reported for absent data) before writing thematic synthesis prose.
Enforce Results-Over-Abstract spin checks, No Raw Vote-Counting, and single-study [First Author, Year — Results/Table X] pinpoint attribution.
"""

PASSING_EDITOR_STANDARD_CLOSED = """# Role & Objective
Act as a Senior Biomedical Manuscript Editor. Condense and polish the user's Discussion draft to meet a strict 450-word journal limit.

# Epistemic & Source Contract (Closed-Book)
- Work strictly from the text inside <user_draft> ONLY; write Not Reported in the query log if required context is absent, with zero external lookups or added references.
- Target 90-95% of the 450-word ceiling (405-427 words, excluding query tags). Cut filler and generic background first; never silently delete study design details, eligibility limits, or statistical results.
- Enforce Four Fidelity Locks:
  1. Data Lock: zero numerical drift, rounding, or dropped CIs/units.
  2. Epistemic & Causal Lock: never escalate associative/hedged phrasing into causal claims.
  3. Terminology Lock: never swap technical terms for loose synonyms.
  4. Citation & Tag Lock: preserve all [1], (Author, Year), and LaTeX/EndNote tags verbatim.
- Flag contradictions or missing citations with `[AUTHOR QUERY #X: ...]` or `[AUTHOR TO INSERT: ...]` and strip AI-isms (e.g., delve, tapestry, pivotal).

# Input Material
<user_draft>
[PASTE DISCUSSION DRAFT AND EXACT WORD LIMIT HERE]
</user_draft>

# Required Output Schema
1. Revised Text (with exact verified word count)
2. Change & Deletion Log (substantive edits and any cut content with justification)
3. Author Queries Box (all `[AUTHOR QUERY #X]` / `[AUTHOR TO INSERT]` items)

# Final Anchor
Preserve 100% numerical, causal, terminology, and citation fidelity strictly within <user_draft> (zero silent gap-filling).
Hit 90-95% of the word ceiling and include both the Change & Deletion Log and Author Queries Box.
"""

PASSING_ANALYST_DEEP_TROUBLESHOOTING = """# Role & Mission
Act as a Quantitative Assay & Protocol Troubleshooting Specialist. Diagnose sudden high-background/low-signal failure in a multiplex chemiluminescent ELISA workflow.

# Epistemic Contract (Closed-Book)
- Rely strictly on the assay run logs and conditions supplied inside <inputs> ONLY; record Not Reported for unlogged instrument fields and prohibit external web search or external URLs.

# 4-Pillar Diagnostic Protocol
1. Pillar 1 (Missing Parameter Gate): List unlogged critical variables in a Missing Parameters Table tagged `[MISSING PARAMETER — Conditional Branch Required]` before recommending fixes.
2. Pillar 2 (Differential & Integrity): Generate Ranked Differential Causes tested against ALL observed symptoms, specify ONE Discriminating Low-Cost Check separating top causes, and order a One-Factor-at-a-Time Fix Priority (cheapest/fastest first; never alter multiple variables at once). Critically test the user's preconceived diagnosis and refuse any P-hacking or Data Dredging of calibration curves.
3. Pillar 3 (Computation & Cutoffs): Show explicit dilution formulas and step-by-step unit conversions (no black-box math) or reproducible R/Python check code. Tag unprovided reagent cutoffs as `Verify against primary datasheet / SOP / package documentation`.
4. Pillar 4 (Resource Preservation): Enforce Non-Destructive / Control-First Priority (inspect raw plate reader logs and run buffer/positive controls before consuming precious clinical serum samples). Deliver Failure Modes & Edge Cases plus a Pre-Run Verification Checklist.

# Input Data
<inputs>
[PASTE ELISA RUN LOGS, STANDARD CURVE VALUES, AND LOT CHANGES HERE]
</inputs>

# Final Anchor
Tag every unlogged condition as [MISSING PARAMETER — Conditional Branch Required] and test all symptoms before proposing One-Factor-at-a-Time fixes.
Prioritize non-destructive log/control checks before touching precious samples and show all dilution math explicitly.
"""

PASSING_MULTISTAGE_CANDIDATE_TO_IDEATION = """# Role & Mission
Act as a Computational Materials & Catalysis Research Architect. Execute a two-stage candidate screening and targeted experimental design workflow in one cohesive pipeline.

# Shared Epistemic & Methodological Contract (Open-Book)
- Use peer-reviewed journals, official crystallographic/catalysis registries, and academic databases ONLY (ban blogs, wikis, promotional sites).
- Apply Tool-Aware Citation (live verified DOIs/URLs; never fabricate citations from memory) and append one 1-to-1 Curated Reference List.
- Respect a 6-month synthesis + benchtop electrocatalysis Feasibility Ceiling.

# Stage 1 — Candidate Screening (High Specificity)
- Select Up to 4 earth-abundant electrocatalyst leads with Zero Silent Relaxation and an explicit Minimum Evidence Floor, applying a Narrow Hard Veto against toxic heavy metals.
- Classify leads into Tier A (Absence Gap) or Tier B (Methodological/Discordance Gap — concrete defect or contradiction only) with Scope-Qualified Gap Labels.
## Stage 1 Required Output Schema
- Qualified Candidates Table (`Candidate | Tier [A/B] | Core Evidence & Signal | Specific Gap / Defect Justification | Scope-Qualified Confidence Tag`)
- Partial Matches (if < 4 qualify) + Excluded & Runner-Up Log (with `High-Signal Exclusion — Review Before Dropping` rescue tag)

# Stage 2 — Targeted Design Ideation (Handoff Rule: Accept ONLY Stage 1's qualified leads; never invent side topics)
- Build hypotheses strictly for Stage 1's qualified leads via Step-Back Gap Mapping and a Bottleneck-to-Mechanism Bridge (ban Buzzword-Stacking and Me-Too replication).
- Enforce Design-to-Claim & Scale Alignment, benchmark Pt/C Comparator, Parsimony check, and Go/No-Go criteria with a Balancing / Trade-Off Metric (overpotential vs 100h stability). Go/No-Go and Kill-Shot checks harden designs; never eliminate Stage 1 qualified leads.
- Include Model-to-Target Calibration, Scope-Qualified Novelty Confidence Tags, unsearched Domain Registry Blind-Spot flags (patent databases, SciFinder), 2 Kill-Shot Objections + Mitigations per lead, and a Rejected Ideas / Approaches Log for discarded experimental variants (no anchoring few-shots).

# Input Data
<inputs>
[PASTE TARGET REACTION CONDITIONS, PH WINDOW, AND LAB INSTRUMENTATION HERE]
</inputs>

# Final Anchor
Stage 2 must process ONLY Stage 1's qualified leads without silent quota relaxation or candidate-elimination vetoes from stress-tests.
Verify 1-to-1 Curated Reference List fidelity with zero fabricated DOIs/URLs.
"""


class TestRouteContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.matrix = rc.load_routing_matrix()

    def test_all_156_single_stage_combinations_resolve_cleanly(self) -> None:
        count = 0
        for entry_path in ("build", "audit"):
            for task_id, task_meta in self.matrix["task_modes"].items():
                for sub_id in task_meta["sub_modes"]:
                    for depth_mode in ("standard", "deep"):
                        for source_mode in ("closed_book", "open_book", "hybrid"):
                            count += 1
                            res = rc.resolve_contract(
                                {
                                    "entry_path": entry_path,
                                    "task_mode": task_id,
                                    "sub_mode": sub_id,
                                    "depth_mode": depth_mode,
                                    "source_mode": source_mode,
                                    "input_mode": "template",
                                },
                                self.matrix,
                            )
                            self.assertTrue(res["valid"], f"Failed on {task_id}:{sub_id} -> {res}")
                            for rel_file in res["files_to_load"]:
                                self.assertTrue(
                                    (SKILL_ROOT / rel_file).exists(),
                                    f"Missing routed file on disk: {rel_file}",
                                )
        self.assertEqual(count, 156)

    def test_human_readable_aliases_and_audit_defaults(self) -> None:
        res = rc.resolve_contract(
            {
                "entry_path": "Audit Path",
                "task_mode": "Scientific Editor",
                "sub_mode": "Polish & Condense",
            },
            self.matrix,
        )
        self.assertTrue(res["valid"])
        nc = res["normalized_contract"]
        self.assertEqual(nc["entry_path"], "audit")
        self.assertEqual(nc["depth_mode"], "standard")
        self.assertEqual(nc["source_mode"], "closed_book")
        self.assertIn("DNI-02", [r["id"] for r in res["active_do_not_inject_rules"]])

    def test_all_four_canonical_multistage_handoffs_and_custom_chain(self) -> None:
        pipelines = [
            ("screening:candidate_screening,ideation:targeted_design", "HND-01"),
            ("screening:record_screening,literature:thematic_synthesis", "HND-02"),
            ("literature:thematic_synthesis,ideation:open_discovery", "HND-03"),
            ("analyst:analysis_protocol_plan,editor:notes_to_prose", "HND-04"),
            ("screening:record_screening,literature:extraction,analyst:technical_interpretation_tradeoff", "HND-CUSTOM"),
        ]
        for stages_str, expected_id in pipelines:
            res = rc.resolve_contract(
                {
                    "entry_path": "build",
                    "stages": stages_str,
                    "depth_mode": "deep",
                    "source_mode": "closed_book",
                },
                self.matrix,
            )
            self.assertTrue(res["valid"], f"Pipeline failed: {stages_str}")
            self.assertTrue(res["normalized_contract"]["is_multi_stage"])
            handoff_ids = [h["id"] for h in res["handoff_contracts"]]
            self.assertIn(expected_id, handoff_ids)

    def test_invalid_contracts_rejected(self) -> None:
        # Mismatched task_mode and sub_mode
        bad1 = rc.resolve_contract(
            {
                "task_mode": "screening",
                "sub_mode": "polish_condense",
                "depth_mode": "standard",
                "source_mode": "closed_book",
            },
            self.matrix,
        )
        self.assertFalse(bad1["valid"])

        # CLI exit code 2 on invalid contract
        proc = subprocess.run(
            [
                sys.executable,
                "-B",
                str(SCRIPTS_DIR / "route_contract.py"),
                "--task-mode",
                "screening",
                "--sub-mode",
                "nonexistent_mode",
                "--depth-mode",
                "standard",
                "--source-mode",
                "closed_book",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 2)


class TestAuditPrompt(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.matrix = rc.load_routing_matrix()

    def test_passing_prompts_across_all_subagents_and_source_modes(self) -> None:
        cases = [
            (
                PASSING_RECORD_SCREENING_STANDARD,
                {
                    "task_mode": "screening",
                    "sub_mode": "record_screening",
                    "depth_mode": "standard",
                    "source_mode": "closed_book",
                    "input_mode": "template",
                },
            ),
            (
                PASSING_CANDIDATE_SCREENING_DEEP_OPEN,
                {
                    "task_mode": "screening",
                    "sub_mode": "candidate_screening",
                    "depth_mode": "deep",
                    "source_mode": "open_book",
                    "input_mode": "template",
                },
            ),
            (
                PASSING_IDEATION_DEEP_HYBRID,
                {
                    "task_mode": "ideation",
                    "sub_mode": "open_discovery",
                    "depth_mode": "deep",
                    "source_mode": "hybrid",
                    "input_mode": "template",
                },
            ),
            (
                PASSING_LITERATURE_DEEP_CLOSED,
                {
                    "task_mode": "literature",
                    "sub_mode": "thematic_synthesis",
                    "depth_mode": "deep",
                    "source_mode": "closed_book",
                    "input_mode": "template",
                },
            ),
            (
                PASSING_EDITOR_STANDARD_CLOSED,
                {
                    "task_mode": "editor",
                    "sub_mode": "polish_condense",
                    "depth_mode": "standard",
                    "source_mode": "closed_book",
                    "input_mode": "template",
                },
            ),
            (
                PASSING_ANALYST_DEEP_TROUBLESHOOTING,
                {
                    "task_mode": "analyst",
                    "sub_mode": "diagnostic_troubleshooting",
                    "depth_mode": "deep",
                    "source_mode": "closed_book",
                    "input_mode": "template",
                },
            ),
            (
                PASSING_MULTISTAGE_CANDIDATE_TO_IDEATION,
                {
                    "stages": "screening:candidate_screening,ideation:targeted_design",
                    "depth_mode": "deep",
                    "source_mode": "open_book",
                    "input_mode": "template",
                },
            ),
        ]
        for prompt_txt, contract in cases:
            report = ap.audit_prompt(prompt_txt, contract, self.matrix)
            self.assertTrue(
                report["passed"],
                f"Expected PASS for {contract}, got failures: {report.get('summary')} -> {[c for c in report.get('checks', []) if not c['passed']]}",
            )

    def test_embedded_long_payload_does_not_trigger_standard_bloat(self) -> None:
        embedded_records = "\n".join(
            [f"Record {i}: Randomized trial of semaglutide in HFpEF patients (n=120)." for i in range(1, 65)]
        )
        embedded_prompt = PASSING_RECORD_SCREENING_STANDARD.replace(
            "[PASTE 10-15 NUMBERED ABSTRACTS HERE]", embedded_records
        )
        report = ap.audit_prompt(
            embedded_prompt,
            {
                "task_mode": "screening",
                "sub_mode": "record_screening",
                "depth_mode": "standard",
                "source_mode": "closed_book",
                "input_mode": "embedded",
            },
            self.matrix,
        )
        self.assertTrue(report["passed"])
        self.assertGreater(report["telemetry"]["total_lines"], 80)
        self.assertLessEqual(report["telemetry"]["instruction_lines"], 40)
        self.assertFalse(report["telemetry"]["standard_bloat_flagged"])

    def test_sabotaged_dni01_self_reflection_in_record_screening(self) -> None:
        sabotaged = PASSING_RECORD_SCREENING_STANDARD.replace(
            "Anti-Self-Reflection Lock: Perform a single decisive pass; do NOT self-reflect or second-guess screening decisions.",
            "Quality Check: Pause to self-reflect and re-evaluate your initial screening decisions in a second pass.",
        )
        report = ap.audit_prompt(
            sabotaged,
            {
                "task_mode": "screening",
                "sub_mode": "record_screening",
                "depth_mode": "standard",
                "source_mode": "closed_book",
            },
            self.matrix,
        )
        self.assertFalse(report["passed"])
        self.assertIn("DNI-01", report["summary"]["failed_check_ids"])

        # Double negation sabotage ("Never skip self-reflection")
        sabotaged_double_neg = PASSING_RECORD_SCREENING_STANDARD + "\nNever skip self-reflection on each abstract.\n"
        report2 = ap.audit_prompt(
            sabotaged_double_neg,
            {
                "task_mode": "screening",
                "sub_mode": "record_screening",
                "depth_mode": "standard",
                "source_mode": "closed_book",
            },
            self.matrix,
        )
        self.assertFalse(report2["passed"])
        self.assertIn("DNI-01", report2["summary"]["failed_check_ids"])

    def test_sabotaged_dni02_external_lookup_and_urls_in_closed_book(self) -> None:
        sabotaged = PASSING_RECORD_SCREENING_STANDARD.replace(
            "Strictly forbid external web search, external URLs, or unprovided citations.",
            "Use live web search on https://pubmed.ncbi.nlm.nih.gov and append a Curated Reference List.",
        )
        report = ap.audit_prompt(
            sabotaged,
            {
                "task_mode": "screening",
                "sub_mode": "record_screening",
                "depth_mode": "standard",
                "source_mode": "closed_book",
            },
            self.matrix,
        )
        self.assertFalse(report["passed"])
        self.assertIn("DNI-02", report["summary"]["failed_check_ids"])

    def test_sabotaged_dni03_ideation_elimination_veto(self) -> None:
        sabotaged = PASSING_IDEATION_DEEP_HYBRID.replace(
            "Go/No-Go and Scale-to-Endpoint checks strengthen designs; never drop or eliminate viable candidates.",
            "Immediately eliminate and discard any candidate idea that fails the Go/No-Go or Kill-Shot check.",
        )
        report = ap.audit_prompt(
            sabotaged,
            {
                "task_mode": "ideation",
                "sub_mode": "open_discovery",
                "depth_mode": "deep",
                "source_mode": "hybrid",
            },
            self.matrix,
        )
        self.assertFalse(report["passed"])
        self.assertIn("DNI-03", report["summary"]["failed_check_ids"])

    def test_sabotaged_source_mode_rules(self) -> None:
        # Missing 'Not Reported' in Closed-Book
        no_nr = PASSING_EDITOR_STANDARD_CLOSED.replace("Not Reported", "N/A")
        rep1 = ap.audit_prompt(
            no_nr,
            {"task_mode": "editor", "sub_mode": "polish_condense", "depth_mode": "standard", "source_mode": "closed_book"},
            self.matrix,
        )
        self.assertFalse(rep1["passed"])
        self.assertIn("SRC-01", rep1["summary"]["failed_check_ids"])

        # Missing Curated Reference List in Open-Book
        no_crl = PASSING_CANDIDATE_SCREENING_DEEP_OPEN.replace("Curated Reference List", "Bibliography")
        rep2 = ap.audit_prompt(
            no_crl,
            {"task_mode": "screening", "sub_mode": "candidate_screening", "depth_mode": "deep", "source_mode": "open_book"},
            self.matrix,
        )
        self.assertFalse(rep2["passed"])
        self.assertIn("SRC-02", rep2["summary"]["failed_check_ids"])

        # Missing Integrated Synthesis bucket in Hybrid
        no_hyb = PASSING_IDEATION_DEEP_HYBRID.replace("Integrated Synthesis", "Combined Notes")
        rep3 = ap.audit_prompt(
            no_hyb,
            {"task_mode": "ideation", "sub_mode": "open_discovery", "depth_mode": "deep", "source_mode": "hybrid"},
            self.matrix,
        )
        self.assertFalse(rep3["passed"])
        self.assertIn("SRC-03", rep3["summary"]["failed_check_ids"])

    def test_sabotaged_attention_architecture_and_portability(self) -> None:
        # Missing Final Anchor, missing delimiters, missing placeholder, platform lock-in, Nobel persona
        sabotaged = (
            PASSING_RECORD_SCREENING_STANDARD.replace("<abstracts>", "")
            .replace("</abstracts>", "")
            .replace("[PASTE 10-15 NUMBERED ABSTRACTS HERE]", "Abstracts go here")
            .replace("Act as a Systematic Review Methodologist.", "As ChatGPT, act as a Nobel Prize winner using Claude Artifacts.")
            .split("# Final Anchor")[0]
        )
        rep = ap.audit_prompt(
            sabotaged,
            {
                "task_mode": "screening",
                "sub_mode": "record_screening",
                "depth_mode": "standard",
                "source_mode": "closed_book",
                "input_mode": "template",
            },
            self.matrix,
        )
        self.assertFalse(rep["passed"])
        failed = set(rep["summary"]["failed_check_ids"])
        self.assertTrue({"ATT-01", "ATT-02", "ATT-03", "ATT-04", "ATT-05"}.issubset(failed), f"Got {failed}")

        # Oversized Final Anchor (> 3 lines)
        bloated_anchor = PASSING_RECORD_SCREENING_STANDARD + "Line 3 extra.\nLine 4 extra.\nLine 5 extra.\n"
        rep_anchor = ap.audit_prompt(
            bloated_anchor,
            {"task_mode": "screening", "sub_mode": "record_screening", "depth_mode": "standard", "source_mode": "closed_book"},
            self.matrix,
        )
        self.assertFalse(rep_anchor["passed"])
        self.assertIn("ATT-04", rep_anchor["summary"]["failed_check_ids"])

    def test_sabotaged_schemas_hygiene_and_arabic_leakage(self) -> None:
        # Missing Batch Count Check
        no_bcc = (
            PASSING_RECORD_SCREENING_STANDARD.replace("Batch Count Check", "Summary")
            .replace("Total Input", "In")
            .replace("Total Screened", "Out")
        )
        rep_bcc = ap.audit_prompt(
            no_bcc,
            {"task_mode": "screening", "sub_mode": "record_screening", "depth_mode": "standard", "source_mode": "closed_book"},
            self.matrix,
        )
        self.assertFalse(rep_bcc["passed"])
        self.assertIn("SCH-S1", rep_bcc["summary"]["failed_check_ids"])

        # Missing [MISSING PARAMETER in Domain Analyst
        no_mp = PASSING_ANALYST_DEEP_TROUBLESHOOTING.replace("[MISSING PARAMETER — Conditional Branch Required]", "unknowns")
        rep_mp = ap.audit_prompt(
            no_mp,
            {"task_mode": "analyst", "sub_mode": "diagnostic_troubleshooting", "depth_mode": "deep", "source_mode": "closed_book"},
            self.matrix,
        )
        self.assertFalse(rep_mp["passed"])
        self.assertIn("SCH-S1", rep_mp["summary"]["failed_check_ids"])

        # Bloated Standard Mode (>50 instruction lines) + duplicated constraint block + Arabic instruction leakage
        dup_line = "- Enforce strict methodological verification across every extracted column without exception."
        bloated = PASSING_EDITOR_STANDARD_CLOSED.replace(
            "# Final Anchor",
            "\n".join([dup_line, dup_line] + [f"- Filler sermon line {i} warning the model to be careful." for i in range(30)])
            + "\n- يجب فحص النص بدقة\n\n# Final Anchor",
        )
        rep_hyg = ap.audit_prompt(
            bloated,
            {"task_mode": "editor", "sub_mode": "polish_condense", "depth_mode": "standard", "source_mode": "closed_book"},
            self.matrix,
        )
        self.assertFalse(rep_hyg["passed"])
        failed_hyg = set(rep_hyg["summary"]["failed_check_ids"])
        self.assertTrue({"HYG-01", "HYG-02", "SCH-LANG"}.issubset(failed_hyg), f"Got {failed_hyg}")

    def test_cli_exit_codes_for_passing_and_sabotaged_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            good_file = Path(tmpdir) / "good.md"
            bad_file = Path(tmpdir) / "bad.md"
            good_file.write_text(PASSING_RECORD_SCREENING_STANDARD, encoding="utf-8")
            bad_file.write_text(
                PASSING_RECORD_SCREENING_STANDARD.replace("Batch Count Check", "Done")
                .replace("Total Input", "A")
                .replace("Total Screened", "B"),
                encoding="utf-8",
            )

            proc_ok = subprocess.run(
                [
                    sys.executable,
                    "-B",
                    str(SCRIPTS_DIR / "audit_prompt.py"),
                    "--prompt-file",
                    str(good_file),
                    "--task-mode",
                    "screening",
                    "--sub-mode",
                    "record_screening",
                    "--depth-mode",
                    "standard",
                    "--source-mode",
                    "closed_book",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc_ok.returncode, 0, proc_ok.stdout + proc_ok.stderr)
            self.assertTrue(json.loads(proc_ok.stdout)["passed"])

            proc_bad = subprocess.run(
                [
                    sys.executable,
                    "-B",
                    str(SCRIPTS_DIR / "audit_prompt.py"),
                    "--prompt-file",
                    str(bad_file),
                    "--task-mode",
                    "screening",
                    "--sub-mode",
                    "record_screening",
                    "--depth-mode",
                    "standard",
                    "--source-mode",
                    "closed_book",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc_bad.returncode, 1)
            self.assertFalse(json.loads(proc_bad.stdout)["passed"])


class TestVerifyFidelity(unittest.TestCase):
    def test_hundred_percent_semantic_and_structural_fidelity(self) -> None:
        report = vf.verify_skill_fidelity(SKILL_ROOT)
        self.assertTrue(report["passed"], f"Fidelity failures: {json.dumps(report['failures'], indent=2)}")
        self.assertEqual(report["metrics"]["failure_count"], 0)
        self.assertEqual(report["metrics"]["preservation_rate_pct"], 100.0)
        self.assertEqual(report["metrics"]["clutter_items_found"], 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
