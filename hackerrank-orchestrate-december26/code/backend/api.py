"""FastAPI backend service for PROOF & LEDGER."""

from typing import Any, Dict, List, Optional
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel

from .config import CURRENCY
from .db import DatabaseManager
from .decision_engine import CaseDecisionResult, decide_case
from .evidence import get_campaign_ads, get_case_scopes, retrieve_case_evidence
from .loaders import (
    get_marketing_request,
    load_campaign_briefs,
    load_marketing_requests,
    resolve_media_asset,
)
from .models import (
    AdRecord,
    CampaignBrief,
    CaseEvidenceBundle,
    CasePlanOutput,
    MarketingRequest,
)

app = FastAPI(
    title="PROOF & LEDGER Backend API",
    version="0.1.0",
    description="Evidence retrieval, integrity verification, and structured decision API for HackerRank Orchestrate December 2026.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

_db = DatabaseManager()


class PlanValidationResult(BaseModel):
    case_id: str
    valid: bool
    errors: List[str]
    warnings: List[str]
    allocated_total_usd: float
    unallocated_budget_usd: float
    request_budget_usd: float


@app.get("/health")
def health() -> Dict[str, Any]:
    """Verify all 8 SQLite databases, request counts, and campaign briefs."""
    db_status = _db.verify_all()
    scored_requests = load_marketing_requests(use_sample=False)
    sample_requests = load_marketing_requests(use_sample=True)
    briefs = load_campaign_briefs(db=_db)
    return {
        "status": "ok",
        "currency": CURRENCY,
        "databases": db_status,
        "counts": {
            "scored_requests": len(scored_requests),
            "sample_requests": len(sample_requests),
            "campaign_briefs": len(briefs),
        },
    }


@app.get("/requests", response_model=List[MarketingRequest])
def list_requests(
    dataset: str = Query("scored", pattern="^(scored|sample)$"),
    campaign_id: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
) -> List[MarketingRequest]:
    """List marketing requests from the scored (500) or sample (37) dataset."""
    rows = load_marketing_requests(use_sample=(dataset == "sample"))
    if campaign_id:
        rows = [r for r in rows if r.campaign_id == campaign_id]
    return rows[offset : offset + limit]


@app.get("/requests/{case_id}", response_model=MarketingRequest)
def get_request(
    case_id: str,
    dataset: str = Query("scored", pattern="^(scored|sample)$"),
) -> MarketingRequest:
    """Retrieve a single marketing request by case_id."""
    req = get_marketing_request(case_id, use_sample=(dataset == "sample"))
    if req is None:
        raise HTTPException(status_code=404, detail=f"Request '{case_id}' not found in {dataset} dataset.")
    return req


@app.get("/campaigns", response_model=List[CampaignBrief])
def list_campaigns() -> List[CampaignBrief]:
    """List all 30 campaign briefs."""
    briefs = load_campaign_briefs(db=_db)
    return [briefs[k] for k in sorted(briefs)]


@app.get("/campaigns/{campaign_id}")
def get_campaign(campaign_id: str) -> Dict[str, Any]:
    """Retrieve a campaign brief and its associated campaign/peer ads."""
    briefs = load_campaign_briefs(db=_db)
    brief = briefs.get(campaign_id)
    if brief is None:
        raise HTTPException(status_code=404, detail=f"Campaign '{campaign_id}' not found.")
    campaign_ads, peer_ads = get_campaign_ads(campaign_id, db=_db)
    return {
        "brief": brief,
        "campaign_ads": campaign_ads,
        "peer_ads": peer_ads,
    }


@app.get("/cases/{case_id}/evidence", response_model=CaseEvidenceBundle)
def get_case_evidence(
    case_id: str,
    dataset: str = Query("scored", pattern="^(scored|sample)$"),
) -> CaseEvidenceBundle:
    """Retrieve full cutoff-enforced, integrity-checked evidence for one case."""
    try:
        return retrieve_case_evidence(case_id, use_sample=(dataset == "sample"), db=_db)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/cases/{case_id}/decide", response_model=CaseDecisionResult)
def run_case_decision(
    case_id: str,
    dataset: str = Query("scored", pattern="^(scored|sample)$"),
) -> CaseDecisionResult:
    """Run the Phase 3 marketing decision intelligence engine for one case."""
    try:
        return decide_case(case_id, use_sample=(dataset == "sample"), db=_db)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get("/media/{asset_path:path}")
def get_media(asset_path: str) -> FileResponse:
    """Serve a local image or video asset from dataset/media/."""
    normalized = asset_path.lstrip("/")
    if not normalized.startswith("media/"):
        normalized = f"media/{normalized}"
    asset = resolve_media_asset(normalized)
    if not asset.exists or not asset.absolute_path:
        raise HTTPException(status_code=404, detail=f"Media asset '{asset_path}' not found.")
    return FileResponse(asset.absolute_path)


@app.post("/cases/{case_id}/plan/validate", response_model=PlanValidationResult)
def validate_case_plan(
    case_id: str,
    plan: CasePlanOutput,
    dataset: str = Query("scored", pattern="^(scored|sample)$"),
) -> PlanValidationResult:
    """Validate a structured CasePlanOutput against request budget and scope eligibility."""
    req = get_marketing_request(case_id, use_sample=(dataset == "sample"))
    if req is None:
        raise HTTPException(status_code=404, detail=f"Request '{case_id}' not found in {dataset} dataset.")

    errors: List[str] = []
    warnings: List[str] = []

    if plan.case_id != case_id:
        errors.append(f"Plan case_id '{plan.case_id}' does not match path '{case_id}'.")

    scopes = {s.scope_id: s for s in get_case_scopes(case_id, db=_db)}
    allocated_total = sum(item.allocation_usd for item in plan.allocations_json)

    for item in plan.allocations_json:
        if item.allocation_usd < 0:
            errors.append(f"Negative allocation_usd ({item.allocation_usd}) for {item.ad_variant_id}.")
        sc = scopes.get(item.scope.scope_id)
        if sc is None:
            errors.append(f"Scope '{item.scope.scope_id}' does not belong to '{case_id}'.")
        elif not sc.is_eligible:
            errors.append(f"Scope '{item.scope.scope_id}' is not eligible ({sc.eligibility_note}).")

    if round(allocated_total + plan.unallocated_budget_usd, 4) != round(req.budget_usd, 4):
        errors.append(
            f"Budget mismatch: allocated ({allocated_total}) + unallocated ({plan.unallocated_budget_usd}) != request budget ({req.budget_usd})."
        )

    return PlanValidationResult(
        case_id=case_id,
        valid=len(errors) == 0,
        errors=errors,
        warnings=warnings,
        allocated_total_usd=allocated_total,
        unallocated_budget_usd=plan.unallocated_budget_usd,
        request_budget_usd=req.budget_usd,
    )
