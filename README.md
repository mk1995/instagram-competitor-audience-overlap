# Instagram Competitor Audience Overlap & Influencer Discovery (No Login)

Export who 2 or more competitor Instagram accounts follow, compute the **exact overlapping accounts** (shared creators, UGC partners, suppliers, and niche communities), and optionally enrich those overlapping handles with **verified emails and phone numbers** — with **zero Instagram login or cookies**.

Powered by:
1. **[Instagram Following List Scraper](https://apify.com/devil_port369-owner/instagram-following)** (`5.0★` · `51,500+ runs` · `From $2.80 / 1,000 records`)
2. **[Instagram Email & Phone Contact Extractor](https://apify.com/devil_port369-owner/instagram-email-phone-scraper-pay-per-result)** *(optional `--enrich` step · `From $2.20 / 1,000 profiles`)*

---

## Why Competitor Following Overlap Beats Hashtag Scraping

Hashtags are flooded with spam and bots. A brand's **following list** is curated by humans — it typically contains their active brand ambassadors, micro-influencers, PR partners, photographers, and niche media accounts. When **2 or 3 competing brands all follow the same creator**, that creator is almost guaranteed to be a high-converting partner in your niche.

---

## Quickstart

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Set your Apify API token

```bash
export APIFY_TOKEN="your_apify_api_token"
```

### 3. Find overlapping accounts across competitor brands

```bash
python find_overlap.py \
  --accounts glossier rarebeauty rhode \
  --max-records 200 \
  --min-overlap 2 \
  --out overlap_creators.csv
```

### 4. Optional: Auto-enrich overlapping accounts with verified emails & phones

Add `--enrich --verify-email` to run the overlapping public handles straight through the cookieless **Instagram Email & Phone Contact Extractor**:

```bash
python find_overlap.py \
  --accounts glossier rarebeauty rhode \
  --max-records 200 \
  --min-overlap 2 \
  --enrich \
  --verify-email \
  --out overlap_creators_with_emails.csv
```

---

## CLI Options

| Flag | Default | Description |
|---|---|---|
| `--accounts` | *(required)* | Two or more public Instagram usernames or profile URLs |
| `--max-records` | `200` | Max following records per competitor (`0` = unlimited) |
| `--min-overlap` | `2` | Minimum number of competitors that must follow an account (`1` = export combined union) |
| `--enrich` | `False` | Also extract public emails, phones, follower counts & categories for matching handles |
| `--verify-email` | `False` | Enable live email deliverability verification during `--enrich` |
| `--out` | `overlap_results.csv` | Output CSV path |

---

## Ready-to-Import n8n Pipeline

Prefer no-code automation? Import [`n8n_workflow.json`](./n8n_workflow.json) into n8n to export a brand's following list, enrich public handles with verified emails and phone numbers, and write safe leads directly to Google Sheets.

Or run the pre-configured Apify Tasks in 1 click:
* [Instagram Competitor Audience Overlap Research](https://apify.com/devil_port369-owner/instagram-competitor-audience-overlap-research)
* [Find Micro-Influencers a Brand Follows on Instagram](https://apify.com/devil_port369-owner/find-micro-influencers-brands-follow-instagram)
* [Export Instagram Following List to CSV (No Login)](https://apify.com/devil_port369-owner/instagram-following-scraper)

---

## Use With AI Agents (Apify MCP Server)

```json
{
  "mcpServers": {
    "apify": {
      "url": "https://mcp.apify.com/?tools=devil_port369-owner/instagram-following,devil_port369-owner/instagram-email-phone-scraper-pay-per-result"
    }
  }
}
```

---

## Frequently Asked Questions

### How do I export who a public Instagram account follows to CSV without logging in?
Pass `--accounts target_handle --min-overlap 1 --max-records 500` to `find_overlap.py` (or run the hosted [Export Instagram Following List to CSV](https://apify.com/devil_port369-owner/instagram-following-scraper) Task on Apify). No Instagram login or cookies are needed.

### Can this script scrape private Instagram accounts?
No. Only publicly accessible Instagram profiles are supported.

### How do I verify extracted emails before cold emailing?
Pass `--enrich --verify-email` here, or run any existing CSV through **[Bulk Email Verifier & Deliverability Checker](https://apify.com/devil_port369-owner/email-verifier)** starting at $0.95/1K.

MIT License.
