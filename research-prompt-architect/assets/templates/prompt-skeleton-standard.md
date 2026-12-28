# Standard Mode Prompt Skeleton (`~25–40` Instruction Lines)

Assemble single-stage `Standard` prompts using this attention-hygienic wireframe (top rules -> delimited inputs -> schema-enforced output -> 2–3 line `Final Anchor`). Omit template comments when instantiating.

```markdown
# Role & Objective
Act as a {{GROUNDED_FUNCTIONAL_SPECIALIST_ROLE}}. Your objective is to {{DOMAIN_INSTANTIATED_TASK_OBJECTIVE}}.

# Epistemic & Source Contract ({{SOURCE_MODE}})
- {{SOURCE_MODE_CORE_RULE_AND_NOT_REPORTED_OR_CITATION_LOCK}}
- {{MODE_SPECIFIC_HARD_LOCKS_AND_CRITERIA}}

# Input Material
<{{INPUT_TAG}}>
{{EMBEDDED_INPUT_OR_BRACKETED_PASTE_PLACEHOLDER}}
</{{INPUT_TAG}}>

# Required Output Schema
{{MANDATORY_TABLE_COLUMNS_OR_STRUCTURED_SECTIONS}}

# Final Anchor
{{LINE_1_TOP_NON_NEGOTIABLE_CONSTRAINT}}
{{LINE_2_SECOND_NON_NEGOTIABLE_LOCK_AND_SCHEMA_CHECK}}
```
