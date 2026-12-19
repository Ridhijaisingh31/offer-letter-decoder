# Letter Decoder

## Problem statement

Employment offer letters often mix fixed pay, variable pay, benefits, and
contract clauses in dense prose.
Letter Decoder turns invented offer-letter text into consistent, reviewable
JSON so readers can identify stated compensation fields and follow-up questions
without treating the output as professional advice.

## Overview and safety

Letter Decoder is an instruction-tuning project for invented Indian employment
offer letters. The target JSON includes a summary, annual CTC, components,
fixed/variable pay, contractual red flags, questions for HR, and a fixed
disclaimer. It must not calculate income tax, give legal or financial advice,
or tell a candidate to accept or reject an offer.

## Links

- Hugging Face model: https://huggingface.co/ridhi31/letter-decoder-adapter
- Kaggle notebook: https://www.kaggle.com/code/incendiaryhavocj/letter-decoder-inference
- Adaption platform interface: https://my-app-id3yy3.adaptionlabs.app

## Output contract

```json
{
  "summary": "short explanation",
  "annual_ctc_inr": 2100000,
  "components": [],
  "fixed_vs_variable": {},
  "red_flags": [],
  "questions_to_ask_hr": [],
  "disclaimer": "This is an explanation aid, not legal or financial advice. Verify with HR and a qualified professional."
}
```

Amounts should be grounded in the letter; missing values should be `null`; red-
flag clauses should be exact quotes and use only `scripts/schema.py` taxonomy.

## Example (invented; final model output pending)

**Letter:** Kitebridge Analytics offers Priya a Software Engineer role in
Hyderabad at ₹21,00,000 annual CTC: Basic ₹6,30,000, HRA ₹3,15,000, Special
Allowance ₹7,35,000, Employer PF ₹1,05,000, and Variable Pay ₹3,15,000. Variable
Pay is subject to performance. The employee must repay training costs if leaving
within six months.

**Model output:** `[Final exported-model output placeholder pending]`

This is an invented illustration, not a real employment offer.

## How to use

Provide an invented offer-letter excerpt and request JSON only:

```text
Input: <invented offer-letter excerpt>
Output: valid JSON using the Letter Decoder schema; use null for missing values;
quote red-flag clauses exactly; include the required disclaimer.
```

## Reproduce and train

```powershell
python scripts/generate_letters.py
python scripts/validate_data.py
python scripts/to_adaption_format.py data/seed.jsonl data/seed_adaption.jsonl
```

Then upload `data/seed_adaption.jsonl` to Adaption as an instruction dataset,
map `prompt` and `completion`, select original completion, train and export the
model, generate predictions on held-out `data/eval.jsonl`, and run:

```powershell
python scripts/evaluate.py --base-jsonl <base-predictions.jsonl> --tuned-jsonl <tuned-predictions.jsonl>
```

The published interface is available at the Adaption link above. Final measured
base-vs-tuned evaluation metrics remain **pending**. Never train on
`data/eval.jsonl`.

## Results

All results are **pending** until base and tuned predictions are evaluated.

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

## Repository layout

- `README.md`: overview and reproduction guide
- `MODEL_CARD.md`: model documentation and limitations
- `LICENSE`: MIT license for code
- `data/handwritten.jsonl`: handwritten seed examples
- `data/generated_seed.jsonl`: generated training examples
- `data/seed.jsonl`: combined training set
- `data/seed_adaption.jsonl`: upload-ready prompt/completion pairs
- `data/eval.jsonl`: held-out evaluation examples
- `data/eval_generated.jsonl`: generated evaluation material
- `scripts/schema.py`: schema and validation helpers
- `scripts/generate_letters.py`: synthetic letter generator
- `scripts/validate_data.py`: data validator
- `scripts/to_adaption_format.py`: upload-format converter
- `scripts/evaluate.py`: base-vs-tuned evaluator

## Limitations

The data is synthetic and relatively small. Outputs can omit, misread, or
over-flag clauses, and valid JSON can still be wrong. Verify with HR and a
qualified professional.

## Author and date

Author: Ridhi Jaisingh  
Date: 2026-12-19
