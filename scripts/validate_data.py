"""Validate Letter Decoder JSONL files and keep eval rows out of seed."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
from schema import validate_record

def load(path):
    rows = []
    for line_no, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip(): continue
        try: rows.append((line_no, json.loads(line)))
        except json.JSONDecodeError as exc: raise ValueError(f"{path}:{line_no}: invalid JSON: {exc}")
    return rows

def main():
    p = argparse.ArgumentParser(); p.add_argument("--seed", default="data/seed.jsonl"); p.add_argument("--eval", default="data/eval.jsonl"); args = p.parse_args()
    failures = []
    seed, evaluation = load(args.seed), load(args.eval)
    for name, rows in (("seed", seed), ("eval", evaluation)):
        seen = set()
        for line_no, row in rows:
            key = hashlib.sha256(row.get("prompt", "").encode()).hexdigest()
            if key in seen: failures.append(f"{name}:{line_no}: duplicate prompt")
            seen.add(key)
            for error in validate_record(row): failures.append(f"{name}:{line_no}: {error}")
    seed_prompts = {row.get("prompt") for _, row in seed}
    for line_no, row in evaluation:
        if row.get("prompt") in seed_prompts: failures.append(f"eval:{line_no}: prompt also appears in seed")
    print(f"Seed rows: {len(seed)}; eval rows: {len(evaluation)}")
    if failures:
        print("Validation failed:")
        print("\n".join(failures[:50]))
        raise SystemExit(1)
    print("Validation passed")

if __name__ == "__main__": main()
