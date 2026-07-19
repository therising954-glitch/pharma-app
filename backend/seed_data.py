from app import models
from app.database import Base, Session, engine
from app.drug_data import DRUGS


def main():
    Base.metadata.create_all(bind=engine)
    s = Session()
    try:
        have = s.query(models.Drug).count()
        if have:
            print(f"registry already holds {have} drugs")
            return
        for row in DRUGS:
            s.add(models.Drug(name=row[0], generic=row[1], rxcui=row[2], klass=row[3],
                              moa=row[4], indication=row[5], adverse=row[6], route=row[7],
                              schedule=row[8]))
        s.commit()
        print(f"seeded {len(DRUGS)} drugs")
    finally:
        s.close()


if __name__ == "__main__":
    main()
