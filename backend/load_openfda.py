import sys
import httpx

from app import models
from app.database import Base, Session, engine

FDA = "https://api.fda.gov/drug/ndc.json"


def pull(limit):
    out, skip = [], 0
    while len(out) < limit:
        n = min(1000, limit - len(out))
        r = httpx.get(FDA, params={"limit": n, "skip": skip}, timeout=60)
        r.raise_for_status()
        rows = r.json().get("results", [])
        if not rows:
            break
        for x in rows:
            name = (x.get("brand_name") or x.get("generic_name") or "").strip()
            if not name:
                continue
            klass = ", ".join(x.get("pharm_class", [])) or "Unclassified"
            out.append((name.title(), (x.get("generic_name") or "").lower(), "",
                        klass, klass, ", ".join(x.get("route", [])) or "",
                        "", ", ".join(x.get("route", [])), ""))
        skip += len(rows)
    return out


def main(limit):
    Base.metadata.create_all(bind=engine)
    s = Session()
    try:
        rows = pull(limit)
        seen = {n[0].lower() for n in s.query(models.Drug.name).all()}
        added = 0
        for r in rows:
            if r[0].lower() in seen:
                continue
            seen.add(r[0].lower())
            s.add(models.Drug(name=r[0], generic=r[1], rxcui=r[2], klass=r[3], moa=r[4],
                              indication=r[5], adverse=r[6], route=r[7], schedule=r[8]))
            added += 1
        s.commit()
        print(f"added {added} drugs from openFDA")
    finally:
        s.close()


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 2000)
