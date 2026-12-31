// Write data/widget-stores.json (one entry per store) for the iPhone store widgets.
// It runs the tracker page's own store-card code, so the widget and the page always agree.
const fs = require("fs"), path = require("path");
const REPO = path.dirname(__dirname);
const html = fs.readFileSync(path.join(REPO, "day-of-week", "index.html"), "utf8");
const cut = (from, to) => { const a = html.indexOf(from), b = html.indexOf(to, a); if (a < 0 || b < 0) throw new Error("store_feed: page code moved near " + from); return html.slice(a, b); };
const data = html.match(/^const DATA_BY_LOC = (\{.*\});\s*$/m)[1];
const year = html.match(/^const YEAR = (\d+);/m)[1];
const code = [
  `const YEAR = ${year}, DATA_BY_LOC = ${data}, st = { m: "total" };`,   // the page's "Total" measure
  cut("  const ALL = Object.keys(DATA_BY_LOC)", "  const GROUPS ="),
  cut("  // day grid:", "  const MEAS ="),
  cut("  const fmt = n =>", "  const storesOf ="),
  cut("  // ---------- planner", "  let OPEN = {}"),
  cut("  function weekRows(s, ld){", "  // ---------- overview table"),   // weekRows returns its rows itself since 12/30 (the page's tile tooltip reads them too)
  `return {STORES, CUR, THRU, DIM, MN, DNS, CMPS, tileData, weekRows};`,
].join("\n");
const P = new Function(code)();
const r = v => v == null ? null : Math.round(v);
const day = dt => `${P.DNS[dt.getDay()]} ${dt.getDate()}`;
const out = { through: `${year}-${String(P.CUR).padStart(2, "0")}-${String(P.THRU).padStart(2, "0")}`, month: P.MN[P.CUR - 1], day: P.THRU, dim: P.DIM(P.CUR), stores: {} };
for (const s of P.STORES) {
  const t = P.tileData(s), m = t.m, w = P.weekRows(s, t.ld), back = new Date(t.ld.getFullYear(), t.ld.getMonth(), t.ld.getDate() - 7);
  let run = m.mtd;
  out.stores[s] = {
    mtd: r(m.mtd), target: r(m.T.t), diff: r(t.diff), share: +t.share.toFixed(3),
    ld: day(t.ld), lv: r(t.lv), lc: t.pv > 0 && t.lc0 != null ? Math.round((t.lc0 / t.pv - 1) * 100) : null, back: `${back.getMonth() + 1}/${back.getDate()}`,
    floor: t.fl > 200 ? r(t.fl) : null, floorPct: t.fl > 200 && t.fp ? Math.round((t.fl / t.fp - 1) * 100) : null, cmp: t.cmp,
    week: w.rows.map(x => ({ l: day(x.dt), c: r(x.c), w: x.back[0].lm ? null : r(x.back[0].v), lm: r((x.back.find(b => b.lm) || {}).v), ch: x.cc != null && x.p > 0 ? Math.round((x.cc / x.p - 1) * 100) : null })),
    sc: r(w.sc), sp: r(w.sp), lift: m.gap <= 0 || !isFinite(m.lift) ? null : Math.round(m.lift * 100),
    next: m.days.map(d => { if (d.k !== "closed") run += d.tgt; return { l: `${P.DNS[d.dt.getDay()]} ${d.dt.getMonth() + 1}/${d.d}`, closed: d.k === "closed", eve: d.k === "sat", tgt: r(d.tgt), avg: r(d.avg), cum: r(run) }; }),
  };
}
fs.writeFileSync(path.join(REPO, "data", "widget-stores.json"), JSON.stringify(out));
console.log(`store widget feed: ${Object.keys(out.stores).length} stores, through ${out.through}`);
