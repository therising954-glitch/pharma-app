"""CSV export endpoint for offline deck use (equity feature per proposal)."""
import csv
from io import StringIO

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from . import models
from .database import db

router = APIRouter()


@router.get("/api/export")
def export_deck(s: Session = Depends(db)):
    """De-identified CSV export of the personal deck. No user identifier is
    included; each row is one card with its verified drug fact and its FSRS
    scheduling state."""
    buf = StringIO()
    w = csv.writer(buf)
    w.writerow(["drug_name", "drug_class", "mechanism", "name_cue", "klass_cue",
                "moa_cue", "body", "story", "verified", "review_score",
                "stability", "difficulty", "reps", "lapses", "state", "due"])
    for c in s.query(models.Card).all():
        m, d = c.mnemonic, c.mnemonic.drug
        w.writerow([d.name, d.klass, d.moa, m.name_cue, m.klass_cue, m.moa_cue,
                    m.body, m.story, m.verified, m.score,
                    round(c.stability, 3), round(c.difficulty, 3),
                    c.reps, c.lapses, c.state,
                    c.due.isoformat() if c.due else ""])
    buf.seek(0)
    return StreamingResponse(iter([buf.getvalue()]), media_type="text/csv",
                             headers={"Content-Disposition":
                                      "attachment; filename=pharmamnemonic-deck.csv"})
