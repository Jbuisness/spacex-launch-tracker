#!/usr/bin/env python3
"""spacex-tracker: upcoming SpaceX launches, countdowns, and vehicle stats.

Pulls live data from the Launch Library 2 API (thespacedevs.com). No API key
and no dependencies beyond the Python standard library.
"""
import argparse
import json
import sys
import urllib.request
from datetime import datetime, timezone

API = "https://ll.thespacedevs.com/2.2.0"
SPACEX_LSP_ID = 121  # Launch Library agency id for SpaceX


def get(path):
    req = urllib.request.Request(API + path, headers={"User-Agent": "spacex-tracker/1.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def parse_dt(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def countdown(net):
    delta = net - datetime.now(timezone.utc)
    secs = int(delta.total_seconds())
    if secs < 0:
        return "launched"
    d, secs = divmod(secs, 86400)
    h, secs = divmod(secs, 3600)
    m, _ = divmod(secs, 60)
    return f"T-{d}d {h:02d}h {m:02d}m"


def upcoming(limit, vehicle_filter=None):
    data = get(f"/launch/upcoming/?lsp__id={SPACEX_LSP_ID}&limit={limit}&mode=detailed")
    rows = []
    for L in data.get("results", []):
        name = L.get("name", "?")
        if vehicle_filter and vehicle_filter.lower() not in name.lower():
            continue
        net = parse_dt(L["net"]) if L.get("net") else None
        pad = (L.get("pad") or {}).get("name", "?")
        loc = (L.get("pad") or {}).get("location", {}).get("name", "?")
        status = (L.get("status") or {}).get("abbrev", "?")
        rows.append((name, net, pad, loc, status))
    return rows


def vehicle_stats(limit=100):
    """Success rate per SpaceX launcher family from recent launches."""
    data = get(f"/launch/previous/?lsp__id={SPACEX_LSP_ID}&limit={limit}")
    stats = {}
    for L in data.get("results", []):
        vehicle = (L.get("rocket") or {}).get("configuration", {}).get("name", "?")
        family = vehicle.split()[0] + (" " + vehicle.split()[1] if vehicle.split()[1:2] == ["9"] else "")
        ok = (L.get("status") or {}).get("abbrev") == "Success"
        n, s = stats.get(family, (0, 0))
        stats[family] = (n + 1, s + (1 if ok else 0))
    return stats


def main():
    p = argparse.ArgumentParser(description="Track upcoming SpaceX launches.")
    p.add_argument("--limit", type=int, default=10, help="number of launches to list")
    p.add_argument("--vehicle", help="filter by vehicle name, e.g. 'Starship' or 'Falcon 9'")
    p.add_argument("--stats", action="store_true", help="show recent success rate by vehicle family")
    p.add_argument("--json", action="store_true", help="emit JSON instead of a table")
    args = p.parse_args()

    if args.stats:
        stats = vehicle_stats()
        print(f"{'Vehicle':<18}{'Launches':>10}{'Success':>9}{'Rate':>8}")
        for fam, (n, s) in sorted(stats.items(), key=lambda kv: -kv[1][0]):
            print(f"{fam:<18}{n:>10}{s:>9}{s / n * 100:>7.1f}%")
        return

    rows = upcoming(args.limit, args.vehicle)
    if args.json:
        print(json.dumps([
            {"name": n, "net": net.isoformat() if net else None, "pad": pad,
             "location": loc, "status": st} for n, net, pad, loc, st in rows], indent=2))
        return

    print(f"{'Launch':<42}{'NET (UTC)':<20}{'Countdown':<16}{'Pad':<28}{'Status'}")
    print("-" * 116)
    for name, net, pad, loc, st in rows:
        net_s = net.strftime("%Y-%m-%d %H:%M") if net else "TBD"
        cd = countdown(net) if net else "-"
        print(f"{name:<42}{net_s:<20}{cd:<16}{pad[:26]:<28}{st}")


if __name__ == "__main__":
    sys.exit(main())
