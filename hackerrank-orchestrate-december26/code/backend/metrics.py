"""Primary outcome and secondary constraint evaluators for Phase 3."""

from collections import defaultdict
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from .models import (
    CaseEvidenceBundle,
    DecisionMetricItem,
    DeliveryRecord,
    OutcomeReport,
    PrimaryMetricValue,
    ScopeRef,
    SecondaryMetricValue,
    SecondaryReport,
)
from .question_parser import ExtractedQuestionTerms


@dataclass
class AdScopeMetrics:
    """Aggregated historical metrics for a single (ad_id, scope_id) pair at cutoff."""

    ad_id: str
    scope_id: str
    delivery_ids: List[str]
    impressions: int
    clicks: int
    spend_usd: float
    qualifying_outcomes: Optional[int]
    primary_status: str  # confirmed | pending | unavailable
    cost_per_outcome: Optional[float]
    conversion_rate_pct: Optional[float]
    net_value_usd: Optional[float]
    roas: Optional[float]
    primary_metric: PrimaryMetricValue
    secondary_metric: Optional[SecondaryMetricValue]
    supporting_report_ids: List[str]


def _evaluate_operator(value: float, operator: str, limit: float) -> Optional[bool]:
    op = operator.strip()
    if op == "<=":
        return value <= limit
    if op == "<":
        return value < limit
    if op == ">=":
        return value >= limit
    if op == ">":
        return value > limit
    if op in ("=", "=="):
        return value == limit
    return None


def evaluate_ad_scope_metrics(
    bundle: CaseEvidenceBundle,
    extracted_terms: Optional[ExtractedQuestionTerms] = None,
) -> List[AdScopeMetrics]:
    """Compute primary and secondary metrics per (ad_id, scope_id) from client deliveries."""
    req = bundle.request

    # Index deliveries by (ad_id, scope_id) - client deliveries only (never peer)
    grouped_deliveries: Dict[Tuple[str, str], List[DeliveryRecord]] = defaultdict(list)
    for d in bundle.deliveries:
        if not d.is_peer:
            grouped_deliveries[(d.ad_id, d.scope_id)].append(d)

    outcomes_by_delivery: Dict[str, List[OutcomeReport]] = defaultdict(list)
    for r in bundle.outcome_reports:
        outcomes_by_delivery[r.delivery_id].append(r)

    secondary_by_delivery: Dict[str, List[SecondaryReport]] = defaultdict(list)
    for r in bundle.secondary_reports:
        secondary_by_delivery[r.delivery_id].append(r)

    results: List[AdScopeMetrics] = []
    for (ad_id, scope_id), delivs in sorted(grouped_deliveries.items()):
        delivery_ids = [d.delivery_id for d in delivs]
        impressions = sum(d.impressions for d in delivs)
        clicks = sum(d.clicks for d in delivs)
        spend_usd = round(sum(d.spend_usd for d in delivs), 4)
        supporting_ids: List[str] = []

        # --- Primary outcome analysis (strictly matching req.success_event) ---
        qual_reports = [
            r
            for did in delivery_ids
            for r in outcomes_by_delivery.get(did, [])
            if r.event == req.success_event
        ]
        for r in qual_reports:
            supporting_ids.append(r.report_id)

        if not qual_reports:
            primary_status = "unavailable"
            qual_outcomes: Optional[int] = None
        elif any(r.status == "pending" for r in qual_reports):
            primary_status = "pending"
            qual_outcomes = None
        elif all(r.status == "confirmed" and r.count is not None for r in qual_reports):
            primary_status = "confirmed"
            qual_outcomes = sum(r.count for r in qual_reports if r.count is not None)
        else:
            primary_status = "unavailable"
            qual_outcomes = None

        cost_per_outcome: Optional[float] = None
        conversion_rate_pct: Optional[float] = None
        net_value_usd: Optional[float] = None
        roas: Optional[float] = None

        if primary_status == "confirmed" and qual_outcomes is not None:
            if qual_outcomes > 0:
                cost_per_outcome = round(spend_usd / qual_outcomes, 4)
            if clicks > 0:
                conversion_rate_pct = round((qual_outcomes / clicks) * 100.0, 4)
            # CSV structured fields are source of truth; fall back to extracted question terms only if missing
            eff_outcome_val = req.outcome_value_usd
            if eff_outcome_val is None and extracted_terms is not None:
                eff_outcome_val = extracted_terms.per_ad_outcome_value_usd.get(
                    ad_id, extracted_terms.default_outcome_value_usd
                )
            eff_incentive = req.incentive_cost_usd
            if eff_incentive is None and extracted_terms is not None:
                eff_incentive = extracted_terms.incentive_cost_usd

            if eff_outcome_val is not None:
                unit_net = eff_outcome_val - (eff_incentive or 0.0)
                net_value_usd = round(qual_outcomes * unit_net - spend_usd, 4)
                if spend_usd > 0:
                    roas = round((qual_outcomes * eff_outcome_val) / spend_usd, 4)

        # Build PrimaryMetricValue matching request.objective
        if req.objective == "cost_per_outcome":
            pval = cost_per_outcome
            pstatus = primary_status if (primary_status != "confirmed" or pval is not None) else "unavailable"
            primary_metric = PrimaryMetricValue(
                name="cost_per_outcome",
                value=pval,
                unit="USD",
                status=pstatus,
            )
        elif req.objective == "max_confirmed_outcomes":
            primary_metric = PrimaryMetricValue(
                name="max_confirmed_outcomes",
                value=float(qual_outcomes) if qual_outcomes is not None else None,
                unit="count",
                status=primary_status,
            )
        elif req.objective == "net_value":
            pval = net_value_usd
            pstatus = primary_status if (primary_status != "confirmed" or pval is not None) else "unavailable"
            primary_metric = PrimaryMetricValue(
                name="net_value",
                value=pval,
                unit="USD",
                status=pstatus,
            )
        else:
            primary_metric = PrimaryMetricValue(
                name=req.objective,
                value=None,
                unit="USD",
                status="unavailable",
            )

        # --- Secondary constraint analysis ---
        secondary_metric: Optional[SecondaryMetricValue] = None
        if req.secondary_metric and req.secondary_operator and req.secondary_limit_pct is not None:
            sec_reports = [
                r
                for did in delivery_ids
                for r in secondary_by_delivery.get(did, [])
                if r.metric == req.secondary_metric
            ]
            for r in sec_reports:
                supporting_ids.append(r.report_id)

            if not sec_reports:
                sec_status = "unavailable"
                sec_val = None
                meets_limit = None
            elif any(r.status == "pending" for r in sec_reports):
                sec_status = "pending"
                sec_val = None
                meets_limit = None
            elif all(
                r.status == "confirmed" and r.numerator is not None and r.denominator is not None
                for r in sec_reports
            ):
                total_num = sum(r.numerator for r in sec_reports if r.numerator is not None)
                total_den = sum(r.denominator for r in sec_reports if r.denominator is not None)
                if total_den > 0:
                    sec_status = "confirmed"
                    sec_val = round((total_num / total_den) * 100.0, 2)
                    meets_limit = _evaluate_operator(
                        sec_val, req.secondary_operator, req.secondary_limit_pct
                    )
                else:
                    sec_status = "unavailable"
                    sec_val = None
                    meets_limit = None
            else:
                sec_status = "unavailable"
                sec_val = None
                meets_limit = None

            secondary_metric = SecondaryMetricValue(
                name=req.secondary_metric,
                value=sec_val,
                unit="percent",
                status=sec_status,
                operator=req.secondary_operator,
                limit=req.secondary_limit_pct,
                meets_limit=meets_limit,
            )

        results.append(
            AdScopeMetrics(
                ad_id=ad_id,
                scope_id=scope_id,
                delivery_ids=delivery_ids,
                impressions=impressions,
                clicks=clicks,
                spend_usd=spend_usd,
                qualifying_outcomes=qual_outcomes,
                primary_status=primary_status,
                cost_per_outcome=cost_per_outcome,
                conversion_rate_pct=conversion_rate_pct,
                net_value_usd=net_value_usd,
                roas=roas,
                primary_metric=primary_metric,
                secondary_metric=secondary_metric,
                supporting_report_ids=supporting_ids,
            )
        )

    return results


def to_decision_metrics_json(metrics_list: List[AdScopeMetrics]) -> List[DecisionMetricItem]:
    """Convert evaluated AdScopeMetrics into output.csv decision_metrics_json items."""
    return [
        DecisionMetricItem(
            ad_variant_id=m.ad_id,
            scope=ScopeRef(scope_id=m.scope_id),
            primary=m.primary_metric,
            secondary=m.secondary_metric,
        )
        for m in metrics_list
    ]
