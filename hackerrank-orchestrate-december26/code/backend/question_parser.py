"""Conservative, deterministic extractor for financial and test parameters in request questions."""

from datetime import date
import re
from typing import Dict, List, Optional
from pydantic import BaseModel, Field

from .models import MarketingRequest


class ExtractedQuestionTerms(BaseModel):
    """Structured terms conservatively extracted from MarketingRequest.question."""

    per_ad_outcome_value_usd: Dict[str, float] = Field(default_factory=dict)
    default_outcome_value_usd: Optional[float] = None
    incentive_cost_usd: Optional[float] = None
    effective_date: Optional[str] = None
    effective_date_met: Optional[bool] = None

    test_arm_cost_usd: Optional[float] = None
    test_num_arms: int = 2
    test_setup_fee_usd: float = 0.0
    estimated_test_cost_usd: Optional[float] = None

    test_review_date: Optional[str] = None
    test_required_days: Optional[int] = None

    assumptions: List[str] = Field(default_factory=list)
    ambiguities: List[str] = Field(default_factory=list)


def _parse_iso(d: str) -> Optional[date]:
    try:
        return date.fromisoformat(d.strip())
    except Exception:
        return None


def extract_question_terms(req: MarketingRequest) -> ExtractedQuestionTerms:
    """Extract only unambiguous financial/test terms from req.question.

    Structured CSV fields (outcome_value_usd, incentive_cost_usd) remain the source of truth
    when populated; extracted values are only used when the structured field is missing.
    """
    q = req.question
    terms = ExtractedQuestionTerms()

    # 1. Check for effective date on published terms
    eff_match = re.search(r"effective\s+(?:on\s+)?(\d{4}-\d{2}-\d{2})", q, re.I)
    if eff_match:
        eff_str = eff_match.group(1)
        terms.effective_date = eff_str
        eff_dt = _parse_iso(eff_str)
        as_of_dt = _parse_iso(req.as_of)
        if eff_dt and as_of_dt:
            terms.effective_date_met = eff_dt <= as_of_dt
            if not terms.effective_date_met:
                terms.ambiguities.append(
                    f"Terms effective on {eff_str} are not yet effective at as_of={req.as_of}."
                )

    # 2. Per-unit outcome value (only if CSV outcome_value_usd is missing)
    if req.outcome_value_usd is None:
        # Pattern A: "$22 per qualifying unit for ad_09 and $25 for ad_11"
        pair_matches = re.findall(
            r"\$(\d+(?:\.\d+)?)\s*(?:per\s+[a-z\s]+?)?\s*for\s+(ad_\d+)",
            q,
            re.I,
        )
        # Also match "ad_09: $22" or "ad_09 ($22)"
        rev_matches = re.findall(
            r"(ad_\d+)\s*(?:\(|:|is|at)?\s*\$(\d+(?:\.\d+)?)",
            q,
            re.I,
        )
        per_ad: Dict[str, float] = {}
        for amt_str, ad_id in pair_matches:
            per_ad[ad_id] = float(amt_str)
        for ad_id, amt_str in rev_matches:
            per_ad.setdefault(ad_id, float(amt_str))

        if per_ad:
            if terms.effective_date_met is False:
                terms.ambiguities.append(
                    "Per-ad unit values in question are not yet effective at as_of; ignored."
                )
            else:
                terms.per_ad_outcome_value_usd = per_ad
                terms.assumptions.append(
                    "Extracted per-ad outcome values from request question: "
                    + ", ".join(f"{k}=${v:g}" for k, v in sorted(per_ad.items()))
                    + (f" (effective {terms.effective_date})" if terms.effective_date else "")
                    + "."
                )
        else:
            # Pattern B: uniform "$22 per qualifying unit/order"
            uni_match = re.search(
                r"\$(\d+(?:\.\d+)?)\s+per\s+(?:qualifying\s+)?(?:unit|order|conversion|install|download|booking)",
                q,
                re.I,
            )
            if uni_match:
                if terms.effective_date_met is False:
                    terms.ambiguities.append(
                        "Per-unit outcome value in question is not yet effective at as_of; ignored."
                    )
                else:
                    val = float(uni_match.group(1))
                    terms.default_outcome_value_usd = val
                    terms.assumptions.append(
                        f"Extracted uniform outcome value ${val:g} per qualifying unit from request question."
                    )

    # 3. Incentive cost (only if CSV incentive_cost_usd is missing)
    if req.incentive_cost_usd is None:
        inc_match = re.search(
            r"\$(\d+(?:\.\d+)?)\s+(?:per[- ]order\s+)?incentive(?:\s+cost)?",
            q,
            re.I,
        )
        if inc_match:
            val = float(inc_match.group(1))
            terms.incentive_cost_usd = val
            terms.assumptions.append(
                f"Extracted incentive cost ${val:g} from request question."
            )

    # 4. A/B test arm prices and one-time setup fees
    arm_match = re.search(
        r"\$(\d+(?:\.\d+)?)\s+(?:of\s+media\s+)?(?:per|each)\s+arm",
        q,
        re.I,
    )
    if arm_match:
        arm_cost = float(arm_match.group(1))
        terms.test_arm_cost_usd = arm_cost
        fee_match = re.search(
            r"(?:one[- ]time\s+)?\$(\d+(?:\.\d+)?)\s+(?:setup|one[- ]time)?\s*fee",
            q,
            re.I,
        )
        setup_fee = float(fee_match.group(1)) if fee_match else 0.0
        terms.test_setup_fee_usd = setup_fee
        est_cost = round(terms.test_num_arms * arm_cost + setup_fee, 2)
        terms.estimated_test_cost_usd = est_cost
        terms.assumptions.append(
            f"Extracted proposed test cost: {terms.test_num_arms} arms x ${arm_cost:g}"
            + (f" + ${setup_fee:g} setup fee" if setup_fee > 0 else "")
            + f" = ${est_cost:g} (estimated; distinct from historical spend)."
        )

    # 5. Review date or delivery+reporting days for test deadline feasibility
    rev_date_match = re.search(
        r"(?:review\s+date|result\s+by|settle\s+by|before)\s+(\d{4}-\d{2}-\d{2})",
        q,
        re.I,
    )
    if rev_date_match:
        terms.test_review_date = rev_date_match.group(1)

    days_matches = re.findall(
        r"(\d+)\s+days?\s+(?:of\s+)?(?:delivery|to\s+deliver|for\s+delivery|reporting|to\s+settle|to\s+report)",
        q,
        re.I,
    )
    if days_matches:
        terms.test_required_days = sum(int(d) for d in days_matches)

    return terms
