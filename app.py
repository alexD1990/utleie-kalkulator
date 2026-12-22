"""Utleie kalkulator – steg-for-steg utgave (Streamlit).

Bygget på beregningene i finance.py og kildene i ressurser.py.
Kjør med:  streamlit run app.py
"""
from __future__ import annotations

import math

import plotly.graph_objects as go
import streamlit as st

from finance import InputsLite, build_model
from ressurser import KILDER, REGLER, RESSURSER, tolkning

# ---------------------------------------------------------------------------
# Standardverdier og oppsett
# ---------------------------------------------------------------------------

DEFAULTS = {
    "price": 5_000_000,
    "down_pct": 20.0,
    "loan_type": "Annuitetslån",
    "rate": 6.0,
    "years": 25,
    "ppy": 12,
    "rent": 30_000,
    "rent_growth": 2.5,
    "felles": 1_500,
    "komm": 600,
    "eiendom": 0,
    "vedl": 800,
    "fors": 400,
    "annet": 0,
    "cost_growth": 2.0,
    "value_growth": 3.0,
    "bench_a_name": "Inflasjon",
    "bench_a_rate": 2.0,
    "bench_a_use_cost": True,
    "bench_b_name": "Indeks 10 %",
    "bench_b_rate": 10.0,
    "airbnb_on": False,
    "airbnb_months": 2,
    "airbnb_nightly": 2_500,
    "airbnb_occ": 75.0,
    "airbnb_infl": False,
    "role": "For utleier",
}

STEPS = [
    (1, "Bolig og lån"),
    (2, "Leie og kostnader"),
    (3, "Resultatet"),
    (4, "Regler og kilder"),
]

ROLE_OPTIONS = ["For utleier", "For leietaker"]
LOAN_OPTIONS = ["Annuitetslån", "Serielån"]

st.set_page_config(
    page_title="Utleie kalkulator",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="auto",
)


# ---------------------------------------------------------------------------
# Valgfri innlogging (kun hvis .streamlit/secrets.toml har credentials)
# ---------------------------------------------------------------------------
def maybe_authenticate():
    try:
        creds = st.secrets.get("credentials")
    except Exception:
        creds = None
    if not creds or "usernames" not in creds:
        return None
    try:
        import streamlit_authenticator as stauth
    except Exception:
        st.error("streamlit-authenticator er ikke installert, men secrets.toml har credentials.")
        st.stop()

    users = creds["usernames"]
    cookie = st.secrets["cookie"]
    auth = stauth.Authenticate(
        credentials={"usernames": {u: {"name": users[u]["name"], "password": users[u]["password"]} for u in users}},
        cookie_name=cookie["name"],
        cookie_key=cookie["key"],
        cookie_expiry_days=int(cookie.get("expiry_days", 30)),
    )
    name, status, _ = auth.login(
        location="main",
        fields={"Form name": "Logg inn", "Username": "Brukernavn", "Password": "Passord", "Login": "Logg inn"},
    )
    if status is False:
        st.error("Feil brukernavn eller passord.")
        st.stop()
    if status is None:
        st.stop()
    return auth


authenticator = maybe_authenticate()

# ---------------------------------------------------------------------------
# Tilstand
# ---------------------------------------------------------------------------
if "step" not in st.session_state:
    try:
        st.session_state.step = min(4, max(1, int(st.query_params.get("steg", 3))))
    except Exception:
        st.session_state.step = 3

# Kanoniske verdier lagres i st.session_state["data"], atskilt fra widget-nøklene.
# Streamlit fjerner verdien til widgets som ikke rendres (f.eks. når en bytter steg),
# så skjemaverdiene må bo et sted som overlever stegbyttet.
if "data" not in st.session_state:
    _initial = dict(DEFAULTS)
    if st.query_params.get("rolle") == "leietaker":
        _initial["role"] = "For leietaker"
    st.session_state["data"] = _initial


def val(key: str):
    return st.session_state["data"][key]


def _save(widget_key: str, data_key: str) -> None:
    st.session_state["data"][data_key] = st.session_state[widget_key]


def goto(step: int) -> None:
    st.session_state.step = int(step)


def reset_all() -> None:
    st.session_state["data"] = dict(DEFAULTS)
    for key in [k for k in list(st.session_state.keys()) if str(k).startswith("w_")]:
        del st.session_state[key]
    st.session_state.step = 3


def w_number(label: str, key: str, *, min_value=0, max_value=None, step=1, fmt: str = "%d", **kw):
    args = dict(label=label, min_value=min_value, step=step, format=fmt, key=f"w_{key}",
                value=val(key), on_change=_save, args=(f"w_{key}", key), **kw)
    if max_value is not None:
        args["max_value"] = max_value
    return st.number_input(**args)


def w_slider(label: str, key: str, lo: float, hi: float, step: float, fmt: str = "%.1f"):
    return st.slider(label, lo, hi, step=step, value=val(key), key=f"w_{key}",
                     label_visibility="collapsed", format=fmt,
                     on_change=_save, args=(f"w_{key}", key))


def w_radio(label: str, key: str, options: list[str]):
    if val(key) not in options:
        st.session_state["data"][key] = options[0]
    return st.radio(label, options, index=options.index(val(key)), key=f"w_{key}",
                    horizontal=True, label_visibility="collapsed",
                    on_change=_save, args=(f"w_{key}", key))


def w_toggle(label: str, key: str):
    return st.toggle(label, value=bool(val(key)), key=f"w_{key}",
                     on_change=_save, args=(f"w_{key}", key))


def w_checkbox(label: str, key: str):
    return st.checkbox(label, value=bool(val(key)), key=f"w_{key}",
                       on_change=_save, args=(f"w_{key}", key))


def w_text(label: str, key: str):
    return st.text_input(label, value=str(val(key)), key=f"w_{key}",
                         on_change=_save, args=(f"w_{key}", key))


# ---------------------------------------------------------------------------
# Formatering
# ---------------------------------------------------------------------------
NNBSP = "\u202f"


def nb(v: float, dec: int = 0) -> str:
    if dec:
        s = f"{abs(v):,.{dec}f}".replace(",", NNBSP).replace(".", ",")
    else:
        s = f"{abs(round(v)):,}".replace(",", NNBSP)
    return ("−" if v < 0 else "") + s


def nok(v: float) -> str:
    return nb(v) + " kr"


def pct(v: float, dec: int = 1) -> str:
    return nb(v, dec) + " %"


def mill(v: float) -> str:
    return nb(v / 1e6, 1) + " mill."


def html(text: str) -> None:
    st.markdown(text, unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Modell
# ---------------------------------------------------------------------------
def current_inputs(airbnb_off: bool = False) -> InputsLite:
    s = st.session_state["data"]
    return InputsLite(
        purchase_price=float(s["price"]),
        down_value=float(s["down_pct"]) / 100.0,
        down_is_percent=True,
        annual_rate=float(s["rate"]) / 100.0,
        years=int(s["years"]),
        ppy=int(s["ppy"]),
        felleskost=float(s["felles"]),
        kommunale=float(s["komm"]),
        eiendomsskatt=float(s["eiendom"]),
        vedlikehold=float(s["vedl"]),
        forsikring=float(s["fors"]),
        annet=float(s["annet"]),
        monthly_rent=float(s["rent"]),
        annual_rent_inflation=float(s["rent_growth"]) / 100.0,
        annual_cost_inflation=float(s["cost_growth"]) / 100.0,
        annual_value_growth=float(s["value_growth"]) / 100.0,
        loan_type="annuity" if s["loan_type"] == "Annuitetslån" else "serial",
        airbnb_enabled=False if airbnb_off else bool(s["airbnb_on"]),
        airbnb_months_per_year=0 if airbnb_off else int(s["airbnb_months"]),
        airbnb_nightly_price=0.0 if airbnb_off else float(s["airbnb_nightly"]),
        airbnb_occupancy=0.0 if airbnb_off else float(s["airbnb_occ"]) / 100.0,
        airbnb_apply_rent_inflation=False if airbnb_off else bool(s["airbnb_infl"]),
    )


def run_model():
    out = build_model(current_inputs())
    baseline = None
    if st.session_state["data"]["airbnb_on"]:
        baseline = build_model(current_inputs(airbnb_off=True))
    metrics = dict(out["metrics"])
    metrics["down_payment"] = out["down_payment"]
    return out, baseline, metrics


# ---------------------------------------------------------------------------
# Diagrammer
# ---------------------------------------------------------------------------
def nice_step(raw: float) -> float:
    if raw <= 0:
        return 1.0
    exp = math.floor(math.log10(raw))
    f = raw / (10 ** exp)
    nf = 1 if f <= 1 else 2 if f <= 2 else 5 if f <= 5 else 10
    return nf * (10 ** exp)


def ticks_for(lo: float, hi: float, target: int = 4):
    step = nice_step((hi - lo) / target)
    lo = math.floor(lo / step) * step
    hi = math.ceil(hi / step) * step
    n = int(round((hi - lo) / step))
    return [lo + step * i for i in range(n + 1)]


def base_layout(height: int = 290) -> dict:
    return dict(
        height=height,
        margin=dict(l=4, r=14, t=46, b=6),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Adwaita Sans, Noto Sans, Liberation Sans, sans-serif", color="#5C6F64", size=11.5),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0,
                    font=dict(size=11.5), bgcolor="rgba(0,0,0,0)"),
        hovermode="x unified",
        hoverlabel=dict(bgcolor="#FFFFFF", bordercolor="#DCE6DF", font=dict(color="#12211A", size=12)),
    )


def x_axis_ticks(years: int):
    vals = sorted(set([1] + list(range(5, years + 1, 5)) + [years]))
    labels = [str(v) if v != years else f"{v} år" for v in vals]
    return vals, labels


def equity_figure(out, baseline, stt) -> go.Figure:
    yearly = out["yearly"]
    years = yearly["year"].tolist()
    fig = go.Figure()
    if baseline is not None:
        fig.add_trace(go.Scatter(
            x=years, y=baseline["yearly"]["equity"], name="Uten Airbnb",
            line=dict(color="#93A39A", width=2, dash="dash"),
            customdata=[nok(v) for v in baseline["yearly"]["equity"]],
            hovertemplate="Uten Airbnb · år %{x}<br>%{customdata}<extra></extra>",
        ))
        fig.add_trace(go.Scatter(
            x=years, y=yearly["equity"], name="Med Airbnb",
            line=dict(color="#1E6B4B", width=3), fill="tozeroy", fillcolor="rgba(30,107,75,0.09)",
            customdata=[nok(v) for v in yearly["equity"]],
            hovertemplate="Med Airbnb · år %{x}<br>%{customdata}<extra></extra>",
        ))
    else:
        fig.add_trace(go.Scatter(
            x=years, y=yearly["equity"], name="Egenkapital i boligen",
            line=dict(color="#1E6B4B", width=3), fill="tozeroy", fillcolor="rgba(30,107,75,0.09)",
            customdata=[nok(v) for v in yearly["equity"]],
            hovertemplate="År %{x}<br>%{customdata}<extra></extra>",
        ))
    bench_a_rate = stt["cost_growth"] if stt["bench_a_use_cost"] else stt["bench_a_rate"]
    bench_a = out["down_payment"] * (1 + bench_a_rate / 100.0) ** yearly["year"].to_numpy()
    bench_b = out["down_payment"] * (1 + stt["bench_b_rate"] / 100.0) ** yearly["year"].to_numpy()
    fig.add_trace(go.Scatter(
        x=years, y=bench_b, name=stt["bench_b_name"],
        line=dict(color="#C08A35", width=2),
        customdata=[nok(v) for v in bench_b],
        hovertemplate=stt["bench_b_name"] + " · år %{x}<br>%{customdata}<extra></extra>",
    ))
    fig.add_trace(go.Scatter(
        x=years, y=bench_a,
        name=f"{stt['bench_a_name']} ({nb(bench_a_rate, 1)} %)",
        line=dict(color="#83948A", width=2, dash="dot"),
        customdata=[nok(v) for v in bench_a],
        hovertemplate="%{fullData.name} · år %{x}<br>%{customdata}<extra></extra>",
    ))
    all_vals = []
    for tr in fig.data:
        all_vals.extend(list(tr.y))
    hi = max(all_vals) * 1.04 if all_vals else 1.0
    vals = ticks_for(0.0, hi, 4)
    tv, tt = x_axis_ticks(int(stt["years"]))
    fig.update_layout(**base_layout(296))
    fig.update_xaxes(showgrid=False, zeroline=False, fixedrange=True, tickmode="array",
                     tickvals=tv, ticktext=tt, tickfont=dict(size=11),
                     range=[-0.4, int(stt["years"]) + 0.9])
    fig.update_yaxes(gridcolor="#E8EEEA", zerolinecolor="#C8D4CC", fixedrange=True, automargin=True,
                     tickmode="array", tickvals=vals,
                     ticktext=[nb(v / 1e6, 1) + " mill." for v in vals], tickfont=dict(size=11),
                     range=[min(vals), max(vals)])
    return fig


def cashflow_figure(out) -> go.Figure:
    yearly = out["yearly"]
    vals = yearly["cash_flow"].tolist()
    colors = ["#1E6B4B" if v >= 0 else "#A6303F" for v in vals]
    fig = go.Figure(go.Bar(
        x=yearly["year"].tolist(), y=vals, marker_color=colors, marker_line_width=0,
        customdata=[nok(v) for v in vals],
        hovertemplate="År %{x}<br>%{customdata}<extra></extra>",
        width=0.72,
    ))
    lo = min(0.0, min(vals)) if vals else 0.0
    hi = max(0.0, max(vals)) if vals else 1.0
    if hi == lo:
        hi = lo + 1
    ticks = ticks_for(lo, hi * 1.06 if hi > 0 else hi, 4)
    tv, _ = x_axis_ticks(int(yearly["year"].max()))
    fig.update_layout(**base_layout(296), showlegend=False)
    fig.update_xaxes(showgrid=False, zeroline=False, fixedrange=True, tickmode="array",
                     tickvals=tv, ticktext=[str(v) for v in tv], tickfont=dict(size=11),
                     range=[0.1, int(yearly["year"].max()) + 0.9])
    fig.update_yaxes(gridcolor="#E8EEEA", zerolinecolor="#C8D4CC", fixedrange=True, automargin=True,
                     tickmode="array", tickvals=ticks,
                     ticktext=[(nb(v / 1000) + "k" if abs(v) >= 1000 else nb(v)) for v in ticks],
                     tickfont=dict(size=11), range=[min(ticks), max(ticks)])
    return fig


# ---------------------------------------------------------------------------
# Småkomponenter (HTML)
# ---------------------------------------------------------------------------
BRAND_MARK = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.1" '
    'stroke-linecap="round" stroke-linejoin="round"><path d="M3 11.5 12 4l9 7.5"/>'
    '<path d="M5.5 10v9h13v-9"/><path d="M10 19v-5h4v5"/></svg>'
)


def page_head(title: str, sub: str) -> None:
    html(f'<div class="page-head"><h1>{title}</h1><p>{sub}</p></div>')


def status_of(dscr: float):
    if dscr < 1.0:
        return "bad", "Dekker ikke lånet"
    if dscr < 1.2:
        return "warn", "Tynn dekning"
    return "ok", "God dekning"


def breakdown_parts(out) -> list[dict]:
    m = out["monthly"].iloc[0]
    a0 = out["amortization"].iloc[0]
    cf = float(m["cash_flow"])
    parts = [
        {"name": "Driftskostnader", "val": float(m["operating_costs"]), "color": "#95A8A0"},
        {"name": "Renter", "val": float(a0["interest"]), "color": "#D8A54E"},
        {"name": "Avdrag", "val": float(a0["principal"]), "color": "#1E6B4B"},
    ]
    if cf > 0:
        parts.append({"name": "Overskudd", "val": cf, "color": "#7BBF9E"})
    return parts


def breakdown_html(out) -> str:
    parts = breakdown_parts(out)
    total = sum(p["val"] for p in parts) or 1.0
    segs = "".join(
        f'<span style="width:{p["val"] / total * 100:.2f}%;background:{p["color"]}"></span>' for p in parts
    )
    rows = "".join(
        f'<div><i style="background:{p["color"]}"></i>{p["name"]}<b>{nok(p["val"])}</b></div>' for p in parts
    )
    cf = float(out["monthly"].iloc[0]["cash_flow"])
    if cf < 0:
        rows += f'<div><i style="background:#A6303F"></i>Underskudd<b>{nok(-cf)}</b></div>'
    return f'<div class="breakdown">{segs}</div><div class="breakdown-legend">{rows}</div>'


def hero_html(out) -> str:
    m = out["monthly"].iloc[0]
    cf = float(m["cash_flow"])
    sign = "+" if cf >= 0 else "−"
    cls = "pos" if cf >= 0 else "neg"
    sub = (f'Leie {nok(float(m["rent"]))} − kostnader {nok(float(m["operating_costs"]))} '
           f'− lån {nok(float(m["debt_service"]))}')
    return (
        '<section class="card hero">'
        '<div><div class="label">Kontantstrøm måned 1</div>'
        f'<div class="big {cls}">{sign}{nb(abs(cf))}<small>kr</small></div>'
        f'<div class="sub">{sub}</div></div>'
        f'<div class="hero-side">{breakdown_html(out)}</div>'
        '</section>'
    )


def metrics_html(out, metrics) -> str:
    dscr = float(metrics["dscr_y1"])
    dscr_hint = "under 1,00 = underskudd" if dscr < 1 else "under 1,20 er tynn" if dscr < 1.2 else "buffer over 20 %"
    dscr_cls = "warn" if dscr < 1.2 else "ok"
    ltv = float(metrics["ltv_at_purchase"])
    return (
        '<div class="metrics">'
        f'<div class="metric"><span>Avkastning år 1</span><b>{pct(float(metrics["cap_rate_y1"]) * 100)}</b>'
        '<em class="ok">netto leie / kjøpesum</em></div>'
        f'<div class="metric"><span>Gjeldsdekning år 1</span><b>{nb(dscr, 2)}</b>'
        f'<em class="{dscr_cls}">{dscr_hint}</em></div>'
        f'<div class="metric"><span>Belåningsgrad</span><b>{nb(ltv * 100)} %</b>'
        f'<em class="ok">egenkapital {mill(out["down_payment"])}</em></div>'
        '</div>'
    )


def summary_html(out, metrics) -> str:
    m = out["monthly"].iloc[0]
    cf = float(m["cash_flow"])
    sign = "+" if cf >= 0 else "−"
    cls = "pos" if cf >= 0 else "neg"
    parts = breakdown_parts(out)
    total = sum(p["val"] for p in parts) or 1.0
    segs = "".join(
        f'<span style="width:{p["val"] / total * 100:.2f}%;background:{p["color"]}"></span>' for p in parts
    )
    badge_cls, badge_txt = status_of(float(metrics["dscr_y1"]))
    return (
        '<div class="summary-card">'
        '<div class="kicker"><span><i></i>Live sammendrag</span>'
        f'<span>kjøpesum {mill(float(st.session_state["data"]["price"]))}</span></div>' 
        f'<div class="sum-big {cls}">{sign}{nb(abs(cf))} kr</div>'
        '<div class="sum-sub">per måned etter drift og lån, før skatt</div>'
        f'<div class="sum-bar">{segs}</div>'
        f'<div class="sum-status"><span class="badge {badge_cls}"><i></i>{badge_txt}</span></div>'
        f'<div class="sum-row"><span>Leie per måned</span><b>{nok(float(m["rent"]))}</b></div>'
        f'<div class="sum-row"><span>Kostnader per måned</span><b>{nok(float(m["operating_costs"]))}</b></div>'
        f'<div class="sum-row"><span>Lån per måned</span><b>{nok(float(m["debt_service"]))}</b></div>'
        f'<div class="sum-row"><span>Egenkapital</span><b>{nok(out["down_payment"])}</b></div>'
        f'<div class="sum-row"><span>Gjeldsdekning</span><b>{nb(float(metrics["dscr_y1"]), 2)}</b></div>'
        '</div>'
    )


def insight_rows(metrics, out) -> str:
    items = list(tolkning(metrics))
    neg_years = out["yearly"].loc[out["yearly"]["cash_flow"] < 0, "year"].tolist()
    if neg_years:
        years_txt = ", ".join(str(int(y)) for y in neg_years[:8])
        if len(neg_years) > 8:
            years_txt += f" … ({len(neg_years)} år)"
        items.append({"niva": "advarsel",
                      "tekst": f"Negativ kontantstrøm i år {years_txt}. Du må dekke underskuddet selv."})
    return "".join(
        f'<div class="insight {"neg" if i["niva"] == "negativ" else "warn" if i["niva"] == "advarsel" else ""}">'
        f'<i></i><p>{i["tekst"]}</p></div>'
        for i in items
    )


def resources_html(role_key: str) -> str:
    items = [r for r in RESSURSER if r["rolle"] in (role_key, "begge")]
    rows = []
    for r in items:
        source = KILDER.get(r["kilde"], r["kilde"])
        domain = r["url"].split("://", 1)[-1].split("/", 1)[0].removeprefix("www.")
        rows.append(
            f'<a class="res-row" href="{r["url"]}" target="_blank" rel="noopener">'
            f'<span class="res-main"><span class="res-title">{r["tittel"]}</span>'
            f'<span class="res-desc">{r["tekst"]}</span></span>'
            f'<span class="res-meta">{source} · {domain}</span></a>'
        )
    return "".join(rows)


def rules_html() -> str:
    rows = []
    for r in REGLER:
        domain = r["url"].split("://", 1)[-1].split("/", 1)[0].removeprefix("www.")
        rows.append(
            f'<article class="rule-row"><div class="rule-head"><h4>{r["tema"]}</h4>'
            f'<span class="rule-law">{r["hjemmel"]}</span></div><p>{r["tekst"]}</p>'
            f'<a class="rule-link" href="{r["url"]}" target="_blank" rel="noopener">Les mer på {domain}</a></article>'
        )
    return "".join(rows)


def section_head(title: str, sub: str = "") -> None:
    html(f'<div class="form-section-head"><h3>{title}</h3>' + (f'<p>{sub}</p>' if sub else "") + "</div>")


def divider() -> None:
    html('<div class="soft-divider"></div>')


def slider_block(key: str, label: str, value_text: str, lo: float, hi: float, step: float, fmt: str = "%.1f") -> None:
    with st.container(key=f"sld_{key}"):
        html(f'<div class="slider-top"><span>{label}</span><b>{value_text}</b></div>')
        w_slider(label, key, lo, hi, step, fmt)


# ---------------------------------------------------------------------------
# CSS
# ---------------------------------------------------------------------------
CSS = """
<style>
:root {
  --bg:#EFF4F0; --surface:#FFFFFF; --tint:#F7FAF8; --sage:#E3EDE6;
  --ink:#12211A; --muted:#5C6F64; --border:#DCE6DF; --border-strong:#C4D2C9;
  --accent:#1E6B4B; --accent-strong:#154D36; --accent-soft:#D9EFE1;
  --amber:#94620F; --amber-soft:#FBEFD8; --red:#A6303F; --red-soft:#FAE4E7;
}
html, body, .stApp, [data-testid="stAppViewContainer"] {
  background: var(--bg) !important; color: var(--ink);
  font-family: "Adwaita Sans", "Noto Sans", "Liberation Sans", system-ui, sans-serif;
  font-size: 14px;
}
header[data-testid="stHeader"] { background: transparent !important; height: 0 !important; overflow: visible !important; }
[data-testid="stExpandSidebarButton"] {
  width: 38px !important; height: 38px !important; min-height: 38px !important; padding: 0 !important;
  border-radius: 12px !important; background: #fff !important; border: 1px solid var(--border-strong) !important;
  color: var(--ink) !important;
}
[data-testid="stDecoration"], [data-testid="stStatusWidget"], footer { display: none !important; }
[data-testid="stToolbar"] { background: transparent !important; }
div[data-testid="stMainBlockContainer"] { padding: 28px 34px 44px !important; max-width: 1560px; }
.stApp p, .stApp h1, .stApp h2, .stApp h3, .stApp h4 { color: var(--ink); }

/* Sidebar */
section[data-testid="stSidebar"] {
  background: var(--bg) !important; border-right: 1px solid var(--border);
  width: 262px !important; min-width: 262px !important;
}
section[data-testid="stSidebar"] > div { width: 262px !important; }
div[data-testid="stSidebarContent"] { padding: 22px 16px 20px 18px !important; }
[data-testid="stSidebarHeader"] { height: 0 !important; padding: 0 !important; }
[data-testid="stSidebarCollapseButton"] { position: absolute; top: 16px; right: 12px; z-index: 40; }
[data-testid="stSidebarCollapseButton"] button {
  width: 32px !important; height: 32px !important; min-height: 32px !important; padding: 0 !important;
  border-radius: 999px !important; background: #fff !important; border: 1px solid var(--border) !important;
  color: var(--muted) !important; box-shadow: 0 1px 2px rgba(18,40,30,.06);
}
.brand { display: flex; align-items: center; gap: 10px; padding: 0 6px 4px; }
.brand-mark { width: 34px; height: 34px; border-radius: 11px; background: var(--accent); display: grid; place-items: center; flex: none; }
.brand-mark svg { width: 18px; height: 18px; }
.brand b { font-size: 16px; letter-spacing: -0.02em; display: block; line-height: 1.15; }
.brand span.sub { font-size: 11.5px; color: var(--muted); }

/* Sidebar-nav */
.st-key-nav_wrap { margin-top: 22px; }
.st-key-nav_wrap div[data-testid="stVerticalBlock"] { gap: 3px !important; }
.st-key-nav_1 button, .st-key-nav_2 button, .st-key-nav_3 button, .st-key-nav_4 button {
  width: 100%; justify-content: flex-start !important; border: 0 !important; background: transparent !important;
  border-radius: 13px !important; padding: 9px 10px !important; min-height: 46px; box-shadow: none !important;
}
.st-key-nav_1 button p, .st-key-nav_2 button p, .st-key-nav_3 button p, .st-key-nav_4 button p {
  font-size: 13.5px !important; font-weight: 500 !important; color: var(--muted) !important; margin: 0 !important;
}
.st-key-nav_1 button::before, .st-key-nav_2 button::before, .st-key-nav_3 button::before, .st-key-nav_4 button::before {
  width: 26px; height: 26px; border-radius: 50%; border: 1.5px solid var(--border-strong);
  display: grid; place-items: center; font-size: 12px; font-weight: 600; color: var(--muted);
  flex: none; margin-right: 11px;
}
.st-key-nav_1 button::before { content: "1"; }
.st-key-nav_2 button::before { content: "2"; }
.st-key-nav_3 button::before { content: "3"; }
.st-key-nav_4 button::before { content: "4"; }
.st-key-nav_1 button:hover, .st-key-nav_2 button:hover, .st-key-nav_3 button:hover, .st-key-nav_4 button:hover {
  background: rgba(255,255,255,.6) !important;
}
.st-key-nav_1 button[kind="primary"], .st-key-nav_2 button[kind="primary"],
.st-key-nav_3 button[kind="primary"], .st-key-nav_4 button[kind="primary"] {
  background: #fff !important; box-shadow: 0 1px 3px rgba(18,40,30,.07) !important;
}
.st-key-nav_1 button[kind="primary"] p, .st-key-nav_2 button[kind="primary"] p,
.st-key-nav_3 button[kind="primary"] p, .st-key-nav_4 button[kind="primary"] p {
  color: var(--ink) !important; font-weight: 650 !important;
}
.st-key-nav_1 button[kind="primary"]::before, .st-key-nav_2 button[kind="primary"]::before,
.st-key-nav_3 button[kind="primary"]::before, .st-key-nav_4 button[kind="primary"]::before {
  background: var(--accent); border-color: var(--accent); color: #fff;
}

/* Sidekort */
.side-card { margin-top: 26px; background: var(--sage); border-radius: 14px; padding: 14px 15px; font-size: 12px; color: #3E5749; line-height: 1.5; }
.side-card b { display: block; color: var(--ink); font-size: 12.5px; margin-bottom: 3px; }
.st-key-side_rules { margin-top: 8px; }
.st-key-side_rules button {
  width: 100%; border: 0 !important; background: #fff !important; color: var(--accent-strong) !important;
  font-size: 12px !important; font-weight: 600 !important; padding: 7px 11px !important;
  border-radius: 999px !important; min-height: 32px !important;
}
.st-key-side_rules button p { font-size: 12px !important; font-weight: 600 !important; color: var(--accent-strong) !important; }
.st-key-reset_btn { margin-top: 14px; }
.st-key-reset_btn button {
  width: 100%; border: 0 !important; background: transparent !important; color: var(--muted) !important;
  font-size: 12px !important; padding: 4px 6px !important; min-height: 28px !important;
  text-decoration: underline; text-underline-offset: 3px; justify-content: flex-start !important;
}
.st-key-reset_btn button p { font-size: 12px !important; color: var(--muted) !important; font-weight: 400 !important; }
.side-foot { font-size: 11px; color: #8A9A90; margin-top: 10px; padding: 0 6px; line-height: 1.45; }

/* Sidetittel */
.page-head h1 { margin: 0 0 4px !important; font-size: 32px !important; font-weight: 650 !important;
  letter-spacing: -0.035em !important; line-height: 1.12 !important; color: var(--ink) !important; padding: 0 !important; }
.page-head p { margin: 0; color: var(--muted); font-size: 14px; }
.st-key-content_col div[data-testid="stVerticalBlock"] { gap: 16px; }

/* Kort */
.st-key-form_card, .st-key-chart_eq, .st-key-chart_cf, .st-key-insight_card,
.st-key-res_card, .st-key-rules_card, .st-key-tables_card {
  background: var(--surface); border-radius: 22px; padding: 22px 24px !important;
  border: 1px solid rgba(18,40,30,.05); box-shadow: 0 1px 2px rgba(18,40,30,.03);
}
.st-key-form_card, .st-key-chart_eq, .st-key-chart_cf, .st-key-insight_card, .st-key-res_card, .st-key-rules_card { gap: 12px !important; }
.st-key-form_card div[data-testid="stVerticalBlock"], .st-key-chart_eq div[data-testid="stVerticalBlock"],
.st-key-chart_cf div[data-testid="stVerticalBlock"], .st-key-insight_card div[data-testid="stVerticalBlock"],
.st-key-res_card div[data-testid="stVerticalBlock"], .st-key-rules_card div[data-testid="stVerticalBlock"] { gap: 12px !important; }
.form-section-head h3 { margin: 0 0 2px; font-size: 15px; font-weight: 650; letter-spacing: -0.01em; }
.form-section-head p { margin: 0; font-size: 12.5px; color: var(--muted); }
.soft-divider { height: 1px; background: #ECF1ED; margin: 18px 0 16px; }
.field-label { font-size: 12.5px; color: var(--muted); margin-bottom: 6px; }

/* Skjemafelt */
label[data-testid="stWidgetLabel"] p { font-size: 12.5px !important; color: var(--muted) !important; font-weight: 400 !important; }
label[data-testid="stWidgetLabel"] { margin-bottom: 4px; }
div[data-testid="stNumberInputContainer"] {
  border-radius: 14px !important; border: 1px solid var(--border-strong) !important; background: var(--tint) !important;
  height: 46px !important; min-height: 46px !important;
}
div[data-testid="stNumberInputContainer"]:focus-within {
  border-color: var(--accent) !important; background: #fff !important; box-shadow: 0 0 0 3px rgba(30,107,75,.13);
}
input[data-testid="stNumberInputField"] {
  background: transparent !important; border: 0 !important; font-size: 15px !important; color: var(--ink) !important;
  font-variant-numeric: tabular-nums; padding: 0 13px !important; height: 44px !important;
}
div[data-testid="stNumberInputContainer"] button { display: none !important; }
div[data-testid="stTextInputRootElement"] {
  border-radius: 14px !important; border: 1px solid var(--border-strong) !important; background: var(--tint) !important;
  height: 46px !important; min-height: 46px !important;
}
div[data-testid="stTextInputRootElement"]:focus-within { border-color: var(--accent) !important; background: #fff !important; }
input[data-testid="stTextInputField"] {
  font-size: 15px !important; height: 44px !important; padding: 0 13px !important; color: var(--ink) !important;
}
[class*="st-key-big_"] div[data-testid="stNumberInputContainer"] { height: 56px !important; }
[class*="st-key-big_"] input[data-testid="stNumberInputField"] {
  font-size: 21px !important; font-weight: 600 !important; letter-spacing: -0.02em; height: 54px !important;
}

/* Sliderblokker */
[class*="st-key-sld_"] { background: var(--tint); border-radius: 14px; padding: 12px 16px 8px !important; }
.slider-top { display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 0; }
.slider-top span { font-size: 12.5px; color: var(--muted); }
.slider-top b { font-size: 20px; font-weight: 640; letter-spacing: -0.02em; font-variant-numeric: tabular-nums; }
[class*="st-key-sld_"] div[data-testid="stSlider"] { padding-top: 2px; padding-bottom: 2px; }
div[data-testid="stSlider"] div[data-testid="stSliderThumbValue"], div[data-testid="stSlider"] div[data-testid="stSliderTickBar"] { display: none !important; }
[class*="st-key-sld_"] label[data-testid="stWidgetLabel"] { display: none !important; }
div[data-testid="stSlider"] div[data-baseweb="slider"] div[role="slider"] { box-shadow: 0 0 0 3px #fff, 0 1px 4px rgba(18,40,30,.25); }

/* Pilleradio (lånetype / rolle) */
div[data-testid="stRadioGroup"] {
  display: inline-flex !important; flex-direction: row !important; gap: 2px !important;
  background: var(--sage); padding: 4px; border-radius: 999px; flex-wrap: wrap; width: fit-content !important;
}
div[data-testid="stRadioGroup"] > div { background: transparent; border-radius: 999px; }
div[data-testid="stRadioGroup"] > div:has(input:checked) { background: #fff; box-shadow: 0 1px 2px rgba(18,40,30,.1); }
div[data-testid="stRadioGroup"] label[data-testid="stRadioOption"] { padding: 6px 16px; margin: 0 !important; min-height: 34px; }
div[data-testid="stRadioGroup"] label[data-testid="stRadioOption"] > div > div:first-child { display: none !important; }
div[data-testid="stRadioGroup"] label[data-testid="stRadioOption"] p { font-size: 13px !important; color: var(--muted) !important; margin: 0 !important; }
div[data-testid="stRadioGroup"] > div:has(input:checked) label p { color: var(--ink) !important; font-weight: 650 !important; }
[data-testid="stWidgetLabel"]:has(+ div[data-testid="stRadioGroup"]) { margin-bottom: 8px !important; }

/* Knapper */
div[data-testid="stButton"] button, button[data-testid="stBaseButton-secondary"],
button[data-testid="stBaseButton-primary"], div[data-testid="stDownloadButton"] button {
  border-radius: 999px !important; padding: 10px 20px !important; font-size: 13.5px !important; font-weight: 600 !important; min-height: 42px;
}
button[kind="primary"], button[data-testid="stBaseButton-primary"] {
  background: var(--accent) !important; color: #fff !important; border: 1px solid var(--accent) !important;
}
button[kind="primary"]:hover, button[data-testid="stBaseButton-primary"]:hover {
  background: var(--accent-strong) !important; border-color: var(--accent-strong) !important; color: #fff !important;
}
button[kind="secondary"], button[data-testid="stBaseButton-secondary"] {
  background: transparent !important; color: var(--accent-strong) !important; border: 1px solid var(--border-strong) !important;
}
button[kind="secondary"]:hover, button[data-testid="stBaseButton-secondary"]:hover {
  background: #fff !important; border-color: var(--border-strong) !important; color: var(--accent-strong) !important;
}
button p { font-size: 13.5px !important; }
button[kind="primary"] p, button[data-testid="stBaseButton-primary"] p { color: #fff !important; }
button[kind="secondary"] p, button[data-testid="stBaseButton-secondary"] p { color: var(--accent-strong) !important; }

/* Hovedkort: hero */
.card { background: var(--surface); border-radius: 22px; padding: 24px 26px; border: 1px solid rgba(18,40,30,.05); box-shadow: 0 1px 2px rgba(18,40,30,.03); }
.hero { display: grid; grid-template-columns: 1.1fr .9fr; gap: 24px; align-items: center; }
.hero .label { font-size: 13px; color: var(--muted); }
.hero .big { font-size: 58px; font-weight: 660; letter-spacing: -0.045em; line-height: 1.05; margin-top: 4px; font-variant-numeric: tabular-nums; }
.hero .big small { font-size: 20px; font-weight: 550; margin-left: 4px; color: var(--muted); letter-spacing: -0.01em; }
.hero .sub { color: var(--muted); font-size: 12.5px; margin-top: 6px; }
.pos { color: var(--accent-strong) !important; } .neg { color: var(--red) !important; }
.breakdown { display: flex; height: 14px; border-radius: 999px; background: var(--sage); overflow: hidden; gap: 2px; }
.breakdown span { display: block; height: 100%; border-radius: 999px; }
.breakdown-legend { display: grid; grid-template-columns: 1fr; gap: 5px; font-size: 12px; color: var(--muted); margin-top: 10px; }
.breakdown-legend div { display: flex; align-items: center; gap: 7px; }
.breakdown-legend i { width: 8px; height: 8px; border-radius: 3px; display: block; }
.breakdown-legend b { margin-left: auto; color: var(--ink); font-weight: 600; font-variant-numeric: tabular-nums; white-space: nowrap; }

/* Metrikkort */
.metrics { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; }
.metric { background: #fff; border-radius: 14px; padding: 15px 17px; border: 1px solid rgba(18,40,30,.05); }
.metric span { font-size: 12px; color: var(--muted); display: block; }
.metric b { font-size: 24px; font-weight: 630; letter-spacing: -0.025em; display: block; margin-top: 2px; font-variant-numeric: tabular-nums; }
.metric em { font-style: normal; font-size: 11.5px; display: block; margin-top: 2px; color: var(--muted); }
.metric em.warn { color: var(--amber); } .metric em.ok { color: var(--accent); }

/* Korttitler og innsikt */
.card-head { display: flex; align-items: baseline; justify-content: space-between; gap: 12px; }
.card-head h2 { margin: 0; font-size: 15.5px; font-weight: 650; letter-spacing: -0.01em; }
.card-head span { font-size: 12px; color: var(--muted); }
.insight { display: flex; gap: 11px; padding: 10px 0; border-top: 1px solid #ECF1ED; font-size: 13px; line-height: 1.5; }
.insight:first-child { border-top: 0; padding-top: 2px; }
.insight i { width: 8px; height: 8px; border-radius: 50%; margin-top: 6px; flex: none; background: var(--accent); }
.insight.warn i { background: #C68B25; } .insight.neg i { background: var(--red); }
.insight p { margin: 0; }

/* Sammendrag */
.st-key-summary_wrap { position: sticky; top: 22px; }
.st-key-summary_wrap div[data-testid="stVerticalBlock"] { gap: 10px !important; }
.summary-card { background: #fff; border-radius: 22px; padding: 20px 20px 18px; border: 1px solid rgba(18,40,30,.05); box-shadow: 0 6px 20px rgba(18,40,30,.05); }
.summary-card .kicker { font-size: 12px; color: var(--muted); display: flex; align-items: center; justify-content: space-between; }
.summary-card .kicker i { width: 7px; height: 7px; border-radius: 50%; background: var(--accent); display: inline-block; margin-right: 6px; }
.sum-big { font-size: 36px; font-weight: 660; letter-spacing: -0.04em; line-height: 1.1; margin: 8px 0 2px; font-variant-numeric: tabular-nums; }
.sum-sub { font-size: 11.5px; color: var(--muted); }
.sum-bar { height: 9px; border-radius: 999px; background: var(--sage); overflow: hidden; display: flex; gap: 2px; margin: 14px 0 10px; }
.sum-bar span { display: block; height: 100%; border-radius: 999px; }
.sum-status { margin: 2px 0 6px; }
.badge { display: inline-flex; align-items: center; gap: 8px; border-radius: 999px; padding: 7px 13px; font-size: 12.5px; font-weight: 600; }
.badge i { width: 8px; height: 8px; border-radius: 50%; background: currentColor; }
.badge.ok { background: var(--accent-soft); color: var(--accent-strong); }
.badge.warn { background: var(--amber-soft); color: var(--amber); }
.badge.bad { background: var(--red-soft); color: var(--red); }
.sum-row { display: flex; justify-content: space-between; font-size: 12.5px; padding: 6px 0; border-top: 1px solid #EEF3EF; color: var(--muted); }
.sum-row b { color: var(--ink); font-weight: 600; font-variant-numeric: tabular-nums; }
.st-key-summary_wrap div[data-testid="stHorizontalBlock"] { gap: 8px !important; }
.st-key-summary_wrap div[data-testid="stButton"] button { width: 100%; padding: 9px 10px !important; min-height: 38px; }
.st-key-summary_wrap div[data-testid="stButton"] button p { font-size: 12.5px !important; }

/* Kilder og regler */
.res-row { display: grid; grid-template-columns: 1fr auto; gap: 18px; padding: 14px 0; border-top: 1px solid #ECF1ED; text-decoration: none; color: inherit; }
.res-row:first-child { border-top: 0; padding-top: 2px; }
.res-title { display: block; font-size: 14px; font-weight: 600; color: var(--ink); }
.res-row:hover .res-title { color: var(--accent-strong); text-decoration: underline; text-underline-offset: 3px; }
.res-desc { display: block; font-size: 12.5px; color: var(--muted); margin-top: 2px; line-height: 1.5; }
.res-meta { font-size: 11.5px; color: var(--muted); white-space: nowrap; margin-top: 2px; }
.rule-row { padding: 13px 0; border-top: 1px solid #ECF1ED; }
.rule-row:first-child { border-top: 0; padding-top: 2px; }
.rule-head { display: flex; justify-content: space-between; align-items: baseline; gap: 12px; }
.rule-head h4 { margin: 0; font-size: 14px; font-weight: 650; }
.rule-law { font-size: 11.5px; color: var(--muted); white-space: nowrap; }
.rule-row p { margin: 4px 0 0; font-size: 12.5px; color: var(--muted); line-height: 1.55; }
.rule-link { display: inline-block; margin-top: 6px; font-size: 12px; color: var(--accent-strong); text-decoration: none; font-weight: 550; }
.rule-link:hover { text-decoration: underline; }
.callout { background: var(--accent-soft); border-radius: 14px; padding: 14px 17px; font-size: 12.5px; color: #2D5A42; line-height: 1.5; }
.callout a { color: #1B5A3F; text-decoration: underline; }
.st-key-role_wrap div[data-testid="stVerticalBlock"] { gap: 6px !important; }

/* Plotly og tabeller */
div[data-testid="stPlotlyChart"] { margin-top: -4px; }
div[data-testid="stExpander"] { border: 0 !important; }
div[data-testid="stExpander"] details { border: 0 !important; background: transparent !important; }
div[data-testid="stExpander"] summary { padding: 4px 0 !important; }
div[data-testid="stExpander"] summary p { font-size: 13.5px !important; font-weight: 600; color: var(--ink) !important; }
.st-key-tables_card { padding: 14px 22px !important; }

/* Mellomrom */
[data-testid="stVerticalBlock"] { gap: 1rem; }
div[data-testid="stCaptionContainer"] p { font-size: 11.5px; color: var(--muted); }
@media (max-width: 1150px) {
  .hero { grid-template-columns: 1fr; }
  .metrics { grid-template-columns: 1fr; }
}
@media (max-width: 900px) {
  header[data-testid="stHeader"] { height: 52px !important; }
  [data-testid="stToolbar"] { display: flex !important; }
  section[data-testid="stSidebar"] { min-width: 0 !important; }
  section[data-testid="stSidebar"] > div { width: 100% !important; }
  div[data-testid="stMainBlockContainer"] { padding: 58px 18px 30px !important; }
  .page-head h1 { font-size: 26px !important; }
  .hero .big { font-size: 44px; }
  .res-row { grid-template-columns: 1fr; gap: 4px; }
  .res-meta { margin-top: 0; }
  .rule-head { flex-wrap: wrap; gap: 4px; }
  .breakdown-legend, .metrics { font-size: 12px; }
}

/* Høyere spesifisitet – må ligge etter de generelle knappereglene */
.st-key-nav_1 button[kind="primary"], .st-key-nav_2 button[kind="primary"],
.st-key-nav_3 button[kind="primary"], .st-key-nav_4 button[kind="primary"] {
  border: 0 !important; background: #fff !important; color: var(--ink) !important;
  box-shadow: 0 1px 3px rgba(18,40,30,.07) !important;
}
.st-key-side_rules button[kind="secondary"] {
  width: 100%; border: 0 !important; background: #fff !important; color: var(--accent-strong) !important;
  font-size: 12px !important; font-weight: 600 !important; padding: 7px 11px !important;
  border-radius: 999px !important; min-height: 32px !important;
}
.st-key-side_rules button[kind="secondary"] p { font-size: 12px !important; font-weight: 600 !important; color: var(--accent-strong) !important; }
.st-key-side_rules button[kind="secondary"]:hover { background: #fff !important; }
.st-key-reset_btn button[kind="secondary"] {
  width: 100%; border: 0 !important; background: transparent !important; color: var(--muted) !important;
  font-size: 12px !important; padding: 4px 6px !important; min-height: 28px !important;
  text-decoration: underline; text-underline-offset: 3px; justify-content: flex-start !important;
  box-shadow: none !important;
}
.st-key-reset_btn button[kind="secondary"] p { font-size: 12px !important; color: var(--muted) !important; font-weight: 400 !important; }
.st-key-reset_btn button[kind="secondary"]:hover { background: transparent !important; }
.stMarkdown a.res-row, .stMarkdown a.res-row:hover { text-decoration: none !important; }
.stMarkdown a.res-row span { text-decoration: none !important; }
.stMarkdown a.res-row:hover .res-title { text-decoration: underline !important; text-underline-offset: 3px; }
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
with st.sidebar:
    html(
        '<div class="brand"><span class="brand-mark">' + BRAND_MARK + '</span>'
        '<span><b>Utleie</b><span class="sub">Kalkulator</span></span></div>'
    )
    with st.container(key="nav_wrap"):
        for num, label in STEPS:
            st.button(
                label,
                key=f"nav_{num}",
                type="primary" if st.session_state.step == num else "secondary",
                on_click=goto,
                args=(num,),
                width="stretch",
            )
    html(
        '<div class="side-card"><b>Usikker på reglene?</b>'
        'Depositum, oppsigelse og vedlikehold er forklart med kilder fra Huseierne og Leieboerforeningen.</div>'
    )
    st.button("Åpne regler og kilder", key="side_rules", on_click=goto, args=(4,), width="stretch")
    st.button("Nullstill alle tall", key="reset_btn", on_click=reset_all, width="stretch")
    html('<div class="side-foot">Alt regnes lokalt. Tallene er før skatt.</div>')
    if authenticator is not None:
        authenticator.logout("Logg ut", "sidebar")


# ---------------------------------------------------------------------------
# Kjør modellen
# ---------------------------------------------------------------------------
out, baseline, metrics = run_model()

left_col, right_col = st.columns([2.28, 1], gap="large")

# --------------------------- Hovedkolonne ----------------------------------
with left_col:
    with st.container(key="content_col"):
        step = int(st.session_state.step)

        # ---------------- STEG 1: Bolig og lån ----------------
        if step == 1:
            page_head("Bolig og lån", "Grunnlaget for kalkylen. Alt oppdateres i sammendraget til høyre.")

            with st.container(key="form_card"):
                section_head("Hva koster boligen?", "Kjøpesum og hvor mye du legger inn selv.")
                c1, c2 = st.columns(2, gap="medium")
                with c1:
                    with st.container(key="big_price"):
                        w_number("Kjøpesum (kr)", "price", step=50_000)
                with c2:
                    with st.container(key="big_down"):
                        w_number("Egenkapital (%)", "down_pct", min_value=0.0, max_value=100.0,
                                 step=1.0, fmt="%.1f")
                divider()
                section_head("Lånet", "Annuitetslån har like betalinger hele perioden. Serielån har synkende betalinger og høyere avdrag tidlig.")
                c1, c2 = st.columns(2, gap="medium")
                with c1:
                    slider_block("rate", "Nominell rente per år", f"{nb(val('rate'), 1)} %",
                                 0.0, 12.0, 0.1, "%.1f")
                with c2:
                    html('<div class="field-label">Lånetype</div>')
                    w_radio("Lånetype", "loan_type", LOAN_OPTIONS)
                c1, c2 = st.columns(2, gap="medium")
                with c1:
                    w_number("Nedbetalingstid (år)", "years", min_value=1, max_value=40, step=1)
                with c2:
                    w_number("Betalinger per år", "ppy", min_value=1, max_value=12, step=1)

            a, b = st.columns([3, 2])
            with b:
                st.button("Neste: leie og kostnader", key="next_1", type="primary",
                          on_click=goto, args=(2,), width="stretch")

        # ---------------- STEG 2: Leie og kostnader ----------------
        elif step == 2:
            page_head("Leie og kostnader", "Hva får du inn, og hva koster det å eie per måned?")

            with st.container(key="form_card"):
                section_head("Leieinntekt", "Bruttoleie før strøm og andre avtalte tillegg.")
                c1, c2 = st.columns(2, gap="medium")
                with c1:
                    with st.container(key="big_rent"):
                        w_number("Leie per måned (kr)", "rent", step=500)
                with c2:
                    slider_block("rent_growth", "Årlig leievekst", f"{nb(val('rent_growth'), 1)} %",
                                 0.0, 8.0, 0.1, "%.1f")

                divider()
                section_head("Kostnader per måned", "Bruk månedlige beløp for måned 1. Kommunale avgifter og felleskostnader hører hjemme i leien – de kan ikke kreves som tillegg.")
                c1, c2, c3 = st.columns(3, gap="medium")
                with c1:
                    w_number("Felleskostnader (kr)", "felles", step=100)
                    w_number("Vedlikehold (kr)", "vedl", step=50)
                with c2:
                    w_number("Kommunale avgifter (kr)", "komm", step=50)
                    w_number("Forsikring (kr)", "fors", step=50)
                with c3:
                    w_number("Eiendomsskatt (kr)", "eiendom", step=50)
                    w_number("Annet (kr)", "annet", step=50)

                divider()
                section_head("Vekst og sammenligning", "Verdiøkning på boligen og hva pengene kunne gitt i en annen investering.")
                c1, c2, c3 = st.columns(3, gap="medium")
                with c1:
                    slider_block("cost_growth", "Kostnadsvekst", f"{nb(val('cost_growth'), 1)} %",
                                 0.0, 8.0, 0.1, "%.1f")
                with c2:
                    slider_block("value_growth", "Verdiøkning bolig", f"{nb(val('value_growth'), 1)} %",
                                 0.0, 8.0, 0.1, "%.1f")
                with c3:
                    slider_block("bench_b_rate", "Indeksavkastning", f"{nb(val('bench_b_rate'), 1)} %",
                                 0.0, 15.0, 0.5, "%.1f")

                w_toggle("Bruk Airbnb enkelte måneder i stedet for vanlig leie", "airbnb_on")
                if val("airbnb_on"):
                    c1, c2, c3 = st.columns(3, gap="medium")
                    with c1:
                        w_number("Måneder per år", "airbnb_months", max_value=12)
                    with c2:
                        w_number("Døgnpris (kr)", "airbnb_nightly", step=100)
                    with c3:
                        slider_block("airbnb_occ", "Dekningsgrad", f"{nb(val('airbnb_occ'), 0)} %",
                                     0.0, 100.0, 1.0, "%.0f")
                    w_toggle("La døgnpris følge leieveksten", "airbnb_infl")

                with st.expander("Alternativ A i sammenligningen"):
                    c1, c2, c3 = st.columns([1.2, 1, 1.2], gap="medium")
                    with c1:
                        w_text("Navn", "bench_a_name")
                    with c2:
                        w_number("Årlig avkastning (%)", "bench_a_rate", min_value=0.0, step=0.5,
                                 fmt="%.1f", disabled=bool(val("bench_a_use_cost")))
                    with c3:
                        html('<div style="height: 26px"></div>')
                        w_checkbox("Følg kostnadsveksten", "bench_a_use_cost")

            a, b, c = st.columns([2, 2, 3])
            with a:
                st.button("Tilbake", key="prev_2", on_click=goto, args=(1,), width="stretch")
            with b:
                st.button("Se resultatet", key="next_2", type="primary", on_click=goto, args=(3,), width="stretch")

        # ---------------- STEG 3: Resultatet ----------------
        elif step == 3:
            page_head(
                "Resultatet",
                f'Leilighet på Torshov, 58 m² selveier · kjøpesum <span class="num">{nok(float(val("price")))}</span>',
            )
            html(hero_html(out))
            html(metrics_html(out, metrics))

            c1, c2 = st.columns([1.45, 1], gap="medium")
            with c1:
                with st.container(key="chart_eq"):
                    html(
                        f'<div class="card-head"><h2>Egenkapital mot alternativer</h2>'
                        f'<span>{int(val("years"))} år · start {mill(out["down_payment"])}</span></div>' 
                    )
                    st.plotly_chart(equity_figure(out, baseline, st.session_state["data"]), width="stretch",
                                    config={"displayModeBar": False})
            with c2:
                with st.container(key="chart_cf"):
                    html('<div class="card-head"><h2>Kontantstrøm per år</h2><span>før skatt</span></div>')
                    st.plotly_chart(cashflow_figure(out), width="stretch", config={"displayModeBar": False})

            with st.container(key="insight_card"):
                html('<div class="card-head"><h2>Hva tallene betyr</h2><span>for dine forutsetninger</span></div>')
                html(insight_rows(metrics, out))

            a, b = st.columns([2, 3])
            with a:
                st.button("Juster tallene", key="prev_3", on_click=goto, args=(2,), width="stretch")
            with b:
                st.button("Videre: regler og kilder", key="next_3", type="primary", on_click=goto, args=(4,), width="stretch")

            with st.container(key="tables_card"):
                with st.expander("Detaljerte tabeller og CSV-nedlasting"):
                    amort = out["amortization"].rename(columns={
                        "period": "Måned", "year": "År", "payment": "Betaling", "interest": "Rente",
                        "principal": "Avdrag", "balance": "Restgjeld",
                    })
                    monthly = out["monthly"].rename(columns={
                        "month": "Måned", "year": "År", "rent": "Leieinntekt", "operating_costs": "Driftskostnader",
                        "NOI": "Netto driftsinntekt", "debt_service": "Gjeldsbetjening", "cash_flow": "Kontantstrøm",
                        "loan_balance": "Restgjeld", "property_value": "Eiendomsverdi", "equity": "Egenkapital",
                    })
                    yearly = out["yearly"].rename(columns={
                        "year": "År", "rent": "Leieinntekt", "operating_costs": "Driftskostnader",
                        "NOI": "Netto driftsinntekt", "debt_service": "Gjeldsbetjening", "cash_flow": "Kontantstrøm",
                        "loan_balance": "Restgjeld", "property_value": "Eiendomsverdi", "equity": "Egenkapital",
                    })
                    t1, t2, t3 = st.tabs(["Amortisering (måned)", "Resultat (måned)", "Resultat (år)"])
                    with t1:
                        st.dataframe(amort, hide_index=True, height=300, width="stretch")
                        st.download_button(
                            "Last ned amortisering (CSV)",
                            data=amort.to_csv(index=False).encode("utf-8"),
                            file_name="amortisering.csv", mime="text/csv", key="dl_amort",
                        )
                    with t2:
                        st.dataframe(monthly, hide_index=True, height=340, width="stretch")
                        st.download_button(
                            "Last ned månedstabell (CSV)",
                            data=monthly.to_csv(index=False).encode("utf-8"),
                            file_name="maaned.csv", mime="text/csv", key="dl_month",
                        )
                    with t3:
                        st.dataframe(yearly, hide_index=True, height=300, width="stretch")
                        st.download_button(
                            "Last ned årstabell (CSV)",
                            data=yearly.to_csv(index=False).encode("utf-8"),
                            file_name="aar.csv", mime="text/csv", key="dl_year",
                        )

        # ---------------- STEG 4: Regler og kilder ----------------
        else:
            page_head("Regler og kilder", "Det viktigste fra husleieloven, med kilder for utleiere og leietakere.")

            with st.container(key="role_wrap"):
                w_radio("Hvem gjelder det?", "role", ROLE_OPTIONS)

            role_key = "utleier" if val("role") == "For utleier" else "leietaker"
            items = [r for r in RESSURSER if r["rolle"] in (role_key, "begge")]

            with st.container(key="res_card"):
                html(
                    f'<div class="card-head"><h2>Kilder for {"utleiere" if role_key == "utleier" else "leietakere"}</h2>'
                    f'<span>{len(items)} kilder</span></div>'
                )
                html(resources_html(role_key))

            with st.container(key="rules_card"):
                html('<div class="card-head"><h2>Regler i korte trekk</h2><span>husleieloven</span></div>')
                html(rules_html())

            html(
                '<div class="callout">Generell informasjon, ikke juridisk rådgivning. Sjekk lovteksten på '
                '<a href="https://lovdata.no/dokument/NL/lov/1999-03-26-17" target="_blank" rel="noopener">lovdata.no</a> '
                'og avtalen din. Tvister kan sendes til Husleietvistutvalget på '
                '<a href="https://htu.no/" target="_blank" rel="noopener">htu.no</a>.</div>'
            )

            a, b = st.columns([3, 2])
            with a:
                st.button("Tilbake til resultatet", key="prev_4", on_click=goto, args=(3,), width="stretch")

# --------------------------- Høyre: live sammendrag -------------------------
with right_col:
    with st.container(key="summary_wrap"):
        html(summary_html(out, metrics))
        b1, b2 = st.columns(2)
        with b1:
            st.button("Tilbake", key="sum_prev", on_click=goto,
                      args=(max(1, int(st.session_state.step) - 1),),
                      disabled=st.session_state.step == 1, width="stretch")
        with b2:
            if st.session_state.step == 3:
                next_label, next_step = "Regler og kilder", 4
            elif st.session_state.step == 4:
                next_label, next_step = "Til resultatet", 3
            else:
                next_label, next_step = "Se resultatet", 3
            st.button(next_label, key="sum_next", type="primary", on_click=goto, args=(next_step,), width="stretch")
