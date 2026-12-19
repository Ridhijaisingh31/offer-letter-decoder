"""Generate invented offer letters and exact gold completions."""
from __future__ import annotations

import argparse
import json
import random
from pathlib import Path
from typing import Any

from schema import DISCLAIMER, TAXONOMY, dump_completion

SEED = 20261219
COMPANY = ["Northwind Logic Pvt Ltd", "Blue Cedar Systems", "Kitebridge Analytics", "Silver Fern Labs", "Copper River Tech"]
ROLES = ["Data Analyst", "Software Engineer", "Product Designer", "ML Engineer", "Operations Lead"]
CITIES = ["Pune", "Bengaluru", "Hyderabad", "Gurugram", "Chennai"]
FLAG_TEXT = {
    "LONG_NOTICE": ("The notice period is 90 days.", 'LONG_NOTICE', "The notice period is longer than 60 days."),
    "SERVICE_BOND": ("You agree to a 24-month service commitment.", 'SERVICE_BOND', "The letter includes a service commitment."),
    "JOINING_BONUS_CLAWBACK": ("The joining bonus must be repaid if you leave within 12 months.", 'JOINING_BONUS_CLAWBACK', "The joining bonus can be clawed back on early departure."),
    "PAID_TRAINING_FEE": ("A training fee of ₹25,000 is payable if the programme is not completed.", 'PAID_TRAINING_FEE', "The candidate may have to pay a training fee."),
    "NON_COMPETE": ("For 12 months after leaving, you may not work for a direct competitor.", 'NON_COMPETE', "The letter contains a post-employment non-compete clause."),
    "UNCLEAR_PROBATION": ("Your probation will continue until management is satisfied.", 'UNCLEAR_PROBATION', "The probation end condition is unclear."),
    "NO_DESIGNATION_OR_LOCATION": ("Your assignment and title may be changed based on business needs.", 'NO_DESIGNATION_OR_LOCATION', "The designation or work location is not fixed."),
    "UNREALISTIC_PERKS": ("Perks include unlimited holidays and guaranteed doubling of salary every year.", 'UNREALISTIC_PERKS', "The stated perks make unusually strong guarantees."),
}


def make_offer(rng: random.Random, index: int, eval_set: bool = False) -> dict[str, Any]:
    ctc_lpa = rng.randint(4, 45)
    ctc = ctc_lpa * 100000
    basic_pct = rng.choice([25, 30, 32, 36, 40, 45])
    variable_pct = rng.choice([0, 10, 15, 20, 28, 35])
    variable_pct = min(variable_pct, 100 - basic_pct - 20)
    basic = ctc * basic_pct // 100
    variable = ctc * variable_pct // 100
    hra = ctc * 15 // 100
    pf = ctc * 5 // 100
    special = ctc - basic - variable - hra - pf
    flags = rng.sample(list(TAXONOMY - {"VAGUE_CTC", "LOW_BASIC", "HIGH_VARIABLE"}), rng.randint(0, 2))
    if basic_pct < 35:
        flags.append("LOW_BASIC")
    if variable_pct > 25:
        flags.append("HIGH_VARIABLE")
    if rng.random() < 0.08:
        flags.append("VAGUE_CTC")
    flags = sorted(set(flags))
    if "JOINING_BONUS_CLAWBACK" in flags:
        special -= 50000
    company, role, city = rng.choice(COMPANY), rng.choice(ROLES), rng.choice(CITIES)
    style = index % 6
    components = [
        {"name": "Basic", "annual_inr": basic},
        {"name": "HRA", "annual_inr": hra},
        {"name": "Special Allowance", "annual_inr": special},
        {"name": "Employer PF", "annual_inr": pf},
    ]
    if variable:
        components.append({"name": "Variable Pay/Bonus", "annual_inr": variable})
    if "JOINING_BONUS_CLAWBACK" in flags:
        components.append({"name": "Joining Bonus", "annual_inr": 50000})
    fixed = ctc - variable
    for component in components:
        component["share_of_ctc_pct"] = round(component["annual_inr"] * 100 / ctc, 2)
        component["explanation"] = _explain(component["name"])
    red_flags = []
    clauses = []
    for flag in flags:
        if flag in FLAG_TEXT:
            clause, code, why = FLAG_TEXT[flag]
        elif flag == "LOW_BASIC":
            clause, code, why = f"Basic pay is ₹{basic:,} per year.", flag, "Basic pay is below 35% of CTC."
        elif flag == "HIGH_VARIABLE":
            clause, code, why = f"Variable pay is ₹{variable:,} per year.", flag, "Variable pay is above 25% of CTC."
        else:
            clause, code, why = "The total CTC is stated without a component breakdown.", flag, "The offer does not provide a clear CTC breakdown."
        clauses.append(clause)
        red_flags.append({"type": code, "clause": clause, "why": why})
    body = _render(style, company, role, city, ctc, components, clauses, flags)
    questions = ["Could HR confirm the expected monthly take-home pay?", "Which parts of the package are fixed and which are conditional?"]
    completion = {"summary": f"This offer is for a {role} role at {company} in {city}. The annual CTC is ₹{ctc:,} and the package includes fixed and variable components.", "annual_ctc_inr": ctc, "components": components, "fixed_vs_variable": {"fixed_pct": round(fixed * 100 / ctc, 2), "variable_pct": round(variable * 100 / ctc, 2)}, "red_flags": red_flags, "questions_to_ask_hr": questions, "disclaimer": DISCLAIMER}
    return {"prompt": body, "completion": dump_completion(completion), "metadata": {"source": "generated_eval" if eval_set else "generated_seed", "index": index}}


def _explain(name: str) -> str:
    return {"Basic": "The core salary used for payroll calculations.", "HRA": "The housing allowance component.", "Special Allowance": "A flexible allowance included in the package.", "Employer PF": "The employer contribution to provident fund.", "Variable Pay/Bonus": "Pay that depends on performance or company conditions.", "Joining Bonus": "A one-time payment associated with joining."}.get(name, "A stated part of the annual package.")


def _render(style, company, role, city, ctc, components, clauses, flags):
    amounts = "; ".join(f"{x['name']}: ₹{x['annual_inr']:,}" for x in components)
    extras = "\n".join(f"- {clause}" for clause in clauses)
    if style == 0:
        return f"Dear Candidate,\nWe are pleased to offer you the position of {role} at {company}, based in {city}.\nAnnual CTC: ₹{ctc:,}.\nCompensation breakdown: {amounts}.\nTerms:\n{extras or '- Standard employment terms apply.'}"
    if style == 1:
        return f"Subject: Offer for {role}\nHello,\n{company} will employ you in {city}. The package is ₹{ctc:,} annual CTC. Components are {amounts}.\nPlease note: {', '.join(clauses) if clauses else 'there are no special conditions listed.'}"
    if style == 2:
        return f"OFFER SUMMARY\nCompany | {company}\nRole | {role}\nLocation | {city}\nAnnual CTC | ₹{ctc:,}\nBreakdown | {amounts}\nConditions | {extras or 'None stated'}"
    if style == 3:
        return f"Offer details for {role}:\n* Employer: {company}\n* Work city: {city}\n* CTC each year: ₹{ctc:,}\n* Pay items: {amounts}\n* Additional terms:\n{extras or '* No additional terms stated.'}"
    if style == 4:
        return f"EMPLOYMENT AGREEMENT ANNEXURE\nThe employer, {company}, appoints the candidate as {role}. The initial place of work is {city}. Consideration shall be an annual cost to company of ₹{ctc:,}, comprising {amounts}.\nSpecial covenants: {('; '.join(clauses)) if clauses else 'none.'}"
    return f"Annexure A — remuneration and conditions\n{company} / {role} / {city}\nTotal annual CTC: ₹{ctc:,}\nSalary schedule:\n{amounts}\nOther provisions:\n{extras or 'No additional provisions.'}"


def write_jsonl(path: Path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed-count", type=int, default=80)
    parser.add_argument("--eval-count", type=int, default=30)
    parser.add_argument("--data-dir", default="data")
    args = parser.parse_args()
    data_dir = Path(args.data_dir)
    generated_seed = [make_offer(random.Random(SEED + i), i) for i in range(args.seed_count)]
    generated_eval = [make_offer(random.Random(SEED + 1000 + i), i + 1000, True) for i in range(args.eval_count)]
    write_jsonl(data_dir / "generated_seed.jsonl", generated_seed)
    write_jsonl(data_dir / "eval_generated.jsonl", generated_eval)
    handwritten_path = data_dir / "handwritten.jsonl"
    if handwritten_path.exists():
        handwritten = [json.loads(line) for line in handwritten_path.read_text(encoding="utf-8").splitlines() if line.strip()]
        write_jsonl(data_dir / "seed.jsonl", generated_seed + handwritten)
    else:
        write_jsonl(data_dir / "seed.jsonl", generated_seed)
    write_jsonl(data_dir / "eval.jsonl", generated_eval)
    print(f"Wrote {len(generated_seed)} generated seed rows and {len(generated_eval)} eval rows")
    if handwritten_path.exists(): print(f"Combined seed rows: {len(generated_seed) + len(handwritten)}")


if __name__ == "__main__":
    main()
