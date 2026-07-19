from sqlalchemy import or_
from sqlalchemy.orm import Session

from . import llm, models
from .config import cfg


class NotFound(Exception):
    pass


class Rejected(Exception):
    pass


def search(s: Session, q, limit=20):
    q = q.strip()
    if not q:
        return []
    like = f"{q}%"
    return (s.query(models.Drug)
            .filter(or_(models.Drug.name.ilike(like), models.Drug.generic.ilike(like)))
            .order_by(models.Drug.name).limit(limit).all())


def find(s: Session, name):
    name = name.strip()
    d = (s.query(models.Drug)
         .filter(or_(models.Drug.name.ilike(name), models.Drug.generic.ilike(name)))
         .first())
    if not d:
        raise NotFound(f"'{name}' is not in the verified drug registry.")
    return d


def record(d):
    return {"name": d.name, "generic": d.generic or "", "klass": d.klass, "moa": d.moa,
            "indication": d.indication, "adverse": d.adverse or ""}


def run(s: Session, name, provider=None):
    p = provider or cfg.llm_provider
    d = find(s, name)
    rec = record(d)
    out = None
    verdict = {"approved": False, "score": 0.0, "reason": "not run"}
    for _ in range(cfg.max_regen_attempts):
        out = llm.generate(rec, p)
        verdict = llm.review(rec, out, p)
        if verdict.get("approved"):
            break
    if not out or not verdict.get("approved"):
        raise Rejected(verdict.get("reason", "reviewer rejected the mnemonic"))

    m = models.Mnemonic(drug_id=d.id, name_cue=out["name_cue"], klass_cue=out["klass_cue"],
                        moa_cue=out["moa_cue"], body=out["body"], story=out.get("story", ""),
                        verified=1, score=float(verdict.get("score", 0)), provider=p)
    s.add(m)
    s.flush()
    s.add(models.Card(mnemonic_id=m.id))
    s.commit()
    s.refresh(m)
    return m
