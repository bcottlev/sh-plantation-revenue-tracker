Bryan uploaded new MyTime exports. Run the whole update, then report. This is the one command for every data update; `/pull-data` fetches the exports first and then does these same steps.

Work in `~/Code/sh-plantation-revenue-tracker`. Read its `CLAUDE.md` if you have not this session. Never message anyone (Slack, text, email) without Bryan's explicit approval, and push only after he says yes.

1. **Sync.** `git pull --rebase --autostash`. The Slack bots commit nightly, so new commits are normal. If the autostash conflicts in `day-of-week/index.html`, keep the upstream (bot) side of the conflicting block, `git add` the file and run `tools/refresh_pages.py` again.
2. **Find the exports.** The newest `revenue_time_series.*.csv` files in the Revenue Analysis folder (path in CLAUDE.md), by modified time: usually one all-store file and one with `PBG` or `PGA` in the name. Say which files you used. Never edit or delete them.
3. **Merge.** `python3 tools/merge_exports.py <files>`.
   - If it warns that the last day may be partial, look at that day. Saved in the evening with a normal ticket count: keep it and say so in the report. Saved after midnight, or the day has only a handful of tickets: it is a nearly empty day, so redo the merge with `--drop-open-day`. Run `git checkout -- data/mytime.csv` first if the partial day is already merged.
   - "double count undone" lines are normal: a refund or late discount that was in both the sale-day row and its own row. A "CHECK" line means the amounts don't match; look at that ticket and tell Bryan.
   - If an export has the same rows as the last one merged, say nothing changed and stop.
4. **Refresh.** `python3 tools/refresh_pages.py`.
   - It prints "manager-reported days replaced by MyTime" when the Slack bot had entered a day from a manager's EoS report and MyTime now has the real number. That is normal.
   - It aborts if days MyTime already had have changed. That means a bad export: look at the rows and tell Bryan before going on.
5. **New month.** If it prints "no <Month> tracker yet", the month rolled over.
   - Ask Bryan for the new targets if he has not given a rule ("Nov +10%" is what he used for December). The page's own default is prior month +10%; `DEF_T` in `tools/add_mtd_section.py` holds bonus-target overrides (empty for December).
   - Write the month that just closed into `month_totals.json` (Plantation at the root; `stores/pbg-east/` and `stores/pbg-northlake/` have their own): `total` = MyTime net, `membership` = Memberships + Membership Discounts, `non_membership` = the difference, `active_days` = days with net > 0.
   - Then `python3 tools/new_month.py "$PWD" YYYY-MM TARGET <slug>` for plantation, pbg-east, pbg-northlake and cooper-city, and re-run step 4.
   - In the report, show the month that just closed against its targets as well as the new month so far.
   - **Boca Raton** exports (`… BR.csv`) come from a separate login. Merge only the current-year files; the history years stay out of `data/mytime.csv`. A store with no rows yet in the newest month is left out of the tiles and the comparison table with a note; ask Bryan for its export.
6. **Check the page.** Serve the repo (`python3 -m http.server 8765 --bind 127.0.0.1`, run in the background; it is often stopped) and open `/day-of-week/` in the browser pane. No console errors, the tiles show the right data-through date, nothing wider than the screen.
7. **Data flags.** For every "check data" flag on a tile, pull that day's tickets from `data/mytime.csv` and compare ticket count, appointments and membership charges with the same weekday a week earlier. Tell Bryan what the data shows and ask whether it was an open slow day; do not guess. When he confirms, add the day to `data/checked_days.json` and re-run `add_mtd_section.py` and `build_planner.py`.
8. **Artifact.** Republish the dashboard to https://claude.ai/artifact/7yGdHGMfJz3ywLBj3UeKGV: copy `day-of-week/index.html` into the scratchpad with the `<title>` changed to `Revenue` (it is pinned under that name), then publish that file to the URL. If the publish is refused because a newer version exists, read the saved copy, merge, and publish again.
9. **Report.**
   - The data range and anything partial.
   - The table from `python3 tools/compare_table.py`, sorted highest revenue first.
   - Who is on pace and the biggest gaps.
   - The data flags with what you found.
   - That the artifact is updated and `planner/index.html` changed.
10. **Push.** Ask "Commit and push?". On yes: `git add` the changed files, commit "Data through MM/DD" with the attribution line from the session reminder, and `git push`. Netlify spends 15 credits on every production deploy, so one push per update, and never push just to test.
