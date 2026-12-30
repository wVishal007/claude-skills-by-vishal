"use strict";
const {plan, columns, rows: N} = window.DATA, C = window.DATA.data;
const M = Object.fromEntries(plan.measures.map(m => [m.name, m]));
const state = {page: 0, filters: {}, from: "", to: "", search: ""};
const all = Array.from({length: N}, (_, i) => i);
const el = (t, p = {}, ...kids) => { const e = Object.assign(document.createElement(t), p); e.append(...kids); return e; };
const blank = v => v === null ? "(Blank)" : String(v);
const match = (i, skipDate) => Object.entries(state.filters).every(([c, v]) => !v || blank(C[c][i]) === v) &&
  (skipDate || !plan.date || ((!state.from || (C[plan.date][i] !== null && C[plan.date][i] >= state.from)) &&
                              (!state.to || (C[plan.date][i] !== null && C[plan.date][i] <= state.to))));
const nums = (col, ix) => ix.map(i => C[col][i]).filter(v => v !== null);
const sum = a => a.reduce((s, v) => s + v, 0);
const div = (a, b) => a === null || b === null || !b ? null : a / b;
const total = (col, ix) => { const a = nums(col, ix); return a.length ? sum(a) : null; };
const iso = d => d.toISOString().slice(0, 10);
const day = (y, m, d) => new Date(Date.UTC(y, m, d));

function value(name, ix) {
  const m = M[name];
  switch (m.kind) {
    case "count": return ix.length || null;
    case "sum": return total(m.col, ix);
    case "average": { const a = nums(m.col, ix); return a.length ? sum(a) / a.length : null; }
    case "min": return nums(m.col, ix).reduce((s, v) => s === null || v < s ? v : s, null);
    case "max": return nums(m.col, ix).reduce((s, v) => s === null || v > s ? v : s, null);
    case "distinct": return new Set(nums(m.col, ix).map(v => String(v).toLowerCase())).size || null;
    case "flag": { const a = nums(m.col, ix); return div(a.filter(v => String(v).toLowerCase() === m.value.toLowerCase()).length, a.length); }
    case "ratio": return div(total(m.a, ix), total(m.b, ix));
    case "margin": { const a = total(m.a, ix), b = total(m.b, ix); return a === null ? null : div(a - (b || 0), a); }
    case "share": return div(value(m.base, ix), value(m.base, all.filter(i => match(i))));
    case "mom": case "yoy": case "running": return timeValue(m, ix);
  }
}
function timeValue(m, ix) {
  const d = C[plan.date], dates = ix.map(i => d[i]).filter(Boolean);
  if (!dates.length) return null;
  const last = dates.reduce((a, b) => a > b ? a : b), pool = all.filter(i => match(i, true) && d[i] !== null);
  const win = (a, b) => value(m.base, pool.filter(i => d[i] >= a && d[i] <= b));
  if (m.kind === "running") return win("", last);
  const [y, mo, dd] = last.split("-").map(Number);
  let cur, prev;
  if (m.kind === "mom") {
    cur = win(iso(day(y, mo - 1, 1)), iso(day(y, mo, 0)));
    prev = win(iso(day(y, mo - 2, 1)), iso(day(y, mo - 1, 0)));
  } else {
    cur = win(y + "-01-01", last);
    const end = Math.min(dd, day(y - 1, mo, 0).getUTCDate());
    prev = win((y - 1) + "-01-01", iso(day(y - 1, mo - 1, end)));
  }
  return prev === null || cur === null ? (prev === null ? null : -1) : div(cur - prev, Math.abs(prev));
}
function format(v, name) {
  if (v === null || v === undefined) return "–";
  const f = M[name] ? M[name].fmt : "";
  if (f.includes("%")) return (f.startsWith("+") && v > 0 ? "+" : "") + (v * 100).toFixed((f.split(";")[0].split(".")[1] || "").replace("%", "").length) + "%";
  const d = f === "#,0" ? 0 : 2;
  return v.toLocaleString("en-US", {minimumFractionDigits: d, maximumFractionDigits: d});
}
function groups(col, ix) {
  const g = new Map();
  for (const i of ix) {
    const k = col === "@month" ? (C[plan.date][i] === null ? null : C[plan.date][i].slice(0, 7)) : C[col][i];
    if (!g.has(k)) g.set(k, []);
    g.get(k).push(i);
  }
  return [...g];
}
function table(head, body) {
  return el("div", {className: "scroll"}, el("table", {},
    el("thead", {}, el("tr", {}, ...head.map(h => el("th", {textContent: h})))),
    el("tbody", {}, ...body.map(r => el("tr", {}, ...r.map(c => el("td", {textContent: c})))))));
}
let charts = [];
function chart(box, option) {
  const d = el("div", {className: "chart"}); box.append(d);
  const c = echarts.init(d); c.setOption({color: plan.palette, grid: {left: 8, right: 36, top: 30, bottom: 8, containLabel: true}, ...option}); charts.push(c);
}
function panel(v, ix) {
  const box = el("div", {className: "panel" + (["line", "table", "decomposition", "matrix"].includes(v.type) ? " wide" : "")});
  const title = el("h2", {textContent: v.title}); box.append(title); document.getElementById("grid").append(box);
  if (v.type === "table") {
    const q = el("input", {placeholder: "Search rows…", value: state.search}), out = el("div");
    const draw = () => {
      const s = state.search.toLowerCase();
      const hit = ix.filter(i => !s || v.columns.some(c => blank(C[c][i]).toLowerCase().includes(s)));
      out.replaceChildren(el("p", {textContent: `${hit.length.toLocaleString()} rows (first 200 shown)`}),
        table(v.columns, hit.slice(0, 200).map(i => v.columns.map(c => blank(C[c][i])))));
    };
    q.oninput = () => { state.search = q.value; draw(); }; box.append(q, out); draw(); return;
  }
  if (v.type === "matrix") {
    box.append(table([v.x, ...v.values], groups(v.x, ix).map(([k, g]) => [blank(k), ...v.values.map(m => format(value(m, g), m))]))); return;
  }
  if (v.type === "scatter") {
    const pts = groups(v.detail, ix).map(([k, g]) => [value(v.x, g), value(v.y, g), blank(k)]);
    chart(box, {tooltip: {formatter: p => echarts.format.encodeHTML(`${p.data[2]}: ${format(p.data[0], v.x)} / ${format(p.data[1], v.y)}`)},
      xAxis: {name: v.x, nameLocation: "middle", nameGap: 26, scale: true}, yAxis: {name: v.y, scale: true},
      grid: {left: 8, right: 16, top: 36, bottom: 30, containLabel: true}, series: [{type: "scatter", symbolSize: 12, data: pts}]}); return;
  }
  let dim = v.x;
  if (v.type === "decomposition") {
    dim = v.by.includes(state.explore) ? state.explore : v.by[0];
    const s = el("select", {}, ...v.by.map(b => el("option", {value: b, textContent: "Break down by " + b, selected: b === dim})));
    s.onchange = () => { state.explore = s.value; render(); }; box.append(s);
  }
  let data = groups(dim, ix).map(([k, g]) => [k, value(v.y, g)]);
  const timey = v.type === "line" || v.type === "histogram";
  data.sort(timey ? (a, b) => (a[0] ?? -Infinity) > (b[0] ?? -Infinity) ? 1 : -1 : (a, b) => (b[1] ?? 0) - (a[1] ?? 0));
  if (!timey && v.type !== "waterfall" && data.length > 15) { data = data.slice(0, 15); title.textContent += " (top 15)"; }
  const names = data.map(d => blank(d[0])), vals = data.map(d => d[1]);
  const tip = {trigger: "axis", valueFormatter: x => format(x, v.y)};
  const cat = {type: "category", data: names}, val = {type: "value"};
  if (v.type === "donut" || v.type === "treemap") {
    const d = data.map((r, i) => ({name: names[i], value: r[1]}));
    chart(box, {tooltip: {valueFormatter: x => format(x, v.y)}, legend: v.type === "donut" ? {bottom: 0, type: "scroll"} : undefined,
      series: [v.type === "donut" ? {type: "pie", radius: ["45%", "70%"], center: ["50%", "45%"], data: d} : {type: "treemap", roam: false, breadcrumb: {show: false}, data: d}]});
  } else if (v.type === "stacked") {
    const series = groups(v.series, ix).map(([k, g]) => ({type: "bar", stack: "s", name: blank(k),
      data: data.map(([x]) => value(v.y, g.filter(i => C[dim][i] === x)))}));
    chart(box, {tooltip: tip, legend: {type: "scroll"}, xAxis: cat, yAxis: val, series});
  } else if (v.type === "waterfall") {
    let run = 0; const base = [], up = [], down = [];
    for (const x of vals) { const n = x || 0; base.push(n >= 0 ? run : run + n); up.push(n >= 0 ? n : "-"); down.push(n < 0 ? -n : "-"); run += n; }
    chart(box, {xAxis: {...cat, data: [...names, "Total"]}, yAxis: val, tooltip: {},
      series: [[...base, 0], [...up, run >= 0 ? run : "-"], [...down, run < 0 ? -run : "-"]].map((d, i) => ({type: "bar", stack: "w", stackStrategy: "all", data: d,
        itemStyle: {color: ["transparent", "#059669", "#dc2626"][i]}}))});
  } else if (v.type === "line") {
    chart(box, {tooltip: tip, xAxis: cat, yAxis: val, series: [{type: "line", smooth: false, data: vals, areaStyle: {opacity: .08}}]});
  } else if (v.type === "histogram") {
    chart(box, {tooltip: tip, xAxis: cat, yAxis: val, series: [{type: "bar", barCategoryGap: "4%", data: vals}]});
  } else {
    chart(box, {tooltip: tip, xAxis: val, yAxis: {...cat, inverse: true}, series: [{type: "bar", data: vals}]});
  }
}
function render() {
  charts.forEach(c => c.dispose()); charts = [];
  const ix = all.filter(i => match(i)), page = plan.pages[state.page];
  document.querySelectorAll("#tabs button").forEach((b, i) => b.className = i === state.page ? "on" : "");
  document.getElementById("cards").replaceChildren(...(state.page ? [] : plan.cards.map(n =>
    el("div", {className: "card"}, el("small", {textContent: n}), el("b", {textContent: format(value(n, ix), n)})))));
  document.getElementById("grid").replaceChildren();
  page.visuals.forEach(v => panel(v, ix));
}
document.documentElement.style.setProperty("--a", plan.palette[0]);
document.getElementById("title").textContent = plan.title;
document.getElementById("banner").textContent = window.DATA.sampled ?
  `Preview shows a ${N.toLocaleString()}-row sample of ${window.DATA.sampled.toLocaleString()} rows; totals differ from Power BI.` : "";
document.getElementById("tabs").append(...plan.pages.map((p, i) => el("button", {textContent: p.title, onclick: () => { state.page = i; render(); }})));
const F = document.getElementById("filters");
if (plan.date) for (const [k, label] of [["from", "From"], ["to", "To"]])
  F.append(el("label", {}, label, el("input", {type: "date", id: k, onchange: e => { state[k] = e.target.value; render(); }})));
for (const c of plan.slicers) {
  const opts = [...new Set(C[c].map(blank))].sort();
  F.append(el("label", {}, c, el("select", {onchange: e => { state.filters[c] = e.target.value; render(); }},
    el("option", {value: "", textContent: "All"}), ...opts.map(o => el("option", {value: o, textContent: o})))));
}
window.addEventListener("resize", () => charts.forEach(c => c.resize()));
window.computeAll = () => Object.fromEntries(plan.measures.map(m => [m.name, value(m.name, all.filter(i => match(i)))]));
render();
