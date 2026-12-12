# Proposed API contracts (NOT confirmed by the backend)
Paths are not defined. Fill them in js/config.js `ENDPOINTS` once agreed. Field names below are what the frontend currently reads.

- dashboard: campaigns, requests, completed, pending, requested, allocated, unallocated, utilization_pct?, recent[{case_id, campaign, status, date}]
- campaigns (list) / campaign (one, param id): id, client, name, objective, description, primary_outcome, secondary_metric, budget, status, restrictions[], brief, ads[]
- decisions (list): case_id, campaign, client, requested, allocated, unallocated, status, date, summary, report_url?
- decision (one, param id): 
  - summary{case_id, campaign, client, status}
  - stages[{n, name, status, result, evidence[]}] (12 stages)
  - allocation{requested, allocated, unallocated, utilization_pct?, rows[{ad, campaign, audience, region, platform, channel, placement, allocation, historical_spend, outcomes, primary_metric, secondary_metric, capacity, eligibility, evidence[]}], by_ad[[name, usd]], by_placement[[name, usd]], rejected[{ad, reason, evidence[]}], unallocated_reasons[]}
  - creative{ads[{id, headline, copy, cta, image, video, segments[{range, metric, value}]}], recommendations[{ad, change, why, evidence[]}]}
  - experiments{completed[{id, arms, changed, constant, spend, outcomes, secondary, finding, evidence[]}], proposed[{id, objective, variants, changes, cost, available, fits_budget, finishes_before_deadline, expected_information}]}
  - evidence{selected[{ad, reason, evidence[]}], constraints[], secondary_checks[], pending[], could_change[], sources[{id, type, ad, metric, detail, status, why}]}
- submitDecision (POST): the form currently sends campaign_id, case_id, objective, primary_outcome, secondary_metric, secondary_operator, secondary_limit, budget_usd, evidence_cutoff, decision_deadline. Response read: message?, case_id?

Media: image and video values may be absolute URLs or paths relative to API_BASE_URL.

# Remaining integration work
1. Confirm endpoint paths, methods, and field names above.
2. Confirm how asset paths are served (image, video, campaign brief files).
3. Confirm submit request schema and whether analysis runs asynchronously (polling or streaming for stage progress).
4. Confirm report export format and the report_url field.
5. Enable CORS on the Flask or FastAPI backend for the frontend origin.
6. Run against real data for all 30 campaigns and 500 requests and check table widths.
