# PROOF & LEDGER

Deterministic, evidence-grounded marketing budget allocation and decision-intelligence agent for the **HackerRank Orchestrate — December 2026** challenge.

---

## 1. Project Overview & Problem Solved

**PROOF & LEDGER** evaluates 500 marketing budget requests across 30 client campaigns, recommending which ad variants and placements to fund in USD, how much to allocate, what budget to leave unallocated, what creative edits or A/B tests to propose, and which database records support every claim.

Core data-integrity guarantees:
- **Cutoff enforcement**: Every decision filters deliveries, outcome reports, secondary reports, ad limits, A/B tests, and video segment metrics to `<= as_of`.
- **Conservative eligibility & capacity**: `eligible = NULL` or `0` is treated as ineligible; `remaining_capacity = NULL` is treated as unknown (never unlimited).
- **Pending & unavailable protection**: Pending or zero-denominator secondary metrics never count as passing constraints (`meets_limit = null`) and block unsupported scaling.
- **Peer vs. campaign separation**: Peer ads are surfaced strictly for creative inspiration, never as client campaign performance.
- **Exact budget reconciliation**: `sum(allocation_usd) + unallocated_budget_usd == request.budget_usd` for every case.

---

## 2. Architecture & Technology Stack

- **Backend & Decision Engine**: Python 3.10+ (tested on Python 3.13.9), FastAPI, Uvicorn, Pydantic, stdlib `sqlite3` (read-only connections), `csv`.
- **Frontend**: Plain HTML5, CSS3, and ES Modules (`frontend/`), zero build step or external JS dependencies.
- **Evaluator**: Deterministic Python validator (`evaluation/main.py`) verifying schema, JSON validity, 500-case coverage, budget reconciliation, eligibility, caps, secondary constraints, and DB `source_id` references.

---

## 3. Folder Structure (inside `code.zip` / `code/`)

```text
├── README.md                  # This project guide
├── requirements.txt           # Python dependencies (fastapi, uvicorn, pydantic)
├── main.py                    # CLI & batch generator (output.csv / --serve / --case / --decide)
├── backend/
│   ├── __init__.py
│   ├── config.py              # Dataset & 8 SQLite DB path resolution
│   ├── db.py                  # Read-only SQLite DatabaseManager
│   ├── models.py              # Pydantic models for evidence & output.csv contract
│   ├── loaders.py             # CSV request, campaign brief, and local media loaders
│   ├── evidence.py            # Cutoff- and integrity-enforced evidence retrieval
│   ├── question_parser.py     # Conservative extractor for free-text financial/test terms
│   ├── metrics.py             # Primary outcome & secondary constraint evaluators
│   ├── analyzers.py           # Creative/video segment & A/B test analyzers
│   ├── allocator.py           # Evidence-grounded USD budget allocator
│   ├── decision_engine.py     # End-to-end decide_case() orchestrator
│   ├── api.py                 # FastAPI REST API + media server
│   └── README_API.md          # Endpoint & schema reference
├── evaluation/
│   ├── main.py                # 500-case & 37-sample evaluator
│   ├── evaluation.md          # Per-case verdicts & sample benchmark summary
│   └── usage_report.md        # Token usage & cost report (0 external LLM calls)
└── frontend/                  # Complete Proof & Ledger web UI (from proof-and-ledger/)
    ├── index.html             # Landing page
    ├── app.html               # Interactive decision-intelligence workspace
    ├── css/styles.css         # Paper & Ink theme styles
    ├── js/config.js           # API base URL & endpoint configuration
    ├── js/api.js              # FastAPI client & view-model adapters
    ├── js/ui.js               # USD/percent formatters, status chips, safe escaping
    ├── js/views.js            # Dashboard, Campaigns, Decision, Analysis, Creative, A/B, Allocation, Evidence, History
    ├── js/main.js             # Hash router & settings
    ├── js/mock.js             # Optional offline mock fallback (disabled by default)
    ├── README.md
    ├── ARCHITECTURE.md
    └── API_CONTRACTS.md
```

---

## 4. Prerequisites & Dependencies

- **Python**: 3.10 or higher (tested on `Python 3.13.9`).
- **Packages** (`requirements.txt`):
  - `fastapi>=0.115.0`
  - `uvicorn>=0.30.0`
  - `pydantic>=2.10.0`

Install dependencies:

```bash
pip install -r requirements.txt
```

---

## 5. Dataset Requirements & Expected Locations

`backend/config.py` resolves `DATASET_DIR` as `../dataset` relative to the `code/` directory (i.e., `dataset/` at the repository root alongside `code/`). Expected contents:
- `dataset/marketing_requests.csv` (500 scored requests)
- `dataset/sample_marketing_requests.csv` (37 sample requests)
- `dataset/sample_output.csv` (37 worked sample plans)
- `dataset/campaign_briefs/` (30 Markdown campaign briefs)
- `dataset/media/` (creative `.jpg`/`.mp4` assets)
- All 8 SQLite databases: `ads.sqlite`, `case_scopes.sqlite`, `ad_limits.sqlite`, `delivery_report.sqlite`, `outcome_reports.sqlite`, `secondary_reports.sqlite`, `ab_tests.sqlite`, `video_segment_metrics.sqlite`

---

## 6. Backend Setup & Startup Commands

From the `code/` directory (with `../dataset` present):

```bash
pip install -r requirements.txt
python main.py --serve --host 127.0.0.1 --port 8000
```

Verify the backend is healthy at `http://127.0.0.1:8000/health`.

---

## 7. Frontend Setup & Startup Commands

No build step is required. From the `frontend/` directory:

```bash
python -m http.server 5173 --bind 127.0.0.1
```

Open `http://127.0.0.1:5173/index.html` or `http://127.0.0.1:5173/app.html` in a browser while the FastAPI backend is running on `http://127.0.0.1:8000`.

---

## 8. Regenerating `output.csv` & Running Evaluation

From the repository root (where `code/` and `dataset/` sit side by side):

```bash
# Regenerate output.csv (500 scored decisions) at the repository root
python code/main.py

# Run the evaluator and update evaluation/evaluation.md and evaluation/usage_report.md
python code/evaluation/main.py
```

---

## 9. API Integration & Configuration

- `frontend/js/config.js` defaults `API_BASE_URL` to `http://127.0.0.1:8000` and `USE_MOCK` to `false` (`pl.mock = '0'`). Both can be adjusted in the sidebar settings in `app.html`.
- CORS is enabled in `backend/api.py` for browser requests.
- Implemented endpoints (documented in `backend/README_API.md`):
  - `GET /health`
  - `GET /requests` & `GET /requests/{case_id}`
  - `GET /campaigns` & `GET /campaigns/{campaign_id}`
  - `GET /cases/{case_id}/evidence`
  - `POST /cases/{case_id}/decide`
  - `POST /cases/{case_id}/plan/validate`
  - `GET /media/{asset_path}`

---

## 10. Important Limitations & Assumptions

- **100% Deterministic Processing**: No external LLM APIs are called (`0` model calls, `0` tokens, `$0.00` external model cost).
- **Conservative Free-Text Extraction**: `backend/question_parser.py` extracts explicit per-unit values, effective dates, and test arm/setup costs only when structured CSV fields are missing and values are unambiguous. Narrative-only projections or unstated deadline durations remain `null` / `unavailable`.
- **Session-Scoped Frontend History**: `frontend/js/api.js` caches analyzed decisions in browser `sessionStorage` (`pl.history.v1`) during a session; the backend does not persist UI run history across restarts.
- **Evaluation Results**: On the 500 scored requests, `evaluation/main.py` recorded `PASS: 190`, `PARTIAL: 310` (due to genuine cutoff uncertainties such as `NULL remaining_capacity`, pending metrics, or unstated test deadlines), and `FAIL: 0`, with `37/37` sample budget reconciliations and `36/37` exact sample allocation matches (the single `case_12` difference is documented in `evaluation/evaluation.md`).
