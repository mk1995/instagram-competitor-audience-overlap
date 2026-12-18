#!/usr/bin/env python3
"""
Instagram Competitor Audience Overlap & Influencer Discovery (No Login)

Exports who 2+ competitor Instagram accounts follow using
`devil_port369-owner/instagram-following`, ranks accounts followed by multiple
competitors, and optionally enriches overlapping public accounts with verified
emails, phone numbers, follower counts, and categories via
`devil_port369-owner/instagram-email-phone-scraper-pay-per-result`.

Actors:
  - https://apify.com/devil_port369-owner/instagram-following
  - https://apify.com/devil_port369-owner/instagram-email-phone-scraper-pay-per-result
"""

import argparse
import csv
import os
import sys
from collections import defaultdict
from typing import Dict, List, Set

from apify_client import ApifyClient

FOLLOWING_ACTOR = "devil_port369-owner/instagram-following"
CONTACT_ACTOR = "devil_port369-owner/instagram-email-phone-scraper-pay-per-result"

BASE_FIELDS = [
    "username",
    "full_name",
    "url",
    "overlap_count",
    "followed_by_competitors",
    "is_verified",
    "is_private",
    "id",
]

ENRICH_FIELDS = [
    "public_email",
    "ExtractedEmails",
    "SafeEmails",
    "HasSafeEmail",
    "contact_phone_number",
    "ExtractedPhones",
    "follower_count",
    "category",
    "city_name",
]


def normalize_handle(raw: str) -> str:
    s = raw.strip().rstrip("/")
    if "instagram.com/" in s:
        s = s.split("instagram.com/")[-1].split("/")[0].split("?")[0]
    return s.lstrip("@").lower()


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Find overlapping accounts followed by 2+ competitor Instagram profiles (no login)."
    )
    parser.add_argument(
        "--accounts",
        nargs="+",
        required=True,
        help="Competitor Instagram usernames or profile URLs (e.g. glossier rarebeauty rhode)",
    )
    parser.add_argument(
        "--max-records",
        type=int,
        default=200,
        help="Max following records per competitor (0 = unlimited, default: 200)",
    )
    parser.add_argument(
        "--min-overlap",
        type=int,
        default=2,
        help="Minimum number of competitors following an account (default: 2; use 1 for union)",
    )
    parser.add_argument(
        "--enrich",
        action="store_true",
        help="Enrich overlapping public accounts with emails, phones, followers & categories",
    )
    parser.add_argument(
        "--verify-email",
        action="store_true",
        help="Verify extracted emails during --enrich",
    )
    parser.add_argument("--out", default="overlap_results.csv", help="Output CSV path")
    args = parser.parse_args()

    token = os.environ.get("APIFY_TOKEN")
    if not token:
        print("Error: Set APIFY_TOKEN environment variable first.", file=sys.stderr)
        return 1

    client = ApifyClient(token)
    followed_by: Dict[str, Set[str]] = defaultdict(set)
    profile_meta: Dict[str, dict] = {}

    for raw_account in args.accounts:
        handle = normalize_handle(raw_account)
        print(f"Fetching following list for @{handle} (max_records={args.max_records})...")
        run = client.actor(FOLLOWING_ACTOR).call(
            run_input={"username": handle, "max_records": args.max_records}
        )
        count = 0
        for item in client.dataset(run["defaultDatasetId"]).iterate_items():
            uname = (item.get("username") or "").strip().lower()
            if not uname:
                continue
            count += 1
            followed_by[uname].add(handle)
            if uname not in profile_meta:
                profile_meta[uname] = item
        print(f"  Retrieved {count} followed accounts for @{handle}.")

    matches = []
    for uname, sources in followed_by.items():
        if len(sources) >= args.min_overlap:
            meta = profile_meta[uname]
            matches.append({
                "username": uname,
                "full_name": meta.get("full_name", ""),
                "url": meta.get("url") or f"https://www.instagram.com/{uname}",
                "overlap_count": len(sources),
                "followed_by_competitors": ", ".join(sorted(sources)),
                "is_verified": meta.get("is_verified", False),
                "is_private": meta.get("is_private", False),
                "id": meta.get("id", ""),
            })

    matches.sort(key=lambda r: (-r["overlap_count"], r["username"]))
    print(f"\nFound {len(matches)} accounts followed by >= {args.min_overlap} target account(s).")

    out_fields = list(BASE_FIELDS)
    if args.enrich and matches:
        out_fields.extend(ENRICH_FIELDS)
        public_handles: List[str] = [m["username"] for m in matches if not m.get("is_private")]
        if public_handles:
            print(f"Enriching {len(public_handles)} public overlapping profiles with emails & phones...")
            run = client.actor(CONTACT_ACTOR).call(
                run_input={"instagram_ids": public_handles, "verify_email": args.verify_email}
            )
            enriched_map = {}
            for item in client.dataset(run["defaultDatasetId"]).iterate_items():
                key = (item.get("username") or "").strip().lower()
                if key:
                    enriched_map[key] = item
            for row in matches:
                info = enriched_map.get(row["username"], {})
                for field in ENRICH_FIELDS:
                    row[field] = info.get(field, "")

    with open(args.out, mode="w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=out_fields)
        writer.writeheader()
        writer.writerows(matches)

    print(f"Saved results to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
