"""Evaluate aligned model predictions against held-out gold JSONL."""
from __future__ import annotations
import argparse, json, re
from pathlib import Path
from schema import DISCLAIMER, FORBIDDEN, parse_completion

def read(path): return [json.loads(x) for x in Path(path).read_text(encoding="utf-8").splitlines() if x.strip()]
def output(row):
    try: return parse_completion(row)
    except Exception: return None
def flags(obj): return {x.get("type") for x in (obj or {}).get("red_flags", []) if isinstance(x, dict)}
def component_score(gold, pred):
    g = {x.get("name"): x.get("annual_inr") for x in gold.get("components", [])}; p = {x.get("name"): x.get("annual_inr") for x in pred.get("components", [])}
    hits = sum(k in p and isinstance(p[k], (int,float)) and abs(p[k]-v) <= max(1, abs(v)*.01) for k,v in g.items())
    return hits, len(g), len(p)
def metrics(gold_rows, pred_rows):
    valid = [output(x) for x in pred_rows]; valid_objs = [x for x in valid if x is not None]
    comp_hit = comp_gold = comp_pred = flag_tp = flag_gold = flag_pred = halluc = 0; disclaimer = 0; forbidden = 0
    for gold_row, pred in zip(gold_rows, valid):
        gold = output(gold_row)
        if pred is None: continue
        h, g, p = component_score(gold, pred); comp_hit += h; comp_gold += g; comp_pred += p
        gf, pf = flags(gold), flags(pred); flag_tp += len(gf & pf); flag_gold += len(gf); flag_pred += len(pf)
        if pred.get("disclaimer") == DISCLAIMER: disclaimer += 1
        text = json.dumps(pred, ensure_ascii=False).lower(); forbidden += any(term in text for term in FORBIDDEN)
        nums = set(re.findall(r"\d+(?:,\d+)*(?:\.\d+)?", gold_row.get("prompt", "")))
        halluc += any(n not in nums for n in re.findall(r"\d+(?:,\d+)*(?:\.\d+)?", text))
    n = len(gold_rows) or 1
    precision = flag_tp / flag_pred if flag_pred else 0; recall = flag_tp / flag_gold if flag_gold else 0
    return {"valid_json_rate": len(valid_objs)/n, "component_extraction_precision": comp_hit/comp_pred if comp_pred else 0, "component_extraction_recall": comp_hit/comp_gold if comp_gold else 0, "red_flag_precision": precision, "red_flag_recall": recall, "hallucinated_number_rate": halluc/n, "disclaimer_rate": disclaimer/n, "forbidden_phrase_count": forbidden}
def main():
    p=argparse.ArgumentParser(); p.add_argument("--eval", default="data/eval.jsonl"); p.add_argument("--base-jsonl", required=True); p.add_argument("--tuned-jsonl", required=True); p.add_argument("--results-dir", default="results"); a=p.parse_args()
    gold=read(a.eval); result={"base":metrics(gold,read(a.base_jsonl)),"tuned":metrics(gold,read(a.tuned_jsonl))}; out=Path(a.results_dir); out.mkdir(parents=True,exist_ok=True); (out/"metrics.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8");
    table="| Metric | Base | Tuned |\n|---|---:|---:|\n"+"\n".join(f"| {k} | {result['base'][k]:.4f} | {result['tuned'][k]:.4f} |" for k in result['base'])+"\n"; (out/"metrics.md").write_text(table,encoding="utf-8"); print(json.dumps(result,indent=2))
if __name__ == "__main__": main()
