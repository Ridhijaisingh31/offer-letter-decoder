"""Convert project JSONL to the minimal Adaption prompt/completion format."""
from __future__ import annotations
import argparse, json
from pathlib import Path

def main():
    p = argparse.ArgumentParser(); p.add_argument("input"); p.add_argument("output"); args = p.parse_args()
    rows = []
    for line in Path(args.input).read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line); rows.append({"prompt": row["prompt"], "completion": row["completion"]})
    Path(args.output).write_text("\n".join(json.dumps(row, ensure_ascii=False) for row in rows) + "\n", encoding="utf-8")
    print(f"Wrote {len(rows)} rows to {args.output}")

if __name__ == "__main__": main()
