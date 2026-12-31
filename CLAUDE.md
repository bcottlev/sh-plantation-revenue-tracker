# Scenthound revenue tracker

This repo holds the revenue trackers for Bryan Cottle's Scenthound scenters. He is a multi-unit franchisee in South Florida with two groups:

- **Broward+**: Plantation, Cooper City (opens Dec 2, 2026), PBG East, PBG Northlake.
- **Palm Beach County** (BCKK, with partners Chris and Tony): Wellington, Lake Worth, West Palm Beach, Boynton Beach, Boca Raton West.

GitHub `bcottlev/sh-plantation-revenue-tracker`. Every push to `main` deploys to Netlify at https://plantation-tracker.netlify.app.

## Rules that always apply

- **Never send a message to anyone without Bryan's explicit approval.** This covers Slack, text and email. Draft it, show it to him and wait for a yes. That includes bonus messages to managers. A bot workflow that already posts on a schedule is fine; a new one-off post is not.
- **Every data update ends with the comparison table** from `python3 tools/compare_table.py`: "[Month] 1–[latest day] compared with the same days in past months". It has each store vs the prior three months, sorted by this month's revenue (highest first), plus Total system and Palm Beach County rows.
- When you deliver an HTML page, say which file to open; Bryan opens it in his browser. Don't just paste a URL.
- **Slack-facing text:**
  - plain and short, no em dashes
  - write "scenter", never "center"
  - Slack doesn't render pasted tables, so use plain lines, and vertical ladders in the form `X = $Y`
- **Role names:** MA is now Wellness Coordinator. VMA is now VWC (Virtual Wellness Coordinator); the page and scripts say VWC everywhere (11/26), though Slack channels may still say VMA. Alina, the Plantation manager, shows up in Slack as "Nina Mariel".
- **MyTime is the revenue source of truth.** Never enter an estimated figure.

## Daily workflow: Bryan says "uploaded new data" (or types `/update-data`)

`/update-data` (`.claude/commands/update-data.md`) is the full routine and the source of truth: merge, refresh, new-month check, page check, data flags, comparison table, artifact, then push after Bryan says yes. The commands below are its core. `/update-revenue` points at it; `/pull-data` fetches the exports first.

MyTime exports (Reports → Revenue Time Series → CSV) land in his iCloud folder:

`~/Library/Mobile Documents/com~apple~CloudDocs/Investments/Scenthound/Administration/AI/Revenue Analysis/`

Usually there are two new files: one for all stores and one for PBG (file names end in `PBG` or `pga`). Take the newest files by modified time; the 5-digit number in the name increases with each export.

```bash
git pull --rebase
python3 tools/merge_exports.py "<folder>/revenue_time_series.NNNNN.csv" "<folder>/revenue_time_series.NNNNN PBG.csv"
python3 tools/refresh_pages.py          # month trackers, day-of-week data, store tiles, planner copy
python3 tools/compare_table.py          # paste this table in your reply
git add -A data day-of-week planner november stores && git commit -m "Data through MM/DD" && git push
```

- **Merge rule:** each export replaces its own date range for its own locations.
- **Refunds and late discounts count once, on the day they were made** (12/30). MyTime writes one row per ticket per export, so a refund made after the sale is netted into the sale-day row in one export and is its own row in a later one. `merge_exports.py` gives the sale day its amount back and prints each "double count undone" line; `refresh_pages.py` accepts a past day that changed only for this reason. A "CHECK" line means the amounts don't match: look at the ticket in MyTime. `--recheck` runs the fix without an export; tests are in `tools/test_merge_exports.py`.
- **Late or early exports:** if an export was saved before 9 PM ET on its last date, that day may be partial and `merge_exports.py` warns. Evening save: keep the day and say it may change. Saved after midnight (the day has only a few tickets): use `--drop-open-day` to leave it out, after `git checkout -- data/mytime.csv` if it is already merged.
- **Safety check:** `refresh_pages.py` aborts if a row from a previous month would change for a day MyTime already had. Days that only the Slack bot had entered (manager EoS revenue, after the last export) are replaced by MyTime's numbers and printed as "manager-reported days replaced". It also corrects the last week of the previous month in that month's trackers (month-end days).

### Bryan says "pull the data": export it yourself

Follow `/pull-data`: export Daily Revenue (detailed CSV) from MyTime in Bryan's Chrome for the 6 stores on the main login, then ask Bryan to **Switch User** to the separate PBG login for PBG East and Northlake. You can't type passwords, so he switches and you wait. Move the files from `~/Downloads` into the Revenue Analysis folder and run the daily workflow above.

### What to report after an update

Keep it short. Cover:

- **Data range:** through which date, and anything partial.
- **Comparison table:** paste it.
- **Pace:** how many stores are on pace, and the biggest gaps. Read them from the store tiles, or compute them from the same model.
- **Data flags:** for example, a day far below normal for that store.

## Pages

| Path | What it is |
|---|---|
| `day-of-week/index.html` | Main page, in three groups: Month to date (all scenters), Store health (all scenters), Store detail (one scenter, picked in its heading). See "Day-of-week page internals". |
| `<month>/index.html` | Plantation month pace tracker (`const dailyRevenue = {...}`, `const targetTotal`). |
| `stores/<slug>/<month>/index.html` | The same tracker for PBG East, PBG Northlake and Cooper City. |
| `planner/index.html` | Standalone copy of the month-to-date section. It is also the claude.ai artifact "November MTD Planner"; Bryan updates that one in claude.ai. |
| `data/mytime.csv` | Every MyTime row merged so far. Do not hand-edit it. |
| `month_totals.json` | Closed-month totals, read by the Slack report. |

### Day-of-week page internals

- **Layout (Bryan, 12/29, two passes: first "organize it from first principles" after ten equal fold rows felt busy, then "too spacy and inefficient" once the rows were only labels).** Dense but calm: space separates groups, not items, and nothing on the page is only a label. Three groups, each a small caps label (topic · period · scope), then ONE line (the answer as the `h2`, its detail in `.range` on the same baseline; the detail drops under it when it doesn't fit), then rows that open. With every row closed the whole page fits one screen (about 600px at his pane size).
  1. **Month to date · all scenters** (`<section class="mtd" id="mtd">`): headline "N of 9 stores on pace to hit target". Rows: By store (open by default) · Pace and daily targets (the tiles) · Trend vs earlier months.
  2. **Store health · all scenters** (`<section class="hl" id="health">`): headline "N of 9 stores are losing members", detail = system floor revenue per day vs last month (the store names are the Membership row's answer). Rows: Membership · Scorecard.
  3. **Store detail · one scenter** (`<div class="sect" id="weekday">`, hand-kept in the page): the heading is the store picker (`#locsel`, a select laid over the store name; it clicks the hidden `#locseg` buttons, which the rest of the script still uses). Detail line = latest day vs that weekday's average. Rows: Weekday pattern (period controls, dot chart, "Weekday table" sub-fold) · Week by week · Outreach (by person and by role in one row, each with its table sub-fold; hidden for stores with no outreach data) · Compared with other stores (always the last 30 days).
  - Both section builders insert before the next block's anchor, so the order holds on re-runs.
- **A row = its name + its answer.** The name (`.rn`) sits in a column as wide in every group (13em); beside it the row's answer (`.rv`), one quiet 13px line worked out from the data, so a closed row still tells him something. It wraps to a second line when the row is narrow and goes under the name on phones (640px and below); it never cuts figures off with "…". Set it with `rowVal(id, html, tip)`: `<i>` = small gray words, `.up` / `.down` / `.amb` = colored figures, `tip` = the hover text that says what the figures mean. No "show/hide" word and no description. Rows are 36px; groups are 26px apart.
  - By store (`mtd-ovv`, in `tiles()`): stores projected under target, furthest first, up to five, each with projected month end as % of target; "Every store on pace" otherwise.
  - Pace and daily targets (`mtd-tlv`, in `tiles()`): the latest day summed over the stores that traded, % vs the same stores a week earlier, "N stores not in yet" when a store that traded a week earlier has no row, open days left.
  - Trend vs earlier months (`mtd-ftv`, in the MTD `render()`): month to date vs each of the last three months, for the measure picked.
  - Membership (`hl-mv`): the shrinking stores, largest drop first, up to four. Scorecard (`hl-sv`): system visits/day, average ticket and discounts, with the change vs last month.
  - Weekday pattern (`wkv`, page `render()`): best and slowest weekday average in the period picked. Week by week (`pv-weeks`, `renderPeriods`): the last full week's average per day vs the week before. Outreach (`outv`, `renderOutreach`): total, booked, per 100. Compared with other stores (`pfv`, `renderPortfolio`): the store's average day in the last 30 days and its rank.
- **Keep it quiet:** only group labels are capitals. One row per question: a chart and its table share a row. Don't add rows without asking where they belong, and give any new row an answer.
- **Phones:** the data date and the dark-mode switch share the top bar's second line. The By store table keeps store names on one line on desktop (rows 31px) and lets them wrap on phones.
- **Shared layout CSS** (`.ghead`, `.rows`, `.fold.row`, `.fold.sub`, `.pick`) is the last block of the MTD CSS in `tools/add_mtd_section.py`, so the planner gets it too. The lower part of the page relies on it.
- **Top bar** always says "Scenthound SFL", with the data date and Refresh small and gray at the right.
- **Folds:** `.fold[aria-controls]` toggles its body and remembers the choice per browser (`dow.fold.<body id>`). `data-open="1"` starts a row open until the viewer closes it. Body ids were kept through the 12/29 reorganization so saved choices carry over.
- **No footer notes:** Bryan removed the billing-day and source notes, and the long explanation under the tiles; don't add them back. Explanations go in hover titles.
- **Class names:** the outreach chart uses `.wk` for weekend bars. Tile classes are `.tw*`; don't reuse short names that the base page already styles.

`DATA_BY_LOC` holds `{"Store": [["MM-DD", weekday 0=Mon..6=Sun, net, nonmembership, batch 1=billing day], ...]}`. It is rebuilt from `data/mytime.csv` by `tools/build_dow.py` and spliced in by `refresh_pages.py`.

The month-to-date section (CSS, HTML and JS) lives entirely in **`tools/add_mtd_section.py`**. Edit it there and re-run `python3 tools/add_mtd_section.py day-of-week/index.html`; it is idempotent. Then run `tools/add_health_section.py day-of-week/index.html` (the MTD step strips the store health styles) and `tools/build_planner.py`, or just run `tools/refresh_pages.py`, which does all three. Never edit the section directly in the HTML, because the next refresh overwrites it.

- **Overview table** ("By store" row, open by default, first row of the group, `overview()`; Bryan designed it 12/19): Month to date (net, vs the chosen month) | Month end (projected, % of target, as two columns; Bryan, 12/25) | Daily (MTD pace, vs the chosen month, increase needed). Highest month-to-date revenue first (Bryan, 12/19), then Broward+, Palm Beach County and Total system last. Keep his column names; avoid the word "normal".
  - Daily figures leave out membership billing days. "vs Nov" compares with the same weekdays in all of November. Increase needed = projected shortfall / open days left.
  - Projected = `model().mid`: net so far + each remaining day at its 6-week weekday average times `paceR`, closed days zero, holiday eves as Saturdays. Same number as the tiles' gap at pace and the system line.
  - `OPENED` shows "new" for months before a store opened. Month to date has a "vs" column for each of the last three months (no month switch), each showing % with the dollar difference beside it (Bryan, 12/21; under it on phones, where the table scrolls sideways). The Daily "vs" column compares with last month. Click a header to sort, a store to open its tile.
- **Store tiles:** sorted by gap at pace, worst first.
  - Collapsed tile:
    - "±$X.Xk at pace": projected month end minus target. Green if it clears the target, amber if within 5% short, red otherwise.
    - The latest day vs the same day a week earlier.
    - A progress bar of month to date / target. Its tick is the weighted expected-to-date: the store's own weekday normals plus the 1st's membership billing.
  - Expanded tile:
    - This week vs the same weekday 1, 2 and 3 weeks back, under its own heading that opens and closes (`.tf`, key `w<store>`); a dashed outline marks a day that fell in last month.
    - Matching-days total and data warnings.
    - Two charts for that store vs last month (`TC`): ahead or behind month to date, and each day (days to come show a Daisy bar: the daily target needed to hit the month target, the same `x.tgt` the Slack copy uses). Each has its own heading that opens and closes (`.tf`, open by default, remembered in localStorage `dow.tf`). They replaced the "Rest of" daily target cards (Bryan, 12/28).
    - No buttons: Bryan had "Copy for Slack" and "Weekday analysis ↓" removed on 12/28.
  - Hover (Bryan, 12/30: "hover over them and see the data points"): one tooltip for all tiles (`#mtd-tt`, class `.tile-tip`, filled by `paceTip` and `weekTip`, wired just above `tiles()`).
    - A tile's heading and pace bar show the bar's points: so far, "Should be at" (the tick, in dollars), projected month end, target, and what each open day left needs against the store's pace.
    - A day in "This week vs earlier weeks" shows that weekday's figure this week and in the three weeks before. Those bars carry no `title`, or two tooltips would show.
    - A click on the heading hides it until the pointer leaves the heading. On touch, a tap on the bar or on a day shows it and it stays until the next tap or scroll; a tap on the heading only opens the tile.
    - The two charts keep their own tooltip (`hover()`).
  - `tools/store_feed.js` (the iPhone widgets' store feed) runs parts of this script in node, cut out by the text markers in that file. Between those markers nothing may touch `document` at load, and `weekRows` must keep returning `rows`. After a change here, run `node tools/store_feed.js` and check that `data/widget-stores.json` did not change.
- **App icon (Bryan, 12/30: "want to improve the icon", the Dock icon of the Revenue artifact installed as a Mac app).** The page draws its own icon: the `app icon` block at the end of the script in `tools/add_mtd_section.py` (a trail of three white dots that grows as it climbs and ends on a Daisy dot, on a charcoal tile). Bryan picked it from two sheets of options (12/30: "like dots", then "as shown but white not blue"), so don't restyle it unasked.
  - It runs only inside the installed app's window, where Claude offers `claude.use("desktop")`; on the website it does nothing. The Revenue artifact declares the `desktop` capability for this (since 12/30). A republish keeps it, so `/update-data` needs no change.
  - Claude uses the drawing as it is, so the tile, its margin (50 of 512) and its round corners (93) are drawn too. The app takes a new icon the next time its window loads the page.
  - Since then Claude saves the artifact's page inside a small outer document: one `<style>` line with its old base style, then the page as sent. Every save reports this as a warning. The page's own `body` rule overrides that style, so nothing changes on screen. Keep sending the plain repo page; when you read the saved copy to merge after a conflict, skip that first line.
  - To see how the Dock will draw a new version first (Bryan's Mac uses the Dark icon style): put the PNG into a throwaway `.app` as `Contents/Resources/app.icns` and render `NSWorkspace.shared.icon(forFile:)`.
  - The `<meta name="claude:search">` line under the page's `<title>` is what Claude's artifact pages ask for. Keep it true if the page changes a lot.
- **Model** (`wstats`, `model`):
  - Each store's last 42 days give per-weekday mean, p25 and p75. Billing days and the 1st are excluded.
  - Projections run at **this month's pace** (since 12/19): the 6-week weekday averages times `paceR` (this month's days vs those averages, eased in over the first 7 traded days). Day cards still show the plain 6-wk avg.
  - Closed days: Thanksgiving, 12/25 and 1/1. The day before Thanksgiving, 12/24 and 12/31 are planned like a Saturday.
  - `CLOSED_DOW` lists stores closed on a weekday; PBG Northlake is closed Sundays.
  - Daily target = round(normal × max(lift, 1)).
- **Collapsed tile is 3 rows** (Bryan wants them compact): name · latest day vs a week earlier · gap at pace; the progress bar; MTD of target · floor $/day · vs prior months.
- **"Check data" flags:** a tile flags a day under 40% of its 6-wk avg. When Bryan confirms a flagged day is real (e.g. "open but slow day"), add it to `data/checked_days.json` (store → {"YYYY-MM-DD": note}) and re-run `add_mtd_section.py` + `build_planner.py`; the flag disappears. First entries 11/27: Wellington 11/23, WPB 11/27, Lake Worth 11/27, all open but slow.
- **Floor figure on each tile:** average net per traded day, leaving out the 1st's billing, vs all of last month. Hidden under $200/day (Cooper City presale).
- **Store health group** (after the month-to-date group), built by **`tools/add_health_section.py`** from `data/mytime.csv` (ticket level) and re-run by `refresh_pages.py`. Edit it there, never in the HTML.
  - Membership row (cards): members billed on the 1st by month (7 months), change since 3 months ago, peak, new membership sales per 30 days. Shrinking/growing = 5% or more over 3 months; the headline counts the shrinking stores and the Membership row's answer names them.
  - Scorecard row: floor $/day, visits/day (service tickets), average service ticket (gross), discount % of services, members, each with change vs last month and a 7-month bar sparkline. Cooper City left out until it opens.
  - PBG East bills many members on sign-up dates, so its 1st-of-month count is only part of its base; the card says so.
  - It hides the store detail group's "Month by month" row, which the scorecard replaces.
- **Trend vs earlier months row:** measure and compare-month controls, KPIs, chart A (running gap vs the comparison month: green ahead, red behind, future days faded) and chart B (daily pairs). A store chip picks what is charted.
- **Dark mode:** neutral charcoal, `body.dark` variables. Bryan dislikes navy and orange in dark mode; keep Skye blues and soft Daisy yellow.
- **Brand colors:** Skye `#2F9BD7`-family blues, Daisy yellow, Shadow navy text.
- **Testing:** check pages headless with Playwright. Look for page errors and for `scrollWidth` wider than the viewport at 390px and at 1280px, in light and dark mode.

## Targets: keep one source

| Store | Monthly target | Basis |
|---|---|---|
| Plantation | Dec $37,000 (Nov $34,000) | Dec: set by Bryan 12/28 (was $38,100, Nov actual +10%, from 12/2; Nov was Alina's bonus target) |
| PBG East | Dec $33,200 (Nov $28,500) | Dec: Nov actual +10% (Nov was Tori's bonus target) |
| PBG Northlake | Dec $18,000 (Nov $17,000) | Dec: Nov actual +10% (Nov was Tori's bonus target) |
| Cooper City | Dec $10,500, Jan $14,000 (stretch $16,000; floor $12,000) | Set by Bryan 12/16 from membership billing trend: the 12/1 and 12/7 billing batches (~$4,900) recur monthly, plus new sign-ups. Nov +10% was far too low |
| Others | prior month × 1.1, rounded to $100 | default |

Bryan set every store to prior month +10% for December, so `DEF_T` (bonus-target overrides) is empty except Cooper City, which Bryan set by hand on 12/16 (its Nov +10% default was far too low), and Plantation, which Bryan set to $37,000 on 12/28. Both overrides apply to whatever month is current, so take Plantation out (or reset it) at the January rollover. Ask each month whether bonus targets apply before putting numbers back in it.

- **Where they live today:**
  - `DEF_T` in `tools/add_mtd_section.py`
  - `const targetTotal` in each month tracker
- **Open issue:** the claude.ai daily digest routine uses August +10%, so Wellington shows $46,449 there and $50,100 on the page.
- **Bryan's decision:** one source for the page, the Slack bot and the digest. A good next step is a `data/targets.json` read by all three.
- **Still to confirm:** Bryan has not confirmed Palm Beach County targets; October +10% makes Wellington and West Palm Beach unreachable.

## Corporate new-store goals

Corporate (told to Bryan 12/16/2026): **400 members at 6 months** and a **$40k month at the 1-year mark**. For Cooper City (opened 12/2/2026) that is Jun 2027 and Dec 2027. These are corporate's ramp goals, separate from Bryan's monthly targets above. The Cooper City tile shows them (`RAMP_GOALS` in `tools/add_mtd_section.py`); its member count is an estimate: paid membership charges in the last 30 days.

## Netlify credits: deploy sparingly

Netlify paused production deploys on 11/24/2026 after the account ran out of credits (billing cycle runs the 8th to the 7th). Every production deploy costs credits.

- **Netlify builds from GitHub itself.** The `deploy-netlify.yml` Action duplicated every deploy and is disabled (`gh workflow disable`). Don't re-enable it.
- **`netlify.toml` `ignore`** skips the deploy when a push only touches data, tools, scripts, `.txt`/`.md` files, `.claude`, `.github` or `month_totals.json`. Pages don't fetch those files; if a page ever starts to, update the rule.
- **Batch your pushes.** Iterate on design locally (headless checks, preview file) and push once when Bryan approves, not after each tweak. One push per data update.
- **After pushing, check the deploy went live:** `curl -s https://plantation-tracker.netlify.app/day-of-week/ | grep -c "<something new>"`, or the Netlify deploys page. A green `git push` doesn't mean the site updated.

## Automation (GitHub Actions)

| Workflow | What it does |
|---|---|
| `daily-slack-report.yml` | "Revenue Bot" posts in #plantation-revenue-updates `C0C9WCYKX8A`, #pbg-revenue-updates `C0CBZGMS9MW` and #cooper-city-revenue-updates `C0CAZSK43V3`. Day N comes from the latest entry's calendar day. Known issue: PBG East's projection is overstated because day 1 is treated as billing. |
| `eos-reminder.yml` + `eos_reminder.py` | At 8 PM it posts a one-line note to a store channel only when a manager End-of-Shift SM report is missing (last 7 days). Tags: Tori for both PBG stores; Holly for Plantation; nobody for Cooper City, checked from Dec 2 (Nina left the company, Dec 2026). Input `post` defaults to false. |
| `pull-eos-desk.yml`, `pull-slack-revenue.yml` | Desk roster and manager revenue from the Slack reports. |
| `ringcentral-archive.yml` | RingCentral call archive. |
| `update-tracker.yml` | Tracker entry. |
| `deploy-netlify.yml` | Disabled since 11/26/2026; Netlify's own GitHub link deploys. |

- **Manual runs:** dispatch with `gh workflow run <file> -f post=true` and read logs with `gh run view --log`.
- **Scheduled tasks in claude.ai, not here:**
  - the 8 PM dispatch of the EOS reminder (`trig_01XfuLQeyrW7onNrbLXG99DB`)
  - the daily digest (`trig_01DYXaXGKk9JCnBomEApbqUh`)

  Changing them happens in claude.ai.
- **Other sessions:** other Claude sessions also commit here, for example "Update EOS desk roster…". Always `git pull --rebase` before you start. If `data/mytime.csv` has uncommitted changes you didn't make, ask before discarding them.

## Other tools

- **Plantation month-end reconciliation:** `tools/reconcile_month.py`.
- **New month tracker:** `tools/new_month.py REPO YYYY-MM TARGET [--compare=YYYY-MM]`. Ask Bryan for the target.
- **One day's figure:** `update_trackers.py REPO YYYY-MM-DD AMOUNT [slug]`.

## Open items to offer, not to do unasked

- **Targets:** one targets file, and Bryan to confirm the Palm Beach County targets.
- **Slack bot:** PBG East's projection in the Slack bot is overstated.
- **Boca Raton ("Boca Raton 9858 Glades Rd", called Boca Raton West elsewhere):** now in `data/mytime.csv` for 2026 (exports named `… BR.csv`, from a separate login; Bryan uploaded Jan–Nov on 12/2). Needs a Boca export with each update; until its newest-month rows are in, the tiles, totals and comparison table leave it out and say so. The 2023–2025 BR files are in the Revenue Analysis folder, not merged (`mytime.csv` is 2026 only, and this repo is public).
- **Cooper City:** December tracker created 12/2 (target $3,000). EOS reminder starts Dec 2.
- **Store schedules:** Plantation is open 7 days. Some Palm Beach County stores take little or nothing on Mondays (West Palm Beach averages about $110), so check that store's own Monday normal before flagging a low Monday.
