#!/usr/bin/env python3
"""After merging exports: update the month trackers, the day-of-week page and the planner.

Usage:
  python3 tools/refresh_pages.py [--days N]

Steps
  1. Month trackers (Plantation, PBG East, PBG Northlake, Cooper City from Dec):
     for every date in the current month that is in data/mytime.csv, enter
     MyTime's net revenue with update_trackers.py (adds or corrects the day).
     --days N limits this to the last N dates (default: whole month).
  2. Day-of-week page: rebuild DATA_BY_LOC from data/mytime.csv with
     tools/build_dow.py and splice it into day-of-week/index.html. Aborts if
     any row before the current month changed (that would mean a bad export),
     unless the only change is a late refund or discount that merge_exports.py
     stopped counting twice; those days are printed.
  3. Re-apply the MTD/store-tiles section (tools/add_mtd_section.py).
  4. Rebuild planner/index.html (the standalone November MTD Planner copy).

Nothing is committed; review `git diff --stat` and commit yourself.
"""
import csv, json, os, re, subprocess, sys, tempfile, collections, datetime as D

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = os.path.join(REPO, "tools")
DOW = os.path.join(REPO, "day-of-week", "index.html")
TRACKED = {"Plantation": "plantation", "PBG East": "pbg-east", "PBG Northlake": "pbg-northlake", "Cooper City": "cooper-city"}

def loc_name(s):
    return re.split(r" \d", s)[0]

def late_refund_only(prev_rows, rows, store, day):
    """True if every ticket that changed on this store's day kept its sale and has a later row of its own.

    That is what undo_double_counts() in merge_exports.py leaves behind. Anything else is a bad export.
    """
    pick = lambda rs: {r["Ticket ID"]: r for r in rs if loc_name(r["Location"]) == store and day_of(r) == day}
    a, b = pick(prev_rows), pick(rows)
    diff = [t for t in a.keys() | b.keys() if a.get(t) != b.get(t)]
    if not diff or any(t not in a or t not in b for t in diff): return False
    later = {r["Ticket ID"] for r in rows if loc_name(r["Location"]) == store and day_of(r) > day and r["Ticket ID"] in diff}
    same = ("Gross Revenue", "Prepaids", "Memberships", "Services", "Products")
    return set(diff) == later and all(a[t][c] == b[t][c] for t in diff for c in same)

def day_of(r):
    return D.datetime.strptime(r["Date"][:10].split(" ")[0], "%m/%d/%Y").date()

def main(argv):
    days = int(argv[argv.index("--days") + 1]) if "--days" in argv else None
    rows = list(csv.DictReader(open(os.path.join(REPO, "data", "mytime.csv"), encoding="utf-8-sig")))
    dates = [D.datetime.strptime(r["Date"][:10].split(" ")[0], "%m/%d/%Y").date() for r in rows]
    last = max(dates); y, m = last.year, last.month
    net = collections.defaultdict(float)
    for r, d in zip(rows, dates):
        if (d.year, d.month) == (y, m) or (last - d).days < 7:
            net[(loc_name(r["Location"]), d)] += float(r["Net Revenue"] or 0)

    # 1. trackers
    dow_before = open(DOW).read()
    for name, slug in TRACKED.items():
        ds_all = sorted(d for (n, d) in net if n == name)
        if days: ds_all = ds_all[-days:]
        for ym in sorted({(d.year, d.month) for d in ds_all}):
            ds = [d for d in ds_all if (d.year, d.month) == ym]
            month_dir = os.path.join(REPO, "" if slug == "plantation" else f"stores/{slug}/", D.date(ym[0], ym[1], 1).strftime("%B").lower())
            if not os.path.exists(os.path.join(month_dir, "index.html")):
                if ym == (y, m): print(f"{name}: no {D.date(y,m,1):%B} tracker yet (tools/new_month.py), skipped")
                continue
            for d in ds:
                out = subprocess.run([sys.executable, os.path.join(REPO, "update_trackers.py"), REPO, d.isoformat(), f"{net[(name, d)]:.2f}", slug], capture_output=True, text=True)
                if out.returncode: print(name, d, out.stdout, out.stderr); return 1
            print(f"{name}: {D.date(ym[0], ym[1], 1):%B} tracker updated for {len(ds)} days through {ds[-1]:%m/%d}")
    open(DOW, "w").write(dow_before)  # update_trackers also edits the DOW page; it is rebuilt below instead

    # 2. day-of-week data
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([sys.executable, os.path.join(T, "build_dow.py"), os.path.join(REPO, "data", "mytime.csv"), "--out", tmp, "--year", str(y)], check=True, capture_output=True)
        built = open(os.path.join(tmp, "day-of-week.html")).read()
    mnew = re.search(r"const DATA_BY_LOC = (.*?);\n", built)
    s = open(DOW).read()
    old = json.loads(re.search(r"const DATA_BY_LOC = (.*?);\n", s).group(1)); new = json.loads(mnew.group(1))
    cut = f"{m:02d}"
    prev_rows = []
    prev_last = None                                   # last day in the previously committed data/mytime.csv
    try:
        prev = subprocess.run(["git", "-C", REPO, "show", "HEAD:data/mytime.csv"], capture_output=True, text=True, check=True).stdout
        pd = [D.datetime.strptime(r["Date"][:10].split(" ")[0], "%m/%d/%Y").date() for r in csv.DictReader(prev.splitlines())]
        prev_rows = list(csv.DictReader(prev.splitlines()))
        prev_last = f"{max(pd):%m-%d}"
    except Exception:
        pass
    changed = [(L, r[0]) for L in old for r in old[L] if r[0] < cut and (prev_last is None or r[0] <= prev_last) and r not in new.get(L, [])]
    replaced = [(L, r[0]) for L in old for r in old[L] if r[0] < cut and prev_last and r[0] > prev_last and r not in new.get(L, [])]
    if replaced: print(f"manager-reported days replaced by MyTime: {replaced}")
    late = [(L, md) for L, md in changed if late_refund_only(prev_rows, rows, L, D.date(y, int(md[:2]), int(md[3:])))]
    if late: print(f"past days corrected for a refund or discount counted twice: {late}")
    changed = [c for c in changed if c not in late]
    if changed:
        print(f"ABORT: {len(changed)} rows before {cut}/01 changed, e.g. {changed[:5]}. Check the export."); return 1
    s = re.sub(r"const DATA_BY_LOC = .*?;\n", lambda _: "const DATA_BY_LOC = " + mnew.group(1) + ";\n", s, count=1)
    open(DOW, "w").write(s)
    print("day-of-week: data through", {L: new[L][-1][0] for L in new})

    # 3. MTD section
    subprocess.run([sys.executable, os.path.join(T, "add_mtd_section.py"), DOW], check=True)
    # 3b. store health section (membership health + scorecard), from data/mytime.csv
    subprocess.run([sys.executable, os.path.join(T, "add_health_section.py"), DOW], check=True)
    # 4. planner copy
    subprocess.run([sys.executable, os.path.join(T, "build_planner.py")], check=True)
    # 5. feed for the iPhone revenue widget
    subprocess.run([sys.executable, os.path.join(T, "build_widget_feed.py")], check=True)
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
