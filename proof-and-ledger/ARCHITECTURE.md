# Architecture
- The backend is the source of truth. The frontend only fetches and displays. It does not rank ads, compute allocations, or write output.csv.
- Data flow: views.js -> api.js -> (mock.js | HTTP). Views never call fetch directly.
- Missing values render as "not provided". A missing spending capacity is shown as "not provided (not unlimited)".
- Statuses: confirmed, pending, unavailable, partial_window, projected. Anything else displays as "status unknown", never as confirmed.
- Budgets are USD. The allocation screen checks that rows sum to allocated and allocated + unallocated equals requested, and shows a warning if not. It never edits backend numbers.
- Per-case modules (analysis, creative, A/B, allocation, evidence) read one decision object chosen from History or the Dashboard.
- Routes: #dashboard, #campaigns[/id], #decision, #analysis, #creative, #ab, #allocation, #evidence[/sourceId], #history, #open/caseId.
