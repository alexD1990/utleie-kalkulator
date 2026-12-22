/* Felles beregningsmotor og små hjelpere for designutkastene.
   Speiler finance.py (annuitet/serie, inflasjon, Airbnb, benchmarks). */

const DEFAULTS = {
  price: 5000000,
  downPct: 20,
  rate: 6.0,
  years: 25,
  ppy: 12,
  loanType: "annuity",
  rent: 30000,
  costs: { felles: 1500, komm: 600, eiendom: 0, vedl: 800, fors: 400, annet: 0 },
  rentGrowth: 2.5,
  costGrowth: 2.0,
  valueGrowth: 3.0,
  airbnb: { on: false, months: 2, nightly: 2500, occ: 75, infl: false },
  benchA: { name: "Inflasjon", rate: 2.0, useCost: true },
  benchB: { name: "Indeks 10 %", rate: 10.0 }
};

const NB0 = new Intl.NumberFormat("nb-NO", { maximumFractionDigits: 0 });
const NB1 = new Intl.NumberFormat("nb-NO", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const NB2 = new Intl.NumberFormat("nb-NO", { minimumFractionDigits: 2, maximumFractionDigits: 2 });

const nok0 = (v) => (v < 0 ? "\u2212" : "") + NB0.format(Math.round(Math.abs(v)));
const nok = (v) => nok0(v) + " kr";
const nokPerMnd = (v) => (v > 0 ? "+" : v < 0 ? "\u2212" : "") + NB0.format(Math.abs(Math.round(v)));
const pct1 = (v, digits = 1) => (digits === 2 ? NB2.format(v) : NB1.format(v)) + " %";
const mill = (v) => NB1.format(v / 1e6) + " mill.";
const pctChange = (v) => (v > 0 ? "+" : v < 0 ? "\u2212" : "") + NB1.format(Math.abs(v) * 100) + " %";

function cloneState(s) { return JSON.parse(JSON.stringify(s)); }

function amortize(principal, annualRate, years, ppy, type) {
  const n = Math.max(0, Math.round(years * ppy));
  const r = annualRate / ppy;
  const payments = [], interest = [], principalArr = [], balances = [];
  let bal = principal;
  if (n === 0) return { payments, interest, principal: principalArr, balances };
  if (type === "annuity") {
    let pmt = r === 0 ? principal / n : (principal * r) / (1 - Math.pow(1 + r, -n));
    for (let t = 1; t <= n; t++) {
      const int = bal * r;
      let prin = pmt - int;
      if (t === n) { prin = bal; pmt = prin + int; }
      bal -= prin;
      payments.push(pmt); interest.push(int); principalArr.push(prin); balances.push(Math.max(bal, 0));
    }
  } else {
    const fixed = principal / n;
    for (let t = 1; t <= n; t++) {
      const int = bal * r;
      let prin = fixed, pmt = fixed + int;
      if (t === n) { prin = bal; pmt = prin + int; bal = 0; }
      else bal -= prin;
      payments.push(pmt); interest.push(int); principalArr.push(prin); balances.push(Math.max(bal, 0));
    }
  }
  return { payments, interest, principal: principalArr, balances };
}

function calculate(st) {
  const down = st.price * (st.downPct / 100);
  const loan = Math.max(0, st.price - down);
  const a = amortize(loan, st.rate / 100, st.years, st.ppy, st.loanType);
  const n = a.payments.length;
  const mr = Math.pow(1 + st.rentGrowth / 100, 1 / 12) - 1;
  const mc = Math.pow(1 + st.costGrowth / 100, 1 / 12) - 1;
  const baseCost = st.costs.felles + st.costs.komm + st.costs.eiendom + st.costs.vedl + st.costs.fors + st.costs.annet;
  const monthly = [];
  for (let m = 0; m < n; m++) {
    let rent = st.rent * Math.pow(1 + mr, m);
    if (st.airbnb.on && st.airbnb.months > 0) {
      const pos = (m % st.ppy) + 1;
      if (pos <= st.airbnb.months) {
        const nightly = st.airbnb.infl ? st.airbnb.nightly * Math.pow(1 + mr, m) : st.airbnb.nightly;
        rent = nightly * 30 * (st.airbnb.occ / 100);
      }
    }
    const cost = baseCost * Math.pow(1 + mc, m);
    const noi = rent - cost;
    const ds = a.payments[m];
    monthly.push({ month: m + 1, rent, cost, noi, ds, cf: noi - ds, interest: a.interest[m], principal: a.principal[m], balance: a.balances[m] });
  }
  const yearly = [];
  for (let y = 1; y <= st.years; y++) {
    const rows = monthly.slice((y - 1) * st.ppy, y * st.ppy);
    const sum = (k) => rows.reduce((s, r) => s + r[k], 0);
    const last = rows[rows.length - 1] || { balance: loan, cf: 0 };
    const value = st.price * Math.pow(1 + st.valueGrowth / 100, y - 1);
    yearly.push({
      year: y, rent: sum("rent"), cost: sum("cost"), noi: sum("noi"), ds: sum("ds"), cf: sum("cf"),
      interest: sum("interest"), principal: sum("principal"),
      balance: last.balance, value, equity: value - last.balance
    });
  }
  const y1 = yearly[0] || { noi: 0, ds: 0, cf: 0 };
  const m1 = monthly[0] || { cf: 0, rent: 0, cost: 0, ds: 0, interest: 0, principal: 0 };
  const dscr = y1.noi / Math.max(1e-9, y1.ds);
  const cap = y1.noi / Math.max(1e-9, st.price);
  const ltv = loan / Math.max(1e-9, st.price);
  const benchArate = st.benchA.useCost ? st.costGrowth : st.benchA.rate;
  const benchA = yearly.map((r) => down * Math.pow(1 + benchArate / 100, r.year));
  const benchB = yearly.map((r) => down * Math.pow(1 + st.benchB.rate / 100, r.year));
  return {
    down, loan, monthly, yearly, month1: m1, y1, dscr, cap, ltv, benchA, benchB,
    totalInterest: yearly.reduce((s, r) => s + r.interest, 0),
    totalCf: yearly.reduce((s, r) => s + r.cf, 0),
    negYears: yearly.filter((r) => r.cf < 0).map((r) => r.year),
    payment: a.payments[0] || 0
  };
}

function calculateWithBaseline(st) {
  const res = calculate(st);
  res.baseline = st.airbnb.on ? calculate(Object.assign(cloneState(st), { airbnb: { ...cloneState(st).airbnb, on: false, months: 0, nightly: 0, occ: 0, infl: false } })) : null;
  return res;
}

function interpretation(res) {
  const out = [];
  const cf = res.month1.cf, dscr = res.dscr, ltv = res.ltv;
  if (cf < 0) out.push({ niva: "negativ", tekst: `Kontantstrømmen er negativ i måned 1 (${nok(cf)}). Du må dekke ${nok(Math.abs(cf))} av lånet selv hver måned.` });
  else out.push({ niva: "positiv", tekst: `Leien dekker drift og lån, med ${nok(cf)} igjen per måned før skatt.` });
  if (dscr < 1.0) out.push({ niva: "negativ", tekst: "Gjeldsdekningsgrad under 1,0: Netto leieinntekt dekker ikke lånebetalingene." });
  else if (dscr < 1.2) out.push({ niva: "advarsel", tekst: `Gjeldsdekningsgrad ${NB2.format(dscr)} er tynn. En renteøkning eller én ledig måned kan gi underskudd.` });
  else out.push({ niva: "positiv", tekst: `Gjeldsdekningsgrad ${NB2.format(dscr)} gir en buffer på ${NB0.format((dscr - 1) * 100)} % før leien ikke dekker lånet.` });
  if (ltv > 0.85) out.push({ niva: "advarsel", tekst: `Belåningsgrad ${NB0.format(ltv * 100)} % er høy. Egenkapitalen tåler lite fall i boligprisene.` });
  else out.push({ niva: "positiv", tekst: `Belåningsgrad ${NB0.format(ltv * 100)} % – egenkapitalen er ${nok(res.down)}.` });
  return out;
}

/* ---------------- Skjemabinding ---------------- */
function getPath(obj, path) { return path.split(".").reduce((o, k) => (o == null ? o : o[k]), obj); }
function setPath(obj, path, val) {
  const keys = path.split(".");
  const last = keys.pop();
  keys.reduce((o, k) => o[k], obj)[last] = val;
}

function bindForm(root, state, onChange) {
  root.querySelectorAll("[data-bind]").forEach((el) => {
    if (el.dataset.bound) return;
    el.dataset.bound = "1";
    const path = el.dataset.bind;
    const isCheck = el.type === "checkbox";
    const isSeg = el.classList.contains("seg-btn");
    const read = () => {
      if (isCheck) return el.checked;
      if (isSeg) return el.dataset.value;
      const num = parseFloat(String(el.value).replace(",", "."));
      return Number.isFinite(num) ? num : 0;
    };
    if (isSeg) {
      el.addEventListener("click", () => {
        setPath(state, path, read());
        root.querySelectorAll(`.seg-btn[data-bind="${path}"]`).forEach((b) => {
          const on = b.dataset.value === String(getPath(state, path));
          b.classList.toggle("active", on);
          b.setAttribute("aria-pressed", on ? "true" : "false");
        });
        onChange();
      });
      const on = el.dataset.value === String(getPath(state, path));
      el.classList.toggle("active", on);
      el.setAttribute("aria-pressed", on ? "true" : "false");
    } else {
      const evt = isCheck ? "change" : "input";
      el.addEventListener(evt, () => {
        let v = read();
        if (el.dataset.min != null && !isCheck && !isSeg) v = Math.max(parseFloat(el.dataset.min), v);
        setPath(state, path, v);
        root.querySelectorAll(`[data-sync="${path}"]`).forEach((o) => {
          if (o === el) return;
          if (o.type === "checkbox") o.checked = !!v; else o.value = v;
        });
        onChange();
      });
    }
  });
}

function syncForm(root, state) {
  root.querySelectorAll("[data-bind]").forEach((el) => {
    const v = getPath(state, el.dataset.bind);
    if (el.classList.contains("seg-btn")) {
      const on = el.dataset.value === String(v);
      el.classList.toggle("active", on);
      el.setAttribute("aria-pressed", on ? "true" : "false");
    } else if (el.type === "checkbox") el.checked = !!v;
    else el.value = v;
  });
}

/* ---------------- SVG-grafer ---------------- */
function svgEl(tag, attrs = {}) {
  const e = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const k in attrs) e.setAttribute(k, attrs[k]);
  return e;
}

function niceStep(raw) {
  if (!(raw > 0)) return 1;
  const exp = Math.floor(Math.log10(raw));
  const f = raw / Math.pow(10, exp);
  const nf = f <= 1 ? 1 : f <= 2 ? 2 : f <= 5 ? 5 : 10;
  return nf * Math.pow(10, exp);
}

function drawLineChart(svg, opts) {
  const W = Math.max(320, svg.clientWidth || 720), H = opts.height || 300;
  const padL = 72, padR = 16, padT = 14, padB = 30;
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  svg.setAttribute("width", W); svg.setAttribute("height", H);
  svg.innerHTML = "";
  const xs = opts.x; // array of years
  const all = opts.series.flatMap((s) => s.values.filter((v) => Number.isFinite(v)));
  const rawMin = opts.min != null ? opts.min : Math.min(0, ...all);
  const rawMax = opts.max != null ? opts.max : Math.max(...all) * 1.04;
  const step = niceStep((rawMax - rawMin || 1) / 4);
  const min = Math.floor(rawMin / step) * step;
  const max = Math.ceil(rawMax / step) * step || step * 4;
  const sx = (x) => padL + ((x - xs[0]) / (xs[xs.length - 1] - xs[0] || 1)) * (W - padL - padR);
  const sy = (y) => padT + (1 - (y - min) / (max - min)) * (H - padT - padB);
  const yTicks = Math.max(1, Math.round((max - min) / step));
  for (let i = 0; i <= yTicks; i++) {
    const val = min + ((max - min) * i) / yTicks;
    const y = sy(val);
    svg.appendChild(svgEl("line", { x1: padL, x2: W - padR, y1: y, y2: y, class: "grid-line" }));
    const t = svgEl("text", { x: padL - 8, y: y + 4, "text-anchor": "end", class: "axis-text" });
    t.textContent = opts.yFormat ? opts.yFormat(val) : NB0.format(val);
    svg.appendChild(t);
  }
  const xStep = opts.xStep || 5;
  xs.forEach((x) => {
    if ((x - xs[0]) % xStep !== 0 && x !== xs[xs.length - 1]) return;
    const t = svgEl("text", { x: sx(x), y: H - 8, "text-anchor": "middle", class: "axis-text" });
    t.textContent = x === xs[xs.length - 1] ? `${x} år` : String(x);
    svg.appendChild(t);
  });
  if (min < 0) svg.appendChild(svgEl("line", { x1: padL, x2: W - padR, y1: sy(0), y2: sy(0), class: "zero-line" }));
  opts.series.forEach((s, idx) => {
    const pts = s.values.map((v, i) => [sx(xs[i]), sy(v)]);
    const d = pts.map((p, i) => `${i === 0 ? "M" : "L"}${p[0].toFixed(1)},${p[1].toFixed(1)}`).join(" ");
    if (s.area) {
      const areaD = `${d} L${sx(xs[xs.length - 1]).toFixed(1)},${sy(min).toFixed(1)} L${sx(xs[0]).toFixed(1)},${sy(min).toFixed(1)} Z`;
      svg.appendChild(svgEl("path", { d: areaD, fill: s.color, opacity: 0.10 }));
    }
    svg.appendChild(svgEl("path", {
      d, fill: "none", stroke: s.color, "stroke-width": s.width || 2.4,
      "stroke-linecap": "round", "stroke-linejoin": "round",
      "stroke-dasharray": s.dash || "none"
    }));
    const lp = pts[pts.length - 1];
    svg.appendChild(svgEl("circle", { cx: lp[0], cy: lp[1], r: 3.4, fill: s.color }));
  });
}

function drawBarChart(svg, opts) {
  const W = Math.max(300, svg.clientWidth || 600), H = opts.height || 230;
  const padL = 64, padR = 12, padT = 14, padB = 28;
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  svg.setAttribute("width", W); svg.setAttribute("height", H);
  svg.innerHTML = "";
  const labels = opts.labels, values = opts.values;
  const rawMax = Math.max(0, ...values), rawMin = Math.min(0, ...values);
  const bstep = niceStep(((rawMax - rawMin) || 1) / 3);
  const max = Math.ceil(rawMax / bstep) * bstep;
  const min = Math.floor(rawMin / bstep) * bstep;
  const bticks = Math.max(1, Math.round((max - min) / bstep));
  const sy = (v) => padT + (1 - (v - min) / (max - min)) * (H - padT - padB);
  for (let i = 0; i <= bticks; i++) {
    const val = min + bstep * i;
    const y = sy(val);
    svg.appendChild(svgEl("line", { x1: padL, x2: W - padR, y1: y, y2: y, class: "grid-line" }));
    const t = svgEl("text", { x: padL - 8, y: y + 4, "text-anchor": "end", class: "axis-text" });
    t.textContent = opts.yFormat ? opts.yFormat(val) : NB0.format(val);
    svg.appendChild(t);
  }
  const n = values.length;
  const slot = (W - padL - padR) / n;
  const bw = Math.max(3, slot - (opts.gap != null ? opts.gap : 4));
  const zeroY = sy(0);
  values.forEach((v, i) => {
    const x = padL + i * slot + (slot - bw) / 2;
    const y = Math.min(sy(v), zeroY), h = Math.max(1, Math.abs(sy(v) - zeroY));
    const fill = v < 0 ? (opts.negColor || "#C0392B") : (opts.color || "#1F7A5C");
    const rect = svgEl("rect", { x, y, width: bw, height: h, rx: opts.radius != null ? opts.radius : 2, fill });
    if (opts.title) { const tt = svgEl("title"); tt.textContent = `År ${labels[i]}: ${nok(v)}`; rect.appendChild(tt); }
    svg.appendChild(rect);
    const every = opts.labelEvery || 5;
    if ((labels[i] - 1) % every === 0 || i === n - 1) {
      const t = svgEl("text", { x: x + bw / 2, y: H - 8, "text-anchor": "middle", class: "axis-text" });
      t.textContent = labels[i];
      svg.appendChild(t);
    }
  });
  svg.appendChild(svgEl("line", { x1: padL, x2: W - padR, y1: zeroY, y2: zeroY, class: "zero-line" }));
}

/* ---------------- Kilde- og regelrendering ---------------- */
function domainOf(url) {
  try { return new URL(url).hostname.replace(/^www\./, ""); } catch (e) { return url; }
}

function renderResources(container, items, kildeMap, opts = {}) {
  container.innerHTML = items.map((r) => `
    <a class="res-row" href="${r.url}" target="_blank" rel="noopener">
      <span class="res-main">
        <span class="res-title">${r.tittel}</span>
        <span class="res-desc">${r.tekst}</span>
      </span>
      <span class="res-meta">${kildeMap[r.kilde] || r.kilde} · ${domainOf(r.url)}</span>
    </a>`).join("");
}

function renderRules(container, rules) {
  container.innerHTML = rules.map((r) => `
    <article class="rule-row">
      <div class="rule-head"><h4>${r.tema}</h4><span class="rule-law">${r.hjemmel}</span></div>
      <p>${r.tekst}</p>
      <a class="rule-link" href="${r.url}" target="_blank" rel="noopener">Les mer på ${domainOf(r.url)}</a>
    </article>`).join("");
}
