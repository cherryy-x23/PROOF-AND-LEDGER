# PROOF & LEDGER — Backend API Reference

Base server: `uvicorn backend.api:app --host 127.0.0.1 --port 8000` (run from `hackerrank-orchestrate-december26/code/`)

Currency: **USD**

## Endpoints

### `GET /health`
Verifies connectivity to all 8 SQLite databases (`ads`, `case_scopes`, `ad_limits`, `delivery_report`, `outcome_reports`, `secondary_reports`, `ab_tests`, `video_segment_metrics`) and returns dataset counts (`scored_requests: 500`, `sample_requests: 37`, `campaign_briefs: 30`).

### `GET /requests`
Query parameters:
- `dataset`: `scored` (default) | `sample`
- `campaign_id`: optional filter (e.g. `campaign_03`)
- `limit`: `1..500` (default `50`)
- `offset`: `>= 0` (default `0`)

Returns `List[MarketingRequest]`.

### `GET /requests/{case_id}`
Query parameters:
- `dataset`: `scored` (default) | `sample`

Returns a single `MarketingRequest`.

### `GET /campaigns`
Returns `List[CampaignBrief]` for all 30 campaigns.

### `GET /campaigns/{campaign_id}`
Returns `{ "brief": CampaignBrief, "campaign_ads": List[AdRecord], "peer_ads": List[AdRecord] }`.

### `GET /cases/{case_id}/evidence`
Query parameters:
- `dataset`: `scored` (default) | `sample`

Returns `CaseEvidenceBundle` containing:
- `request` (`MarketingRequest` with `as_of`, `decision_deadline`, `budget_usd`, `success_event`, `secondary_metric`, `secondary_operator`, `secondary_limit_pct`)
- `campaign_brief` (`CampaignBrief`)
- `campaign_ads` and `peer_ads` (`AdRecord` with `MediaAsset` metadata)
- `scopes`, `eligible_scope_ids`, `ineligible_scope_ids` (`NULL` eligibility is strictly marked ineligible)
- `deliveries` (filtered to `delivery_date <= as_of`) and `peer_deliveries` (`is_peer=true`, creative inspiration only)
- `outcome_reports` (filtered to `reported_on <= as_of`, `status` in `confirmed | pending | unavailable`, `is_qualifying_outcome` matched to `request.success_event`)
- `secondary_reports` (filtered to `reported_on <= as_of`, `status` in `confirmed | pending | unavailable`, `meets_limit` is `null` when pending/unavailable)
- `ad_limits` (filtered to `reported_on <= as_of` and `effective_on <= as_of`, with explicit `remaining_capacity_is_unknown` when `NULL`)
- `ab_tests` (filtered to `reported_on <= as_of`)
- `video_segments` (filtered to `reported_on <= as_of`)
- `integrity_notes`

### `GET /media/{asset_path}`
Safely serves local image/video files from `dataset/media/` (e.g., `/media/starbucks/scheduled-pickup-1094349916323568.mp4`).

### `POST /cases/{case_id}/decide`
Query parameters:
- `dataset`: `scored` (default) | `sample`

Runs the Phase 3 deterministic decision engine on the case's `CaseEvidenceBundle` and returns `CaseDecisionResult`:
- `case_id`: request ID
- `output`: `CasePlanOutput` matching `output.csv` (`allocations_json`, `unallocated_budget_usd`, `decision_metrics_json`, `creative_recommendations_json`, `comparisons_json`, `evidence_refs_json`, `rationale`)
- `candidate_decisions`: per-`(ad_id, scope_id)` eligibility, cap, allocation, and rejection reasons
- `uncertainties`: pending metrics or unknown capacity notes
- `integrity_notes`: cutoff and data integrity notes

### `POST /cases/{case_id}/plan/validate`
Accepts a `CasePlanOutput` JSON body matching `dataset/output_json.md` and validates scope eligibility and USD budget reconciliation (`allocated + unallocated == request.budget_usd`).
