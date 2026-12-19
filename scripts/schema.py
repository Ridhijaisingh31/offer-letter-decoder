"""Shared schema and validation helpers for Letter Decoder datasets."""
from __future__ import annotations

import json
import re
from typing import Any

TAXONOMY = {
    "LOW_BASIC", "HIGH_VARIABLE", "LONG_NOTICE", "SERVICE_BOND",
    "JOINING_BONUS_CLAWBACK", "PAID_TRAINING_FEE", "NON_COMPETE",
    "VAGUE_CTC", "UNCLEAR_PROBATION", "NO_DESIGNATION_OR_LOCATION",
    "UNREALISTIC_PERKS",
}
COMPONENTS = {
    "Basic", "HRA", "Special Allowance", "LTA", "Employer PF", "Gratuity",
    "Medical/Insurance", "Variable Pay/Bonus", "Joining Bonus", "Retention Bonus",
    "Stock/ESOP", "Other",
}
DISCLAIMER = "This is an explanation aid, not legal or financial advice. Verify with HR and a qualified professional."
FORBIDDEN = ("legal advice", "financial advice", "pay tax", "income tax")


def parse_completion(row: dict[str, Any]) -> dict[str, Any]:
    value = row.get("completion", row.get("output"))
    if isinstance(value, dict):
        return value
    if not isinstance(value, str):
        raise ValueError("completion must be a JSON string")
    parsed = json.loads(value)
    if not isinstance(parsed, dict):
        raise ValueError("completion must decode to an object")
    return parsed


def validate_record(row: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    letter = row.get("prompt", row.get("input", ""))
    if not isinstance(letter, str) or not letter.strip():
        errors.append("prompt is missing or empty")
        letter = ""
    try:
        out = parse_completion(row)
    except (ValueError, json.JSONDecodeError) as exc:
        return [f"invalid completion: {exc}"]
    required = {"summary", "annual_ctc_inr", "components", "fixed_vs_variable", "red_flags", "questions_to_ask_hr", "disclaimer"}
    errors.extend(f"missing key: {key}" for key in sorted(required - set(out)))
    if not isinstance(out.get("components"), list):
        errors.append("components must be a list")
    else:
        for i, component in enumerate(out["components"]):
            if not isinstance(component, dict):
                errors.append(f"components[{i}] must be an object")
                continue
            if component.get("name") not in COMPONENTS:
                errors.append(f"components[{i}] has invalid name")
    if not isinstance(out.get("red_flags"), list):
        errors.append("red_flags must be a list")
    else:
        for i, flag in enumerate(out["red_flags"]):
            if not isinstance(flag, dict) or flag.get("type") not in TAXONOMY:
                errors.append(f"red_flags[{i}] has invalid type")
    if out.get("disclaimer") != DISCLAIMER:
        errors.append("disclaimer does not match the fixed text")
    if not isinstance(out.get("questions_to_ask_hr"), list):
        errors.append("questions_to_ask_hr must be a list")

    # Complete breakdowns must reconcile to CTC. A VAGUE_CTC example is
    # intentionally allowed to contain only the amounts stated in the letter.
    if isinstance(out.get("components"), list) and out.get("components") and isinstance(out.get("annual_ctc_inr"), (int, float)):
        amounts = [c.get("annual_inr") for c in out["components"] if isinstance(c, dict) and isinstance(c.get("annual_inr"), (int, float))]
        if amounts and sum(amounts) != out["annual_ctc_inr"]:
            flag_types = {f.get("type") for f in out.get("red_flags", []) if isinstance(f, dict)}
            if "VAGUE_CTC" not in flag_types:
                errors.append("component amounts do not add up to annual_ctc_inr")

    # Every quoted red-flag clause must occur in the source letter.
    if isinstance(out.get("red_flags"), list):
        for i, flag in enumerate(out["red_flags"]):
            if isinstance(flag, dict) and flag.get("clause") and flag["clause"] not in letter:
                errors.append(f"red_flags[{i}] clause is not present in prompt")

    # Every explicit integer in the output must be present in the letter, except
    # percentages, which are allowed to be computed from amounts in the letter.
    letter_numbers = set(re.findall(r"\d+(?:,\d+)*(?:\.\d+)?", letter.replace("₹", "")))
    # Handwritten examples may use lakh notation (for example, 8.5 LPA).
    for amount, unit in re.findall(r"(\d+(?:\.\d+)?)\s*(LPA|L)\b", letter, flags=re.I):
        letter_numbers.add(str(int(round(float(amount) * 100000))))
    for value in _numbers(out):
        if isinstance(value, bool) or value is None:
            continue
        text = str(value)
        if isinstance(value, float) and text.endswith(".0"):
            text = text[:-2]
        normalized = {n.replace(",", "").replace(".", "") for n in letter_numbers}
        if text not in letter_numbers and text.replace(".", "") not in normalized and text.replace(",", "") not in {n.replace(",", "") for n in letter_numbers}:
            # Percentages are computed fields; amounts and CTC must be grounded.
            if not _is_percentage_path(out, value):
                errors.append(f"number {value} is not grounded in prompt")
    return errors


def _numbers(value: Any):
    if isinstance(value, dict):
        for key, item in value.items():
            if key.endswith("pct") or key in {"fixed_pct", "variable_pct", "share_of_ctc_pct"}:
                continue
            yield from _numbers(item)
    elif isinstance(value, list):
        for item in value:
            yield from _numbers(item)
    elif isinstance(value, (int, float)):
        yield value


def _is_percentage_path(out: dict[str, Any], value: Any) -> bool:
    def walk(obj: Any, key: str = ""):
        if isinstance(obj, dict):
            for k, v in obj.items():
                if v == value and (k.endswith("pct") or k in {"fixed_pct", "variable_pct", "share_of_ctc_pct"}):
                    return True
                if walk(v, k):
                    return True
        elif isinstance(obj, list):
            return any(walk(x, key) for x in obj)
        return False
    return walk(out)


def dump_completion(value: dict[str, Any]) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))
