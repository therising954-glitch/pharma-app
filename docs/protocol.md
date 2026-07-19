# PharmaMnemonic — Retention Pilot Protocol (IRB-style summary)

**Study title.** A within-subject pilot of a retrieval-grounded mnemonic-generating study tool (PharmaMnemonic) versus matched plain flashcards for undergraduate nursing pharmacology drug-name learning.

**Investigator.** [Your Name], enrolled in the Educational Technology course.

## 1. Purpose

To collect a directional empirical signal on whether PharmaMnemonic — an LLM-driven mnemonic generator gated by a verified drug registry and delivered through an FSRS-scheduled flashcard loop — produces better one- and two-week retention of drug-name-to-class mappings than a matched plain-flashcard control, at what workload cost, and with what learner-reported confidence.

## 2. Design

Within-subject, counter-balanced. Each participant receives a set of 15 canonical nursing-pharmacology drugs split into two matched sub-sets balanced on class familiarity and word length. One sub-set is studied through PharmaMnemonic; the other is studied through the same FSRS-scheduled flashcard loop without LLM-generated mnemonics. The order of conditions is randomised across participants.

## 3. Participants

- **Target size**: 12–30 participants.
- **Inclusion**: currently enrolled in an undergraduate nursing programme; no prior systematic instruction on the 15 target drugs; able to give informed consent.
- **Exclusion**: prior professional pharmacy or nursing licence; existing use of PharmaMnemonic outside the study.
- **Recruitment**: through the local nursing programme, with an allied-health-programme fallback per the proposal.
- **Compensation**: none.

## 4. Data collected

- **Automatic (FSRS review log)**: card ID, condition, timestamps, self-rating (Again/Hard/Good/Easy), stability, difficulty, review count, lapse count, state.
- **Day 7 cued-recall test**: 15 fill-in-the-blank items scored 0/1 on drug class.
- **Day 14 free-recall test**: 15 free-recall items scored 0/1 on drug class.
- **NASA Task Load Index**: six sub-scales.
- **Confidence**: one 5-point Likert item per drug at day 14.
- **Open-response field**: one free-text question at day 14 on most/least memorable elements.

No patient data, no clinical decisions, no identifying information beyond a study-only participant ID.

## 5. Risks and mitigations

- **Wrong-mnemonic risk.** Every mnemonic is verified against the RxNorm/DrugBank drug record and passed through a reviewer LLM before it reaches the participant. The pipeline refuses generation if the drug is not in the registry. Bounded to remember-level factual knowledge; no dosing or clinical advice.
- **Time burden.** ~90 minutes distributed across three sessions in two weeks; pauseable.
- **Data leakage.** The exported dataset is de-identified before analysis and before any release.

## 6. Consent

In-app informed consent before the day-zero session. States purpose, data collected, voluntary participation, withdrawal rights, investigator contact. A timestamped consent flag is stored; no digital signature.

## 7. Analysis plan

- **Primary**: Hedges' *g* on paired within-subject differences at day 7 and day 14 with 10,000-resample bootstrap 95% confidence intervals.
- **Secondary**: within-subject differences on the NASA-TLX sub-scales and confidence.
- **Robustness check**: linear mixed-effects model (`lme4::lmer`) with condition as fixed effect and participant as random intercept.

Framed as a design-based research probe; small sample by design.
