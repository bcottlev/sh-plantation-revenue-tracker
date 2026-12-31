"""Insert (or replace) the month-to-date section at the top of the day-of-week page.
Usage: python3 mtd_module.py path/to/day-of-week/index.html
The section reads DATA_BY_LOC from the page itself, so it updates whenever the daily data does.
"""
import sys, re

CSS = r'''
/* ---- month to date (MTD) ---- */
/* top bar: data date badge + refresh */
.bar{flex-wrap:wrap;row-gap:8px}
.fresh{display:flex;align-items:center;gap:12px;margin-left:auto;padding:0 2px}
.bar .fresh ~ .theme{margin-left:18px}
.fresh .asof{display:inline-flex;align-items:center;gap:6px;font-size:12px;font-weight:500;color:var(--ink-70);white-space:nowrap}
.fresh .asof::before{content:"";width:5px;height:5px;border-radius:50%;background:var(--great);flex:none}
.fresh .asof small{font-size:12px;font-weight:400;color:var(--mute)}
.fresh .asof.old{color:var(--bad)}.fresh .asof.old::before{background:var(--bad)}
.fresh .rf{display:inline-flex;align-items:center;gap:4px;font:inherit;font-size:12px;font-weight:400;color:var(--mute);background:none;border:0;border-left:1px solid var(--line);padding:1px 0 1px 12px;cursor:pointer}
.fresh .rf:hover{color:var(--skye)}
.fresh .rf.spin svg{animation:rfspin .8s linear infinite}
@keyframes rfspin{to{transform:rotate(360deg)}}
@media (max-width:900px){.fresh{order:9;flex-basis:100%;margin-left:0;padding:4px 0 8px}.bar .fresh ~ .theme{margin-left:auto}}
/* phones: the data date and the dark-mode switch share the bar's second line, instead of a line each */
@media (max-width:560px){.fresh{flex:1 1 auto;padding:2px 0 7px}.bar .fresh ~ .theme{order:10;padding:0 2px 5px 10px}}
.mtd .controls{margin:14px 0 14px}
.mtd-kpis{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin:4px 0 4px}
.mtd-kpi{background:var(--skye-8);border-radius:12px;padding:12px 14px;border-top:3px solid var(--skye)}
.mtd-kpi span{display:block;font-size:11px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:var(--mute)}
.mtd-kpi b{display:block;font-size:clamp(20px,4vw,26px);font-weight:700;color:var(--shadow);font-variant-numeric:tabular-nums;white-space:nowrap}
body.dark .mtd-kpi b{color:var(--ink)}
.mtd-kpi em{font-style:normal;font-size:13px;font-weight:600;color:var(--ink-70)}
.mtd .up{color:var(--great)}.mtd .down{color:var(--bad)}
.mtd-card{background:var(--skye-8);border-radius:12px;padding:14px 16px 10px;margin-top:12px}
.mtd-card header{display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap;align-items:baseline}
.mtd-card header strong{font-size:14px;color:var(--shadow)}body.dark .mtd-card header strong{color:var(--ink)}
.mtd-leg i.fut{background:var(--line);border:1px dashed var(--mute)}
.mtd-leg{font-size:12.5px;color:var(--ink-70);font-weight:500}.mtd-leg i{display:inline-block;width:12px;height:8px;border-radius:2px;margin:0 5px 0 10px;vertical-align:0}
.mtd-fig{position:relative;height:220px;margin-top:6px}.mtd-fig svg{position:absolute;inset:0;width:100%;height:100%}
.mtd-tip{position:absolute;z-index:6;pointer-events:none;background:var(--white);color:var(--ink);border:1px solid var(--line);border-radius:9px;padding:8px 10px;font-size:12.5px;line-height:1.4;box-shadow:0 4px 14px rgba(28,45,90,.18);white-space:nowrap}
.mtd-tip b{display:block}.mtd-tip i{display:inline-block;width:10px;height:6px;border-radius:2px;margin-right:6px}.mtd-tip .s{color:var(--mute);font-size:11.5px}
/* tile tooltip (Bryan, 12/30: "hover over them and see the data points"): a tile's heading and pace bar show the bar's points,
   a day in "This week vs earlier weeks" shows each week's figure. One element for all tiles, fixed to the window. */
.tile-tip{position:fixed;left:0;top:0;z-index:50}
.tile-tip .tg{display:grid;grid-template-columns:auto auto auto;column-gap:14px;font-variant-numeric:tabular-nums}.tile-tip .tg.c2{grid-template-columns:auto auto}
.tile-tip .n,.tile-tip .p{text-align:right}
.tile-tip i.f.g{background:var(--great)}.tile-tip i.f.a{background:#E0A82E}.tile-tip i.f.r{background:var(--bad)}
.tile-tip i.tk{width:2px;height:11px;margin:0 10px -2px 4px;border-radius:1px;background:var(--ink-70)}
.tile-tip i.lm{height:8px;margin-bottom:-1px}
.tw .bars.on{background:color-mix(in srgb,var(--shadow) 7%,transparent);box-shadow:0 0 0 3px color-mix(in srgb,var(--shadow) 7%,transparent);border-radius:3px}
.mtd-note{font-size:12.5px;color:var(--mute);margin:6px 0 0}
.mtd-t{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums;margin-top:8px}
.mtd-t th{font-size:11px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:var(--mute);text-align:right;padding:0 0 8px;border-bottom:1.5px solid var(--line);white-space:nowrap}
.mtd-t th:first-child,.mtd-t td:first-child{text-align:left}
.mtd-t th button{all:unset;cursor:pointer;font:inherit;color:inherit;letter-spacing:inherit;text-transform:inherit}
.mtd-t th button i{font-style:normal;font-size:9px;margin-left:4px;opacity:.45}.mtd-t th.on{color:var(--shadow)}.mtd-t th.on button i{opacity:1;color:var(--skye)}
body.dark .mtd-t th.on{color:var(--ink)}.mtd-t th button:hover{color:var(--skye)}.mtd-t th button:focus-visible{outline:2px solid var(--skye);outline-offset:2px}
.mtd-t td{padding:9px 0;border-bottom:1px solid var(--line);text-align:right;font-size:14.5px;color:var(--ink);white-space:nowrap}
.mtd-t td:first-child{font-weight:700;color:var(--shadow);white-space:normal}body.dark .mtd-t td:first-child{color:var(--ink)}
.mtd-t tbody tr[data-s]{cursor:pointer}.mtd-t tbody tr[data-s]:hover td,.mtd-t tr.sel td{background:var(--skye-8)}
.mtd-t tr.grp td{border-top:2px solid var(--shadow);font-weight:700}
.mtd-t .mtd-bar{display:inline-block;height:7px;border-radius:4px;background:var(--skye);vertical-align:middle;margin-left:6px}
.mtd-t input{width:96px;font:500 15px Barlow,sans-serif;padding:5px 7px;border:1.5px solid var(--line);border-radius:7px;background:var(--white);color:var(--ink);text-align:right}
.mtd-t input.d{width:52px}.mtd-t input:focus-visible{outline:2px solid var(--skye);outline-offset:1px}
.mtd-pill{display:inline-block;padding:2px 9px;border-radius:11px;font-size:12.5px;font-weight:700}
.mtd-pill.ok{background:var(--daisy);color:#1C2D5A}.mtd-pill.no{background:var(--bad-soft);color:var(--bad)}
.mtd-q{font-weight:700;font-size:15px;color:var(--shadow);margin:18px 0 8px}body.dark .mtd-q{color:var(--ink)}
.mtd-row{display:grid;grid-template-columns:150px minmax(0,1fr) 190px;gap:12px;align-items:center;padding:9px 0;border-bottom:1px solid var(--line)}
.mtd-row .nm{font-weight:700;color:var(--shadow);font-size:14.5px}body.dark .mtd-row .nm{color:var(--ink)}
.mtd-row .nm small{display:block;font-weight:500;color:var(--mute);font-size:11.5px}
.mtd-trk{position:relative;height:26px;background:var(--skye-8);border-radius:6px}
.mtd-trk .mt{position:absolute;left:0;top:7px;height:12px;border-radius:3px;background:var(--shadow)}body.dark .mtd-trk .mt{background:#C3CCDD}
.mtd-trk .rg{position:absolute;top:4px;height:18px;border-radius:4px;background:var(--skye-45);opacity:.85}
.mtd-trk .md{position:absolute;top:2px;width:2px;height:22px;background:var(--skye);margin-left:-1px}
.mtd-axis{border-bottom:0;padding:0}.mtd-ax{position:relative;height:16px}.mtd-ax span{position:absolute;transform:translateX(-50%);font-size:11px;color:var(--mute);font-weight:600}
.mtd-trk .tg{position:absolute;top:-3px;width:3px;height:32px;background:var(--daisy);margin-left:-1.5px;border-radius:2px;box-shadow:0 0 0 1px rgba(28,45,90,.35)}
.mtd-row .rt{text-align:right;font-size:13px;color:var(--ink-70);line-height:1.35}
.mtd-row .rt b{color:var(--ink);font-size:14px}
.mtd-st{display:inline-block;padding:1px 8px;border-radius:10px;font-size:11.5px;font-weight:700;margin-left:6px;vertical-align:1px}
.mtd-st.ok{background:var(--great-soft);color:var(--great)}.mtd-st.reach{background:var(--skye-20);color:var(--shadow)}.mtd-st.str{background:rgba(255,231,63,.45);color:#1C2D5A}.mtd-st.risk{background:var(--bad-soft);color:var(--bad)}
body.dark .mtd-st.reach{color:var(--ink)}
.mtd-dsum{font-size:14px;color:var(--ink-70);margin:10px 0 8px}.mtd-dsum b{color:var(--ink)}
.mtd-days{display:grid;grid-template-columns:repeat(auto-fill,minmax(98px,1fr));gap:8px}
.mtd-day{border-radius:10px;padding:9px 10px;background:var(--skye-8);border:1.5px solid transparent;font-variant-numeric:tabular-nums}
.mtd-day .w{font-size:11px;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:var(--mute)}
.mtd-day .v{font-size:18px;font-weight:700;color:var(--shadow);margin-top:2px}body.dark .mtd-day .v{color:var(--ink)}
.mtd-day .x{font-size:11.5px;color:var(--mute)}
.mtd-day .cu{font-size:11.5px;color:var(--ink-70);font-weight:600;margin-top:2px;border-top:1px solid var(--line);padding-top:3px}
.mtd-day.next{border-color:var(--skye);background:var(--white)}
.mtd-day.big{border-color:var(--daisy)}
.mtd-day.closed{opacity:.55}.mtd-day.closed .v{font-size:14px;color:var(--mute)}
.mtd-day.hit{background:var(--great-soft)}.mtd-day.miss{background:var(--bad-soft)}
.mtd-day.hit .v{color:var(--great)}.mtd-day.miss .v{color:var(--bad)}
.mtd-copyrow{display:flex;align-items:center;gap:12px;margin-top:12px;flex-wrap:wrap}
.mtd-copy{font:inherit;font-size:13.5px;font-weight:700;padding:8px 14px;border-radius:999px;border:1.5px solid var(--shadow);background:var(--shadow);color:#fff;cursor:pointer}
body.dark .mtd-copy{background:var(--daisy);border-color:var(--daisy);color:#1C2D5A}
.mtd-copy:focus-visible{outline:2px solid var(--skye);outline-offset:2px}
.mtd-pre{white-space:pre-wrap;background:var(--skye-8);border-radius:8px;padding:10px 12px;font-size:13px;color:var(--ink);margin-top:8px}

.ov{margin:2px 0 0;overflow-x:auto;-webkit-overflow-scrolling:touch}
.ov-top{display:flex;align-items:center;justify-content:flex-end;gap:10px;margin-bottom:8px;font-size:13px;color:var(--mute)}.ov-top .seg{margin:0}
.ov table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}
.ov th,.ov td{padding:5px 8px;text-align:right;font-size:13.5px;font-weight:400;color:var(--ink);white-space:nowrap;border-bottom:1px solid var(--line)}
.ov thead th{font-size:12px;line-height:1.25;font-weight:600;color:var(--mute);vertical-align:bottom}.ov thead button{all:unset;cursor:pointer;white-space:normal}.ov thead button:hover{color:var(--skye)}.ov thead button:focus-visible{outline:2px solid var(--skye);outline-offset:2px}
.ov thead .on{color:var(--ink);text-decoration:underline;text-decoration-color:var(--skye);text-decoration-thickness:2px;text-underline-offset:4px}
.ov thead .g th{font-size:12.5px;font-weight:700;color:var(--shadow);text-align:center;border-bottom:0;padding:4px 8px 0}.ov thead .g td{border-bottom:0}body.dark .ov thead .g th{color:var(--ink)}
.ov .dy{background:var(--skye-8)}.ov td.me,.ov th.me,.ov .mp+.dy,.ov th.me+.dy{border-left:1.5px solid var(--line)}.ov td.me{font-weight:600}.ov td.mp{color:var(--mute)}.ov td.me.g b{color:var(--great)}.ov td.me.a b{color:#8A5F00}.ov td.me.r b{color:var(--bad)}body.dark .ov td.me.a b{color:#E6B84A}.ov td.me b{font-weight:inherit}
.ov tr>:first-child{text-align:left;padding-left:0}.ov tbody th{font-weight:600;white-space:nowrap}
.ov tr[data-s]{cursor:pointer}.ov tr[data-s]:hover>*{background:var(--skye-20)}.ov tr[data-s]:focus-visible{outline:2px solid var(--skye);outline-offset:-2px}
.ov tr.grp>*{font-weight:700}.ov tr:not(.grp)+tr.grp>*{border-top:2px solid var(--ink-70)}
.ov .need{font-weight:700}.ov .need.g{color:var(--great)}.ov .need.a{color:#8A5F00}.ov .need.r{color:var(--bad)}body.dark .ov .need.a{color:#E6B84A}.ov .nw{color:var(--mute);font-weight:400}.ov .usd{color:var(--mute)}
@media (max-width:560px){.ov th,.ov td{padding:6px 4px;font-size:12.5px}.ov tbody th{white-space:normal}.ov .usd{display:block;font-size:11px}.ov thead th{font-size:11px}.ov thead .g th{font-size:12px}.ov tr>:last-child{padding-right:6px}}

.mtd-tiles{display:grid;grid-template-columns:minmax(0,1fr);gap:8px;margin:16px 0 6px;align-items:start}
.tile{background:var(--skye-8);border-radius:12px;padding:10px 14px 9px;border:1px solid transparent}
.tile.open{border-color:var(--line)}
.tile .th{display:flex;flex-wrap:wrap;align-items:baseline;gap:2px 12px;cursor:pointer;background:none;border:0;padding:0;width:100%;text-align:left;font:inherit;color:inherit}
.tile .th:focus-visible{outline:2px solid var(--skye);outline-offset:3px;border-radius:6px}
.tile .tn{font-size:17px;font-weight:700;color:var(--shadow)}body.dark .tile .tn{color:var(--ink)}
.tile .tn i{font-style:normal;display:inline-block;margin-left:6px;font-size:12px;color:var(--mute);transition:transform .15s}
.tile.open .tn i{transform:rotate(180deg)}
.tile .gap{font-size:15px;font-weight:600;white-space:nowrap;font-variant-numeric:tabular-nums}
.tile .gap.g{color:var(--great)}.tile .gap.a{color:#C98A00}.tile .gap.r{color:var(--bad)}
body.dark .tile .gap.a{color:#E6B84A}
.tile .ld{flex:1 1 auto;min-width:0;font-size:13.5px;color:var(--ink-70);font-variant-numeric:tabular-nums}.tile .ld b{color:var(--ink);font-weight:600}.tile .ld .up{color:var(--great)}.tile .ld .down{color:var(--bad)}
.tile .gap{margin-left:auto}
.tile .ld .flag{color:var(--bad);font-weight:600}
.tile .pb{position:relative;height:7px;background:var(--skye-20);border-radius:5px;margin:8px 0 6px}
.tile .pb .f{position:absolute;left:0;top:0;bottom:0;border-radius:5px}
.tile .pb .f.g{background:var(--great)}.tile .pb .f.a{background:#E0A82E}.tile .pb .f.r{background:var(--bad)}
.tile .pb .k{position:absolute;top:-4px;width:2px;height:16px;background:var(--ink-70);margin-left:-1px;border-radius:1px}
.tile .ft{display:flex;justify-content:space-between;gap:2px 10px;flex-wrap:wrap;font-size:13px;color:var(--mute);font-variant-numeric:tabular-nums}
.tile .ramp{font-size:13px;color:var(--mute);margin-top:2px}.tile .ramp b{color:var(--ink);font-weight:600}
.tile .ft .fl{color:var(--ink-70)}.tile .ft .fl b{color:var(--ink);font-weight:600}.tile .ft .up{color:var(--great)}.tile .ft .down{color:var(--bad)}
.tile .body{display:none;margin-top:12px;padding-top:12px;border-top:1px solid var(--line)}.tile.open .body{display:block}
.tw-leg{font-size:12.5px;color:var(--ink-70);margin-bottom:6px}.tw-leg i{display:inline-block;width:11px;height:11px;border-radius:3px;margin:0 5px -1px 0}.tw-leg>span{white-space:nowrap;margin-right:12px;display:inline-block}
.tw{display:grid;grid-template-columns:76px minmax(0,1fr) auto;gap:4px 10px;align-items:center;font-variant-numeric:tabular-nums}
.tw .dl{font-size:13.5px;color:var(--ink)}
.tw .bars{position:relative;display:flex;flex-direction:column;gap:3px;padding:3px 0}
.tw .bars b{display:block;height:5px;border-radius:3px;min-width:2px;position:relative}.tw .bars b.c{height:10px;background:var(--skye)}
.tw .bars b.w1,.tw-leg i.w1,.tile-tip i.w1{background:#8C9AA8}.tw .bars b.w2,.tw-leg i.w2,.tile-tip i.w2{background:#B3BFCA}.tw .bars b.w3,.tw-leg i.w3,.tile-tip i.w3{background:#D2DAE2}
body.dark .tw .bars b.w1,body.dark .tw-leg i.w1,body.dark .tile-tip i.w1{background:#8A8984}body.dark .tw .bars b.w2,body.dark .tw-leg i.w2,body.dark .tile-tip i.w2{background:#B5B3AC}body.dark .tw .bars b.w3,body.dark .tw-leg i.w3,body.dark .tile-tip i.w3{background:#DAD8D1}
.tw .bars b.lm,.tw-leg i.lm,.tile-tip i.lm{background:transparent;border:1.5px dashed var(--mute);box-sizing:border-box}.tw .bars b.lm{height:7px}
.tw .bars b.lm span{position:absolute;left:100%;top:50%;transform:translateY(-50%);margin-left:6px;font-size:11.5px;color:var(--mute);white-space:nowrap;font-weight:400}
.tw .dl,.tw .vv{align-self:start;padding-top:1px}.tw{row-gap:9px}
.tw .bars u{position:absolute;top:0;bottom:0;width:0;border-left:1.5px dashed;text-decoration:none;opacity:.7}.tw .bars u.l{border-color:var(--bad)}.tw .bars u.h{border-color:var(--great)}
.tw .vv{font-size:13.5px;text-align:right;white-space:nowrap;color:var(--ink)}.tw .vv em{font-style:normal;font-weight:600;margin-left:6px}
.tw .vv em.up{color:var(--great)}.tw .vv em.down{color:var(--bad)}
.tw-ax{position:relative;height:16px;margin:0;font-size:11px;color:var(--mute)}.tw-ax span{position:absolute;transform:translateX(-50%)}.tw-ax span:last-child{transform:translateX(-100%)}.tw-ax span:first-child{transform:none}
.tw-ax .l{color:var(--bad);font-weight:600}.tw-ax .h{color:var(--great);font-weight:600}
.tile .sum{font-size:13.5px;color:var(--ink-70);margin:10px 0 4px}
.tile .warn{font-size:12.5px;color:var(--bad);margin:2px 0}
.tile .tf{cursor:pointer;user-select:none;display:flex;align-items:center;gap:8px;font-size:11px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:var(--mute);margin:14px 0 0;padding:6px 0;border-bottom:1px solid var(--line)}
.tile .tf::before{content:"";border-left:7px solid currentColor;border-top:4.5px solid transparent;border-bottom:4.5px solid transparent;opacity:.6;transition:transform .15s;flex:none}
.tile .tf[aria-expanded="true"]::before{transform:rotate(90deg)}.tile .tf:hover{color:var(--skye)}.tile .tf:focus-visible{outline:2px solid var(--skye);outline-offset:2px}
.tile .tf::after{content:"show";margin-left:auto;font-size:10px;opacity:.55}.tile .tf[aria-expanded="true"]::after{content:"hide"}
.tile .body>.tf:first-child{margin-top:8px}.tile .tcf{padding-top:8px}.tile .tcf>.mtd-leg span{white-space:nowrap}.tile .tcf.closed{display:none}.tile .tcf .mtd-fig{height:200px}
.tile .sub2{font-size:11px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:var(--mute);margin:14px 0 6px}
.tile .mtd-days{grid-template-columns:repeat(auto-fill,minmax(104px,1fr))}
.tile .acts{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin-top:10px}
.mtd-ghost{font:inherit;font-size:13.5px;font-weight:600;padding:8px 14px;border-radius:999px;border:1.5px solid var(--line);background:transparent;color:var(--ink);cursor:pointer}
.mtd-ghost:hover{border-color:var(--skye)}
@media (max-width:560px){.tile .ld{order:3;flex-basis:100%}.tw .dl .md{display:none}.tw{grid-template-columns:50px minmax(0,1fr) auto}.tile .mtd-days{grid-template-columns:repeat(3,minmax(0,1fr))}}

/* ---- dark mode, neutral (Claude-style) instead of navy ---- */
body.dark{--ink:#F5F4EF;--ink-70:#C2C0B6;--mute:#9C9A92;--line:#3A3936;--white:#1F1E1D;--skye-8:#262624;--skye-20:#34332F;--skye-45:#5E5D59;--shadow:#E8E6DF;background:#1F1E1D;
  --skye:#5BB0E3;--daisy:#E6D466;--great:#7FB685;--great-soft:rgba(127,182,133,.16);--bad:#E26D6D;--bad-soft:rgba(226,109,109,.14)}
/* accents: Skye blue (lightened for dark) with a soft Daisy, neutrals for selection */
body.dark .tab{background:#30302E;color:#F5F4EF}
body.dark .bar{border-bottom-color:var(--line)}body.dark .mtd{border-bottom-color:var(--line)}
body.dark .seg button[aria-pressed="true"]{background:#F5F4EF;border-color:#F5F4EF;color:#1F1E1D}
body.dark .switch[aria-checked="true"]::after{background:#1F1E1D}
body.dark header .eyebrow{color:var(--skye)}
body.dark .avgmark,body.dark .k-bar{background:#F5F4EF}
body.dark .span,body.dark .k-wd{background:#4A8DB8}body.dark .rowline.wknd .span,body.dark .k-wk{background:var(--daisy)}
body.dark .mtd-trk .rg{background:rgba(91,176,227,.38);opacity:1}
body.dark .mtd-trk .tg{background:#F5F4EF;box-shadow:none}
body.dark .mtd-st.reach{background:#34332F;color:#F5F4EF}body.dark .mtd-st.str{background:rgba(230,212,102,.16);color:#E6D466}
body.dark .mtd-copy{background:#5BB0E3;border-color:#5BB0E3;color:#1F1E1D}
body.dark .mtd-day.next{border-color:#F5F4EF}
body.dark .seg[data-role="MA"],body.dark .track .tlab i.ma{background:#5BB0E3!important}
body.dark .seg[data-role="VWC"],body.dark .track .tlab i.vwc{background:#C2C0B6!important}
body.dark .dot.latest{border-color:#1F1E1D}body.dark .k-latest{border-color:#1F1E1D}
body.dark .tip{background:#3A3936;color:#F5F4EF;box-shadow:0 4px 14px rgba(0,0,0,.55)}body.dark .tip::after{background:#3A3936}
body.dark .tip b{color:#fff}body.dark .tip .mgr,body.dark .tip .who{border-top-color:rgba(255,255,255,.15)}
body.dark .tip .mgr .ops,body.dark .tip .who .vwc{color:rgba(255,255,255,.7)}body.dark .tip .who.none{color:rgba(255,255,255,.55)}
body.dark .tip .v.bad{color:#FFB3A6}body.dark .tip .v.great{color:#9FE3BE}
body.dark .mtd-tip{background:#30302E;border-color:#3A3936;box-shadow:0 4px 14px rgba(0,0,0,.5)}
body.dark .mtd-trk .mt{background:#C2C0B6}body.dark .mtd-day.next{background:#30302E}
body.dark .mtd-t tr.grp td{border-top-color:#5A5955}body.dark .mtd-pre{background:#262624}
@media (max-width:560px){
 .tw-ax span:first-child{display:none}.tw-ax span.l{transform:translateX(-90%)}.tw-ax span.h{transform:translateX(-25%)}
 .mtd-row{grid-template-columns:minmax(0,1fr);gap:5px}.mtd-row .rt{text-align:left}.mtd-axis .rt,.mtd-axis>div:first-child{display:none}
 .mtd-days{grid-template-columns:repeat(3,minmax(0,1fr))}
 .mtd-kpis{grid-template-columns:repeat(2,minmax(0,1fr))}
 .mtd-t td{font-size:13px}.mtd-t th{font-size:10px;letter-spacing:.08em}.mtd-t .mtd-bar{display:none}
}
/* ---- page layout, shared by the main page and the planner. Three groups: month to date, store health, store detail.
   Bryan, 12/29: first "organize it from first principles" (ten equal rows in capitals felt busy), then, of the quiet
   version, "too spacey and inefficient". So space separates groups, not items, and nothing on the page is only a label:
   a group is a small label and ONE line (its answer, then the detail), and each row shows its own answer beside its
   name (.rv), so the page reads without opening anything. Only the labels are capitals. ---- */
body .wrap{padding-top:16px}
body .bar{margin-bottom:18px}
body .mtd,body .hl,body .sect#weekday{margin:0 0 26px;padding:0;border:0}
body .ghead{display:flex;flex-wrap:wrap;align-items:baseline;gap:1px 14px;margin:0 0 7px}
body .ghead>.eyebrow{flex:0 0 100%;font-size:10.5px;letter-spacing:.12em;color:var(--mute);margin:0 0 2px}
body .ghead h2{font-family:Barlow,"Trade Gothic",system-ui,sans-serif;font-weight:600;font-size:19px;letter-spacing:-.01em;line-height:1.25;margin:0;color:var(--shadow)}
body .mtd .ghead h2{font-size:22px;line-height:1.2}
body .ghead>.range{font-size:13px;line-height:1.35;font-weight:500;color:var(--ink-70);font-variant-numeric:tabular-nums;margin:0}
body .ghead>.range b{color:var(--shadow);font-weight:700}
body.dark .ghead h2,body.dark .ghead>.range b{color:var(--ink)}
body .ghead .up{color:var(--great)}body .ghead .down{color:var(--bad)}
body .rows{border-bottom:1px solid var(--line)}
body .fold.row{display:flex;align-items:baseline;gap:8px;margin:0;padding:7px 2px;border:0;border-top:1px solid var(--line);border-radius:0;font-size:14.5px;font-weight:600;letter-spacing:0;text-transform:none;line-height:20px;color:var(--shadow)}
body.dark .fold.row{color:var(--ink)}
body .fold.row:hover{color:var(--skye)}
body .fold.row::before{align-self:flex-start;margin-top:6px;border-left-width:6px;border-top-width:4px;border-bottom-width:4px;opacity:.45}
body .fold.row::after,body .fold.sub::after{content:none}
/* a row = its name, in a column as wide in every group, then its answer in one quiet line (two when the row is narrow) */
body .fold.row .rn{flex:0 0 13em}
body .fold.row .rv{flex:1 1 0;min-width:0;display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:2;overflow:hidden;font-size:13px;line-height:20px;font-weight:400;color:var(--ink-70);font-variant-numeric:tabular-nums}
body .rv i{font-style:normal;color:var(--mute)}
body .rv .up{color:var(--great)}body .rv .down{color:var(--bad)}body .rv .amb{color:#8A5F00}body.dark .rv .amb{color:#E6B84A}
body .fold.row+.fbody:not(.closed){padding:2px 0 16px}
body .fold.sub{margin:10px 0 0;padding:5px 0;border:0;font-size:13px;font-weight:600;letter-spacing:0;text-transform:none;color:var(--ink-70)}
/* the charts inside a store tile open the same quiet way */
body .tile .tf{font-size:13px;font-weight:600;letter-spacing:0;text-transform:none;color:var(--ink-70);margin:12px 0 0;padding:10px 0 2px;border-bottom:0;border-top:1px solid var(--line)}
body .tile .tf:hover{color:var(--skye)}
body .tile .tf::before{border-left-width:6px;border-top-width:4px;border-bottom-width:4px;opacity:.45}
body .tile .tf::after,body .tile .tf[aria-expanded]::after{content:none}
body .tile .body>.tf:first-child{border-top:0;margin-top:0;padding-top:8px}
body .days,body .periods,body .sect#weekday .days,body .sect#weekday .periods{margin:0}
body .mtd-tiles{margin:8px 0 0}
body #wkbody>.range{margin:6px 0 0}
body #otable{overflow-x:auto;-webkit-overflow-scrolling:touch}
/* phones: the answer goes under the name, on up to two lines */
@media (max-width:640px){
 body .mtd,body .hl,body .sect#weekday{margin-bottom:22px}
 body .fold.row{flex-wrap:wrap;row-gap:0;padding:8px 2px 9px}
 body .fold.row .rn{flex:1 1 0}
 body .fold.row .rv{flex:0 0 100%;box-sizing:border-box;padding-left:14px;font-size:12.5px;line-height:1.35}
}
body .fold.row .rv:empty{display:none}
/* store picker in the store detail heading: the store name with a caret; the real select lies over it, invisible */
body .pick{position:relative;display:inline-flex;align-items:center;gap:9px;cursor:pointer;border-radius:6px}
body .pick::after{content:"";border-left:5px solid transparent;border-right:5px solid transparent;border-top:6px solid currentColor;opacity:.45;margin-top:3px}
body .pick:hover{color:var(--skye)}
body .pick select{position:absolute;inset:0;width:100%;height:100%;opacity:0;cursor:pointer;font-size:16px;border:0;margin:0}
body .pick:has(select:focus-visible){outline:2px solid var(--skye);outline-offset:3px}
body #locctl{display:none}
'''

HTML = r'''<section class="mtd" id="mtd">
  <div class="ghead">
    <p class="eyebrow" id="mtd-eyebrow"></p>
    <h2 class="mtd-h" id="mtd-head"></h2>
    <p class="range" id="mtd-sub"></p>
  </div>
  <div class="rows">
  <p class="fold row" role="button" tabindex="0" aria-controls="mtd-ovb" aria-expanded="true" data-open="1" id="mtd-ovt" title="Every store's month to date against the last three months, its projected month end against target, and its daily pace."><span class="rn">By store</span><span class="rv" id="mtd-ovv"></span></p>
  <div id="mtd-ovb" class="fbody"><div class="ov" id="mtd-ov"></div></div>
  <p class="fold row" role="button" tabindex="0" aria-controls="mtd-tlb" aria-expanded="false" id="mtd-tlt" title="One tile per store: where it stands against the pace it needs, and the revenue needed each remaining day to reach the target. Open a tile for the detail."><span class="rn">Pace and daily targets</span><span class="rv" id="mtd-tlv"></span></p>
  <div id="mtd-tlb" class="fbody"><div class="mtd-tiles" id="mtd-tiles"></div><div class="mtd-tip tile-tip" id="mtd-tt" hidden></div></div>
  <p class="fold row" role="button" tabindex="0" aria-controls="mtd-trends" aria-expanded="false" id="mtd-ft" title="This month against earlier months, day by day, for the whole system or one store."><span class="rn">Trend vs earlier months</span><span class="rv" id="mtd-ftv"></span></p>
  <div id="mtd-trends" class="fbody">
    <div class="controls">
      <div class="ctlrow">
        <div class="ctl"><p class="eyebrow">Measure</p><div class="seg" id="mtd-meas" role="group" aria-label="MTD measure"></div></div>
        <div class="ctl"><p class="eyebrow">Compare to</p><div class="seg" id="mtd-cmp" role="group" aria-label="Compare month"></div></div>
      </div>
      <div class="ctl"><p class="eyebrow">Chart</p><div class="seg" id="mtd-sel" role="group" aria-label="Store to chart"></div></div>
    </div>
    <div class="mtd-kpis" id="mtd-kpis"></div>
    <div class="mtd-card">
      <header><strong id="mtd-ta"></strong><span class="mtd-leg"><i style="background:var(--great)"></i>Ahead<i style="background:var(--bad)"></i>Behind<i class="fut"></i>Days to come</span></header>
      <div class="mtd-fig" id="mtd-fa"><svg id="mtd-sa" role="img" aria-label="Running gap versus comparison month"></svg><div class="mtd-tip" id="mtd-pa" hidden></div></div>
    </div>
    <div class="mtd-card">
      <header><strong id="mtd-tb"></strong><span class="mtd-leg"><i style="background:var(--skye)"></i><span id="mtd-lcur"></span><i style="background:var(--skye-45)"></i><span id="mtd-lcmp"></span><i class="fut"></i>Days to come</span></header>
      <div class="mtd-fig" id="mtd-fb"><svg id="mtd-sb" role="img" aria-label="Daily revenue, this month versus comparison month"></svg><div class="mtd-tip" id="mtd-pb" hidden></div></div>
      <p class="mtd-note">Hover or tap either chart for that day.</p>
    </div>
  </div>
  </div>
</section>
'''

JS = r'''
<script>
/* ---- month to date section: built from DATA_BY_LOC on this page ---- */
(function(){
  const ALL = Object.keys(DATA_BY_LOC).filter(s => (DATA_BY_LOC[s] || []).length);
  const rowM = s => +DATA_BY_LOC[s][DATA_BY_LOC[s].length-1][0].slice(0,2), newestM = Math.max(0, ...ALL.map(rowM));
  const STALE = ALL.filter(s => rowM(s) < newestM);          // a store with no rows yet in the newest month (export missing): left out of tiles and totals, not shown as $0
  const STORES = ALL.filter(s => !STALE.includes(s));
  if (!STORES.length) { document.getElementById("mtd").style.display = "none"; return; }
  const MN = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
  const DNS = ["Sun","Mon","Tue","Wed","Thu","Fri","Sat"];
  const HOLI = new Set(["01-01","11-26","12-25"]);           // closed at every scenter (2026)
  const CLOSED_DOW = {"PBG Northlake":[0]};                  // JS getDay(): 0 = Sunday
  const RAMP = __RAMP__;                                     // corporate ramp goals for new stores
  const CHECKED = __CHECKED__;                               // low days confirmed real (data/checked_days.json): no "check data" flag
  const DEF_T = {"Plantation":37000,"Cooper City":10500};
  const GROUPS = [["Total system",STORES],["Broward (Plantation + Cooper City)",["Plantation","Cooper City"]],["PBG (East + Northlake)",["PBG East","PBG Northlake"]],["Palm Beach County",["Wellington","Lake Worth","West Palm Beach","Boynton Beach","Boca Raton"]]]
    .map(([n,l]) => [n, l.filter(s => STORES.includes(s))]).filter(g => g[1].length > 1);
  // day grid: G[store][month] = {net:[31], mem:[31], has:[31]}
  const G = {}; let lastM = 0, lastD = 0;
  STORES.forEach(s => { G[s] = {}; DATA_BY_LOC[s].forEach(r => {
    const m = +r[0].slice(0,2), d = +r[0].slice(3,5);
    const g = G[s][m] || (G[s][m] = {net:Array(31).fill(0), mem:Array(31).fill(0), has:Array(31).fill(false), bat:Array(31).fill(false)});
    const net = +r[2] || 0, nm = r[3] == null ? net : +r[3];
    g.net[d-1] += net; g.mem[d-1] += net - nm; g.has[d-1] = true; if (r[4] === 1 || d === 1) g.bat[d-1] = true;
    if (m > lastM || (m === lastM && d > lastD)) { lastM = m; lastD = d; }
  }); });
  const CUR = lastM, THRU = lastD, DIM = m => new Date(YEAR, m, 0).getDate();
  const CMPS = [CUR-1, CUR-2, CUR-3].filter(m => m >= 1);
  const MEAS = {total:"Total", mem:"Memberships", add:"Add-ons & other"};
  let st = {m:"total", c:CMPS[0], sel:"Total system", sk:"n", sd:-1};
  const fmt = n => (n < 0 ? "-" : "") + "$" + Math.abs(Math.round(n)).toLocaleString("en-US");
  const kf = v => { const a = Math.abs(v); return (v < 0 ? "-" : "") + "$" + (a >= 1000 ? (a/1000).toFixed(a >= 10000 ? 0 : 1) + "k" : Math.round(a)); };
  const pct = (a,b) => b ? Math.round((a/b - 1) * 100) : null;
  const pc = p => p == null ? "—" : `<span class="${p >= 0 ? "up" : "down"}">${p > 0 ? "+" : ""}${p}%</span>`;
  const val = (s,m,d) => { const g = G[s][m]; if (!g) return 0; const n = g.net[d-1], me = g.mem[d-1]; return st.m === "total" ? n : st.m === "mem" ? me : n - me; };
  const has = (s,m) => !!G[s][m];
  const day = (ls,m,d) => ls.reduce((a,s) => a + val(s,m,d), 0);
  const sum = (ls,m,to) => { let t = 0; for (let d = 1; d <= to; d++) t += day(ls,m,d); return t; };
  const cum = (ls,m,to) => { const o = []; let t = 0; for (let d = 1; d <= to; d++) { t += day(ls,m,d); o.push(t); } return o; };
  const storesOf = n => (GROUPS.find(g => g[0] === n) || [n, [n]])[1];
  const ticks = (lo,hi,n) => { const sp = hi - lo || 1, s0 = sp / n, mg = 10 ** Math.floor(Math.log10(s0)), step = [1,2,2.5,5,10].map(x => x*mg).find(x => x >= s0); const o = []; for (let v = Math.ceil(lo/step)*step; v <= hi + 1e-9; v += step) o.push(v); return o; };
  const ord = n => n + (n % 10 === 1 && n !== 11 ? "st" : n % 10 === 2 && n !== 12 ? "nd" : n % 10 === 3 && n !== 13 ? "rd" : "th");
  const pm = p => `<span class="${p >= 0 ? "up" : "down"}">${p > 0 ? "+" : p < 0 ? "−" : ""}${Math.abs(p)}%</span>`;   // signed %, with a real minus sign
  const rowVal = (id, h, tip) => { const e = document.getElementById(id); if (e) { e.innerHTML = h; e.title = tip || ""; } };   // the answer a row shows beside its name; what it means goes in its hover text
  let CH = null;
  function seg(id, opts, key){
    const el = document.getElementById(id);
    el.innerHTML = opts.map(([v,l]) => `<button data-v="${v}"${st[key] == v ? ' aria-pressed="true"' : ""}>${l}</button>`).join("");
    el.onclick = e => { const b = e.target.closest("button"); if (!b) return; st[key] = key === "c" ? +b.dataset.v : b.dataset.v; render(); };
  }
  function chOf(ls, c){                                    // chart data: this month against month c
    const cd = DIM(c), nov = cum(ls, CUR, THRU), pri = cum(ls, c, cd);
    const dn = [], dp = []; for (let d = 1; d <= 31; d++) { dn.push(d <= THRU ? day(ls, CUR, d) : null); dp.push(d <= cd ? day(ls, c, d) : null); }
    return {ls, c, cd, nov, pri, dn, dp, gap: nov.map((v,i) => v - pri[i])};
  }
  function prep(){ CH = chOf(storesOf(st.sel), st.c); }
  const svgA = document.getElementById("mtd-sa"), svgB = document.getElementById("mtd-sb");
  svgA._ch = () => CH; svgB._ch = () => CH;
  function axis(o, lo, hi, y, pl, W, pr){ for (const v of ticks(lo,hi,4)) o.push(`<line x1="${pl}" x2="${W-pr}" y1="${y(v)}" y2="${y(v)}" stroke="var(--line)"/><text x="${pl-6}" y="${y(v)+4}" text-anchor="end" font-size="11" fill="var(--mute)">${kf(v)}</text>`); }
  function future(o, x, bw, W, pr, pt, H, pb, dim, quiet){
    if (THRU >= dim) return; const x0 = x(THRU + 1), x1 = Math.min(x(dim) + bw, W - pr);
    o.push(`<rect x="${x0}" y="${pt}" width="${x1 - x0}" height="${H - pt - pb}" fill="var(--line)" opacity=".45"/>`);
    o.push(`<line x1="${x0}" x2="${x0}" y1="${pt}" y2="${H - pb}" stroke="var(--mute)" stroke-dasharray="3 3"/>`);
    if (!quiet) o.push(`<text x="${(x0 + x1) / 2}" y="${H - pb - 6}" text-anchor="middle" font-size="11" font-weight="600" fill="var(--mute)">${dim - THRU} day${dim - THRU > 1 ? "s" : ""} to come</text>`);
  }
  function xlab(o, x, bw, H){ for (const d of [1,8,15,22,29]) o.push(`<text x="${x(d)+bw/2}" y="${H-6}" text-anchor="middle" font-size="11" fill="var(--mute)">${d}</text>`); }
  function drawA(svg = svgA){
    const CH = svg._ch(); if (!CH) return; const W = svg.clientWidth, H = svg.clientHeight; if (!W) return;
    const pl = W < 520 ? 42 : 54, pr = 8, pt = 10, pb = 22, g = CH.gap;
    const mx = Math.max(...g.map(Math.abs), 1) * 1.15, lo = Math.min(...g) < 0 ? -mx : -mx * .15, hi = Math.max(...g) > 0 ? mx : mx * .15;
    const bw = (W - pl - pr) / 31, x = d => pl + (d-1) * bw, y = v => pt + (hi - v) / (hi - lo) * (H - pt - pb);
    const o = []; future(o, x, bw, W, pr, pt, H, pb, DIM(CUR)); axis(o, lo, hi, y, pl, W, pr);
    o.push(`<line x1="${pl}" x2="${W-pr}" y1="${y(0)}" y2="${y(0)}" stroke="var(--shadow)" stroke-width="1.2"/>`);
    g.forEach((v,i) => { const y0 = y(0), y1 = y(v); o.push(`<rect x="${(x(i+1)+bw*.15).toFixed(1)}" width="${(bw*.7).toFixed(1)}" y="${Math.min(y0,y1).toFixed(1)}" height="${Math.max(1,Math.abs(y1-y0)).toFixed(1)}" rx="2" fill="${v >= 0 ? "var(--great)" : "var(--bad)"}"/>`); });
    xlab(o, x, bw, H);
    const L = g[g.length-1]; o.push(`<text x="${Math.min(x(THRU)+bw+4, W-pr-56)}" y="${y(L)+(L >= 0 ? -6 : 14)}" font-size="12" font-weight="700" fill="var(--ink)">${L >= 0 ? "+" : ""}${kf(L)}</text>`);
    o.push(`<rect class="hov" y="${pt}" height="${H-pt-pb}" width="${bw}" fill="var(--shadow)" opacity="0"/>`);
    svg.innerHTML = o.join(""); svg._g = {pl, bw, N: THRU};
  }
  function drawB(svg = svgB){
    const CH = svg._ch(); if (!CH) return; const W = svg.clientWidth, H = svg.clientHeight; if (!W) return;
    const pl = W < 520 ? 42 : 54, pr = 8, pt = 10, pb = 22;
    const tg = CH.tg || [], all = [...CH.dn, ...CH.dp, ...tg].filter(v => v != null), rest = [...CH.dn.slice(1), ...CH.dp.slice(1), ...tg.slice(1)].filter(v => v != null);
    const d1 = Math.max(CH.dn[0] || 0, CH.dp[0] || 0), rm = Math.max(...rest, 1), clip = d1 > rm * 1.6;
    const hi = (clip ? rm : Math.max(...all, 1)) * 1.12, lo = Math.min(0, ...all);
    const bw = (W - pl - pr) / 31, x = d => pl + (d-1) * bw, y = v => pt + (hi - v) / (hi - lo) * (H - pt - pb), w = bw * .38, cl = v => Math.min(v, hi);
    const o = []; future(o, x, bw, W, pr, pt, H, pb, DIM(CUR), !!CH.tg); axis(o, lo, hi, y, pl, W, pr);
    for (let d = 1; d <= 31; d++) { const p = CH.dp[d-1], n = CH.dn[d-1], fut = d > THRU;
      if (p != null) o.push(`<rect x="${(x(d)+bw*.1).toFixed(1)}" width="${w.toFixed(1)}" y="${Math.min(y(0),y(cl(p))).toFixed(1)}" height="${Math.max(1,Math.abs(y(cl(p))-y(0))).toFixed(1)}" rx="1.5" fill="var(--skye-45)"${fut ? ' fill-opacity=".35" stroke="var(--skye-45)" stroke-dasharray="2 2"' : ""}/>`);
      if (n != null) o.push(`<rect x="${(x(d)+bw*.1+w).toFixed(1)}" width="${w.toFixed(1)}" y="${Math.min(y(0),y(cl(n))).toFixed(1)}" height="${Math.max(1,Math.abs(y(cl(n))-y(0))).toFixed(1)}" rx="1.5" fill="var(--skye)"/>`);
      else if (tg[d-1] != null) o.push(`<rect x="${(x(d)+bw*.1+w).toFixed(1)}" width="${w.toFixed(1)}" y="${y(cl(tg[d-1])).toFixed(1)}" height="${Math.max(1,y(0)-y(cl(tg[d-1]))).toFixed(1)}" rx="1.5" fill="var(--daisy)"/>`); }
    xlab(o, x, bw, H);
    if (clip) o.push(`<text x="${x(2)+4}" y="${y(hi)+12}" font-size="11" fill="var(--mute)">${W < 520 ? "Day 1 cut off: " + kf(CH.dn[0] || 0) : "Day 1 (membership billing): " + kf(CH.dn[0] || 0) + " vs " + kf(CH.dp[0] || 0) + ", bars cut off"}</text>`);
    o.push(`<rect class="hov" y="${pt}" height="${H-pt-pb}" width="${bw}" fill="var(--shadow)" opacity="0"/>`);
    svg.innerHTML = o.join(""); svg._g = {pl, bw, N: 31};
  }
  const RO = new ResizeObserver(es => es.forEach(e => e.target._draw && e.target._draw(e.target)));
  svgA._draw = drawA; svgB._draw = drawB; RO.observe(svgA); RO.observe(svgB);
  function tipHtml(d, CH){
    const hn = d <= THRU, hp = d <= CH.cd, wn = DNS[new Date(YEAR, CUR-1, d).getDay()], wp = DNS[new Date(YEAR, CH.c-1, d).getDay()];
    let h = `<b>Day ${d}</b>`;
    if (hn && hp) { const g = CH.gap[d-1]; h += `<div class="${g >= 0 ? "up" : "down"}" style="font-weight:700">${g >= 0 ? "Ahead" : "Behind"} ${fmt(Math.abs(g))} MTD (${pc(pct(CH.nov[d-1], CH.pri[d-1]))})</div>`; }
    if (hn) h += `<div><i style="background:var(--skye)"></i>${MN[CUR-1]} ${d} (${wn}): ${fmt(CH.dn[d-1])} that day</div><div class="s">${fmt(CH.nov[d-1])} month to date</div>`;
    if (!hn && CH.tg && CH.tg[d-1] != null) h += `<div><i style="background:var(--daisy)"></i>${MN[CUR-1]} ${d} (${wn}): needs ${fmt(CH.tg[d-1])} to hit target</div>`;
    if (hp) h += `<div><i style="background:var(--skye-45)"></i>${MN[CH.c-1]} ${d} (${wp}): ${fmt(CH.dp[d-1])} that day</div><div class="s">${fmt(CH.pri[d-1])} month to date</div>`;
    return h;
  }
  function hover(fig){                                      // tooltip for one chart: fig holds an svg (with _ch) and a .mtd-tip
    const svg = fig.querySelector("svg"), tip = fig.querySelector(".mtd-tip");
    const leave = () => { tip.hidden = true; const h = svg.querySelector(".hov"); if (h) h.setAttribute("opacity", "0"); };
    const move = ev => { const CH = svg._ch(); if (!CH || !svg._g) return; const g = svg._g, r = svg.getBoundingClientRect(); const d = Math.floor((ev.clientX - r.left - g.pl) / g.bw) + 1;
      if (d < 1 || d > g.N || (d > THRU && d > CH.cd)) return leave();
      const h = svg.querySelector(".hov"); h.setAttribute("x", g.pl + (d-1) * g.bw); h.setAttribute("opacity", ".07");
      tip.innerHTML = tipHtml(d, CH); tip.hidden = false;
      const X = g.pl + (d - .5) * g.bw, fw = fig.clientWidth, tw = tip.offsetWidth; let L = X + 14; if (L + tw > fw) L = X - tw - 14; if (L < 0) L = 0;
      tip.style.left = L + "px"; tip.style.top = "2px"; };
    fig.addEventListener("pointermove", move); fig.addEventListener("pointerdown", move); fig.addEventListener("pointerleave", leave);
  }
  hover(document.getElementById("mtd-fa")); hover(document.getElementById("mtd-fb"));
  // ---------- planner: weekday-aware forecast, odds and daily targets ----------
  const pad = n => String(n).padStart(2,"0");
  const mmdd = dt => pad(dt.getMonth()+1) + "-" + pad(dt.getDate());
  const wdIdx = dt => (dt.getDay() + 6) % 7;                 // 0 = Mon … 6 = Sun, as in the data
  const thanks = m => { if (m !== 11) return null; const f = new Date(YEAR, 10, 1); const first = 1 + ((4 - f.getDay() + 7) % 7); return first + 21; };
  function kind(s, dt){                                     // "closed" | "sat" (holiday eve, plays like a Saturday) | "normal"
    const k = mmdd(dt), tg = thanks(dt.getMonth()+1);
    if (HOLI.has(k) || (tg && dt.getMonth() === 10 && dt.getDate() === tg)) return "closed";
    if ((CLOSED_DOW[s] || []).includes(dt.getDay())) return "closed";
    if (tg && dt.getMonth() === 10 && dt.getDate() === tg - 1) return "sat";
    if (k === "12-24" || k === "12-31") return "sat";
    return "normal";
  }
  function wstats(s){                                       // last 6 weeks, per weekday: mean, p25, p75 (billing days and the 1st excluded)
    const end = new Date(YEAR, CUR-1, THRU), by = Array.from({length:7}, () => []);
    DATA_BY_LOC[s].forEach(r => { const dt = new Date(YEAR, +r[0].slice(0,2)-1, +r[0].slice(3,5)), age = (end - dt) / 864e5;
      if (age >= 0 && age < 42 && r[4] !== 1 && +r[0].slice(3,5) !== 1 && (+r[2] || 0) > 0) by[r[1]].push(+r[2]); });
    return by.map(v => { v.sort((a,b) => a-b); if (!v.length) return {m:0, lo:0, hi:0, n:0}; const q = p => v[Math.min(v.length-1, Math.round(p*(v.length-1)))];
      return {m: v.reduce((a,b) => a+b, 0) / v.length, lo: q(.25), hi: q(.75), n: v.length}; });
  }
  function target(s){ if (DEF_T[s]) return {t: DEF_T[s], src: "bonus target"};
    const g = G[s][CUR-1]; const prev = g ? g.net.reduce((a,b) => a+b, 0) : 0; return {t: Math.round(prev * 1.1 / 100) * 100, src: MN[(CUR+10)%12] + " +10%"}; }
  // traded days this month, without membership billing days: the basis for every daily figure
  const traded = (s, m, to) => { const g = G[s][m], o = []; if (g) for (let d = 1; d <= to; d++) if (g.has[d-1] && !g.bat[d-1] && g.net[d-1] > 0) o.push({w: wdIdx(new Date(YEAR, m-1, d)), v: g.net[d-1]}); return o; };
  const PR = {};
  function paceR(s){                                        // this month's days vs the 6-week average of the same weekdays; eases in over the first 7 traded days
    if (PR[s]) return PR[s]; const W = wstats(s), t = traded(s, CUR, THRU), a = t.reduce((x,y) => x + y.v, 0), e = t.reduce((x,y) => x + W[y.w].m, 0);
    return PR[s] = e > 0 ? 1 + (a / e - 1) * Math.min(1, t.length / 7) : 1;
  }
  function model(s){
    const W = wstats(s), R = paceR(s), dim = DIM(CUR), g = G[s][CUR]; let mtd = 0; if (g) for (let d = 0; d < THRU; d++) mtd += g.net[d];
    const days = []; for (let d = THRU + 1; d <= dim; d++) { const dt = new Date(YEAR, CUR-1, d), k = kind(s, dt), w = k === "sat" ? 5 : wdIdx(dt), on = k === "closed" ? 0 : 1;
      days.push({d, dt, k, avg: on * W[w].m, base: on * W[w].m * R, lo: on * W[w].lo * R, hi: on * W[w].hi * R}); }   // avg = plain 6-week average; base = the same at this month's pace
    const T = target(s), sm = days.reduce((a,x) => a + x.base, 0), lo = mtd + days.reduce((a,x) => a + x.lo, 0), hi = mtd + days.reduce((a,x) => a + x.hi, 0), mid = mtd + sm;
    const gap = T.t - mtd, lift = sm ? gap / sm - 1 : (gap > 0 ? Infinity : -1), k = gap > 0 && sm ? gap / sm : 1;
    days.forEach(x => x.tgt = x.k === "closed" ? 0 : Math.round(x.base * Math.max(k, 1) / 10) * 10);
    // the week behind: actual vs that weekday's normal
    const past = []; for (let d = Math.max(1, THRU - 6); d <= THRU; d++) { const dt = new Date(YEAR, CUR-1, d), w = wdIdx(dt), act = g ? g.net[d-1] : 0, k2 = kind(s, dt);
      if (d === 1) continue; past.push({d, dt, act, base: k2 === "closed" ? 0 : W[k2 === "sat" ? 5 : w].m, k: k2}); }
    const status = lo >= T.t ? ["ok","On track"] : mid >= T.t ? ["reach","Likely"] : hi >= T.t ? ["str","Within reach"] : ["risk","At risk"];
    return {s, mtd, T, lo, mid, hi, gap, lift, days, past, status, open: days.filter(x => x.k !== "closed").length};
  }
  // ---------- store tiles ----------
  const netOn = (s, dt) => { const g = G[s][dt.getMonth()+1]; return g && g.has[dt.getDate()-1] ? g.net[dt.getDate()-1] : null; };
  const floorOn = (s, dt) => { const g = G[s][dt.getMonth()+1]; return g && g.has[dt.getDate()-1] ? g.net[dt.getDate()-1] - g.mem[dt.getDate()-1] : null; };   // net without memberships
  const dayVal = (s, dt) => dt.getDate() === 1 ? floorOn(s, dt) : netOn(s, dt);          // the 1st is billing day: show it without memberships
  const pairOn = (s, a, b) => a.getDate() === 1 || b.getDate() === 1 ? [floorOn(s, a), floorOn(s, b)] : [netOn(s, a), netOn(s, b)];   // like for like when either side is the 1st
  const lastDate = s => { const r = DATA_BY_LOC[s][DATA_BY_LOC[s].length-1]; return new Date(YEAR, +r[0].slice(0,2)-1, +r[0].slice(3,5)); };
  const addD = (dt, n) => new Date(dt.getFullYear(), dt.getMonth(), dt.getDate() + n);
  const lab = dt => DNS[dt.getDay()] + " " + (dt.getMonth()+1) + "/" + dt.getDate();
  function expShare(s){                                  // weighted share of the month's revenue normally booked by THRU
    const W = wstats(s), dim = DIM(CUR), prev = G[s][CUR-1];
    const w = d => { if (d === 1) return prev ? prev.net[0] : W[wdIdx(new Date(YEAR, CUR-1, 1))].m;
      const dt = new Date(YEAR, CUR-1, d), k = kind(s, dt); return k === "closed" ? 0 : W[k === "sat" ? 5 : wdIdx(dt)].m; };
    let a = 0, t = 0; for (let d = 1; d <= dim; d++) { const x = w(d); t += x; if (d <= THRU) a += x; } return t ? a / t : THRU / dim;
  }
  function tileData(s){
    const m = model(s), proj = m.mid, diff = proj - m.T.t, cls = diff >= 0 ? "g" : diff >= -0.05 * m.T.t ? "a" : "r";
    const ld = lastDate(s), lv = dayVal(s, ld) ?? 0, [lc0, pv] = pairOn(s, ld, addD(ld, -7));
    const W = wstats(s), flags = [];
    for (let i = 6; i >= 0; i--) { const dt = addD(ld, -i); if (dt.getDate() === 1) continue; const v = netOn(s, dt), k = kind(s, dt), nrm = W[wdIdx(dt)].m;
      const iso = `${dt.getFullYear()}-${String(dt.getMonth()+1).padStart(2,"0")}-${String(dt.getDate()).padStart(2,"0")}`;
      if (k !== "closed" && !(CHECKED[s] || {})[iso] && nrm > 300 && (v == null || v < nrm * 0.4)) flags.push(`${lab(dt)} shows ${fmt(v || 0)} (6-wk avg ${fmt(nrm)}): store closed, or sales missing from the export?`); }
    const cmp = CMPS.slice(0,2).map(mm => { const a = sum([s], CUR, THRU), b = has(s, mm) ? sum([s], mm, THRU) : 0; return b ? `vs ${MN[mm-1]} ${pct(a,b) > 0 ? "+" : ""}${pct(a,b)}%` : null; }).filter(Boolean);
    const fl = floorDay(s, CUR, THRU), fp = has(s, CUR-1) ? floorDay(s, CUR-1, DIM(CUR-1)) : null;
    return {m, proj, diff, cls, ld, lv, lc0, pv, flags, cmp, share: expShare(s), fl, fp};
  }
  function floorDay(s, mm, to){                          // avg net per traded day, leaving out the 1st (membership billing)
    const g = G[s][mm]; if (!g) return null; let t = 0, n = 0;
    for (let d = 2; d <= to; d++) if (g.has[d-1] && g.net[d-1] > 0) { t += g.net[d-1]; n++; }
    return n ? t / n : null;
  }
  const kd = v => (v >= 0 ? "+" : "−") + "$" + (Math.abs(v)/1000).toFixed(1) + "k";
  const TC = CMPS[0];                                      // tile charts compare with last month
  let TF = {}; try { TF = JSON.parse(localStorage.getItem("dow.tf") || "{}"); } catch (e) {}
  let OPEN = {}; try { OPEN = JSON.parse(localStorage.getItem("dow.tiles") || "{}"); } catch (e) {}
  const TXT = {};
  function weekRows(s, ld){
    const rows = []; for (let i = 6; i >= 0; i--) { const dt = addD(ld, -i), first = dt.getDate() === 1;
      const back = [1,2,3].map(w => { const d = addD(dt, -7*w); return {w, d, v: first ? floorOn(s, d) : dayVal(s, d), nm: first || d.getDate() === 1, lm: d.getMonth() !== dt.getMonth()}; });
      const [cc, p] = pairOn(s, dt, back[0].d);
      rows.push({dt, first, c: dayVal(s, dt), cc, back, p}); }
    const MIN_REV = 600;  // red minimum-revenue line in every store tile
    const mx0 = Math.max(1000, ...rows.flatMap(r => [r.c || 0, ...r.back.map(x => x.v || 0)])), mx = Math.ceil(mx0 * 1.08 / 500) * 500, P = v => Math.max(0, Math.min(100, v / mx * 100));
    const nt = v => v ? " (without memberships)" : "";
    // data-wk = the row's place in `rows`: the tile tooltip reads the day's figures from there (no title on a bar, or two tooltips would show)
    const html = rows.map((r, i) => { const ch = r.cc != null && r.p > 0 ? Math.round((r.cc / r.p - 1) * 100) : null;
      const seen = r.back.filter(x => x.v != null), bk = seen.map(x => x.lm
        ? `<b class="lm" style="width:${P(x.v)}%"><span>${MN[x.d.getMonth()]} ${x.d.getDate()}</span></b>`
        : `<b class="w${x.w}" style="width:${P(x.v)}%"></b>`).join("");
      const say = [`${lab(r.dt)}: ${r.c == null ? "no figure" : fmt(r.c)}${nt(r.first)}`, ...seen.map(x => `${lab(x.d)}: ${fmt(x.v)}${nt(x.nm)}`)].join("; ");
      return `<div class="dl" data-wk="${i}">${DNS[r.dt.getDay()]} <span class="md">${r.dt.getMonth()+1}/</span>${r.dt.getDate()}${r.first ? "*" : ""}</div><div class="bars" data-wk="${i}" role="img" aria-label="${say}"><u class="l" style="left:${P(MIN_REV)}%"></u><u class="h" style="left:${P(1000)}%"></u><b class="c" style="width:${P(r.c || 0)}%"></b>${bk}</div>
        <div class="vv" data-wk="${i}">${r.c == null ? "—" : fmt(r.c)}${ch == null ? "" : `<em class="${ch >= 0 ? "up" : "down"}">${ch > 0 ? "+" : ""}${ch}%</em>`}</div>`; }).join("");
    const ax = [0, MIN_REV, 1000, mx].filter((v,i,a) => a.indexOf(v) === i).map(v => `<span class="${v === MIN_REV ? "l" : v === 1000 ? "h" : ""}" style="left:${P(v)}%">${fmt(v)}</span>`).join("");
    const both = rows.filter(r => r.cc != null && r.p != null), sc = both.reduce((a,r) => a + r.cc, 0), sp = both.reduce((a,r) => a + r.p, 0);
    return {rows, html, ax, sc, sp, first: rows.find(r => r.first)};
  }
  // ---------- overview table: month to date | month end | daily ----------
  const OPENED = {"Cooper City": 12};                        // month a new store opened: months before it are shown as "new"
  const OVG = [["Broward+", ["Plantation","Cooper City","PBG East","PBG Northlake"]], ["Palm Beach County", ["Wellington","Lake Worth","West Palm Beach","Boynton Beach","Boca Raton"]], ["Total system", STORES]]
    .map(([n,l]) => [n, l.filter(s => STORES.includes(s))]).filter(g => g[1].length > 1);
  const ov = {c: CMPS[0], k: "mtd", d: -1};
  const sgn = v => Math.round(v) === 0 ? "$0" : (v > 0 ? "+" : "−") + fmt(Math.abs(v));
  function ovRow(s, c){
    const m = model(s), t = traded(s, CUR, THRU), act = t.reduce((a,x) => a + x.v, 0), isNew = OPENED[s] > c || !has(s, c);
    const by = Array.from({length:7}, () => []); if (!isNew) traded(s, c, DIM(c)).forEach(x => by[x.w].push(x.v));
    const mean = w => by[w].reduce((a,b) => a + b, 0) / by[w].length, like = t.filter(x => by[x.w].length);
    const net = (mm) => G[s][mm] ? G[s][mm].net.slice(0, Math.min(THRU, DIM(mm))).reduce((a,b) => a + b, 0) : 0;
    const short = m.T.t - m.mid;
    const pv = {}, nw = {}; CMPS.forEach(mm => { pv[mm] = net(mm); nw[mm] = OPENED[s] > mm || !has(s, mm); });
    return {s, mtd: m.mtd, proj: m.mid, prev: net(c), pv, nw, isNew, pace: t.length ? act / t.length : 0, dv: isNew || !like.length ? null : like.reduce((a,x) => a + x.v - mean(x.w), 0) / like.length,
      short, open: m.open, inc: m.open ? short / m.open : short, cls: short <= 0 ? "g" : short <= .05 * m.T.t ? "a" : "r", T: m.T.t};
  }
  function overview(){
    const c = ov.c, R = STORES.map(s => ovRow(s, c)), val = (k => ({s: r => r.s, mtd: r => r.mtd, proj: r => r.proj, pt: r => r.proj / r.T, pace: r => r.pace, dv: r => r.dv == null ? -Infinity : r.dv, inc: r => r.inc}[k] || (r => { const mm = +k.slice(2); return r.nw[mm] || !r.pv[mm] ? -Infinity : r.mtd / r.pv[mm]; })))(ov.k);
    R.sort((a,b) => { const x = val(a), y = val(b); return (x < y ? -1 : x > y ? 1 : 0) * ov.d; });
    const grp = OVG.map(([n,l]) => { const g = R.filter(r => l.includes(r.s)), S = f => g.reduce((a,r) => a + (f(r) || 0), 0), short = S(r => r.short), open = Math.max(...g.map(r => r.open)), T = S(r => r.T);
      const pv = {}, nw = {}; CMPS.forEach(mm => { pv[mm] = S(r => r.pv[mm]); nw[mm] = g.every(r => r.nw[mm]); });
      return {s: n, grp: true, mtd: S(r => r.mtd), proj: S(r => r.proj), T, prev: S(r => r.prev), pv, nw, pace: S(r => r.pace), dv: g.some(r => r.dv != null) ? S(r => r.dv) : null, short, inc: open ? short / open : short, open, cls: short <= 0 ? "g" : short <= .05 * T ? "a" : "r"}; });
    const cm = MN[c-1], mo = MN[CUR-1];
    const need = r => !r.open ? (r.short > 0 ? "missed by " + fmt(r.short) : "target hit") : r.inc < 1 ? "on pace" : "+" + fmt(r.inc);
    const row = r => `<tr${r.grp ? ' class="grp"' : ` data-s="${r.s}" tabindex="0"`}><th scope="row">${r.s}</th><td>${fmt(r.mtd)}</td>
      ${CMPS.map(mm => `<td class="vs" title="${r.nw[mm] ? (OPENED[r.s] ? "Opened in " + MN[OPENED[r.s]-1] : "No data") : `${MN[mm-1]} 1–${Math.min(THRU, DIM(mm))}: ${fmt(r.pv[mm])}`}">${r.nw[mm] || !r.pv[mm] ? '<span class="nw">new</span>' : (p => (p > 0 ? "+" : p < 0 ? "−" : "") + Math.abs(p) + "%")(pct(r.mtd, r.pv[mm])) + ` <span class="usd">(${fmt(Math.abs(r.mtd - r.pv[mm]))})</span>`}</td>`).join("")}
      <td class="me ${r.cls}" title="Target ${fmt(r.T)}: ${r.short <= 0 ? fmt(-r.short) + " over" : fmt(r.short) + " short"}"><b>${fmt(r.proj)}</b></td><td class="mp">${Math.floor(r.proj / r.T * 100)}%</td>
      <td class="dy">${fmt(r.pace)}</td><td class="dy">${r.dv == null ? '<span class="nw">new</span>' : sgn(r.dv)}</td><td class="dy need ${r.cls}">${need(r)}</td></tr>`;
    const H = (k, l, t, x) => `<th scope="col" class="${x || ""}${ov.k === k ? " on" : ""}"${ov.k === k ? ` aria-sort="${ov.d < 0 ? "descending" : "ascending"}"` : ""}><button type="button" data-k="${k}" title="${t}">${l}</button></th>`;
    document.getElementById("mtd-ov").innerHTML = `
      <table><thead><tr class="g"><td></td><th colspan="${1 + CMPS.length}" scope="colgroup">Month to date</th><th colspan="2" scope="colgroup" class="me">Month end</th><th colspan="3" scope="colgroup" class="dy">Daily</th></tr>
      <tr>${H("s", "Store", "Sort by name")}${H("mtd", `${mo} 1–${THRU}`, "Net revenue so far")}${CMPS.map(mm => H("vs" + mm, "vs " + MN[mm-1], `Same dates in ${MN[mm-1]}, in % and dollars`)).join("")}${H("proj", "Projected", `Net revenue so far plus each day left in ${mo}: the last 6 weeks' average for that weekday at this month's pace. Closed days count as zero.`, "me")}${H("pt", "% of target", "Projected month end as a share of the store's target", "mp")}${H("pace", "MTD pace", "Average per open day this month, without membership billing days", "dy")}${H("dv", "vs " + cm, `This month's days against the average of the same weekdays in ${cm}, without membership billing days`, "dy")}${H("inc", "Increase needed", `Extra per open day, on top of ${mo}'s pace on the same weekdays, to reach the target`, "dy")}</tr></thead>
      <tbody>${R.map(row).join("")}${grp.map(row).join("")}</tbody></table>`;
  }
  (function(){ const el = document.getElementById("mtd-ov");
    const go = s => { const t = document.querySelector(`#mtd-tiles .tile[data-s="${s}"]`); if (!t) return; const tl = document.getElementById("mtd-tlt"); if (tl && tl.getAttribute("aria-expanded") !== "true") tl.click(); if (!t.classList.contains("open")) t.querySelector(".th").click(); t.scrollIntoView({behavior: "smooth", block: "start"}); };
    el.addEventListener("click", e => { const k = e.target.closest("[data-k]"), r = e.target.closest("tr[data-s]");
      if (k) { const n = k.dataset.k; ov.d = ov.k === n ? -ov.d : n === "s" ? 1 : -1; ov.k = n; overview(); el.querySelector(`[data-k="${n}"]`).focus(); }
      else if (r) go(r.dataset.s); });
    el.addEventListener("keydown", e => { if (e.key === "Enter" && e.target.matches("tr[data-s]")) go(e.target.dataset.s); });
  })();
  // ---------- tile tooltip (Bryan, 12/30): hover a tile's heading or pace bar for the bar's points; hover a day in
  // "This week vs earlier weeks" for each week's figure. The two charts in a tile keep their own tooltip (hover()). ----------
  const TD = {};                                             // per store, kept by tiles(): {t: its tile figures, wk: its week rows}
  const mday = dt => MN[dt.getMonth()] + " " + dt.getDate();
  function paceTip(t){
    const m = t.m, T = m.T.t, n = m.open, days = n + " open day" + (n > 1 ? "s" : "") + " left", of = v => T > 0 ? v + "%" : "";
    const row = (k, l, v, p) => `<span><i${k ? ` class="${k}"` : ""}></i>${l}</span><span class="n">${fmt(v)}</span><span class="p s">${p}</span>`;
    const left = !n ? "No open days left · " + (m.gap > 0 ? fmt(m.gap) + " short of target" : m.gap < 0 ? fmt(-m.gap) + " over target" : "on target")
      : m.gap <= 0 ? "Target reached · " + days : `${days}: ${fmt(m.gap / n)} a day needed, ${fmt((m.mid - m.mtd) / n)} at pace`;
    return `<b>${MN[CUR-1]} ${THRU > 1 ? "1–" + THRU : 1}</b><div class="tg">${row("f " + t.cls, "So far", m.mtd, of(Math.round(m.mtd / T * 100)))}${row("tk", "Should be at", t.share * T, of(Math.round(t.share * 100)))}${row("", "Projected month end", t.proj, of(Math.floor(t.proj / T * 100)))}${row("", "Target", T, "")}</div><div class="s">${left}</div>`;
  }
  function weekTip(r){
    const note = r.first || r.back.some(x => x.nm);          // a 1st of the month is shown without memberships: say so beside it
    const row = (k, l, v, nm) => `<span><i ${k}></i>${l}</span><span class="n">${v == null ? "—" : fmt(v)}</span>${note ? `<span class="p s">${nm ? "excl. memberships" : ""}</span>` : ""}`;
    return `<b>${DNS[r.dt.getDay()]} ${mday(r.dt)}</b><div class="tg${note ? "" : " c2"}">${row('style="background:var(--skye)"', "This week", r.c, r.first)}${r.back.map(x => row(`class="${x.lm ? "lm" : "w" + x.w}"`, mday(x.d), x.v, x.nm)).join("")}</div>`;
  }
  (function(){ const box = document.getElementById("mtd-tiles"), tip = document.getElementById("mtd-tt"); if (!box || !tip) return;
    let quiet = null, lit = null;                            // quiet = the tile whose heading was just clicked (no tip until the pointer leaves the heading); lit = the day row in view
    const dim = () => { if (lit) { lit.classList.remove("on"); lit = null; } };
    const hide = () => { tip.hidden = true; dim(); };
    const show = (h, x, a, above) => { tip.innerHTML = h; tip.hidden = false;
      const tw = tip.offsetWidth, th = tip.offsetHeight, vw = document.documentElement.clientWidth, vh = document.documentElement.clientHeight;
      let L = x + 14; if (L + tw > vw - 8) L = x - tw - 14;
      let Y = above ? a.top - th - 8 : a.bottom + 10; if (above ? Y < 8 : Y + th > vh - 8) Y = above ? a.bottom + 8 : a.top - th - 10;
      tip.style.left = Math.max(8, L) + "px"; tip.style.top = Math.max(8, Y) + "px"; };
    const move = ev => {
      const tile = ev.target.closest(".tile"), d = tile && TD[tile.dataset.s]; if (!d) return hide();
      const cell = ev.target.closest("[data-wk]");
      if (cell) { const bars = cell.parentNode.querySelector(`.bars[data-wk="${cell.dataset.wk}"]`);
        if (lit !== bars) { dim(); lit = bars; bars.classList.add("on"); }
        quiet = null; return show(weekTip(d.wk[+cell.dataset.wk]), ev.clientX, bars.getBoundingClientRect(), true); }
      if (lit && ev.target.classList.contains("tw")) return;  // between two day rows: keep the day in view, so the tip does not blink on the way down
      dim();
      const pb = tile.querySelector(".pb").getBoundingClientRect(), touch = ev.pointerType === "touch";   // a tap on the heading opens the tile, so on touch only the bar shows the tip
      if (ev.clientY > pb.bottom + 5 || (touch && (ev.clientY < pb.top - 8 || ev.target.closest(".th")))) { quiet = null; return hide(); }
      if (quiet === tile) return hide();
      quiet = null; show(paceTip(d.t), ev.clientX, pb, false); };
    box.addEventListener("pointermove", move); box.addEventListener("pointerdown", move);
    box.addEventListener("pointerleave", ev => { if (ev.pointerType !== "touch") { quiet = null; hide(); } });
    box.addEventListener("click", e => { const th = e.target.closest(".th"); if (th) { quiet = e.detail ? th.closest(".tile") : null; hide(); } });   // e.detail is 0 for a keyboard or scripted click: the pointer is not on the heading then
    document.addEventListener("pointerdown", e => { if (!box.contains(e.target)) hide(); });
    addEventListener("scroll", hide, {passive: true, capture: true});
  })();
  function tiles(){
    overview();
    const T = STORES.map(s => ({s, ...tileData(s)})).sort((a,b) => a.diff - b.diff);
    const on = T.filter(t => t.cls === "g").length, sysProj = T.reduce((a,t) => a + t.proj, 0), sysT = T.reduce((a,t) => a + t.m.T.t, 0);
    document.getElementById("mtd-head").textContent = `${on} of ${T.length} stores on pace to hit target`;
    const n = STORES.reduce((x,s) => x + G[s][CUR].net.slice(0, THRU).reduce((y,z) => y + z, 0), 0);
    document.getElementById("mtd-sub").innerHTML = `System ${fmt(n)} so far · projected <b>${fmt(sysProj)}</b> vs ${fmt(sysT)} target${STALE.length ? ` · not included until its ${MN[newestM-1]} data is in: ${STALE.map(x => { const d = lastDate(x); return x + " (data stops " + (d.getMonth()+1) + "/" + d.getDate() + ")"; }).join(", ")}` : ""}`;
    // what the closed rows say. By store: the stores projected short of target, worst first, with projected month end as a share of target
    const off = T.filter(t => t.cls !== "g");
    rowVal("mtd-ovv", off.length ? `<i>Off pace</i> ` + off.slice(0, 5).map(t => `${t.s} <span class="${t.cls === "r" ? "down" : "amb"}">${Math.floor(t.proj / t.m.T.t * 100)}%</span>`).join(" · ") + (off.length > 5 ? ` · +${off.length - 5}` : "") : "Every store on pace", "Stores projected to finish the month under target, furthest first. The % is the projected month end as a share of the target.");
    // Pace and daily targets: the latest day across the stores that traded, against the same stores a week earlier, and the open days left
    (function(){ const d0 = new Date(YEAR, CUR-1, THRU), d7 = addD(d0, -7); let lv = 0, sc = 0, sp = 0, late = 0, any = false;
      STORES.forEach(s => { const v = dayVal(s, d0); if (v == null) { if (netOn(s, d7) != null) late++; return; } any = true; lv += v; const [c, p] = pairOn(s, d0, d7); if (c != null && p != null) { sc += c; sp += p; } });
      const left = Math.max(0, ...T.map(t => t.m.open)), ch = sp > 0 ? Math.round((sc / sp - 1) * 100) : null;
      rowVal("mtd-tlv", !any ? "" : `<i>${DNS[d0.getDay()]} ${MN[CUR-1]} ${THRU}</i> ${fmt(lv)}${THRU === 1 ? " <i>excl. memberships</i>" : ""}${ch == null ? "" : ` · ${pm(ch)} <i>vs ${MN[d7.getMonth()]} ${d7.getDate()}</i>`}${late ? ` · <i>${late} store${late > 1 ? "s" : ""} not in yet</i>` : ""}${left ? ` · ${left} day${left > 1 ? "s" : ""} <i>left</i>` : ""}`, "The latest day at every store that traded, against the same stores a week earlier, and the open days left this month."); })();
    document.getElementById("mtd-tiles").innerHTML = T.map((t, i) => {
      const m = t.m, wk = weekRows(t.s, t.ld), fill = Math.min(100, m.mtd / m.T.t * 100), lc = t.pv > 0 && t.lc0 != null ? Math.round((t.lc0 / t.pv - 1) * 100) : null;
      TD[t.s] = {t, wk: wk.rows};
      const S = d => lab(d.dt);
      const big = Math.max(...m.days.map(x => x.tgt), 0);
      let run = m.mtd; m.days.forEach(x => { if (x.k !== "closed") run += x.tgt; x.cum = run; });
      const days = m.days.map(x => x.k === "closed" ? `<div class="mtd-day closed"><div class="w">${S(x)}</div><div class="v">closed</div><div class="x">${x.d === thanks(CUR) && CUR === 11 ? "Thanksgiving" : ""}</div></div>`
        : `<div class="mtd-day${x.tgt === big ? " big" : ""}"><div class="w">${S(x)}${x.k === "sat" ? " ★" : ""}</div><div class="v">${fmt(x.tgt)}</div><div class="x">${x.k === "sat" ? "holiday eve" : "6-wk avg " + fmt(x.avg)}</div><div class="cu">→ ${"$" + (x.cum / 1000).toFixed(1)}k total</div></div>`).join("");
      TXT[t.s] = `*${t.s} · ${MN[CUR-1]} targets*\nSo far: ${fmt(m.mtd)} · Target: ${fmt(m.T.t)}${m.gap > 0 ? ` · ${fmt(m.gap)} to go` : " ✅"}\n` + m.days.filter(x => x.k !== "closed").map(x => `${S(x)}: ${fmt(x.tgt)}${x.k === "sat" ? " (holiday eve)" : ""} → ${fmt(x.cum)} total`).join("\n");
      return `<div class="tile${OPEN[t.s] ? " open" : ""}" data-s="${t.s}">
        <button type="button" class="th" aria-expanded="${!!OPEN[t.s]}"><span class="tn">${t.s}<i>▾</i></span><span class="ld">${DNS[t.ld.getDay()]} <b>${fmt(t.lv)}</b>${t.ld.getDate() === 1 ? " excl. memberships" : ""}${lc == null ? "" : ` ${pc(lc)} vs ${(addD(t.ld, -7).getMonth()+1) + "/" + addD(t.ld, -7).getDate()}`}${t.flags.length ? ` · <span class="flag">check data</span>` : ""}</span><span class="gap ${t.cls}">${kd(t.diff)} at pace</span></button>
        <div class="pb" role="img" aria-label="So far ${fmt(m.mtd)} of the ${fmt(m.T.t)} target. Should be at ${fmt(t.share * m.T.t)} by ${MN[CUR-1]} ${THRU}. Projected month end ${fmt(t.proj)}."><span class="f ${t.cls}" style="width:${fill}%"></span><span class="k" style="left:${Math.min(100, t.share*100)}%"></span></div>
        <div class="ft"><span>${fmt(m.mtd)} of ${fmt(m.T.t)} (${Math.round(m.mtd / m.T.t * 100)}%) · <span title="Day ${THRU} of ${DIM(CUR)}">month ${Math.round(THRU / DIM(CUR) * 100)}% done</span>${t.fl && t.fl > 200 ? ` · <span class="fl" title="Average per traded day, leaving out the 1st's billing${t.fp ? `; ${MN[CUR-2]} was ${fmt(t.fp)}` : ""}">Floor <b>${fmt(t.fl)}/day</b>${t.fp ? ` ${pc(pct(t.fl, t.fp))}` : ""}</span>` : ""}</span><span>${t.cmp.join(" · ")}</span></div>
        ${RAMP[t.s] ? `<div class="ramp" title="Members = paid membership charges in the 30 days through ${RAMP[t.s].thru}">Corp goal: <b>${RAMP[t.s].members} members</b> by ${RAMP[t.s].membersBy} (about ${RAMP[t.s].now} now) · <b>$${RAMP[t.s].rev/1000}k month</b> by ${RAMP[t.s].revBy}</div>` : ""}
        <div class="body">
          ${(o => `<p class="tf" role="button" tabindex="0" data-tf="w${t.s}" aria-controls="tcw${i}" aria-expanded="${o}">This week vs earlier weeks</p>
          <div class="tcf${o ? "" : " closed"}" id="tcw${i}">`)(TF["w" + t.s] !== false)}
          <div class="tw-leg"><span><i style="background:var(--skye)"></i>This week</span><span><i class="w1"></i>1 wk ago</span><span><i class="w2"></i>2 wks ago</span><span><i class="w3"></i>3 wks ago</span><span><i class="lm"></i>Last month</span></div>
          <div class="tw">${wk.html}<span></span><div class="tw-ax">${wk.ax}</div><span></span></div>
          ${wk.first ? `<p class="sum">* ${lab(wk.first.dt)} is membership billing day: memberships are taken out of it and of the days it is compared with.</p>` : ""}
          <p class="sum">Matching days ${fmt(wk.sc)} vs ${fmt(wk.sp)} the week before ${wk.sp ? pc(pct(wk.sc, wk.sp)) : ""}</p>
          </div>
          ${t.flags.map(f => `<p class="warn">⚠ ${f}</p>`).join("")}
          ${[["a", `Ahead or behind ${MN[TC-1]}, month to date`, `<span><i style="background:var(--great)"></i>Ahead</span><span><i style="background:var(--bad)"></i>Behind</span><span><i class="fut"></i>Days to come</span>`],
             ["b", `Each day, ${MN[CUR-1]} vs ${MN[TC-1]}`, `<span><i style="background:var(--skye)"></i>${MN[CUR-1]}</span><span><i style="background:var(--skye-45)"></i>${MN[TC-1]}</span><span><i style="background:var(--daisy)"></i>Needed to hit target</span><span><i class="fut"></i>Days to come</span>`]].map(([k, l, lg]) => {
            const open = TF[k + t.s] !== false, id = "tc" + k + i;
            return `<p class="tf" role="button" tabindex="0" data-tf="${k + t.s}" aria-controls="${id}" aria-expanded="${open}">${l}</p>
          <div class="tcf${open ? "" : " closed"}" id="${id}"><div class="mtd-leg">${lg}</div><div class="mtd-fig" data-fig="${k}" data-s="${t.s}"><svg role="img" aria-label="${l}, ${t.s}"></svg><div class="mtd-tip" hidden></div></div></div>`; }).join("")}
        </div></div>`; }).join("");
    document.querySelectorAll("#mtd-tiles .mtd-fig").forEach(fig => { const svg = fig.querySelector("svg"), ch = chOf([fig.dataset.s], TC), m = T.find(x => x.s === fig.dataset.s).m;
      if (fig.dataset.fig === "b") { ch.tg = Array(31).fill(null); m.days.forEach(x => { if (x.k !== "closed" && x.tgt > 0) ch.tg[x.d-1] = x.tgt; }); }
      svg._ch = () => ch; svg._draw = fig.dataset.fig === "a" ? drawA : drawB; hover(fig); RO.observe(svg); });
  }
  function liftTxt(m){ if (m.gap <= 0) return "target already reached"; const d = m.T.t - m.mid; return d <= 0 || !m.open ? `on pace to clear it by ${fmt(-d)}` : `needs <b>+${fmt(d / m.open)}/day</b> over ${MN[CUR-1]}'s pace`; }
  document.getElementById("mtd-tiles").addEventListener("keydown", e => { if ((e.key === "Enter" || e.key === " ") && e.target.matches(".tf")) { e.preventDefault(); e.target.click(); } });
  document.getElementById("mtd-tiles").addEventListener("click", async e => {
    const tf = e.target.closest(".tf"); if (tf) { const k = tf.dataset.tf, b = document.getElementById(tf.getAttribute("aria-controls")), open = tf.getAttribute("aria-expanded") !== "true";
      tf.setAttribute("aria-expanded", open); b.classList.toggle("closed", !open); TF[k] = open; try { localStorage.setItem("dow.tf", JSON.stringify(TF)); } catch (er) {} return; }
    const th = e.target.closest(".th"); if (th) { const t = th.closest(".tile"), s = t.dataset.s; OPEN[s] = !OPEN[s]; t.classList.toggle("open", OPEN[s]); th.setAttribute("aria-expanded", OPEN[s]); try { localStorage.setItem("dow.tiles", JSON.stringify(OPEN)); } catch (er) {} return; }
    const cp = e.target.closest("[data-copy]"); if (cp) { const s = cp.dataset.copy, out = document.querySelector(`[data-out="${s}"]`), pre = document.querySelector(`[data-pre="${s}"]`);
      try { await navigator.clipboard.writeText(TXT[s]); out.textContent = "Copied. Review it before you send it."; pre.hidden = true; }
      catch (er) { pre.textContent = TXT[s]; pre.hidden = false; out.textContent = "Copy didn't work here; select the text below."; } return; }
  });
  function render(){
    seg("mtd-meas", Object.entries(MEAS), "m"); seg("mtd-cmp", CMPS.map(m => [m, MN[m-1]]), "c");
    seg("mtd-sel", [["Total system","Total system"], ...STORES.map(x => [x, x])], "sel");
    const n = sum(STORES, CUR, THRU);
    document.getElementById("mtd-eyebrow").textContent = `Month to date · ${MN[CUR-1]} 1–${THRU}, ${YEAR} · all scenters`;
    document.getElementById("mtd-kpis").innerHTML = [[CUR, n, MN[CUR-1] + " 1–" + THRU, "this month"], ...CMPS.map(m => { const v = sum(STORES, m, THRU); return [m, v, MN[m-1] + " 1–" + THRU, pc(pct(n, v)) + " vs " + MN[m-1]]; })]
      .map(([m,v,l,d]) => `<div class="mtd-kpi"><span>${l}</span><b>${fmt(v)}${m === CUR ? "" : `<em>${d}</em>`}</b></div>`).join("");
    rowVal("mtd-ftv", (st.m === "total" ? "" : `<i>${MEAS[st.m]}</i> `) + CMPS.map(m => { const v = sum(STORES, m, THRU); return v ? `${pm(pct(n, v))} <i>vs ${MN[m-1]}</i>` : ""; }).filter(Boolean).join(" · "), "All stores, month to date, against the same dates in earlier months.");
    document.getElementById("mtd-ta").textContent = `${st.sel} · ahead or behind ${MN[st.c-1]}, month to date`;
    document.getElementById("mtd-tb").textContent = `${st.sel} · each day, ${MN[CUR-1]} vs ${MN[st.c-1]}`;
    document.getElementById("mtd-lcur").textContent = MN[CUR-1]; document.getElementById("mtd-lcmp").textContent = MN[st.c-1];
    prep(); drawA(); drawB();
  }
  // data freshness in the top bar: a clear "Data through" badge and a refresh button
  (function(){ const bar = document.querySelector(".bar"), cr = bar && bar.querySelector(".crumb"); if (!cr) return;
    const d = new Date(YEAR, CUR-1, THRU), now = new Date(), age = Math.floor((new Date(now.getFullYear(), now.getMonth(), now.getDate()) - d) / 864e5);
    cr.innerHTML = `Daily Revenue Tracker`;
    let f = bar.querySelector(".fresh"); if (!f) { f = document.createElement("div"); f.className = "fresh"; cr.after(f); }
    f.innerHTML = `<span class="asof${age > 1 ? " old" : ""}" title="Latest day in the MyTime exports"><small>Data through</small>${DNS[d.getDay()]} ${MN[CUR-1]} ${THRU}${age > 1 ? ` · ${age} days old` : ""}</span>`
      + `<button type="button" class="rf" aria-label="Refresh the page"><svg width="11" height="11" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M13.5 8a5.5 5.5 0 1 1-1.6-3.9"/><path d="M14 2v3.5h-3.5"/></svg>Refresh</button>`;
    f.querySelector(".rf").addEventListener("click", e => { e.currentTarget.classList.add("spin"); const u = new URL(location.href); u.searchParams.set("r", Date.now()); try { location.replace(u.href); } catch (_) { location.reload(); } }); })();
  tiles();
  render();
  // outreach person colours: softer palette in dark mode, original in light
  if (typeof OCOLORS !== "undefined") {
    const LIGHTC = OCOLORS.slice(), DARKC = ["#5BB0E3","#C2C0B6","#E6D466","#7FB685","#8FA8D8","#9CCDEB","#B58BC4","#C9787F"];
    const sync = () => { const d = document.body.classList.contains("dark"); OCOLORS.splice(0, OCOLORS.length, ...(d ? DARKC : LIGHTC)); if (typeof renderOutreach === "function") renderOutreach(); };
    document.getElementById("themeswitch").addEventListener("click", sync); sync();
  }
})();
/* ---- app icon (Bryan, 12/30: "want to improve the icon", of the Revenue artifact installed as a Mac app) ----
   Only inside that app's own window does Claude hand the page claude.use("desktop"); there the page draws its Dock icon and passes it on.
   On the website and everywhere else this does nothing. Claude uses the drawing as it is, so the tile, its margin and its round corners
   are part of it (margin 50 and radius 93 on a 512 canvas, the same as Claude's stock tile).
   The design is Bryan's pick from two sheets of options (12/30: "like dots", then "as shown but white not blue"). */
(function(){
  const icon = () => { const c = document.createElement("canvas"); c.width = c.height = 512; const g = c.getContext("2d");
    const box = (x, y, w, h, r) => { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); };
    const grad = (y0, y1, a, b) => { const q = g.createLinearGradient(0, y0, 0, y1); q.addColorStop(0, a); q.addColorStop(1, b); return q; };
    box(50, 50, 412, 412, 93); g.fillStyle = grad(50, 462, "#3B3B3E", "#1D1D1F"); g.fill();                     // charcoal tile
    g.save(); g.clip(); box(51.5, 51.5, 409, 409, 91.5); g.lineWidth = 3; g.strokeStyle = grad(50, 300, "rgba(255,255,255,.16)", "rgba(255,255,255,0)"); g.stroke(); g.restore();   // a hairline of light along its top edge
    const dot = (x, y, r, f, a) => { g.globalAlpha = a; g.beginPath(); g.arc(x, y, r, 0, 2 * Math.PI); g.fillStyle = f; g.fill(); g.globalAlpha = 1; };
    [[123, 366, 16, .5], [187, 322, 24, .72], [267, 262, 34, 1]].forEach(([x, y, r, a]) => dot(x, y, r, "#F5F4EF", a));   // a trail of white dots that grows as it climbs
    dot(357, 180, 48, grad(132, 228, "#FFEC66", "#FFD233"), 1);                                                          // and ends on a Daisy dot
    return c.toDataURL("image/png"); };
  const go = () => { const c = window.claude; if (!c || !c.use) return false;
    c.use("desktop").then(d => { if (d && d.app && d.app.dock && d.app.dock.setIcon) return d.app.dock.setIcon(icon()); }).catch(() => {}); return true; };
  const quiet = f => { try { return f(); } catch (_) { return true; } };
  if (!quiet(go)) addEventListener("load", () => quiet(go), {once: true});   // Claude's bridge is there at once; one more try once the page has loaded, in case it is late
})();
</script>
'''

import json as _json, os as _os
_ck = _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), "data", "checked_days.json")
_ckd = {k: v for k, v in _json.load(open(_ck)).items() if not k.startswith("_")} if _os.path.exists(_ck) else {}
JS = JS.replace("__CHECKED__", _json.dumps(_ckd))

# Corporate ramp goals for a new store (told to Bryan 12/16/2026): 400 members at 6 months, a $40k month at 1 year.
import csv as _csv, datetime as _dt
RAMP_GOALS = {"Cooper City": {"members": 400, "membersBy": "Jun 2027", "rev": 40000, "revBy": "Dec 2027"}}
_rows = list(_csv.DictReader(open(_os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), "data", "mytime.csv"), encoding="utf-8-sig")))
for _s, _g in RAMP_GOALS.items():
    _m = [(_dt.datetime.strptime(r["Date"][:10], "%m/%d/%Y"), float(r["Memberships"] or 0) + float(r["Membership Discounts"] or 0))
          for r in _rows if r["Location"].startswith(_s)]
    _last = max(d for d, v in _m)
    _g["now"] = sum(1 for d, v in _m if v > 0 and (_last - d).days < 30)   # comped charges net to 0 and are left out
    _g["thru"] = f"{_last.month}/{_last.day}"
JS = JS.replace("__RAMP__", _json.dumps(RAMP_GOALS))

p = sys.argv[1]
s = open(p).read()
# remove any earlier copy, so the script can be re-run
s = re.sub(r'\n/\* ---- month to date \(MTD\) ---- \*/.*?(?=\n</style>)', '', s, count=1, flags=re.S)
s = re.sub(r'\n*<section class="mtd" id="mtd">.*?</section>\n', '\n', s, count=1, flags=re.S)
s = re.sub(r'\n+<script>\n/\* ---- month to date section.*?</script>\n', '\n', s, count=1, flags=re.S)
s = s.replace('\n</style>', CSS + '</style>', 1)
anchor = '<section class="hl" id="health">'           # store health section, if present, comes right after MTD
if anchor not in s: anchor = '<div class="sect" id="weekday">'
if anchor not in s: anchor = '<header>\n  <p class="eyebrow" id="latestline">'
assert anchor in s
s = s.replace(anchor, HTML + '\n' + anchor, 1)
assert s.count('</body>') == 1
s = s.replace('</body>', JS + '</body>', 1)
open(p, 'w').write(s)
print('ok')
