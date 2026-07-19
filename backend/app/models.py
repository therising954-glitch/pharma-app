from datetime import datetime, timezone

from sqlalchemy import Column, Integer, String, Float, DateTime, Text, ForeignKey, Index
from sqlalchemy.orm import relationship

from .database import Base


def now():
    return datetime.now(timezone.utc)


class Drug(Base):
    __tablename__ = "drugs"

    id = Column(Integer, primary_key=True)
    name = Column(String, index=True, nullable=False)
    generic = Column(String, index=True)
    rxcui = Column(String, index=True)
    klass = Column(String, nullable=False)
    moa = Column(Text, nullable=False)
    indication = Column(Text, nullable=False)
    adverse = Column(Text, default="")
    route = Column(String, default="")
    schedule = Column(String, default="")


Index("ix_drug_name_generic", Drug.name, Drug.generic)


class Mnemonic(Base):
    __tablename__ = "mnemonics"

    id = Column(Integer, primary_key=True)
    drug_id = Column(Integer, ForeignKey("drugs.id"), nullable=False)
    name_cue = Column(String, nullable=False)
    klass_cue = Column(String, nullable=False)
    moa_cue = Column(String, nullable=False)
    body = Column(Text, nullable=False)
    story = Column(Text, default="")
    verified = Column(Integer, default=0)
    score = Column(Float, default=0.0)
    provider = Column(String, default="mock")
    created = Column(DateTime, default=now)

    drug = relationship("Drug")
    card = relationship("Card", back_populates="mnemonic", uselist=False)


class Card(Base):
    __tablename__ = "cards"

    id = Column(Integer, primary_key=True)
    mnemonic_id = Column(Integer, ForeignKey("mnemonics.id"), nullable=False)
    stability = Column(Float, default=0.0)
    difficulty = Column(Float, default=0.0)
    reps = Column(Integer, default=0)
    lapses = Column(Integer, default=0)
    state = Column(String, default="new")
    last = Column(DateTime, nullable=True)
    due = Column(DateTime, default=now)

    mnemonic = relationship("Mnemonic", back_populates="card")


class Log(Base):
    __tablename__ = "logs"

    id = Column(Integer, primary_key=True)
    card_id = Column(Integer, ForeignKey("cards.id"), nullable=False)
    rating = Column(Integer, nullable=False)
    stability = Column(Float, default=0.0)
    difficulty = Column(Float, default=0.0)
    at = Column(DateTime, default=now)
