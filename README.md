# PharmaMnemonic

A retrieval-grounded, mnemonic-generating study tool for undergraduate nursing
pharmacology. Combines four cognitive-science commitments into a single
workflow: forced retrieval practice, spaced repetition, keyword mnemonic
encoding, and cognitive-load-managed presentation, with an LLM used only as a
constrained content engine gated by a verified drug registry.

## Stack

- **Backend**: FastAPI, SQLAlchemy, SQLite (Python 3.11+)
- **Frontend**: React 18, Vite, TailwindCSS
- **Scheduler**: FSRS (full 19-weight Free Spaced Repetition Scheduler)
- **Pipeline**: registry lookup → structured chain-of-thought prompt → generator → reviewer pass → FSRS review with cue fading
- **LLM back-ends**: `mock` (offline, default), `openai` (GPT-4o), `anthropic` (Claude 3.5 Sonnet)

## Run the backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate         # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python seed_data.py               # seeds 35 canonical nursing drugs
uvicorn app.main:app --reload --port 8000
```

API docs at http://localhost:8000/docs

### Optional: load a larger registry from openFDA

```bash
python load_openfda.py 2000       # pulls up to 2000 real drugs from the NDC API
```

## Run the frontend

```bash
cd frontend
npm install
npm run dev
```

App at http://localhost:5173

## Configuration

Copy or create `backend/.env`:

```
llm_provider=openai              # or anthropic, or mock (default)
openai_api_key=sk-...
anthropic_api_key=sk-...
```

## Tests, benchmark, and CSV export

```bash
cd backend
pytest                            # 3 FSRS unit tests against published reference vectors
python -m app.eval_harness        # writes benchmark_output.csv
curl http://localhost:8000/api/export -o deck.csv   # de-identified deck export (equity feature)
```

## Safety and scope

- Generation is refused when the requested drug is not in the verified registry.
- A mnemonic is served only after the reviewer LLM approves it against the registry record.
- Up to three regeneration attempts before the pipeline surfaces "no safe mnemonic available".
- Bounded to remember-level factual knowledge. Not clinical advice. No patient data.

## Repository layout

```
backend/
  app/
    main.py         FastAPI app, generate/due/rate/stats endpoints
    pipeline.py     lookup → generate → review → schedule
    llm.py          structured chain-of-thought prompt + reviewer + 3 back-ends
    fsrs.py         full FSRS algorithm (19 weights, unit-tested)
    models.py       SQLAlchemy schema (drugs, mnemonics, cards, logs)
    database.py     SQLite session
    config.py       env-driven settings
    drug_data.py    35-drug canonical seed
    export.py       CSV export endpoint for offline deck use
    eval_harness.py 50-drug benchmark across back-ends × grounding
  load_openfda.py   optional registry expansion via openFDA NDC API
  seed_data.py      one-shot registry seed
  tests/test_fsrs.py  3 unit tests

frontend/
  src/
    App.jsx         3-tab shell (Generate / Review / Library)
    api.js          fetch wrappers
    components/
      Generate.jsx  drug search + pipeline run + result card
      Review.jsx    forced-recall review with cue fading and FSRS rating
      Library.jsx   deck browse
      Flashcard.jsx card with stability-driven cue fading

docs/
  protocol.md          IRB-style retention-pilot protocol summary
  DATA_SHARING.md      data-sharing statement (MIT + CC BY 4.0)

analysis/
  pilot.R              R script: paired-samples Hedges' g + lme4 robustness
  pilot_sample.csv     example 14-participant input for pilot.R
```

## License

MIT for source code. De-identified pilot dataset and benchmark CSV under CC BY 4.0. See `docs/DATA_SHARING.md`.
