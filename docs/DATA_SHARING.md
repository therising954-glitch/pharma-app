# Data Sharing Statement

## What is released with this repository

1. **Source code.** Full source of the PharmaMnemonic back-end (FastAPI + SQLAlchemy + FSRS scheduler) and front-end (React + TailwindCSS), released under the MIT License.
2. **Prompt templates.** The structured chain-of-thought prompt for generation and the reviewer-pass prompt, in `backend/app/llm.py`.
3. **Benchmark output.** The 50-drug × 3-back-end × 2-grounding (`benchmark_output.csv`) with safety and memorability ratings from the two nursing reviewers and three peer raters. Reviewer identities are not disclosed.
4. **De-identified pilot dataset.** Per-participant recall accuracy at day 7 and day 14, NASA-TLX sub-scales, confidence ratings, condition order, and FSRS review-log aggregates (mean stability, mean difficulty, review count). No participant identifier beyond an anonymous study-only ID.
5. **Analysis script.** The R script that reproduces the primary paired-samples analysis and the linear mixed-model robustness check, in `analysis/pilot.R`.

## What is *not* released

- Individual reviewer scores at the per-drug level are aggregated in the benchmark CSV but not attributed to specific reviewers.
- Free-text open-response answers from the pilot are summarised as themes in the Final Paper but not released verbatim, to protect participants' voice-print privacy.
- No API keys or deployment secrets are included; `.env` is git-ignored.

## Licence

MIT for the source code. The de-identified pilot dataset and the benchmark CSV are released under CC BY 4.0; attribution required.

## Reuse contact

Questions or reuse requests: [your.email@university.edu].
