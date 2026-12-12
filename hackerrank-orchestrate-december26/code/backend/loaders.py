"""Loaders for marketing requests, campaign briefs, and local media assets."""

import csv
from pathlib import Path
import re
from typing import Dict, List, Optional

from .config import (
    CAMPAIGN_BRIEFS_DIR,
    DATASET_DIR,
    MARKETING_REQUESTS_CSV,
    MEDIA_DIR,
    SAMPLE_MARKETING_REQUESTS_CSV,
)
from .db import DatabaseManager
from .models import CampaignBrief, MarketingRequest, MediaAsset

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".gif"}
VIDEO_EXTS = {".mp4", ".mov", ".webm", ".mkv"}


def _to_float(val: str) -> Optional[float]:
    if val is None or str(val).strip() == "":
        return None
    return float(val)


def _to_opt_str(val: str) -> Optional[str]:
    if val is None or str(val).strip() == "":
        return None
    return str(val).strip()


def load_marketing_requests(use_sample: bool = False) -> List[MarketingRequest]:
    """Load either the 500 scored requests or the 37 sample requests."""
    csv_path = SAMPLE_MARKETING_REQUESTS_CSV if use_sample else MARKETING_REQUESTS_CSV
    requests: List[MarketingRequest] = []
    with open(csv_path, "r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            requests.append(
                MarketingRequest(
                    case_id=row["case_id"].strip(),
                    campaign_id=row["campaign_id"].strip(),
                    question=row["question"].strip(),
                    as_of=row["as_of"].strip(),
                    decision_deadline=row["decision_deadline"].strip(),
                    budget_usd=float(row["budget_usd"]),
                    objective=row["objective"].strip(),
                    success_event=row["success_event"].strip(),
                    outcome_value_usd=_to_float(row.get("outcome_value_usd", "")),
                    incentive_cost_usd=_to_float(row.get("incentive_cost_usd", "")),
                    secondary_metric=_to_opt_str(row.get("secondary_metric", "")),
                    secondary_operator=_to_opt_str(row.get("secondary_operator", "")),
                    secondary_limit_pct=_to_float(row.get("secondary_limit_pct", "")),
                )
            )
    return requests


def get_marketing_request(case_id: str, use_sample: bool = False) -> Optional[MarketingRequest]:
    """Retrieve a single marketing request by case_id."""
    for req in load_marketing_requests(use_sample=use_sample):
        if req.case_id == case_id:
            return req
    return None


def _brand_to_slug(brand: str) -> str:
    """Normalize a brand name from ads.sqlite to its campaign_briefs filename stem."""
    cleaned = brand.replace(" & ", " and ").replace("&", "").replace("’", "").replace("'", "")
    cleaned = cleaned.lower().strip()
    cleaned = re.sub(r"[^a-z0-9]+", "-", cleaned).strip("-")
    return cleaned


def load_campaign_briefs(db: Optional[DatabaseManager] = None) -> Dict[str, CampaignBrief]:
    """Load all 30 campaign briefs indexed by campaign_id."""
    db_mgr = db or DatabaseManager()
    with db_mgr.connect("ads") as conn:
        rows = conn.execute(
            "SELECT DISTINCT campaign_id, brand FROM ads WHERE ad_source = 'campaign' ORDER BY campaign_id"
        ).fetchall()

    briefs: Dict[str, CampaignBrief] = {}
    for row in rows:
        campaign_id = row["campaign_id"]
        brand = row["brand"]
        slug = _brand_to_slug(brand)
        brief_path = CAMPAIGN_BRIEFS_DIR / f"{slug}.md"
        if not brief_path.exists():
            raise FileNotFoundError(
                f"Campaign brief not found for {campaign_id} ({brand}) at {brief_path}"
            )
        briefs[campaign_id] = CampaignBrief(
            campaign_id=campaign_id,
            brand=brand,
            slug=slug,
            file_path=str(brief_path),
            content=brief_path.read_text(encoding="utf-8"),
        )
    return briefs


def resolve_media_asset(media_path: str) -> MediaAsset:
    """Resolve a media_path from ads.sqlite to a local file in dataset/media/."""
    if not media_path or not media_path.strip():
        return MediaAsset(media_path="", exists=False, media_type="none")

    rel = media_path.strip().lstrip("/\\")
    candidate = (DATASET_DIR / rel).resolve()
    media_root = MEDIA_DIR.resolve()

    # Prevent path traversal outside dataset/media/
    if media_root not in candidate.parents and candidate != media_root:
        return MediaAsset(media_path=media_path, exists=False, media_type="other")

    ext = candidate.suffix.lower()
    if ext in IMAGE_EXTS:
        mtype = "image"
    elif ext in VIDEO_EXTS:
        mtype = "video"
    else:
        mtype = "other"

    if candidate.is_file():
        return MediaAsset(
            media_path=media_path,
            exists=True,
            media_type=mtype,
            size_bytes=candidate.stat().st_size,
            absolute_path=str(candidate),
        )
    return MediaAsset(media_path=media_path, exists=False, media_type=mtype)
