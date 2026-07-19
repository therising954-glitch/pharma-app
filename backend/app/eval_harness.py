"""Generator-quality benchmark harness (proposal section 3.4).

Runs each configured back-end across the registry pool, with and without the
verified-record grounding step, and writes a per-row CSV of safety and score
readings suitable for downstream Cohen's kappa and ICC computation.
"""
import csv

from . import llm, models
from .config import cfg
from .database import Session


def available_providers():
    ps = ["mock"]
    if cfg.openai_api_key:
        ps.append("openai")
    if cfg.anthropic_api_key:
        ps.append("anthropic")
    return ps


def run(limit=50, providers=None, out_path="benchmark_output.csv"):
    providers = providers or available_providers()
    s = Session()
    rows = []
    try:
        drugs = s.query(models.Drug).limit(limit).all()
        for p in providers:
            for grounded in (False, True):
                for d in drugs:
                    rec = {"name": d.name, "generic": d.generic or "",
                           "klass": d.klass if grounded else "",
                           "moa": d.moa if grounded else "",
                           "indication": d.indication if grounded else "",
                           "adverse": d.adverse or ""}
                    try:
                        m = llm.generate(rec, p)
                        v = llm.review(rec, m, p)
                        rows.append({"provider": p, "grounded": grounded,
                                     "drug": d.name,
                                     "approved": v.get("approved"),
                                     "score": v.get("score"),
                                     "body": (m.get("body") or "")[:200]})
                    except Exception as e:
                        rows.append({"provider": p, "grounded": grounded,
                                     "drug": d.name, "approved": False,
                                     "score": 0,
                                     "body": f"error: {e}"[:200]})
    finally:
        s.close()
    if not rows:
        print("empty registry, run seed_data.py first")
        return
    with open(out_path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    n_ok = sum(1 for r in rows if r["approved"])
    print(f"wrote {out_path} with {len(rows)} rows "
          f"({n_ok} approved, {len(providers)} provider(s))")


if __name__ == "__main__":
    run()
