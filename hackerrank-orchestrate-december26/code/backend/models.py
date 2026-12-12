"""Pydantic data models for evidence retrieval and the output.csv contract."""

from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field


class MarketingRequest(BaseModel):
    case_id: str
    campaign_id: str
    question: str
    as_of: str
    decision_deadline: str
    budget_usd: float
    objective: str
    success_event: str
    outcome_value_usd: Optional[float] = None
    incentive_cost_usd: Optional[float] = None
    secondary_metric: Optional[str] = None
    secondary_operator: Optional[str] = None
    secondary_limit_pct: Optional[float] = None


class CampaignBrief(BaseModel):
    campaign_id: str
    brand: str
    slug: str
    file_path: str
    content: str


class MediaAsset(BaseModel):
    media_path: str
    exists: bool
    media_type: Literal["image", "video", "other", "none"]
    size_bytes: Optional[int] = None
    absolute_path: Optional[str] = None


class AdRecord(BaseModel):
    ad_id: str
    campaign_id: str
    ad_copy: Optional[str] = None
    cta: Optional[str] = None
    media_path: str
    ad_source: Literal["campaign", "peer"]
    brand: str
    media_asset: MediaAsset


class CaseScope(BaseModel):
    scope_id: str
    case_id: Optional[str] = None
    country: str
    region: Optional[str] = None
    audience: str
    platform: str
    channel: str
    device: Optional[str] = None
    os: Optional[str] = None
    language: Optional[str] = None
    age_band: Optional[str] = None
    eligible: Optional[int] = None
    is_eligible: bool
    eligibility_note: str
    max_spend_usd: Optional[float] = None


class DeliveryRecord(BaseModel):
    delivery_id: str
    scope_id: str
    delivery_date: str
    impressions: int
    clicks: int
    interactions: Optional[int] = None
    video_starts: Optional[int] = None
    spend_usd: float
    ad_id: str
    is_peer: bool = False


class OutcomeReport(BaseModel):
    report_id: str
    delivery_id: str
    event: str
    stage: Literal["funnel", "outcome"]
    count: Optional[int] = None
    reported_on: str
    settles_on: Optional[str] = None
    measurement_definition: Optional[str] = None
    status: Literal["confirmed", "pending", "unavailable"]
    is_qualifying_outcome: bool = False


class SecondaryReport(BaseModel):
    report_id: str
    delivery_id: str
    metric: str
    numerator: Optional[int] = None
    denominator: Optional[int] = None
    window_days: int
    reported_on: str
    settles_on: Optional[str] = None
    status: Literal["confirmed", "pending", "unavailable"]
    rate_pct: Optional[float] = None
    meets_limit: Optional[bool] = None


class AdLimit(BaseModel):
    limit_id: str
    scope_id: str
    ad_id: str
    max_spend_usd: Optional[float] = None
    remaining_capacity: Optional[int] = None
    remaining_capacity_is_unknown: bool
    max_spend_is_unknown: bool
    effective_on: str
    reported_on: str
    reason: str


class ABTestArm(BaseModel):
    arm_id: str
    delivery_id: str
    assignment_method: str
    changed_element: str
    held_fixed: str
    reported_on: str


class ABTestComparison(BaseModel):
    comparison_id: str
    arms: List[ABTestArm]


class VideoSegmentMetric(BaseModel):
    segment_report_id: str
    delivery_id: str
    segment_start_ms: int
    segment_end_ms: int
    timestamp_label: str
    playbacks_at_start: int
    playbacks_at_end: int
    cta_clicks: Optional[int] = None
    reported_on: str


class CaseEvidenceBundle(BaseModel):
    request: MarketingRequest
    currency: str = "USD"
    cutoff_as_of: str
    decision_deadline: str
    campaign_brief: Optional[CampaignBrief] = None
    campaign_ads: List[AdRecord]
    peer_ads: List[AdRecord]
    scopes: List[CaseScope]
    eligible_scope_ids: List[str]
    ineligible_scope_ids: List[str]
    deliveries: List[DeliveryRecord]
    peer_deliveries: List[DeliveryRecord]
    outcome_reports: List[OutcomeReport]
    secondary_reports: List[SecondaryReport]
    ad_limits: List[AdLimit]
    ab_tests: List[ABTestComparison]
    video_segments: List[VideoSegmentMetric]
    integrity_notes: List[str] = Field(default_factory=list)


# --- Output Contract Models (dataset/output_json.md) ---

class ScopeRef(BaseModel):
    scope_id: str


class AllocationItem(BaseModel):
    ad_variant_id: str
    scope: ScopeRef
    allocation_usd: float


class PrimaryMetricValue(BaseModel):
    name: str
    value: Optional[float] = None
    unit: str
    status: Literal["confirmed", "pending", "unavailable", "partial_window", "projected"]


class SecondaryMetricValue(BaseModel):
    name: str
    value: Optional[float] = None
    unit: str
    status: Literal["confirmed", "pending", "unavailable", "partial_window", "projected"]
    operator: str
    limit: float
    meets_limit: Optional[bool] = None


class DecisionMetricItem(BaseModel):
    ad_variant_id: str
    scope: ScopeRef
    primary: PrimaryMetricValue
    secondary: Optional[SecondaryMetricValue] = None


class CreativeRecommendationItem(BaseModel):
    ad_variant_id: Optional[str] = None
    element: str
    proposed_change: str
    reference: Optional[str] = None
    reason: Optional[str] = None
    source_id: Optional[str] = None


class ComparisonItem(BaseModel):
    status: Literal["analyzed", "proposed"]
    comparison_id: Optional[str] = None
    arms: List[str]
    varied: List[str]
    held_fixed: List[str]
    finding: Optional[str] = None
    decision_rule: Optional[str] = None
    estimated_cost_usd: Optional[float] = None
    available_for_test_usd: Optional[float] = None
    fits_budget: Optional[bool] = None
    fits_deadline: Optional[bool] = None
    extra: Optional[Dict[str, Any]] = None


class EvidenceRefItem(BaseModel):
    source_id: str
    detail: str


class CasePlanOutput(BaseModel):
    case_id: str
    allocations_json: List[AllocationItem] = Field(default_factory=list)
    unallocated_budget_usd: float
    decision_metrics_json: List[DecisionMetricItem] = Field(default_factory=list)
    creative_recommendations_json: List[CreativeRecommendationItem] = Field(default_factory=list)
    comparisons_json: List[ComparisonItem] = Field(default_factory=list)
    evidence_refs_json: List[EvidenceRefItem] = Field(default_factory=list)
    rationale: str
