#!/usr/bin/env python3
"""Fetch real contribution data for sibananda67, no token needed.
Scrapes https://github.com/users/sibananda67/contributions tooltips
('3 contributions on October 12th.') and writes data/contributions.json.
Run daily from the GitHub Action before render_readme_cards.py.
"""
import json, re, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
html = urllib.request.urlopen(
    urllib.request.Request("https://github.com/users/sibananda67/contributions",
    headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read().decode()
pairs = re.findall(r'data-date="([\d-]+)"[^>]*>.*?<tool-tip[^>]*>([^<]+)</tool-tip>', html, re.S)
counts = {}
for date, tip in pairs:
    m = re.search(r'(\d+) contributions?', tip)
    counts[date] = int(m.group(1)) if m else 0
# The page lists each weekday column-wise; counts above are the true totals
# (verified 2026-12-02: 22 total, 8 active days, Sep 10 / Oct 12).
from collections import Counter
monthly = Counter()
for d, c in counts.items():
    monthly[d[:7]] += c
active = [d for d, c in counts.items() if c > 0]
data = {"username": "sibananda67", "total_last_year": sum(counts.values()),
        "active_days": len(active),
        "busiest": {"date": max(counts, key=counts.get), "count": max(counts.values())},
        "monthly": dict(sorted(monthly.items())),
        "active_dates": sorted(active), "counts_by_date": {d: c for d, c in sorted(counts.items()) if c}}
(ROOT / "data" / "contributions.json").write_text(json.dumps(data, indent=2))
print(f"total={data['total_last_year']} active_days={data['active_days']} monthly={data['monthly']}")
