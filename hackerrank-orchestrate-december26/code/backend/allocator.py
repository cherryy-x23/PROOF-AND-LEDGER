"""Evidence-grounded budget allocation engine for Phase 3."""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from .metrics import AdScopeMetrics
from .models import (
    AdLimit,
    AllocationItem,
    CaseEvidenceBundle,
    CaseScope,
    EvidenceRefItem,
    ScopeRef,
)


@dataclass
class CandidateEvaluation:
    ad_id: str
    scope_id: str
    eligible_for_funding: bool
    allocated_usd: float = 0.0
    cap_usd: Optional[float] = None
    rejection_reasons: List[str] = field(default_factory=list)
    notes: List[str] = field(default_factory=list)
    rank_key: Tuple[float, ...] = (0.0,)


@dataclass
class AllocationResult:
    allocations: List[AllocationItem]
    unallocated_budget_usd: float
    candidates: List[CandidateEvaluation]
    evidence_refs: List[EvidenceRefItem]
    uncertainties: List[str]


def _rank_key(objective: str, m: AdScopeMetrics) -> Tuple[float, ...]:
    """Return sort key (smaller tuple = higher priority)."""
    if objective == "cost_per_outcome":
        cpo = m.cost_per_outcome if m.cost_per_outcome is not None else float("inf")
        outcomes = -(m.qualifying_outcomes or 0)
        return (cpo, outcomes, m.ad_id, m.scope_id)
    if objective == "max_confirmed_outcomes":
        outcomes = -(m.qualifying_outcomes or 0)
        cpo = m.cost_per_outcome if m.cost_per_outcome is not None else float("inf")
        return (outcomes, cpo, m.ad_id, m.scope_id)
    if objective == "net_value":
        nv = -(m.net_value_usd if m.net_value_usd is not None else float("-inf"))
        cpo = m.cost_per_outcome if m.cost_per_outcome is not None else float("inf")
        return (nv, cpo, m.ad_id, m.scope_id)
    return (0.0, m.ad_id, m.scope_id)


def allocate_budget(
    bundle: CaseEvidenceBundle,
    metrics_list: List[AdScopeMetrics],
) -> AllocationResult:
    """Allocate request budget only to eligible, constraint-passing, evidence-backed (ad, scope) pairs."""
    req = bundle.request
    scopes_by_id: Dict[str, CaseScope] = {s.scope_id: s for s in bundle.scopes}

    # Group ad_limits by (scope_id, ad_id); if multiple, take most restrictive / latest effective
    limits_by_pair: Dict[Tuple[str, str], List[AdLimit]] = {}
    for lim in bundle.ad_limits:
        limits_by_pair.setdefault((lim.scope_id, lim.ad_id), []).append(lim)

    evaluations: List[CandidateEvaluation] = []
    evidence_refs: List[EvidenceRefItem] = []
    uncertainties: List[str] = []

    for m in metrics_list:
        ev = CandidateEvaluation(ad_id=m.ad_id, scope_id=m.scope_id, eligible_for_funding=True)
        sc = scopes_by_id.get(m.scope_id)

        # 1. Scope eligibility check (NULL or 0 is ineligible)
        if sc is None:
            ev.eligible_for_funding = False
            ev.rejection_reasons.append(f"Scope {m.scope_id} not found for case {req.case_id}.")
        elif not sc.is_eligible:
            ev.eligible_for_funding = False
            ev.rejection_reasons.append(f"Scope {m.scope_id} is {sc.eligibility_note}.")

        # 2. Primary outcome check
        if m.primary_status != "confirmed" or m.primary_metric.value is None:
            ev.eligible_for_funding = False
            ev.rejection_reasons.append(
                f"Primary metric '{m.primary_metric.name}' is {m.primary_status} (not confirmed)."
            )
        elif req.objective == "net_value" and (m.net_value_usd is None or m.net_value_usd <= 0):
            ev.eligible_for_funding = False
            ev.rejection_reasons.append(
                f"Net value is non-positive ({m.net_value_usd} USD)."
            )
        elif req.objective == "max_confirmed_outcomes" and (m.qualifying_outcomes or 0) <= 0:
            ev.eligible_for_funding = False
            ev.rejection_reasons.append("Zero confirmed qualifying outcomes.")

        # 3. Secondary metric constraint check
        if m.secondary_metric is not None:
            sec = m.secondary_metric
            if sec.status != "confirmed":
                ev.eligible_for_funding = False
                ev.rejection_reasons.append(
                    f"Secondary metric '{sec.name}' is {sec.status} (cannot establish limit pass)."
                )
                uncertainties.append(
                    f"{m.ad_id} in {m.scope_id} has {sec.status} secondary metric '{sec.name}'."
                )
            elif sec.meets_limit is False:
                ev.eligible_for_funding = False
                ev.rejection_reasons.append(
                    f"Secondary metric '{sec.name}' ({sec.value}%) failed limit ({sec.operator} {sec.limit}%)."
                )
            elif sec.meets_limit is None:
                ev.eligible_for_funding = False
                ev.rejection_reasons.append(
                    f"Secondary metric '{sec.name}' status could not be evaluated."
                )

        # 4. Scope & Ad-level caps and remaining capacity
        caps: List[float] = []
        if sc is not None and sc.max_spend_usd is not None:
            caps.append(sc.max_spend_usd)
            if sc.max_spend_usd <= 0:
                ev.eligible_for_funding = False
                ev.rejection_reasons.append(f"Scope {m.scope_id} has max_spend_usd={sc.max_spend_usd}.")

        pair_limits = limits_by_pair.get((m.scope_id, m.ad_id), [])
        for lim in pair_limits:
            evidence_refs.append(
                EvidenceRefItem(
                    source_id=lim.limit_id,
                    detail=f"Ad limit on {m.ad_id} in {m.scope_id}: max_spend_usd={lim.max_spend_usd}, remaining_capacity={lim.remaining_capacity}. {lim.reason}",
                )
            )
            if lim.max_spend_usd is not None:
                caps.append(lim.max_spend_usd)
                if lim.max_spend_usd <= 0:
                    ev.eligible_for_funding = False
                    ev.rejection_reasons.append(f"Ad limit {lim.limit_id} sets max_spend_usd=0.")
            if lim.remaining_capacity is not None:
                if lim.remaining_capacity == 0:
                    ev.eligible_for_funding = False
                    ev.rejection_reasons.append(f"Ad limit {lim.limit_id} has remaining_capacity=0.")
                elif m.cost_per_outcome is not None and m.cost_per_outcome > 0:
                    cap_from_units = round(lim.remaining_capacity * m.cost_per_outcome, 2)
                    caps.append(cap_from_units)
                    ev.notes.append(
                        f"Capacity {lim.remaining_capacity} units * ${m.cost_per_outcome:.2f}/outcome = ${cap_from_units:.2f} cap."
                    )
            else:
                uncertainties.append(
                    f"Ad limit {lim.limit_id} ({m.ad_id} in {m.scope_id}) has NULL remaining_capacity (not treated as unlimited)."
                )
                if lim.max_spend_usd is None and (sc is None or sc.max_spend_usd is None):
                    ev.eligible_for_funding = False
                    ev.rejection_reasons.append(
                        f"Ad limit {lim.limit_id} has NULL remaining_capacity and no explicit max_spend_usd cap."
                    )

        ev.cap_usd = min(caps) if caps else None
        ev.rank_key = _rank_key(req.objective, m)
        evaluations.append(ev)

    # 5. Greedy allocation over eligible candidates respecting scope caps & total budget
    remaining_budget = round(req.budget_usd, 4)
    scope_remaining: Dict[str, Optional[float]] = {
        s.scope_id: s.max_spend_usd for s in bundle.scopes
    }

    eligible_evals = sorted(
        [e for e in evaluations if e.eligible_for_funding],
        key=lambda e: e.rank_key,
    )

    allocations: List[AllocationItem] = []
    seen_pairs = set()

    for ev in eligible_evals:
        if remaining_budget <= 0:
            ev.notes.append("No remaining request budget.")
            continue
        pair = (ev.ad_id, ev.scope_id)
        if pair in seen_pairs:
            continue

        sc_rem = scope_remaining.get(ev.scope_id)
        if sc_rem is not None and sc_rem <= 0:
            ev.notes.append(f"Scope {ev.scope_id} spend cap already exhausted.")
            continue

        max_alloc = remaining_budget
        if ev.cap_usd is not None:
            max_alloc = min(max_alloc, ev.cap_usd)
        if sc_rem is not None:
            max_alloc = min(max_alloc, sc_rem)

        max_alloc = round(max_alloc, 2)
        if max_alloc <= 0:
            continue

        seen_pairs.add(pair)
        ev.allocated_usd = max_alloc
        allocations.append(
            AllocationItem(
                ad_variant_id=ev.ad_id,
                scope=ScopeRef(scope_id=ev.scope_id),
                allocation_usd=max_alloc,
            )
        )
        remaining_budget = round(remaining_budget - max_alloc, 4)
        if sc_rem is not None:
            scope_remaining[ev.scope_id] = round(sc_rem - max_alloc, 4)

    unallocated = round(req.budget_usd - sum(a.allocation_usd for a in allocations), 2)

    return AllocationResult(
        allocations=allocations,
        unallocated_budget_usd=unallocated,
        candidates=evaluations,
        evidence_refs=evidence_refs,
        uncertainties=uncertainties,
    )
