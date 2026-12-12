"""Reusable evidence retrieval functions enforcing challenge data integrity rules."""

from collections import defaultdict
from typing import Dict, List, Optional, Tuple

from .config import CURRENCY
from .db import DatabaseManager
from .loaders import get_marketing_request, load_campaign_briefs, resolve_media_asset
from .models import (
    ABTestArm,
    ABTestComparison,
    AdLimit,
    AdRecord,
    CaseEvidenceBundle,
    CaseScope,
    DeliveryRecord,
    MarketingRequest,
    OutcomeReport,
    SecondaryReport,
    VideoSegmentMetric,
)


def _format_ms_range(start_ms: int, end_ms: int) -> str:
    def _fmt(ms: int) -> str:
        total_sec = ms // 1000
        mins, secs = divmod(total_sec, 60)
        return f"{mins:02d}:{secs:02d}"

    return f"{_fmt(start_ms)}–{_fmt(end_ms)}"


def _evaluate_limit(
    rate_pct: Optional[float],
    operator: Optional[str],
    limit_pct: Optional[float],
) -> Optional[bool]:
    if rate_pct is None or operator is None or limit_pct is None:
        return None
    op = operator.strip()
    if op == "<=":
        return rate_pct <= limit_pct
    if op == "<":
        return rate_pct < limit_pct
    if op == ">=":
        return rate_pct >= limit_pct
    if op == ">":
        return rate_pct > limit_pct
    if op in ("=", "=="):
        return rate_pct == limit_pct
    return None


def get_campaign_ads(
    campaign_id: str,
    db: Optional[DatabaseManager] = None,
) -> Tuple[List[AdRecord], List[AdRecord]]:
    """Retrieve campaign-specific ads and peer ads separately."""
    db_mgr = db or DatabaseManager()
    with db_mgr.connect("ads") as conn:
        rows = conn.execute(
            """
            SELECT ad_id, campaign_id, ad_copy, cta, media_path, ad_source, brand
            FROM ads
            WHERE campaign_id = ?
            ORDER BY ad_id
            """,
            (campaign_id,),
        ).fetchall()

    campaign_ads: List[AdRecord] = []
    peer_ads: List[AdRecord] = []
    for r in rows:
        record = AdRecord(
            ad_id=r["ad_id"],
            campaign_id=r["campaign_id"],
            ad_copy=r["ad_copy"],
            cta=r["cta"],
            media_path=r["media_path"] or "",
            ad_source=r["ad_source"],
            brand=r["brand"],
            media_asset=resolve_media_asset(r["media_path"] or ""),
        )
        if record.ad_source == "campaign":
            campaign_ads.append(record)
        else:
            peer_ads.append(record)
    return campaign_ads, peer_ads


def get_case_scopes(
    case_id: str,
    db: Optional[DatabaseManager] = None,
) -> List[CaseScope]:
    """Retrieve case-specific scopes. NULL eligibility is strictly NOT eligible."""
    db_mgr = db or DatabaseManager()
    with db_mgr.connect("case_scopes") as conn:
        rows = conn.execute(
            """
            SELECT scope_id, case_id, country, region, audience, platform, channel,
                   device, os, language, age_band, eligible, max_spend_usd
            FROM case_scopes
            WHERE case_id = ?
            ORDER BY scope_id
            """,
            (case_id,),
        ).fetchall()

    scopes: List[CaseScope] = []
    for r in rows:
        elig_val = r["eligible"]
        if elig_val == 1:
            is_elig = True
            note = "eligible"
        elif elig_val == 0:
            is_elig = False
            note = "ineligible (eligible=0)"
        else:
            is_elig = False
            note = "ineligible (eligible=NULL; NULL is not eligible)"

        scopes.append(
            CaseScope(
                scope_id=r["scope_id"],
                case_id=r["case_id"],
                country=r["country"],
                region=r["region"],
                audience=r["audience"],
                platform=r["platform"],
                channel=r["channel"],
                device=r["device"],
                os=r["os"],
                language=r["language"],
                age_band=r["age_band"],
                eligible=elig_val,
                is_eligible=is_elig,
                eligibility_note=note,
                max_spend_usd=r["max_spend_usd"],
            )
        )
    return scopes


def get_deliveries_for_scopes(
    scope_ids: List[str],
    as_of: str,
    db: Optional[DatabaseManager] = None,
) -> List[DeliveryRecord]:
    """Retrieve client deliveries in the case's scopes on or before as_of."""
    if not scope_ids:
        return []
    db_mgr = db or DatabaseManager()
    placeholders = ",".join("?" for _ in scope_ids)
    with db_mgr.connect("delivery_report") as conn:
        rows = conn.execute(
            f"""
            SELECT delivery_id, scope_id, delivery_date, impressions, clicks,
                   interactions, video_starts, spend_usd, ad_id
            FROM delivery_report
            WHERE scope_id IN ({placeholders})
              AND delivery_date <= ?
            ORDER BY delivery_date, delivery_id
            """,
            (*scope_ids, as_of),
        ).fetchall()

    return [
        DeliveryRecord(
            delivery_id=r["delivery_id"],
            scope_id=r["scope_id"],
            delivery_date=r["delivery_date"],
            impressions=r["impressions"],
            clicks=r["clicks"],
            interactions=r["interactions"],
            video_starts=r["video_starts"],
            spend_usd=r["spend_usd"],
            ad_id=r["ad_id"],
            is_peer=False,
        )
        for r in rows
    ]


def get_peer_deliveries(
    peer_ad_ids: List[str],
    as_of: str,
    db: Optional[DatabaseManager] = None,
) -> List[DeliveryRecord]:
    """Retrieve peer ad deliveries (creative inspiration / benchmark only, never client performance)."""
    if not peer_ad_ids:
        return []
    db_mgr = db or DatabaseManager()
    placeholders = ",".join("?" for _ in peer_ad_ids)
    with db_mgr.connect("delivery_report") as conn:
        rows = conn.execute(
            f"""
            SELECT delivery_id, scope_id, delivery_date, impressions, clicks,
                   interactions, video_starts, spend_usd, ad_id
            FROM delivery_report
            WHERE ad_id IN ({placeholders})
              AND delivery_date <= ?
            ORDER BY delivery_date, delivery_id
            """,
            (*peer_ad_ids, as_of),
        ).fetchall()

    return [
        DeliveryRecord(
            delivery_id=r["delivery_id"],
            scope_id=r["scope_id"],
            delivery_date=r["delivery_date"],
            impressions=r["impressions"],
            clicks=r["clicks"],
            interactions=r["interactions"],
            video_starts=r["video_starts"],
            spend_usd=r["spend_usd"],
            ad_id=r["ad_id"],
            is_peer=True,
        )
        for r in rows
    ]


def get_outcome_reports(
    delivery_ids: List[str],
    as_of: str,
    success_event: Optional[str] = None,
    db: Optional[DatabaseManager] = None,
) -> List[OutcomeReport]:
    """Retrieve outcome and funnel reports visible by as_of, distinguishing confirmed vs pending."""
    if not delivery_ids:
        return []
    db_mgr = db or DatabaseManager()
    placeholders = ",".join("?" for _ in delivery_ids)
    with db_mgr.connect("outcome_reports") as conn:
        rows = conn.execute(
            f"""
            SELECT report_id, delivery_id, event, stage, count, reported_on,
                   settles_on, measurement_definition
            FROM outcome_reports
            WHERE delivery_id IN ({placeholders})
              AND reported_on <= ?
            ORDER BY reported_on, report_id
            """,
            (*delivery_ids, as_of),
        ).fetchall()

    reports: List[OutcomeReport] = []
    for r in rows:
        count = r["count"]
        settles_on = r["settles_on"]
        if count is not None and (settles_on is None or settles_on <= as_of):
            status = "confirmed"
        elif settles_on is not None or count is None:
            status = "pending"
        else:
            status = "unavailable"

        reports.append(
            OutcomeReport(
                report_id=r["report_id"],
                delivery_id=r["delivery_id"],
                event=r["event"],
                stage=r["stage"],
                count=count,
                reported_on=r["reported_on"],
                settles_on=settles_on,
                measurement_definition=r["measurement_definition"],
                status=status,
                is_qualifying_outcome=(
                    success_event is not None and r["event"] == success_event
                ),
            )
        )
    return reports


def get_secondary_reports(
    delivery_ids: List[str],
    as_of: str,
    secondary_operator: Optional[str] = None,
    secondary_limit_pct: Optional[float] = None,
    db: Optional[DatabaseManager] = None,
) -> List[SecondaryReport]:
    """Retrieve secondary metric reports visible by as_of. Pending results are never treated as confirmed."""
    if not delivery_ids:
        return []
    db_mgr = db or DatabaseManager()
    placeholders = ",".join("?" for _ in delivery_ids)
    with db_mgr.connect("secondary_reports") as conn:
        rows = conn.execute(
            f"""
            SELECT report_id, delivery_id, metric, numerator, denominator,
                   window_days, reported_on, settles_on
            FROM secondary_reports
            WHERE delivery_id IN ({placeholders})
              AND reported_on <= ?
            ORDER BY reported_on, report_id
            """,
            (*delivery_ids, as_of),
        ).fetchall()

    reports: List[SecondaryReport] = []
    for r in rows:
        num = r["numerator"]
        den = r["denominator"]
        settles_on = r["settles_on"]

        if settles_on is not None and settles_on > as_of:
            status = "pending"
            rate_pct = None
        elif num is None or den is None:
            status = "pending" if settles_on is not None else "unavailable"
            rate_pct = None
        elif den == 0:
            status = "unavailable"
            rate_pct = None
        else:
            status = "confirmed"
            rate_pct = round((num / den) * 100.0, 4)

        meets_limit = (
            _evaluate_limit(rate_pct, secondary_operator, secondary_limit_pct)
            if status == "confirmed"
            else None
        )

        reports.append(
            SecondaryReport(
                report_id=r["report_id"],
                delivery_id=r["delivery_id"],
                metric=r["metric"],
                numerator=num,
                denominator=den,
                window_days=r["window_days"],
                reported_on=r["reported_on"],
                settles_on=settles_on,
                status=status,
                rate_pct=rate_pct,
                meets_limit=meets_limit,
            )
        )
    return reports


def get_ad_limits(
    scope_ids: List[str],
    as_of: str,
    db: Optional[DatabaseManager] = None,
) -> List[AdLimit]:
    """Retrieve ad spending/capacity limits effective and reported by as_of. NULL capacity != unlimited."""
    if not scope_ids:
        return []
    db_mgr = db or DatabaseManager()
    placeholders = ",".join("?" for _ in scope_ids)
    with db_mgr.connect("ad_limits") as conn:
        rows = conn.execute(
            f"""
            SELECT limit_id, scope_id, ad_id, max_spend_usd, remaining_capacity,
                   effective_on, reported_on, reason
            FROM ad_limits
            WHERE scope_id IN ({placeholders})
              AND reported_on <= ?
              AND effective_on <= ?
            ORDER BY effective_on, limit_id
            """,
            (*scope_ids, as_of, as_of),
        ).fetchall()

    return [
        AdLimit(
            limit_id=r["limit_id"],
            scope_id=r["scope_id"],
            ad_id=r["ad_id"],
            max_spend_usd=r["max_spend_usd"],
            remaining_capacity=r["remaining_capacity"],
            remaining_capacity_is_unknown=(r["remaining_capacity"] is None),
            max_spend_is_unknown=(r["max_spend_usd"] is None),
            effective_on=r["effective_on"],
            reported_on=r["reported_on"],
            reason=r["reason"],
        )
        for r in rows
    ]


def get_ab_tests(
    delivery_ids: List[str],
    as_of: str,
    db: Optional[DatabaseManager] = None,
) -> List[ABTestComparison]:
    """Retrieve A/B test records linked to the given deliveries and visible by as_of."""
    if not delivery_ids:
        return []
    db_mgr = db or DatabaseManager()
    placeholders = ",".join("?" for _ in delivery_ids)
    with db_mgr.connect("ab_tests") as conn:
        comp_rows = conn.execute(
            f"""
            SELECT DISTINCT comparison_id
            FROM ab_tests
            WHERE delivery_id IN ({placeholders})
              AND reported_on <= ?
            ORDER BY comparison_id
            """,
            (*delivery_ids, as_of),
        ).fetchall()

        comp_ids = [r["comparison_id"] for r in comp_rows]
        if not comp_ids:
            return []

        comp_ph = ",".join("?" for _ in comp_ids)
        arm_rows = conn.execute(
            f"""
            SELECT comparison_id, arm_id, delivery_id, assignment_method,
                   changed_element, held_fixed, reported_on
            FROM ab_tests
            WHERE comparison_id IN ({comp_ph})
              AND reported_on <= ?
            ORDER BY comparison_id, arm_id, delivery_id
            """,
            (*comp_ids, as_of),
        ).fetchall()

    grouped: Dict[str, List[ABTestArm]] = defaultdict(list)
    for r in arm_rows:
        grouped[r["comparison_id"]].append(
            ABTestArm(
                arm_id=r["arm_id"],
                delivery_id=r["delivery_id"],
                assignment_method=r["assignment_method"],
                changed_element=r["changed_element"],
                held_fixed=r["held_fixed"],
                reported_on=r["reported_on"],
            )
        )

    return [
        ABTestComparison(comparison_id=cid, arms=arms)
        for cid, arms in grouped.items()
    ]


def get_video_segment_metrics(
    delivery_ids: List[str],
    as_of: str,
    db: Optional[DatabaseManager] = None,
) -> List[VideoSegmentMetric]:
    """Retrieve video segment metrics visible by as_of."""
    if not delivery_ids:
        return []
    db_mgr = db or DatabaseManager()
    placeholders = ",".join("?" for _ in delivery_ids)
    with db_mgr.connect("video_segment_metrics") as conn:
        rows = conn.execute(
            f"""
            SELECT segment_report_id, delivery_id, segment_start_ms, segment_end_ms,
                   playbacks_at_start, playbacks_at_end, cta_clicks, reported_on
            FROM video_segment_metrics
            WHERE delivery_id IN ({placeholders})
              AND reported_on <= ?
            ORDER BY delivery_id, segment_start_ms
            """,
            (*delivery_ids, as_of),
        ).fetchall()

    return [
        VideoSegmentMetric(
            segment_report_id=r["segment_report_id"],
            delivery_id=r["delivery_id"],
            segment_start_ms=r["segment_start_ms"],
            segment_end_ms=r["segment_end_ms"],
            timestamp_label=_format_ms_range(r["segment_start_ms"], r["segment_end_ms"]),
            playbacks_at_start=r["playbacks_at_start"],
            playbacks_at_end=r["playbacks_at_end"],
            cta_clicks=r["cta_clicks"],
            reported_on=r["reported_on"],
        )
        for r in rows
    ]


def retrieve_case_evidence(
    case_id: str,
    use_sample: bool = False,
    db: Optional[DatabaseManager] = None,
) -> CaseEvidenceBundle:
    """Retrieve all cutoff-enforced, integrity-checked evidence for a single marketing request."""
    req: Optional[MarketingRequest] = get_marketing_request(case_id, use_sample=use_sample)
    if req is None:
        raise ValueError(f"Marketing request '{case_id}' not found (use_sample={use_sample}).")

    db_mgr = db or DatabaseManager()
    briefs = load_campaign_briefs(db=db_mgr)
    campaign_brief = briefs.get(req.campaign_id)

    campaign_ads, peer_ads = get_campaign_ads(req.campaign_id, db=db_mgr)
    scopes = get_case_scopes(req.case_id, db=db_mgr)

    eligible_scope_ids = [s.scope_id for s in scopes if s.is_eligible]
    ineligible_scope_ids = [s.scope_id for s in scopes if not s.is_eligible]
    all_scope_ids = [s.scope_id for s in scopes]

    deliveries = get_deliveries_for_scopes(all_scope_ids, req.as_of, db=db_mgr)
    delivery_ids = [d.delivery_id for d in deliveries]

    peer_ad_ids = [a.ad_id for a in peer_ads]
    peer_deliveries = get_peer_deliveries(peer_ad_ids, req.as_of, db=db_mgr)
    all_relevant_delivery_ids = delivery_ids + [d.delivery_id for d in peer_deliveries]

    outcome_reports = get_outcome_reports(
        all_relevant_delivery_ids,
        req.as_of,
        success_event=req.success_event,
        db=db_mgr,
    )
    secondary_reports = get_secondary_reports(
        all_relevant_delivery_ids,
        req.as_of,
        secondary_operator=req.secondary_operator,
        secondary_limit_pct=req.secondary_limit_pct,
        db=db_mgr,
    )
    ad_limits = get_ad_limits(all_scope_ids, req.as_of, db=db_mgr)
    ab_tests = get_ab_tests(delivery_ids, req.as_of, db=db_mgr)
    video_segments = get_video_segment_metrics(all_relevant_delivery_ids, req.as_of, db=db_mgr)

    integrity_notes: List[str] = [
        f"Historical evidence filtered to as_of <= {req.as_of} (decision_deadline={req.decision_deadline}).",
        f"Qualifying outcome event for this request: '{req.success_event}'.",
    ]
    if any(s.eligible is None for s in scopes):
        integrity_notes.append("One or more scopes had NULL eligibility and were marked ineligible.")
    if any(lim.remaining_capacity_is_unknown for lim in ad_limits):
        integrity_notes.append("One or more ad_limits have NULL remaining_capacity (not treated as unlimited).")
    if any(sr.status == "pending" for sr in secondary_reports) or any(
        orpt.status == "pending" for orpt in outcome_reports
    ):
        integrity_notes.append("Pending reports present at cutoff; excluded from confirmed metrics.")
    if peer_ads:
        integrity_notes.append("Peer ads/deliveries included for creative inspiration/benchmarking only.")

    return CaseEvidenceBundle(
        request=req,
        currency=CURRENCY,
        cutoff_as_of=req.as_of,
        decision_deadline=req.decision_deadline,
        campaign_brief=campaign_brief,
        campaign_ads=campaign_ads,
        peer_ads=peer_ads,
        scopes=scopes,
        eligible_scope_ids=eligible_scope_ids,
        ineligible_scope_ids=ineligible_scope_ids,
        deliveries=deliveries,
        peer_deliveries=peer_deliveries,
        outcome_reports=outcome_reports,
        secondary_reports=secondary_reports,
        ad_limits=ad_limits,
        ab_tests=ab_tests,
        video_segments=video_segments,
        integrity_notes=integrity_notes,
    )
