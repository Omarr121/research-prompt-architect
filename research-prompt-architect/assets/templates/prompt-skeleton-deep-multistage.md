# Deep Mode & Multi-Stage Prompt Skeleton

Assemble `Deep` or `Multi-Stage` prompts into **one single, cohesive English prompt** with deduplicated shared rules at the top, explicit stage handoffs, 4-pillar schema-enforced tables, delimited inputs, and a 2–3 line `Final Anchor` at the very bottom.

```markdown
# Role & Mission
Act as a {{GROUNDED_FUNCTIONAL_SPECIALIST_ROLE}}. Execute {{SINGLE_DEEP_MISSION_OR_NUMBERED_MULTI_STAGE_PIPELINE}} with strict methodological rigor.

# Shared Epistemic & Methodological Contract ({{SOURCE_MODE}})
- {{DEDUPLICATED_SOURCE_MODE_CONTRACT}}
- {{SHARED_DOMAIN_CONSTRAINTS_AND_FEASIBILITY_CEILING}}
- {{ACTIVE_DO_NOT_INJECT_COMPLIANT_LOCKS}}

# Stage 1 — {{STAGE_1_NAME_AND_SUB_MODE}}
{{STAGE_1_PILLAR_RULES}}
## Stage 1 Required Output Schema
{{STAGE_1_MANDATORY_TABLES_AND_TAGS}}

<!-- Include Stage 2+ ONLY when multi-stage is active -->
# Stage 2 — {{STAGE_2_NAME_AND_SUB_MODE}} (Handoff Rule: {{EXPLICIT_STAGE_1_TO_2_GATE}})
{{STAGE_2_PILLAR_RULES}}
## Stage 2 Required Output Schema
{{STAGE_2_MANDATORY_TABLES_AND_TAGS}}

# Input Data
<{{INPUT_TAG}}>
{{EMBEDDED_INPUT_OR_BRACKETED_PASTE_PLACEHOLDER}}
</{{INPUT_TAG}}>

# Final Anchor
{{LINE_1_SOURCE_AND_FIDELITY_INVARIANT}}
{{LINE_2_MODE_CRITICAL_LOCK_AND_HANDOFF_OR_COUNT_CHECK}}
```
