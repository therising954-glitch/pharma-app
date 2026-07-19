from datetime import datetime, timezone

from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session

from . import fsrs, models, pipeline
from .database import Base, engine, db
from .export import router as export_router

Base.metadata.create_all(bind=engine)

app = FastAPI(title="PharmaMnemonic", version="2.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"],
                   allow_headers=["*"])
app.include_router(export_router)


class GenIn(BaseModel):
    name: str
    provider: str | None = None


class RateIn(BaseModel):
    rating: int


def drug_json(d):
    return {"id": d.id, "name": d.name, "generic": d.generic, "klass": d.klass,
            "moa": d.moa, "indication": d.indication, "adverse": d.adverse,
            "route": d.route, "schedule": d.schedule}


def mnem_json(m):
    return {"id": m.id, "name_cue": m.name_cue, "klass_cue": m.klass_cue,
            "moa_cue": m.moa_cue, "body": m.body, "story": m.story,
            "verified": m.verified, "score": m.score, "provider": m.provider}


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/drugs")
def drugs(q: str = Query("", alias="q"), s: Session = Depends(db)):
    if q:
        return [drug_json(d) for d in pipeline.search(s, q)]
    rows = s.query(models.Drug).order_by(models.Drug.name).limit(50).all()
    return [drug_json(d) for d in rows]


@app.get("/api/drugs/{drug_id}")
def drug(drug_id: int, s: Session = Depends(db)):
    d = s.get(models.Drug, drug_id)
    if not d:
        raise HTTPException(404, "drug not found")
    return drug_json(d)


@app.get("/api/stats")
def stats(s: Session = Depends(db)):
    return {"drugs": s.query(models.Drug).count(),
            "mnemonics": s.query(models.Mnemonic).count(),
            "cards": s.query(models.Card).count(),
            "reviews": s.query(models.Log).count()}


@app.post("/api/generate")
def generate(body: GenIn, s: Session = Depends(db)):
    try:
        m = pipeline.run(s, body.name, body.provider)
    except pipeline.NotFound as e:
        raise HTTPException(404, str(e))
    except pipeline.Rejected as e:
        raise HTTPException(422, str(e))
    out = mnem_json(m)
    out["drug"] = drug_json(m.drug)
    return out


@app.get("/api/cards/due")
def due(s: Session = Depends(db)):
    rows = (s.query(models.Card)
            .filter(models.Card.due <= datetime.now(timezone.utc))
            .order_by(models.Card.due).all())
    res = []
    for c in rows:
        m = c.mnemonic
        res.append({"id": c.id, "state": c.state, "due": c.due.isoformat(),
                    "stability": c.stability, "difficulty": c.difficulty, "reps": c.reps,
                    "mnemonic": mnem_json(m), "drug": drug_json(m.drug)})
    return res


@app.post("/api/cards/{card_id}/rate")
def rate(card_id: int, body: RateIn, s: Session = Depends(db)):
    if body.rating not in (1, 2, 3, 4):
        raise HTTPException(400, "rating must be 1 to 4")
    c = s.get(models.Card, card_id)
    if not c:
        raise HTTPException(404, "card not found")
    st = fsrs.State(c.stability, c.difficulty, c.reps, c.lapses, c.state, c.due, c.last)
    nx = fsrs.step(st, body.rating)
    s.add(models.Log(card_id=c.id, rating=body.rating, stability=nx.stability,
                     difficulty=nx.difficulty))
    c.stability, c.difficulty = nx.stability, nx.difficulty
    c.reps, c.lapses, c.state = nx.reps, nx.lapses, nx.state
    c.due, c.last = nx.due, nx.last
    s.commit()
    return {"id": c.id, "state": c.state, "due": c.due.isoformat(),
            "stability": c.stability, "difficulty": c.difficulty, "reps": c.reps}
