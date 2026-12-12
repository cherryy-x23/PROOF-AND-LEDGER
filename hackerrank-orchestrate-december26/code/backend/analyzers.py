"""Creative, video segment, and A/B test analyzers for Phase 3."""

from collections import defaultdict
from datetime import date, timedelta
from typing import Dict, List, Optional, Tuple

from .metrics import AdScopeMetrics
from .models import (
    ABTestComparison,
    AdRecord,
    CaseEvidenceBundle,
    ComparisonItem,
    CreativeRecommendationItem,
    EvidenceRefItem,
    VideoSegmentMetric,
)
from .question_parser import ExtractedQuestionTerms


def analyze_creatives(
    bundle: CaseEvidenceBundle,
    metrics_list: List[AdScopeMetrics],
) -> Tuple[List[CreativeRecommendationItem], List[EvidenceRefItem]]:
    """Generate evidence-grounded creative recommendations from campaign ads, video segments, and peer inspiration."""
    recs: List[CreativeRecommendationItem] = []
    refs: List[EvidenceRefItem] = []

    ads_by_id: Dict[str, AdRecord] = {a.ad_id: a for a in bundle.campaign_ads}
    delivery_to_ad: Dict[str, str] = {
        d.delivery_id: d.ad_id for d in bundle.deliveries if not d.is_peer
    }

    # 1. Analyze video segment metrics for client deliveries
    segs_by_delivery: Dict[str, List[VideoSegmentMetric]] = defaultdict(list)
    for seg in bundle.video_segments:
        if seg.delivery_id in delivery_to_ad:
            segs_by_delivery[seg.delivery_id].append(seg)

    for did, segs in sorted(segs_by_delivery.items()):
        ad_id = delivery_to_ad[did]
        if len(segs) < 2:
            continue
        opening = segs[0]
        # Find the segment with the highest CTA clicks after the opening
        later_segs = [s for s in segs[1:] if s.cta_clicks is not None]
        if not later_segs:
            continue
        best_later = max(later_segs, key=lambda s: s.cta_clicks or 0)
        opening_cta = opening.cta_clicks or 0
        if (best_later.cta_clicks or 0) > opening_cta:
            recs.append(
                CreativeRecommendationItem(
                    ad_variant_id=ad_id,
                    element="video opening",
                    proposed_change=(
                        f"Test moving the {best_later.timestamp_label} segment to the opening "
                        f"(had {best_later.cta_clicks} CTA clicks vs {opening_cta} in {opening.timestamp_label})."
                    ),
                    reference=best_later.timestamp_label,
                    reason=(
                        f"In {did}, {best_later.timestamp_label} generated {best_later.cta_clicks} CTA clicks "
                        f"with {best_later.playbacks_at_start}->{best_later.playbacks_at_end} playbacks, "
                        f"outperforming the opening {opening.timestamp_label} ({opening_cta} CTA clicks)."
                    ),
                    source_id=best_later.segment_report_id,
                )
            )
            refs.append(
                EvidenceRefItem(
                    source_id=best_later.segment_report_id,
                    detail=(
                        f"{ad_id} ({did}) segment {best_later.timestamp_label} recorded "
                        f"{best_later.cta_clicks} CTA clicks ({best_later.playbacks_at_start} to "
                        f"{best_later.playbacks_at_end} playbacks)."
                    ),
                )
            )

    # 2. Check campaign ads for missing media or copy/CTA observations when no video rec was added
    if not recs and bundle.peer_ads:
        peer = bundle.peer_ads[0]
        peer_desc = f"Peer creative inspiration ({peer.brand} {peer.ad_id})"
        if peer.cta:
            peer_desc += f" uses CTA '{peer.cta}'"
        if peer.media_asset.exists:
            peer_desc += f" with {peer.media_asset.media_type} asset ({peer.media_path})"
        recs.append(
            CreativeRecommendationItem(
                ad_variant_id=None,
                element="creative concept (peer inspiration)",
                proposed_change=(
                    f"Consider testing a creative treatment inspired by {peer.brand}'s {peer.ad_id} "
                    f"(inspiration only; not client performance)."
                ),
                reference=peer.media_path or peer.cta,
                reason=peer_desc,
                source_id=peer.ad_id,
            )
        )
        refs.append(
            EvidenceRefItem(
                source_id=peer.ad_id,
                detail=f"Peer ad from {peer.brand} referenced strictly for creative inspiration (not client performance).",
            )
        )

    return recs, refs


def _check_test_deadline(
    as_of: str,
    extracted_terms: Optional[ExtractedQuestionTerms],
) -> Optional[bool]:
    if extracted_terms is None:
        return None
    if not extracted_terms.test_review_date or extracted_terms.test_required_days is None:
        return None
    try:
        as_of_dt = date.fromisoformat(as_of)
        rev_dt = date.fromisoformat(extracted_terms.test_review_date)
        return (as_of_dt + timedelta(days=extracted_terms.test_required_days)) <= rev_dt
    except Exception:
        return None


def analyze_ab_tests(
    bundle: CaseEvidenceBundle,
    metrics_list: List[AdScopeMetrics],
    creative_recs: List[CreativeRecommendationItem],
    unallocated_budget_usd: Optional[float] = None,
    extracted_terms: Optional[ExtractedQuestionTerms] = None,
) -> Tuple[List[ComparisonItem], List[EvidenceRefItem]]:
    """Analyze completed A/B tests and propose follow-up tests when supported by evidence."""
    req = bundle.request
    comparisons: List[ComparisonItem] = []
    refs: List[EvidenceRefItem] = []

    metrics_by_delivery: Dict[str, AdScopeMetrics] = {}
    for m in metrics_list:
        for did in m.delivery_ids:
            metrics_by_delivery[did] = m

    for comp in bundle.ab_tests:
        arm_ids = []
        varied = []
        held_fixed = []
        arm_summaries = []

        for arm in comp.arms:
            if arm.arm_id not in arm_ids:
                arm_ids.append(arm.arm_id)
            if arm.changed_element not in varied:
                varied.append(arm.changed_element)
            if arm.held_fixed not in held_fixed:
                held_fixed.append(arm.held_fixed)

            m = metrics_by_delivery.get(arm.delivery_id)
            if m is not None:
                p_str = (
                    f"{m.primary_metric.name}={m.primary_metric.value} {m.primary_metric.unit} ({m.primary_metric.status})"
                )
                if m.secondary_metric is not None:
                    s_str = (
                        f"{m.secondary_metric.name}={m.secondary_metric.value}% "
                        f"({m.secondary_metric.status}, meets_limit={m.secondary_metric.meets_limit})"
                    )
                else:
                    s_str = "no secondary metric"
                arm_summaries.append(f"{arm.arm_id} ({arm.delivery_id}, {m.ad_id}): {p_str}; {s_str}")
            else:
                arm_summaries.append(f"{arm.arm_id} ({arm.delivery_id}): delivery metrics unavailable at cutoff")

        finding = " | ".join(arm_summaries)
        comparisons.append(
            ComparisonItem(
                status="analyzed",
                comparison_id=comp.comparison_id,
                arms=arm_ids,
                varied=varied,
                held_fixed=held_fixed,
                finding=finding,
            )
        )
        refs.append(
            EvidenceRefItem(
                source_id=comp.comparison_id,
                detail=f"Completed A/B comparison covering arms {', '.join(arm_ids)} reported on or before {req.as_of}.",
            )
        )

    # Propose a follow-up test if a video opening change was recommended or test pricing was given
    est_cost = extracted_terms.estimated_test_cost_usd if extracted_terms else None
    avail_for_test = unallocated_budget_usd
    fits_budget: Optional[bool] = (
        round(avail_for_test, 2) >= round(est_cost, 2)
        if (est_cost is not None and avail_for_test is not None)
        else None
    )
    fits_deadline = _check_test_deadline(req.as_of, extracted_terms)

    sec_clause = (
        f" and {req.secondary_metric} {req.secondary_operator} {req.secondary_limit_pct}%"
        if req.secondary_metric and req.secondary_operator and req.secondary_limit_pct is not None
        else ""
    )

    proposed_added = False
    for rec in creative_recs:
        if rec.ad_variant_id is not None and rec.element == "video opening":
            comparisons.append(
                ComparisonItem(
                    status="proposed",
                    comparison_id=None,
                    arms=["current opening", f"lead with {rec.reference}"],
                    varied=["opening video segment"],
                    held_fixed=["target audience", "ad copy", "CTA", "placement", "equal arm spend"],
                    decision_rule=(
                        f"Switch to the {rec.reference} opening if it improves {req.objective} "
                        f"on '{req.success_event}'{sec_clause} after both arms settle."
                    ),
                    estimated_cost_usd=est_cost,
                    available_for_test_usd=avail_for_test if est_cost is not None else None,
                    fits_budget=fits_budget,
                    fits_deadline=fits_deadline,
                )
            )
            proposed_added = True
            break

    if not proposed_added and est_cost is not None:
        comparisons.append(
            ComparisonItem(
                status="proposed",
                comparison_id=None,
                arms=["control variant", "proposed treatment variant"],
                varied=["single creative/copy element per request"],
                held_fixed=["target audience", "placement", "offer", "equal arm spend"],
                decision_rule=(
                    f"Adopt treatment if it improves {req.objective} "
                    f"on '{req.success_event}'{sec_clause} after both arms settle."
                ),
                estimated_cost_usd=est_cost,
                available_for_test_usd=avail_for_test,
                fits_budget=fits_budget,
                fits_deadline=fits_deadline,
            )
        )

    return comparisons, refs
