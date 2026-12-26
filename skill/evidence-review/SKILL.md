---
name: evidence-review
description: Review a synthetic four-row programme report against supplied source values; infer status labels and use a deterministic workbook delivery step.
version: 1.0.0
metadata:
  sparkaceharness-executor: operations.json
  sparkaceharness-route-words: "programme evidence review"
---
# Evidence quality review
Classify every case using the visible input table: MATCH means the reported value equals the sole available source; MISMATCH means the sole source differs; MISSING means there is no source value; CONFLICT means two available source values differ. Never infer a missing value or choose a winner between conflicting sources. Call the structured tool `skills_op_evidence_review_build` exactly once with `source: "claims.csv"`, `output: "evidence-review.xlsx"` and `labels` mapping all case IDs to one of the four exact status values. The tool preserves both source values, independently checks the proposed labels, and saves the workbook. Human review is always required. Do not call shell, external services, or edit the source. Report the artifact and any disagreement explicitly.
