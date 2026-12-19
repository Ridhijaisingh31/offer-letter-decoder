# Letter Decoder model card

## Problem statement

Offer letters combine compensation details and contractual language that can be
difficult to compare consistently.
This project explores structured extraction from invented offer letters while
keeping outputs bounded by a schema and explicit safety limits.

## Model identity

- Base model ID: `Qwen/Qwen3.5-4B`
- Fine-tuned model ID: `ridhi31/letter-decoder-adapter`
- Base-model license: Apache-2.0 (per the Qwen3.5-4B model card)
- Project code license: MIT (`LICENSE`)
- Author: Ridhi Jaisingh
- Date: 2026-12-19

## Intended use

- Educational or prototyping workflows for invented offer letters.
- Checking adherence to a known JSON schema.
- Preparing questions for HR or a qualified professional.

## Out-of-scope use

No legal, tax, payroll, investment, or financial advice; no accept/reject
recommendations; no unapproved processing of confidential real offers; and no
treating generated values or red flags as verified facts.

## Training data and method

The dataset contains synthetic Indian offer-letter excerpts and structured JSON
targets, with a held-out evaluation file kept separate. The Adaption run was
configured as SFT instruction tuning with LoRA on `Qwen/Qwen3.5-4B`, using the
original prompt and original completion columns. Exact export metadata and
final run details are **pending** dashboard/export confirmation.

## Safety behavior

The target requires this exact disclaimer:

> This is an explanation aid, not legal or financial advice. Verify with HR and a qualified professional.

The validator checks required keys, component names, red-flag taxonomy, quoted-
clause grounding, numeric grounding, and arithmetic where a complete breakdown
is provided.

## Example

The final exported-model example is **pending**. The README contains an
invented illustrative letter and explicitly does not claim a measured output.

## Evaluation and results

Use held-out `data/eval.jsonl` and `scripts/evaluate.py`. All results are
**pending** until base and tuned predictions are generated.

| Metric | Base | Tuned |
|---|---:|---:|
| Valid JSON rate | pending | pending |
| Component extraction precision | pending | pending |
| Component extraction recall | pending | pending |
| Red-flag precision | pending | pending |
| Red-flag recall | pending | pending |
| Hallucinated-number rate | pending | pending |
| Required disclaimer rate | pending | pending |
| Forbidden phrase count | pending | pending |

## Reproduction

Generate and validate data, upload `data/seed_adaption.jsonl` to Adaption,
train with original prompt/completion columns, export the model, generate base
and tuned predictions for `data/eval.jsonl`, run the evaluator, and add measured
metrics and sample output here. Do not train on the held-out set.

## Links

- Hugging Face model: https://huggingface.co/ridhi31/letter-decoder-adapter
- Kaggle notebook: https://www.kaggle.com/code/incendiaryhavocj/letter-decoder-inference
- Adaption platform interface: https://my-app-id3yy3.adaptionlabs.app

## Limitations

Synthetic data may not represent real documents. The model can omit, misread,
or over-flag clauses; currency formats and incomplete CTC breakdowns are hard
cases; valid JSON can still be factually wrong. Always verify with HR and a
qualified professional.
