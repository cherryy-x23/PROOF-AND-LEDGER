"""Phase 3 Decision Engine orchestrating evidence retrieval, analysis, allocation, and explanation."""

from typing import Dict, List, Optional
from pydantic import BaseModel

from .allocator import CandidateEvaluation, allocate_budget
from .analyzers import analyze_ab_tests, analyze_creatives
from .db import DatabaseManager
from .evidence import retrieve_case_evidence
from .metrics import AdScopeMetrics, evaluate_ad_scope_metrics, to_decision_metrics_json
from .models import CaseEvidenceBundle, CasePlanOutput, EvidenceRefItem
from .question_parser import ExtractedQuestionTerms, extract_question_terms


class CandidateDecisionSummary(BaseModel):
    ad_id: str
    scope_id: str
    eligible_for_funding: bool
    allocated_usd: float
    cap_usd: Optional[float] = None
    rejection_reasons: List[str]
    notes: List[str]


class CaseDecisionResult(BaseModel):
    case_id: str
    output: CasePlanOutput
    candidate_decisions: List[CandidateDecisionSummary]
    uncertainties: List[str]
    integrity_notes: List[str]


def _dedupe_refs(refs: List[EvidenceRefItem]) -> List[EvidenceRefItem]:
    seen = set()
    out: List[EvidenceRefItem] = []
    for r in refs:
        key = (r.source_id, r.detail)
        if key not in seen:
            seen.add(key)
            out.append(r)
    return out


def _build_rationale(
    bundle: CaseEvidenceBundle,
    metrics_list: List[AdScopeMetrics],
    candidates: List[CandidateEvaluation],
    unallocated_usd: float,
    uncertainties: List[str],
    terms: ExtractedQuestionTerms,
) -> str:
    req = bundle.request
    parts: List[str] = []

    funded = [c for c in candidates if c.allocated_usd > 0]
    rejected = [c for c in candidates if not c.eligible_for_funding]

    if funded:
        funded_strs = [f"{c.ad_id} in {c.scope_id} (${c.allocated_usd:g})" for c in funded]
        parts.append(
            f"Allocated ${req.budget_usd - unallocated_usd:g} of ${req.budget_usd:g} USD "
            f"for {req.objective} on '{req.success_event}' to: {', '.join(funded_strs)}."
        )
    else:
        parts.append(
            f"Allocated $0 of ${req.budget_usd:g} USD because no candidate had confirmed, "
            f"eligible, constraint-passing evidence at cutoff {req.as_of}."
        )

    if unallocated_usd > 0:
        parts.append(f"Left ${unallocated_usd:g} USD unallocated due to scope/ad caps or unverified options.")

    if rejected:
        rej_strs = [f"{c.ad_id}/{c.scope_id} ({'; '.join(c.rejection_reasons)})" for c in rejected[:4]]
        parts.append(f"Excluded: {'; '.join(rej_strs)}.")

    if terms.assumptions:
        parts.append(f"Request assumptions ({req.case_id}): {' '.join(terms.assumptions)}")

    if uncertainties:
        parts.append(f"Uncertainties at cutoff: {uncertainties[0]}")

    return " ".join(parts)


def decide_case(
    case_id: str,
    use_sample: bool = False,
    db: Optional[DatabaseManager] = None,
    bundle: Optional[CaseEvidenceBundle] = None,
) -> CaseDecisionResult:
    """Run the full Phase 3 marketing decision intelligence pipeline for one case."""
    ev_bundle = bundle or retrieve_case_evidence(case_id, use_sample=use_sample, db=db)
    terms = extract_question_terms(ev_bundle.request)

    metrics_list = evaluate_ad_scope_metrics(ev_bundle, extracted_terms=terms)
    decision_metrics = to_decision_metrics_json(metrics_list)

    creative_recs, creative_refs = analyze_creatives(ev_bundle, metrics_list)
    alloc_res = allocate_budget(ev_bundle, metrics_list)
    comparisons, ab_refs = analyze_ab_tests(
        ev_bundle,
        metrics_list,
        creative_recs,
        unallocated_budget_usd=alloc_res.unallocated_budget_usd,
        extracted_terms=terms,
    )

    all_uncertainties = list(alloc_res.uncertainties) + list(terms.ambiguities)

    # Collect real report evidence refs for evaluated metrics
    metric_refs: List[EvidenceRefItem] = []
    for m in metrics_list:
        for rid in m.supporting_report_ids:
            metric_refs.append(
                EvidenceRefItem(
                    source_id=rid,
                    detail=f"Supports {m.ad_id} in {m.scope_id} ({m.primary_metric.name}={m.primary_metric.value}, status={m.primary_metric.status}).",
                )
            )
    if terms.assumptions:
        metric_refs.append(
            EvidenceRefItem(
                source_id=ev_bundle.request.case_id,
                detail=" ".join(terms.assumptions),
            )
        )

    all_refs = _dedupe_refs(metric_refs + alloc_res.evidence_refs + ab_refs + creative_refs)

    rationale = _build_rationale(
        ev_bundle,
        metrics_list,
        alloc_res.candidates,
        alloc_res.unallocated_budget_usd,
        all_uncertainties,
        terms,
    )

    plan = CasePlanOutput(
        case_id=ev_bundle.request.case_id,
        allocations_json=alloc_res.allocations,
        unallocated_budget_usd=alloc_res.unallocated_budget_usd,
        decision_metrics_json=decision_metrics,
        creative_recommendations_json=creative_recs,
        comparisons_json=comparisons,
        evidence_refs_json=all_refs,
        rationale=rationale,
    )

    cand_summaries = [
        CandidateDecisionSummary(
            ad_id=c.ad_id,
            scope_id=c.scope_id,
            eligible_for_funding=c.eligible_for_funding,
            allocated_usd=c.allocated_usd,
            cap_usd=c.cap_usd,
            rejection_reasons=c.rejection_reasons,
            notes=c.notes,
        )
        for c in alloc_res.candidates
    ]

    return CaseDecisionResult(
        case_id=ev_bundle.request.case_id,
        output=plan,
        candidate_decisions=cand_summaries,
        uncertainties=all_uncertainties,
        integrity_notes=ev_bundle.integrity_notes,
    )
