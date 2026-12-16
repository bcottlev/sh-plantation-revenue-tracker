#!/usr/bin/env python3
"""Write data/widget.json: the small feed that the iPhone revenue widget reads.

Month-to-date system net, the month's target (sum of store targets: prior month
x 1.1 rounded to $100, with the hand-set overrides below) and the latest day by
store. Run by refresh_pages.py after every data update.
"""
import csv, os, re, json, calendar, collections, datetime as D

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OVERRIDE = {"Cooper City": 10500}  # same as DEF_T in add_mtd_section.py (Dec 2026)

def main():
    c = collections.defaultdict(float); last = None; store_last = {}
    for r in csv.DictReader(open(os.path.join(REPO, "data", "mytime.csv"), encoding="utf-8-sig")):
        d = D.datetime.strptime(r["Date"][:10].split(" ")[0], "%m/%d/%Y").date()
        s = re.split(r" \d", r["Location"])[0]
        last = d if last is None or d > last else last
        store_last[s] = max(store_last.get(s, d), d)
        c[(s, d)] += float(r["Net Revenue"] or 0)
    ym = (last.year, last.month); py, pm = (last.year - 1, 12) if last.month == 1 else (last.year, last.month - 1)
    stores = sorted(s for s in store_last if (store_last[s].year, store_last[s].month) == ym)
    month = lambda s, y, m: sum(v for (k, d), v in c.items() if k == s and (d.year, d.month) == (y, m))
    mtd = sum(month(s, *ym) for s in stores)
    tgt = {s: OVERRIDE.get(s, round(month(s, py, pm) * 1.1 / 100) * 100) for s in stores}
    day = sorted(((round(c.get((s, last), 0)), s) for s in stores), reverse=True)
    out = {"through": last.isoformat(), "day": last.day, "dim": calendar.monthrange(*ym)[1],
           "month": last.strftime("%b"), "mtd": round(mtd), "target": sum(tgt.values()),
           "latest": [{"s": s, "v": v, "m": round(month(s, *ym)), "t": tgt[s]} for v, s in day], "latestTotal": sum(v for v, _ in day)}
    json.dump(out, open(os.path.join(REPO, "data", "widget.json"), "w"), separators=(",", ":"))
    print(f"widget feed: {out['month']} {out['day']}, MTD ${out['mtd']:,} of ${out['target']:,}")

if __name__ == "__main__":
    main()
