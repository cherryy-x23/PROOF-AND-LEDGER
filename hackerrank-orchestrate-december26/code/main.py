"""CLI entrypoint and batch output generator for PROOF & LEDGER."""

import argparse
import csv
import json
import sys
from pathlib import Path

from backend.config import REPO_ROOT
from backend.db import DatabaseManager
from backend.decision_engine import decide_case
from backend.loaders import load_marketing_requests
from backend.evidence import retrieve_case_evidence

OUTPUT_COLUMNS = [
    "case_id",
    "allocations_json",
    "unallocated_budget_usd",
    "decision_metrics_json",
    "creative_recommendations_json",
    "comparisons_json",
    "evidence_refs_json",
    "rationale",
]


def _format_num(val: float) -> str:
    if float(val).is_integer():
        return str(int(val))
    return str(round(val, 2))


def generate_output_csv(output_path: Path | None = None, use_sample: bool = False) -> Path:
    """Run the decision engine on all marketing requests and write output.csv."""
    target = output_path or (REPO_ROOT / "output.csv")
    db = DatabaseManager()
    requests = load_marketing_requests(use_sample=use_sample)

    with open(target, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=OUTPUT_COLUMNS)
        writer.writeheader()
        for req in requests:
            res = decide_case(req.case_id, use_sample=use_sample, db=db)
            out = res.output
            writer.writerow(
                {
                    "case_id": out.case_id,
                    "allocations_json": json.dumps(
                        [a.model_dump() for a in out.allocations_json],
                        separators=(",", ":"),
                    ),
                    "unallocated_budget_usd": _format_num(out.unallocated_budget_usd),
                    "decision_metrics_json": json.dumps(
                        [m.model_dump() for m in out.decision_metrics_json],
                        separators=(",", ":"),
                    ),
                    "creative_recommendations_json": json.dumps(
                        [c.model_dump() for c in out.creative_recommendations_json],
                        separators=(",", ":"),
                    ),
                    "comparisons_json": json.dumps(
                        [cmp.model_dump(exclude_none=False) for cmp in out.comparisons_json],
                        separators=(",", ":"),
                    ),
                    "evidence_refs_json": json.dumps(
                        [r.model_dump() for r in out.evidence_refs_json],
                        separators=(",", ":"),
                    ),
                    "rationale": out.rationale,
                }
            )
    return target


def main() -> int:
    parser = argparse.ArgumentParser(description="PROOF & LEDGER backend CLI")
    parser.add_argument("--serve", action="store_true", help="Start the FastAPI backend server")
    parser.add_argument("--host", default="127.0.0.1", help="Host to bind when serving")
    parser.add_argument("--port", type=int, default=8000, help="Port to bind when serving")
    parser.add_argument("--case", type=str, help="Print JSON evidence bundle for a case_id")
    parser.add_argument("--decide", type=str, help="Run Phase 3 decision engine for a case_id")
    parser.add_argument("--sample", action="store_true", help="Use sample_marketing_requests.csv")
    parser.add_argument(
        "--generate-all",
        action="store_true",
        help="Generate output.csv for all 500 requests in dataset/marketing_requests.csv",
    )
    args = parser.parse_args()

    if args.serve:
        import uvicorn

        uvicorn.run("backend.api:app", host=args.host, port=args.port, reload=False)
        return 0

    if args.decide:
        result = decide_case(args.decide, use_sample=args.sample)
        print(result.model_dump_json(indent=2))
        return 0

    if args.case:
        bundle = retrieve_case_evidence(args.case, use_sample=args.sample)
        print(bundle.model_dump_json(indent=2))
        return 0

    # Default (and --generate-all): generate output.csv at repository root
    out_path = generate_output_csv(use_sample=args.sample)
    print(f"Generated {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
