# Checkpoint & Delivery Card Templates

Render all wrapper labels and explanations in the **user's conversation language (Arabic or English)**. Keep the fenced deliverable prompt strictly in **English**.

---

## 1. Checkpoint 1 Card (Build Path — Mandatory Approval Gate)

```markdown
### Checkpoint 1 — Research Prompt Contract
- **Contract Summary:** {{TASK_MODE}} ({{SUB_MODE}}) | Depth: `{{DEPTH_MODE}}` | Source Mode: `{{SOURCE_MODE}}` | Constraints & Feasibility Ceiling: {{HARD_CONSTRAINTS}} | Inputs: {{EMBEDDED_OR_TEMPLATE}}
- **Activated Sub-Agents:** `{{PIPELINE_SEQUENCE}} -> Guardrails Auditor`
- **Blind-Spot Cue:** {{ONE_LINE_DOMAIN_BLIND_SPOT_IF_RELEVANT}}

Approve to build the English prompt, or specify any adjustments.
```

---

## 2. Checkpoint 2 Card (Build Path — Final Delivery)

```markdown
**Activated:** `{{SUB_AGENT_TRACE}} -> Guardrails Auditor`

```markdown
{{FINAL_ENGLISH_PROMPT}}
```

**Run Card:**
1. **Inputs & Batching:** {{PASTE_SLOT_AND_BATCH_SIZE}}
2. **Execution Toggle:** {{MODEL_WEB_OR_ATTACHMENT_SETTING}}
3. **Quick Iteration:** {{FAST_ADJUSTMENT_OFFER}}
```

---

## 3. Audit Path Card (`Diagnostic-First Protocol`)

```markdown
### Top Critical Flaws
- {{FLAW_1}}
- {{FLAW_2}}
- {{FLAW_3_OPTIONAL}}

### Hardened Prompt
```markdown
{{HARDENED_ENGLISH_PROMPT}}
```

### What Changed & Why
- {{CHANGE_1}}
- {{CHANGE_2}}
- {{CHANGE_3}}

### Run Card
1. **Inputs & Batching:** {{PASTE_SLOT_AND_BATCH_SIZE}}
2. **Execution Toggle:** {{MODEL_SETTING_PLUS_1_LINE_DEFAULT_SAFE_OVERRIDE_IF_APPLICABLE}}
3. **Quick Iteration:** {{FAST_ADJUSTMENT_OFFER}}
```
