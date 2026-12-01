import os, time, html, sqlite3, requests
import pandas as pd, streamlit as st
import plotly.graph_objects as go
from dotenv import load_dotenv

load_dotenv()
st.set_page_config(page_title="SmartAgri Market Intelligence", page_icon="🌾", layout="wide")

GREEN, AMBER, DARK, RED, GREY, SAND = "#2F7D5B", "#E0A526", "#14231F", "#B5443A", "#5B6B65", "#E1DED0"
CYCLE = [GREEN, AMBER, "#3C6E9F", RED, "#7B5EA7", "#2A9D8F", "#8D6E63", "#546E7A"]

st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700;800&display=swap');
html, body, [class*="css"], .stApp {font-family: 'Plus Jakarta Sans', 'Segoe UI', sans-serif;}
#MainMenu {visibility: hidden;} footer {visibility: hidden;} header[data-testid="stHeader"] {background: transparent;}
.stApp {background: radial-gradient(circle at 12% 8%, rgba(47,125,91,.14), transparent 38%), radial-gradient(circle at 92% 4%, rgba(224,165,38,.16), transparent 34%), radial-gradient(circle at 80% 95%, rgba(60,110,159,.08), transparent 40%), linear-gradient(180deg,#F8F6EE 0%,#EDF2EA 100%); background-attachment: fixed;}
.block-container {padding-top: 1.6rem; max-width: 1240px;}
[data-testid="stSidebar"] {background: linear-gradient(180deg,#10201B 0%,#1B3A2E 100%);}
[data-testid="stSidebar"] * {color: #E6F0EA !important;}
[data-testid="stSidebar"] a {border-radius: 10px;}
[data-testid="stSidebar"] a:hover {background: rgba(255,255,255,.08);}
h1, h2, h3 {color: #14231F; letter-spacing: -0.01em; font-weight: 800;}
@keyframes rise {from {opacity:0; transform: translateY(14px);} to {opacity:1; transform: translateY(0);}}
@keyframes drift {0% {background-position: 0% 50%;} 50% {background-position: 100% 50%;} 100% {background-position: 0% 50%;}}
.hero {position:relative; overflow:hidden; background: linear-gradient(120deg,#10201B,#1F5A42,#2F7D5B,#1F5A42); background-size: 300% 300%; animation: drift 14s ease infinite, rise .6s ease both; padding:38px 42px; border-radius:22px; margin-bottom:26px; box-shadow: 0 18px 40px rgba(20,35,31,.22);}
.hero:before {content:""; position:absolute; right:-60px; top:-70px; width:300px; height:300px; border-radius:50%; background: radial-gradient(circle, rgba(224,165,38,.55), transparent 65%);}
.hero:after {content:""; position:absolute; right:140px; bottom:-120px; width:260px; height:260px; border-radius:50%; background: radial-gradient(circle, rgba(255,255,255,.14), transparent 65%);}
.hero h1 {position:relative; color:#FFFDF5; font-size:2.35rem; font-weight:800; margin:0 0 8px 0; padding:0;}
.hero p {position:relative; color:#D9E8DF; font-size:1.06rem; margin:0; max-width:760px; line-height:1.55;}
.chips {position:relative; margin-top:16px;}
.chip {display:inline-block; background:rgba(255,255,255,.14); border:1px solid rgba(255,255,255,.25); color:#F2F7F3; padding:4px 13px; border-radius:999px; font-size:.8rem; font-weight:600; margin:0 8px 6px 0; backdrop-filter: blur(4px);}
.card {background: rgba(255,255,255,.86); backdrop-filter: blur(6px); border:1px solid rgba(225,222,208,.9); border-left:5px solid #2F7D5B; border-radius:16px; padding:20px 22px; height:100%; box-shadow: 0 6px 20px rgba(20,35,31,.06); transition: transform .2s ease, box-shadow .2s ease; animation: rise .5s ease both;}
.card:hover {transform: translateY(-4px); box-shadow: 0 14px 30px rgba(20,35,31,.13);}
.card h4 {margin:0 0 8px 0; color:#2F7D5B; font-weight:800;} .card p {margin:0; color:#33433D; line-height:1.55;}
.price {font-size:3rem; font-weight:800; color:#14231F; line-height:1.15;}
.badge {display:inline-block; padding:3px 12px; border-radius:999px; font-size:.85rem; font-weight:700; margin-left:8px; vertical-align:middle;}
.live {background:#DFF2E8; color:#1B6B45;} .stale {background:#FBE9C6; color:#7A5200;} .warn {background:#F8D9D4; color:#8A2B1E;}
.kpi {background: rgba(255,255,255,.88); border:1px solid rgba(225,222,208,.9); border-top:4px solid #E0A526; border-radius:14px; padding:14px 18px; box-shadow: 0 4px 14px rgba(20,35,31,.06); transition: transform .2s ease; animation: rise .5s ease both;}
.kpi:hover {transform: translateY(-3px);}
.kpi .v {font-size:1.5rem; white-space:nowrap; font-weight:800; color:#14231F; line-height:1.2;} .kpi .l {color:#5B6B65; font-size:.82rem; margin-top:2px;}
.flow {display:flex; align-items:stretch; gap:10px; flex-wrap:wrap; margin:8px 0 24px;}
.step {flex:1; min-width:150px; background: rgba(255,255,255,.88); border:1px solid #E1DED0; border-radius:14px; padding:14px 16px; box-shadow: 0 4px 14px rgba(20,35,31,.05); transition: transform .2s ease;}
.step:hover {transform: translateY(-3px);}
.step b {display:block; color:#2F7D5B; margin-bottom:4px;} .step span {font-size:.85rem; color:#33433D;}
.arrow {align-self:center; color:#E0A526; font-size:1.5rem; font-weight:800;}
[data-testid="stPlotlyChart"] {background: rgba(255,255,255,.80); border:1px solid rgba(225,222,208,.9); border-radius:16px; padding:6px; box-shadow: 0 4px 16px rgba(20,35,31,.05);}
[data-testid="stDataFrame"] {border-radius:12px; overflow:hidden;}
.stButton > button, .stDownloadButton > button {background:#2F7D5B; color:white; border:0; border-radius:10px; font-weight:700; padding:.5rem 1.1rem;}
.stButton > button:hover, .stDownloadButton > button:hover {background:#256448; color:white;}
</style>""", unsafe_allow_html=True)


# ---------- small UI helpers ----------
def hero(title, sub, chips=None):
    c = "".join(f'<span class="chip">{x}</span>' for x in (chips or []))
    st.markdown(f'<div class="hero"><h1>{title}</h1><p>{sub}</p><div class="chips">{c}</div></div>', unsafe_allow_html=True)

def kpi(col, value, label):
    col.markdown(f'<div class="kpi"><div class="v">{value}</div><div class="l">{label}</div></div>', unsafe_allow_html=True)

def card(col, title, body):
    col.markdown(f'<div class="card"><h4>{title}</h4><p>{body}</p></div>', unsafe_allow_html=True)

def flow(steps):
    items = '<div class="arrow">&rarr;</div>'.join(f'<div class="step"><b>{t}</b><span>{d}</span></div>' for t, d in steps)
    st.markdown(f'<div class="flow">{items}</div>', unsafe_allow_html=True)


# ---------- chart helpers ----------
def _base(fig, h=360, title=None):
    fig.update_layout(height=h, margin=dict(l=10, r=10, t=60 if title else 24, b=10),
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(family="Segoe UI, Inter, sans-serif", color=DARK),
                      legend=dict(orientation="h", x=1, xanchor="right", y=1.03, yanchor="bottom"), hoverlabel=dict(bgcolor="white"))
    if title:
        fig.update_layout(title=dict(text=title, font=dict(size=16, color=DARK)))
    fig.update_xaxes(gridcolor=SAND, zeroline=False)
    fig.update_yaxes(gridcolor=SAND, zeroline=False)
    return fig

def bar_compare(s, highlight=None, title=None):
    s = s.sort_values()
    colors = [AMBER if i == highlight else GREEN for i in s.index]
    fig = go.Figure(go.Bar(x=s.values, y=[str(i) for i in s.index], orientation="h", marker_color=colors,
                           hovertemplate="%{y}: Rs %{x:,.0f}<extra></extra>"))
    fig.update_xaxes(title="Rs per quintal")
    return _base(fig, max(300, 26 * len(s) + 80), title)

def lines(wide, title=None):
    fig = go.Figure()
    for i, c in enumerate(wide.columns):
        fig.add_trace(go.Scatter(x=wide.index, y=wide[c], name=str(c), mode="lines",
                                 line=dict(color=CYCLE[i % len(CYCLE)], width=2)))
    fig.update_yaxes(title="Rs per quintal")
    return _base(fig, 380, title)

def fan(o, h=7, title=None):
    x = o.index + pd.Timedelta(days=h)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=x, y=o["p_hi"], line=dict(width=0), hoverinfo="skip", showlegend=False))
    fig.add_trace(go.Scatter(x=x, y=o["p_lo"], fill="tonexty", fillcolor="rgba(47,125,91,0.18)",
                             line=dict(width=0), name="80% interval", hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=x, y=o["p_med"], line=dict(color=GREEN, width=2), name="Forecast"))
    fig.add_trace(go.Scatter(x=x, y=o["actual"], line=dict(color=DARK, width=1.5), name="Actual"))
    fig.update_yaxes(title="Rs per quintal")
    return _base(fig, 380, title)

def grouped(res, ycol, lo, hi, ytitle, title, ref=None, rng=None):
    fig = go.Figure()
    for h, col in ((7, GREEN), (14, AMBER)):
        x = res[res.h == h].sort_values("market")
        fig.add_trace(go.Bar(name=f"{h} day", x=x["market"], y=x[ycol], marker_color=col,
                             error_y=dict(type="data", symmetric=False, array=(x[hi] - x[ycol]).clip(lower=0),
                                          arrayminus=(x[ycol] - x[lo]).clip(lower=0), color=GREY, thickness=1.2)))
    if ref is not None:
        fig.add_hline(y=ref[0], line_dash="dash", line_color=RED if ref[0] else DARK, annotation_text=ref[1])
    fig.update_layout(barmode="group")
    fig.update_yaxes(title=ytitle, range=rng)
    return _base(fig, 380, title)

def gain_chart(res, title=None):
    return grouped(res, "gain_pts", "gain_lo", "gain_hi", "Error reduction vs naive (points)", title, ref=(0, "no gain"))

def coverage_chart(res, title=None):
    return grouped(res, "cov_rolling_%", "cov_lo", "cov_hi", "Interval coverage (%)", title, ref=(80, "target 80%"), rng=[0, 105])

def option_chart(rec):
    lab = rec["market"].astype(str) + " / " + rec["sell_after_days"].astype(int).astype(str) + "d"
    fig = go.Figure()
    fig.add_trace(go.Bar(name="Expected net", x=lab, y=rec["exp_net_per_qtl"], marker_color=GREEN))
    fig.add_trace(go.Bar(name="Worst case", x=lab, y=rec["worst_net_per_qtl"], marker_color=AMBER))
    fig.update_layout(barmode="group")
    fig.update_yaxes(title="Net Rs per quintal")
    return _base(fig, 340)


# ---------- database helpers ----------
DB = "data/mandi.db"

def db_ok():
    return os.path.exists(DB)

def _open():
    c = sqlite3.connect(DB, check_same_thread=False)
    best, n = None, -1
    for (t,) in c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'").fetchall():
        k = c.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0]
        if k > n:
            best, n = t, k
    if not best:
        c.close(); return None, None, None
    cols = [r[1] for r in c.execute(f'PRAGMA table_info("{best}")')]
    pick = lambda *k: next((x for x in cols if any(y in x.lower() for y in k)), None)
    return c, best, {"D": pick("date"), "M": pick("market"), "C": pick("commodity"), "S": pick("state"), "P": pick("modal")}

def parse_dates(s):
    s = s.astype(str)
    d = pd.to_datetime(s, errors="coerce", format="ISO8601")
    bad = d.isna()
    if bad.any():
        d[bad] = pd.to_datetime(s[bad], errors="coerce", format="%d/%m/%Y")
    return d

@st.cache_data(ttl=300)
def db_summary():
    if not db_ok():
        return None
    c, t, m = _open()
    if not c or not all([m["C"], m["M"], m["D"]]):
        return None
    r = c.execute(f'SELECT COUNT(*), COUNT(DISTINCT "{m["C"]}"), COUNT(DISTINCT "{m["M"]}"), COUNT(DISTINCT "{m["D"]}"), MAX("{m["D"]}") FROM "{t}"').fetchone()
    c.close()
    return dict(rows=r[0], commodities=r[1], markets=r[2], days=r[3], last=r[4])

@st.cache_data(ttl=600)
def db_commodities():
    if not db_ok():
        return []
    c, t, m = _open()
    if not c or not m["C"]:
        return []
    out = [r[0] for r in c.execute(f'SELECT DISTINCT "{m["C"]}" FROM "{t}" ORDER BY 1') if r[0]]
    c.close()
    return out

@st.cache_data(ttl=600)
def db_commodity_df(name):
    if not db_ok():
        return pd.DataFrame()
    c, t, m = _open()
    if not c or not all([m["C"], m["M"], m["D"], m["P"]]):
        return pd.DataFrame()
    d = pd.read_sql_query(f'SELECT * FROM "{t}" WHERE "{m["C"]}" = ?', c, params=(name,))
    c.close()
    out = pd.DataFrame({"date": parse_dates(d[m["D"]]), "market": d[m["M"]],
                        "modal": pd.to_numeric(d[m["P"]], errors="coerce")})
    out["state"] = d[m["S"]] if m["S"] else ""
    for k in ("variety", "grade"):
        out[k] = d[k] if k in d else ""
    return out.dropna(subset=["date", "modal"])



def market_map(r):
    try:
        from src.casestudy import COORDS
        import numpy as np
        x = r[r.h == 14].copy()
        pts = []
        for _, row in x.iterrows():
            k = str(row["market"]).upper()
            v = COORDS.get(k) or COORDS.get(row["market"])
            if v:
                pts.append((row["market"], float(v[0]), float(v[1]), float(row["gain_pts"])))
        if not pts:
            return
        d = pd.DataFrame(pts, columns=["market", "lat", "lon", "gain"])
        f = go.Figure(go.Scattergeo(lat=d.lat, lon=d.lon, text=d.market, mode="markers+text", textposition="top center",
                                    marker=dict(size=16 + 4 * d.gain.abs().clip(upper=5), color=d.gain, colorscale=[[0, RED], [0.5, "#F2E9C9"], [1, GREEN]],
                                                cmid=0, line=dict(width=1, color="white"), colorbar=dict(title="gain (pts)")),
                                    hovertemplate="%{text}<br>14 day gain vs naive: %{marker.color:+.2f} pts<extra></extra>"))
        f.update_geos(scope="asia", center=dict(lat=24, lon=79), projection_scale=3.6, showcountries=True, countrycolor="#B9C4BC",
                      showland=True, landcolor="#F3F0E4", showocean=True, oceancolor="#E2EEF3", bgcolor="rgba(0,0,0,0)", showframe=False)
        st.subheader("Where the model helps (14 day forecast, per market)")
        st.plotly_chart(_base(f, 460), width="stretch")
    except Exception:
        pass

# ---------- page: overview ----------
def page_home():
    hero("Smart Agri Market Intelligence",
         "Real mandi prices, forecasts with honest uncertainty, and selling advice for farmers. Final-year major project, IILM University.",
         ["Live government data", "All commodities", "Calibrated 80% intervals", "Cost-aware decisions", "Real-data evaluation"])
    s = db_summary()
    k = st.columns(5)
    if s:
        kpi(k[0], f"{s['rows']:,}", "price quotes collected")
        kpi(k[1], f"{s['commodities']}", "commodities")
        kpi(k[2], f"{s['markets']:,}", "markets")
        kpi(k[3], f"{s['days']}", "days collected")
        kpi(k[4], str(s["last"])[:10], "latest data")
    else:
        st.info("No database yet. Run python collect_all.py once to start collecting real prices.")

    st.subheader("How it works")
    flow([("Collect", "Government mandi feed every night, every commodity"),
          ("Clean", "Unusual quotes flagged against the market's own range"),
          ("Forecast", "Quantile boosting with a conformal 80% range"),
          ("Decide", "Net profit after transport, storage, spoilage"),
          ("Advise", "Dashboard for farmers and evaluators")])
    a, b, c = st.columns(3)
    card(a, "Real prices, live", "Today's quote from the government mandi feed for any commodity, with stale-data and outlier warnings.")
    card(b, "Forecast with uncertainty", "Not just one number: a price range that is checked against what actually happened.")
    card(c, "Where and when to sell", "Every option is scored on money in hand after costs and risk, tuned to how cautious the farmer is.")

    st.subheader("Evaluation on real history")
    st.caption("Onion, daily prices 2020 to 2022, markets within 400 km of Aligarh. Scored on real quotes only. Error bars are 95% block-bootstrap intervals.")
    p = "outputs/real/eval_all_markets.csv"
    if os.path.exists(p):
        r = pd.read_csv(p)
        k = st.columns(4)
        for col, h in zip(k[:2], (7, 14)):
            x = r[r.h == h]
            kpi(col, f"{int((x.gain_pts > 0).sum())} of {len(x)}", f"markets where the model beats naive ({h} day)")
        for col, h in zip(k[2:], (7, 14)):
            x = r[r.h == h]
            kpi(col, f"{x['cov_rolling_%'].mean():.1f}%", f"mean interval coverage ({h} day, target 80%)")
        st.write("")
        l, rt = st.columns(2)
        l.plotly_chart(gain_chart(r, "Error reduction vs naive forecast"), width="stretch")
        rt.plotly_chart(coverage_chart(r, "80% interval coverage"), width="stretch")
        market_map(r)
        st.caption("Preliminary: bars whose error bars cross zero are not yet statistically proven. More history is being added.")
        ab = "outputs/real/ablation_weather.csv"
        if os.path.exists(ab):
            with st.expander("Does real rainfall help the forecast?"):
                st.plotly_chart(gain_chart(pd.read_csv(ab), "Error reduction from adding rainfall"), width="stretch")
    else:
        st.info("Run python eval_all.py to generate these results.")
    with st.expander("Nightly collector status"):
        if os.path.exists("snapshot.log"):
            st.code("".join(open("snapshot.log", errors="ignore").readlines()[-12:]) or "(empty)")
        else:
            st.write("No snapshot.log yet.")


# ---------- page: live price ----------
KEY = os.getenv("DATAGOV_API_KEY")
URL = "https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070"
HDR = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/124 Safari/537.36", "Accept": "application/json"}

def api_get(params):
    err = "unknown error"
    for t in range(3):
        try:
            r = requests.get(URL, params=params, headers=HDR, timeout=(8, 40))
            if r.status_code == 200:
                return r.json().get("records", []), None
            err = f"HTTP {r.status_code}"
        except Exception as e:
            err = type(e).__name__
        time.sleep(1.5 * (t + 1))
    return None, err

@st.cache_data(ttl=600, show_spinner=False)
def fetch_live(commodity):
    if not KEY:
        raise RuntimeError("DATAGOV_API_KEY is missing in .env")
    rows, off = [], 0
    while off < 10000:
        rec, err = api_get({"api-key": KEY, "format": "json", "limit": 1000, "offset": off, "filters[commodity]": commodity})
        if rec is None:
            raise RuntimeError(err)
        rows += rec
        if len(rec) < 1000:
            break
        off += 1000
    df = pd.DataFrame(rows)
    if not df.empty:
        try:
            from src import db
            db.upsert(df.copy(), "live_lookup")
        except Exception:
            pass
    return df

def norm_live(df):
    o = pd.DataFrame({"state": df.get("state", ""), "market": df.get("market", ""),
                      "variety": df.get("variety", ""), "grade": df.get("grade", ""),
                      "min": pd.to_numeric(df.get("min_price"), errors="coerce"),
                      "modal": pd.to_numeric(df.get("modal_price"), errors="coerce"),
                      "max": pd.to_numeric(df.get("max_price"), errors="coerce"),
                      "date": pd.to_datetime(df.get("arrival_date"), dayfirst=True, errors="coerce")})
    return o.dropna(subset=["modal", "date"])

def page_live():
    st.title("Live mandi price")
    st.caption("Real quotes from the government mandi feed (data.gov.in), in Rs per quintal as reported.")
    names = db_commodities()
    options = names or ["Onion", "Potato", "Tomato", "Wheat"]
    crop = st.selectbox("Commodity", options, index=options.index("Onion") if "Onion" in options else 0)
    df, err, mode = None, None, "live"
    try:
        with st.spinner("Fetching live prices..."):
            raw = fetch_live(crop)
        if raw.empty:
            err = "the feed has no quotes for this commodity today"
        else:
            df = norm_live(raw)
    except Exception as e:
        err = str(e)
    if df is None or df.empty:
        st.warning(f"Live feed unavailable ({err}). Showing the last stored prices if we have any.")
        df = db_commodity_df(crop)
        mode = "stored"
    if df.empty:
        st.info("No prices found for this commodity."); st.stop()
    df = df[df["date"] == df.groupby("market")["date"].transform("max")]
    states = sorted(s for s in df["state"].dropna().unique() if s)
    c1, c2 = st.columns(2)
    sel_state = c1.selectbox("State", ["All states"] + states)
    pool = df if sel_state == "All states" else df[df["state"] == sel_state]
    sel_market = c2.selectbox("Market", sorted(pool["market"].dropna().unique()))
    rows = pool[pool["market"] == sel_market]
    price = float(rows["modal"].median())
    date = rows["date"].max()
    today = pd.Timestamp.now(tz="Asia/Kolkata").tz_localize(None).normalize()
    age = max((today - date).days, 0)
    med = float(pool["modal"].median())
    suspect = len(pool) >= 5 and (price > 2 * med or price < 0.5 * med)
    badge = '<span class="badge live">LIVE</span>' if (mode == "live" and age <= 1) else f'<span class="badge stale">{age} days old</span>'
    if suspect:
        badge += '<span class="badge warn">Unusual quote</span>'
    lo_p = rows["min"].min() if "min" in rows else float("nan")
    hi_p = rows["max"].max() if "max" in rows else float("nan")
    st.markdown(f'<div class="card"><h4>{html.escape(str(sel_market))} &middot; {html.escape(str(crop))}</h4>'
                f'<div class="price">Rs {price:,.0f}<span style="font-size:1.1rem;font-weight:400"> per quintal</span>{badge}</div>'
                f'<p>Quote date {date.date()} &middot; min Rs {lo_p:,.0f} &middot; max Rs {hi_p:,.0f}</p></div>', unsafe_allow_html=True)
    if suspect:
        st.warning(f"This price is far from the typical Rs {med:,.0f} for {sel_state}. Treat it with caution.")
    mm = pool.groupby("market")["modal"].median().sort_values(ascending=False)
    if len(mm) > 1:
        rank = int(list(mm.index).index(sel_market)) + 1
        st.write(f"Ranks **#{rank} of {len(mm)}** markets in {sel_state if sel_state != 'All states' else 'India'}, "
                 f"{(price / med - 1) * 100:+.0f}% versus the median of Rs {med:,.0f}.")
        st.subheader("Comparison with other markets")
        st.plotly_chart(bar_compare(mm.head(15), highlight=sel_market), width="stretch")
    with st.expander("All quotes for this market"):
        st.dataframe(rows[[c for c in ("variety", "grade", "min", "modal", "max") if c in rows]], hide_index=True, width="stretch")


# ---------- page: price board ----------
def page_board():
    st.title("All-commodity price board")
    st.caption("Prices collected nightly from the government mandi feed, Rs per quintal as reported. "
               "Quotes far from the day's median are flagged and left out of rankings. Varieties and grades are mixed.")
    names = db_commodities()
    if not names:
        st.error("Database is empty. Run: python collect_all.py"); return
    crop = st.selectbox("Commodity (type to search)", names, index=names.index("Onion") if "Onion" in names else 0)
    d = db_commodity_df(crop)
    d = d[d["modal"] > 0].copy()
    if d.empty:
        st.warning("No data for this commodity yet."); return
    med = d.groupby("date")["modal"].transform("median")
    cnt = d.groupby("date")["modal"].transform("count")
    d["suspect"] = (cnt >= 10) & ((d["modal"] > 2 * med) | (d["modal"] < 0.5 * med))
    last = d["date"].max()
    today = d[d["date"] == last]
    good = today[~today["suspect"]]
    a, b, c, e = st.columns(4)
    kpi(a, str(last.date()), "latest date")
    kpi(b, int(today["market"].nunique()), "markets reporting")
    kpi(c, f"{good['modal'].median():,.0f}" if len(good) else "n/a", "median price (Rs/qtl)")
    kpi(e, int(today["suspect"].sum()), "quotes flagged")
    st.write("")
    if d["state"].astype(str).str.len().gt(0).any():
        st.subheader("By state")
        g = (good.groupby("state")["modal"].agg(median="median", lowest="min", highest="max", quotes="count")
             .sort_values("median", ascending=False).round(0))
        st.dataframe(g, width="stretch")
    mm = good.groupby("market")["modal"].median().sort_values().round(0).reset_index()
    l, r = st.columns(2)
    l.subheader("Highest-priced markets")
    l.dataframe(mm.tail(10).iloc[::-1], width="stretch", hide_index=True)
    r.subheader("Lowest-priced markets")
    r.dataframe(mm.head(10), width="stretch", hide_index=True)
    st.subheader("National median price over time")
    h = d[~d["suspect"]].groupby("date")["modal"].median()
    if len(h) > 1:
        st.plotly_chart(lines(h.to_frame("Median price")), width="stretch")
    else:
        st.info("Only one day of data so far. This chart grows every night as the collector runs.")


# ---------- page: market explorer ----------
@st.cache_resource(show_spinner="Loading real history...")
def load_hist():
    from src import casestudy
    S, crops, missing = casestudy.setup()
    return S, crops

def page_explorer():
    st.title("Market explorer (real history)")
    st.caption("Real daily mandi prices from public archives. Gaps up to 7 days are interpolated. Data ends where shown.")
    try:
        S, crops = load_hist()
    except Exception as e:
        st.error(f"Could not load history: {e}"); return
    if not crops:
        st.error("No crop data found in data/real."); return
    import src.config as C
    crop = st.selectbox("Crop", crops)
    mk = sorted(m for (c, m) in S if c == crop)
    sel = st.multiselect("Markets", mk, default=mk[:4])
    if not sel:
        st.info("Pick at least one market."); return
    px = lambda m: pd.Series(S[(crop, m)]["modal_price"].to_numpy(), index=S[(crop, m)].index)
    wide = pd.concat({m: px(m) for m in sel}, axis=1, sort=True)
    lo, hi = wide.index.min().date(), wide.index.max().date()
    rng = st.slider("Date range", lo, hi, (lo, hi))
    wide = wide.loc[str(rng[0]):str(rng[1])]
    st.subheader("Price per quintal (Rs)")
    st.plotly_chart(lines(wide), width="stretch")
    cols = st.columns(len(sel))
    for col, m in zip(cols, sel):
        s = wide[m].dropna()
        if len(s) > 31:
            col.metric(m, f"Rs {s.iloc[-1]:.0f}", f"{(s.iloc[-1] / s.iloc[-31] - 1) * 100:+.1f}% vs 30 days")
    st.subheader("Seasonality: average price by month (1.0 = overall average)")
    m0 = st.selectbox("Market for seasonality", sel)
    s = px(m0)
    st.bar_chart((s.groupby(s.index.month).mean() / s.mean()).rename("price index"))
    if (crop, C.HOME) in S:
        st.subheader(f"Price gap versus {C.HOME} (positive = higher than home)")
        gap = wide.sub(px(C.HOME).reindex(wide.index), axis=0).drop(columns=[C.HOME], errors="ignore")
        if gap.shape[1]:
            st.plotly_chart(lines(gap), width="stretch")


# ---------- page: forecast and decision ----------
def _sane(S, c, mk, home):
    # data-quality guard: drop markets whose latest price is stale or implausible, so one bad record cannot drive the advice
    import numpy as np
    if len(mk) < 3:
        return list(mk), {}
    ref = S[(c, home)].index[-1] if (c, home) in S else max(S[(c, m)].index[-1] for m in mk)
    last = {m: float(S[(c, m)]["modal_price"].iloc[-1]) for m in mk}
    med = float(np.median(list(last.values())))
    keep, flags = [], {}
    for m in mk:
        s = S[(c, m)]["modal_price"].astype(float)
        p = last[m]
        if m == home:
            keep.append(m)
        elif (ref - S[(c, m)].index[-1]).days > 10:
            flags[m] = f"its data ends on {S[(c, m)].index[-1].date()}, older than the other markets"
        elif p > 2.0 * med or p < med / 2.0:
            flags[m] = f"its latest price Rs {p:,.0f} is far from the typical Rs {med:,.0f}, so it looks like a data error"
        elif p > 1.8 * float(s.tail(30).median()):
            flags[m] = f"its latest price Rs {p:,.0f} jumped far above its own recent level (Rs {s.tail(30).median():,.0f})"
        else:
            keep.append(m)
    return (keep, flags) if len(keep) >= 2 else (list(mk), {})


@st.cache_resource(show_spinner="Training models on real history. The first load takes a minute or two...")
def load_forecasts():
    from src import casestudy
    import src.config as C
    S, crops, missing = casestudy.setup()
    from src.forecast import run_forecasts
    from src.decision import HORIZONS
    data = {}
    for c in crops:
        mk = [m for m in C.MARKETS if (c, m) in S]
        if C.HOME not in mk or len(mk) < 2:
            continue
        mk, _ = _sane(S, c, mk, C.HOME)
        fc = {(m, h): run_forecasts(S[(c, m)], h) for m in mk for h in HORIZONS}
        data[c] = (mk, fc, S[(c, C.HOME)].index[-1].date())
    return data

def _crop_pick(col, data, key):
    opts = list(data) + [c for c in db_commodities() if c not in data] if db_ok() else list(data)
    return col.selectbox("Crop", opts, key=key, format_func=lambda c: c if c in data else c + "  (history building)")

def _no_forecast(crop):
    df = db_commodity_df(crop)
    n = int(df.date.nunique()) if not df.empty else 0
    need = 730
    st.markdown(f"""<div style="background:#fff;border-radius:20px;padding:22px 26px;box-shadow:0 4px 20px rgba(20,35,31,.08);border-left:8px solid {AMBER}">
      <div style="font-size:1.5rem;font-weight:800;color:{DARK}">No forecast for {crop} yet</div>
      <div style="color:{GREY};margin-top:6px">A forecast model must be trained and tested on real price history. We have collected <b>{n} day(s)</b> of {crop} prices so far; the models need about <b>{need} days (2 years)</b> to be trained and tested honestly. Onion has this history, so it has full forecasts, decisions and health checks.</div></div>""", unsafe_allow_html=True)
    st.progress(min(1.0, n / need), text=f"History collected: {n} of {need} days")
    if not df.empty:
        last = df[df.date == df.date.max()]
        st.info(f"Meanwhile, today's reported price for {crop}: middle price Rs {last.modal.median():,.0f} per quintal across {last.market.nunique()} markets. Open the Farmer assistant for the best markets today.")
    st.caption("Why not forecast anyway? A model trained on a few weeks would look accurate on the data it has seen and fail on new prices. We prefer no forecast to a misleading one. Adding a crop's multi-year history (for example a CEDA download) makes it appear here automatically once it is added to the case study.")


def page_forecast():
    hero("Forecast and selling decision",
         "The model forecasts the price with an 80% range, then ranks where and when to sell after transport, storage and spoilage.")
    st.info("Historical case study: real daily prices up to the date shown, not today's prices. Costs and distances are placeholder assumptions.")
    try:
        data = load_forecasts()
    except Exception as e:
        st.error(f"Could not build forecasts: {e}"); return
    if not data:
        st.error("No crop has enough real history yet. Check data/real and src/config.py (ASSUMP)."); return
    import src.config as C
    from src.forecast import metrics
    from src.decision import recommend
    x1, x2, x3 = st.columns(3)
    crop = _crop_pick(x1, data, "fc_crop")
    if crop not in data:
        _no_forecast(crop); return
    qty = x2.number_input("Quantity (quintals)", 1, 5000, 50)
    lam = x3.slider("Caution (0 = chase profit, 1 = play safe)", 0.0, 1.0, 0.5, 0.05)
    mk, fc, last_date = data[crop]
    st.caption(f"Home market: {C.HOME}. Data as of {last_date}. Markets considered: {', '.join(mk)}.")
    price_now = {m: fc[(m, 7)]["last"][0] for m in mk}
    latest = {k: v["last"][1:] for k, v in fc.items()}
    rec = recommend(crop, qty, mk, price_now, latest, lam=lam).head(6)
    best = rec.iloc[0]
    st.markdown(
        f'<div class="card"><h4>Recommended</h4>'
        f'<div class="price">{best["market"]}<span style="font-size:1.2rem;font-weight:400"> sell after {int(best["sell_after_days"])} days</span></div>'
        f'<p>Expected net Rs {best["exp_net_per_qtl"]:,.0f} per quintal &middot; worst case Rs {best["worst_net_per_qtl"]:,.0f} '
        f'&middot; about Rs {best["expected_total_Rs"]:,.0f} for {qty} quintals</p></div>', unsafe_allow_html=True)
    st.write("")
    st.plotly_chart(option_chart(rec), width="stretch")
    with st.expander("Full table of options"):
        st.dataframe(rec, width="stretch", hide_index=True)
    t7, t14 = st.tabs(["7 day forecast", "14 day forecast"])
    for tab, h in ((t7, 7), (t14, 14)):
        with tab:
            o = fc[(C.HOME, h)]["out"].tail(220)
            st.plotly_chart(fan(o, h, f"{crop} at {C.HOME}: {h} day forecast against what happened"), width="stretch")
            st.caption("How accurate has it been on past data?")
            st.dataframe(pd.DataFrame([metrics(fc[(C.HOME, h)]["out"])]).round(2), hide_index=True, width="stretch")


# ---------- page: about ----------
def page_about():
    st.title("About this system")
    st.markdown("""
**Smart Agri Market Intelligence Platform** helps a farmer decide where and when to sell.

**Data.** Live prices come from the government mandi feed (data.gov.in). History comes from public Agmarknet-based archives and a nightly collection made by this system. Quotes far from the day's range are flagged.

**Forecast.** Quantile gradient boosting predicts the 7 and 14 day price change with an 80% range, calibrated with a rolling conformal method. Real rainfall is an input.

**Decision.** Each option (market, days to wait) is scored on net money after transport, storage, spoilage and commission, and can be tuned for risk.

**Limits (please read).**
- Forecast results are preliminary: the gain over a simple baseline is not yet statistically proven.
- Costs and distances are placeholder assumptions.
- Historical pages use data that ends in 2022. Only the live pages use today's data.
- This is decision support, not financial advice.
""")



# ---------- page: market pulse ----------
@st.cache_data(ttl=600)
def pulse_table():
    if not db_ok():
        return pd.DataFrame()
    c, t, m = _open()
    if not c or not all([m["C"], m["M"], m["D"], m["P"]]):
        return pd.DataFrame()
    d = pd.read_sql_query(f'SELECT "{m["C"]}" c, "{m["M"]}" m, "{m["D"]}" d, "{m["P"]}" p' + (f', "{m["S"]}" s' if m["S"] else "") + f' FROM "{t}"', c)
    c.close()
    d["d"] = parse_dates(d["d"]); d["p"] = pd.to_numeric(d["p"], errors="coerce")
    if "s" not in d: d["s"] = ""
    return d.dropna(subset=["d", "p"]).query("p > 0")

def page_pulse():
    hero("Market pulse", "What is moving in Indian mandis right now: biggest price changes, state comparison, and whether today's price is high or low.")
    d = pulse_table()
    if d.empty:
        st.info("No data yet. Run python collect_all.py."); return
    g = d.groupby(["c", "d"])["p"].agg(med="median", n="count").reset_index()
    rows = []
    for c, x in g.groupby("c"):
        x = x[x.n >= 5].sort_values("d")
        if len(x) >= 2:
            a, b = x.iloc[-2], x.iloc[-1]
            rows.append((c, b.med, (b.med / a.med - 1) * 100, b.n, str(b.d.date())))
    mv = pd.DataFrame(rows, columns=["commodity", "price_now", "change_pct", "markets", "date"])
    mv = mv[mv.change_pct.abs() < 60]
    st.subheader("Biggest movers since the previous collection")
    if mv.empty:
        st.info("Need at least two collected days to show movers.")
    else:
        l, r = st.columns(2)
        up = mv.nlargest(8, "change_pct").sort_values("change_pct")
        dn = mv.nsmallest(8, "change_pct").sort_values("change_pct", ascending=False)
        for col, x, color, ttl in ((l, up, GREEN, "Rising"), (r, dn, RED, "Falling")):
            f = go.Figure(go.Bar(x=x.change_pct, y=x.commodity, orientation="h", marker_color=color,
                                 hovertemplate="%{y}: %{x:+.1f}%<extra></extra>"))
            f.update_xaxes(title="Change in national median (%)")
            col.plotly_chart(_base(f, 330, ttl), width="stretch")
        st.download_button("Download movers (CSV)", mv.round(2).to_csv(index=False), "movers.csv", "text/csv")
    st.subheader("Compare states and judge today's price")
    names = sorted(d["c"].unique())
    crop = st.selectbox("Commodity", names, index=names.index("Onion") if "Onion" in names else 0, key="pulse_crop")
    x = d[d.c == crop]
    last = x.d.max()
    today = x[x.d == last]
    med = today.p.median()
    today = today[(today.p < 2 * med) & (today.p > 0.5 * med)]
    stt = today[today.s.astype(str) != ""].groupby("s")["p"].median().sort_values()
    if len(stt) > 1:
        st.plotly_chart(bar_compare(stt.tail(20), title=f"{crop}: median price by state on {last.date()}"), width="stretch")
    mk = sorted(x.m.unique())
    m = st.selectbox("Your market", mk, key="pulse_mkt")
    hist = x[x.m == m].groupby("d")["p"].median()
    if len(hist) < 7:
        st.info(f"Only {len(hist)} days of history for this market so far. The high/low verdict unlocks after 7 days and gets better every night.")
    else:
        now = hist.iloc[-1]
        pct = (hist <= now).mean() * 100
        verdict = "HIGH: a good time to sell" if pct >= 75 else ("LOW: consider waiting" if pct <= 25 else "NORMAL")
        k = st.columns(3)
        kpi(k[0], f"Rs {now:,.0f}", f"latest price at {m}")
        kpi(k[1], f"{pct:.0f}th", f"percentile of its own {len(hist)}-day history")
        kpi(k[2], verdict.split(":")[0], verdict.split(": ")[-1] if ":" in verdict else "within its usual range")
        st.plotly_chart(lines(hist.to_frame(m)), width="stretch")
    st.caption("Based on prices this system has collected. It is a guide, not a guarantee.")


# ---------- page: research results ----------
def _pool(df, h):
    import numpy as np
    from math import comb
    g = df[df.h == h].gain_pts.dropna().to_numpy()
    if len(g) == 0:
        return None
    rng = np.random.default_rng(0)
    b = [rng.choice(g, len(g)).mean() for _ in range(4000)]
    k, n = int((g > 0).sum()), len(g)
    p = min(1.0, 2 * sum(comb(n, i) for i in range(k, n + 1)) / 2 ** n)
    return dict(h=h, markets=n, mean_gain=g.mean(), lo=float(np.percentile(b, 2.5)), hi=float(np.percentile(b, 97.5)), better=f"{k}/{n}", p=p)

def page_research():
    hero("Research results", "Honest evaluation on real history: forecast accuracy, interval reliability, and statistical tests. Everything here is computed from real prices.")
    p = "outputs/real/eval_all_markets.csv"
    if not os.path.exists(p):
        st.info("Run python eval_all.py to generate results."); return
    r = pd.read_csv(p)
    st.subheader("Pooled result across all markets")
    pr = [x for x in (_pool(r, 7), _pool(r, 14)) if x]
    k = st.columns(len(pr))
    for col, x in zip(k, pr):
        kpi(col, f"{x['mean_gain']:+.2f} pts", f"{x['h']} day: mean error reduction vs naive, 95% CI [{x['lo']:.2f}, {x['hi']:.2f}], better in {x['better']}, sign test p={x['p']:.3f}")
    st.caption("Markets are correlated, so these tests are indicative rather than strict. A confidence interval that excludes zero supports a real gain.")
    l, rt = st.columns(2)
    l.plotly_chart(gain_chart(r, "Error reduction per market"), width="stretch")
    rt.plotly_chart(coverage_chart(r, "80% interval coverage per market"), width="stretch")
    with st.expander("Per-market table", expanded=True):
        st.dataframe(r.round(2), hide_index=True, width="stretch")
        st.download_button("Download results (CSV)", r.round(3).to_csv(index=False), "eval_all_markets.csv", "text/csv")
    ab = "outputs/real/ablation_weather.csv"
    if os.path.exists(ab):
        a = pd.read_csv(ab)
        st.subheader("Does real rainfall help?")
        ps = [x for x in (_pool(a, 7), _pool(a, 14)) if x]
        k = st.columns(len(ps))
        for col, x in zip(k, ps):
            kpi(col, f"{x['mean_gain']:+.2f} pts", f"{x['h']} day effect of rainfall, 95% CI [{x['lo']:.2f}, {x['hi']:.2f}]")
        st.plotly_chart(gain_chart(a, "Error reduction from adding rainfall"), width="stretch")
    dp = "outputs/real/decision_all_crops.csv"
    if os.path.exists(dp):
        with st.expander("Decision engine backtest"):
            st.dataframe(pd.read_csv(dp).round(2), hide_index=True, width="stretch")
    st.subheader("Method")
    st.markdown("""
- **Model:** quantile gradient boosting predicts the 7 and 14 day price change at the 10th, 50th and 90th percentiles.
- **Uncertainty:** conformalized quantile regression with a rolling 90-day window targets 80% coverage.
- **Baselines:** naive (last price), ridge regression and random forest.
- **Evaluation:** time-ordered 60/20/20 split with a gap, scored only on days with a real quote, 95% block-bootstrap intervals.
- **Limits:** about 2.5 years of onion history, costs and distances are placeholders, results are preliminary.
""")


# ---------- page: risk simulator ----------
def _draw(p_lo, p_med, p_hi, n, rng):
    import numpy as np
    xl, xm, xh = np.log(p_lo), np.log(p_med), np.log(p_hi)
    xs = np.array([xl - (xm - xl) * 0.225, xl, xm, xh, xh + (xh - xm) * 0.225])
    xs = np.maximum.accumulate(xs + np.arange(5) * 1e-9)
    u = rng.uniform(0.01, 0.99, n)
    return np.exp(np.interp(u, [0.01, 0.1, 0.5, 0.9, 0.99], xs))

def page_risk():
    import numpy as np
    hero("Risk simulator", "One expected profit hides the risk. We simulate thousands of possible prices for each selling option and show the chance of a bad outcome.")
    try:
        data = load_forecasts()
    except Exception as e:
        st.error(f"Could not build forecasts: {e}"); return
    if not data:
        st.error("No crop has enough real history yet."); return
    import src.config as C
    from src.decision import recommend
    x1, x2, x3 = st.columns(3)
    crop = x1.selectbox("Crop", list(data), key="rk_crop")
    qty = x2.number_input("Quantity (quintals)", 1, 5000, 50, key="rk_qty")
    n = x3.select_slider("Simulated price paths", [1000, 5000, 20000], 5000, key="rk_n")
    mk, fc, last_date = data[crop]
    price_now = {m: fc[(m, 7)]["last"][0] for m in mk}
    latest = {k: v["last"][1:] for k, v in fc.items()}
    rec = recommend(crop, qty, mk, price_now, latest, lam=0.5)
    base = rec[(rec.market == C.HOME) & (rec.sell_after_days == 0)]
    base_net = float(base.exp_net_per_qtl.iloc[0]) if len(base) else float(rec.exp_net_per_qtl.min())
    rng = np.random.default_rng(42)
    rows, sims = [], {}
    for _, r in rec.head(10).iterrows():
        m, d = r["market"], int(r["sell_after_days"])
        exp, worst, plo, pmed = float(r["exp_net_per_qtl"]), float(r["worst_net_per_qtl"]), float(r["p_lo"]), float(r["p_med"])
        if d in (7, 14) and (m, d) in latest and pmed > plo + 1e-9:
            lo, med, hi = latest[(m, d)]
            a = (exp - worst) / (pmed - plo)
            net = a * _draw(lo, med, hi, n, rng) + (exp - a * pmed)
        else:
            net = np.full(n, exp)
        label = f"{m}, sell in {d} d" if d else f"{m}, sell now"
        sims[label] = net
        q10 = np.percentile(net, 10)
        rows.append({"Option": label, "Expected net (Rs/qtl)": net.mean(), "5th percentile": np.percentile(net, 5),
                     "95th percentile": np.percentile(net, 95), "CVaR 10% (avg of worst 10%)": net[net <= q10].mean(),
                     "Chance of beating sell-now at home": (net > base_net).mean() * 100,
                     "Expected total (Rs)": net.mean() * qty})
    t = pd.DataFrame(rows)
    best_e = t.loc[t["Expected net (Rs/qtl)"].idxmax()]
    best_s = t.loc[t["CVaR 10% (avg of worst 10%)"].idxmax()]
    k = st.columns(3)
    kpi(k[0], best_e["Option"], f"highest expected profit (Rs {best_e['Expected net (Rs/qtl)']:,.0f} per quintal)")
    kpi(k[1], best_s["Option"], f"safest option: best average of the worst 10% (Rs {best_s['CVaR 10% (avg of worst 10%)']:,.0f})")
    kpi(k[2], f"Rs {base_net:,.0f}", f"reference: sell now at {C.HOME}")
    st.write("")
    fig = go.Figure()
    top = t.sort_values("Expected net (Rs/qtl)", ascending=False).head(3)["Option"]
    for i, lab in enumerate(top):
        if sims[lab].std() > 1e-6:
            fig.add_trace(go.Histogram(x=sims[lab], name=lab, opacity=0.55, nbinsx=60, marker_color=CYCLE[i % len(CYCLE)]))
    fig.add_vline(x=base_net, line_dash="dash", line_color=DARK, annotation_text="sell now at home")
    fig.update_layout(barmode="overlay")
    fig.update_xaxes(title="Net income per quintal (Rs)")
    fig.update_yaxes(title="Simulated paths")
    st.plotly_chart(_base(fig, 380, "Spread of possible outcomes"), width="stretch")
    st.dataframe(t.round(1), hide_index=True, width="stretch")
    st.download_button("Download simulation summary (CSV)", t.round(2).to_csv(index=False), "risk_summary.csv", "text/csv")
    st.caption("Prices are drawn from the model's own 10th, 50th and 90th percentile forecast, with the same costs as the decision engine. CVaR is the average outcome in the worst 10% of cases. Waiting often raises the expected profit but also widens the spread.")


# ---------- page: market linkages ----------
def _granger_p(x, y, p=2):
    import numpy as np
    from scipy import stats
    n = len(y)
    Y = y[p:]
    own = [y[p - i:n - i] for i in range(1, p + 1)]
    oth = [x[p - i:n - i] for i in range(1, p + 1)]
    Xr = np.column_stack([np.ones(n - p)] + own)
    Xu = np.column_stack([Xr] + oth)
    rr = Y - Xr @ np.linalg.lstsq(Xr, Y, rcond=None)[0]
    ru = Y - Xu @ np.linalg.lstsq(Xu, Y, rcond=None)[0]
    df2 = len(Y) - Xu.shape[1]
    if df2 <= 0 or ru @ ru <= 0:
        return 1.0
    F = ((rr @ rr - ru @ ru) / p) / (ru @ ru / df2)
    return float(stats.f.sf(F, p, df2))

@st.cache_data(show_spinner="Testing which markets lead the others...")
def link_table(crop, p):
    import numpy as np
    S, _ = load_hist()
    mk = sorted(m for (c, m) in S if c == crop)
    w = pd.concat({m: np.log(pd.Series(S[(crop, m)]["modal_price"].to_numpy(), index=S[(crop, m)].index)).resample("W").mean().diff() for m in mk}, axis=1).dropna()
    rows = [(a, b, _granger_p(w[a].to_numpy(), w[b].to_numpy(), p)) for a in mk for b in mk if a != b]
    t = pd.DataFrame(rows, columns=["leader", "follower", "p"]).sort_values("p").reset_index(drop=True)
    m_ = len(t)
    q = (t["p"] * m_ / (np.arange(m_) + 1)).to_numpy()
    t["q"] = np.minimum.accumulate(q[::-1])[::-1].clip(max=1)
    return t, len(w), mk

def page_links():
    import numpy as np
    hero("Market linkages", "Which markets move first and which follow? A Granger causality test on weekly price changes, with false-discovery control, maps price leadership between markets.")
    try:
        S, crops = load_hist()
    except Exception as e:
        st.error(f"Could not load history: {e}"); return
    if not crops:
        st.error("No crop data found."); return
    x1, x2, x3 = st.columns(3)
    crop = x1.selectbox("Crop", crops, key="lk_crop")
    p = x2.slider("Lags tested (weeks)", 1, 4, 2, key="lk_p")
    alpha = x3.select_slider("False-discovery rate", [0.01, 0.05, 0.10], 0.05, key="lk_a")
    t, nw, mk = link_table(crop, p)
    sig = t[t.q < alpha]
    short = lambda s: str(s).split("(")[0].title()
    k = st.columns(4)
    kpi(k[0], len(mk), "markets compared")
    kpi(k[1], nw, "weeks of data")
    kpi(k[2], f"{len(sig)} of {len(t)}", "significant leader-follower links")
    out = sig.groupby("leader").size().reindex(mk).fillna(0)
    inn = sig.groupby("follower").size().reindex(mk).fillna(0)
    lead = (out - inn)
    kpi(k[3], short(lead.idxmax()) if len(sig) else "none", "strongest price leader")
    st.write("")
    ang = np.linspace(0, 2 * np.pi, len(mk), endpoint=False)
    pos = {m: (np.cos(a), np.sin(a)) for m, a in zip(mk, ang)}
    fig = go.Figure()
    for _, r in sig.iterrows():
        (x0, y0), (x1_, y1_) = pos[r.leader], pos[r.follower]
        fig.add_annotation(x=x1_ * 0.93, y=y1_ * 0.93, ax=x0 * 0.93, ay=y0 * 0.93, xref="x", yref="y", axref="x", ayref="y",
                           showarrow=True, arrowhead=3, arrowsize=1.1, arrowwidth=1 + min(3, -np.log10(max(r.q, 1e-6)) / 2), arrowcolor="rgba(47,125,91,0.55)")
    fig.add_trace(go.Scatter(x=[pos[m][0] for m in mk], y=[pos[m][1] for m in mk], mode="markers+text", text=[short(m) for m in mk],
                             textposition="top center", marker=dict(size=[22 + 6 * out[m] for m in mk], color=[lead[m] for m in mk],
                             colorscale=[[0, AMBER], [0.5, "#F2E9C9"], [1, GREEN]], cmid=0, line=dict(width=1.5, color="white"), colorbar=dict(title="leader score")),
                             hovertemplate="%{text}<extra></extra>"))
    fig.update_xaxes(visible=False, range=[-1.4, 1.4]); fig.update_yaxes(visible=False, range=[-1.35, 1.35], scaleanchor="x")
    c1, c2 = st.columns([3, 2])
    c1.plotly_chart(_base(fig, 520, "Price leadership network (arrow = leads)"), width="stretch")
    tab = pd.DataFrame({"Market": [short(m) for m in mk], "Leads": out.astype(int).values, "Follows": inn.astype(int).values, "Leader score": lead.astype(int).values}).sort_values("Leader score", ascending=False)
    c2.subheader("Leaders and followers")
    c2.dataframe(tab, hide_index=True, width="stretch")
    c2.caption("Leader score = markets it leads minus markets it follows. Dot size grows with the number of markets it leads.")
    mat = t.pivot(index="leader", columns="follower", values="q").reindex(index=mk, columns=mk)
    hm = go.Figure(go.Heatmap(z=-np.log10(mat.clip(lower=1e-6).to_numpy(dtype=float)), x=[short(m) for m in mk], y=[short(m) for m in mk],
                              colorscale=[[0, "#F6F4EC"], [1, GREEN]], colorbar=dict(title="-log10 q"), hovertemplate="%{y} leads %{x}: %{z:.2f}<extra></extra>"))
    hm.update_xaxes(title="Follower"); hm.update_yaxes(title="Leader", autorange="reversed")
    st.plotly_chart(_base(hm, 420, "Strength of evidence that the row market leads the column market"), width="stretch")
    st.download_button("Download link table (CSV)", t.round(5).to_csv(index=False), "market_links.csv", "text/csv")
    st.caption("Method: weekly average log price changes, F-test of whether past changes in market A improve the forecast of market B beyond B's own past, Benjamini-Hochberg correction across all pairs. Granger causality shows predictive lead, not proof of cause. Gaps up to 7 days are interpolated in the source data.")


# ---------- page: model health and explainability ----------
_FEAT = {"ret_lag1": "1-day return", "ret_lag2": "2-day return", "ret_lag3": "3-day return", "ret_lag7": "7-day return", "ret_lag14": "14-day return",
         "ret_lag28": "28-day return", "dev_ma7": "gap to 7-day average", "dev_ma30": "gap to 30-day average", "dev_ma60": "gap to 60-day average",
         "dev_ma90": "gap to 90-day average", "vol7": "7-day volatility", "vol28": "28-day volatility", "pos30": "position in 30-day range",
         "arr_ratio": "arrivals vs 30-day average", "rain7": "rain, last 7 days", "rain14": "rain, last 14 days", "sin_doy": "season (sine)",
         "cos_doy": "season (cosine)", "nat_dev": "gap to national average", "nat_ret7": "national 7-day change", "nat_ret14": "national 14-day change",
         "spread_chg7": "weekly change in national gap"}

def page_health():
    import numpy as np
    hero("Model health and explainability", "Is the model still reliable, and what is it paying attention to? Rolling accuracy, interval coverage, a drift alarm and feature importance.")
    try:
        data = load_forecasts()
        S, _ = load_hist()
    except Exception as e:
        st.error(f"Could not build forecasts: {e}"); return
    if not data:
        st.error("No crop has enough real history yet."); return
    from src.forecast import build_features
    x1, x2, x3 = st.columns(3)
    crop = _crop_pick(x1, data, "mh_crop")
    if crop not in data:
        _no_forecast(crop); return
    mk, fc, last_date = data[crop]
    market = x2.selectbox("Market", mk, key="mh_mkt")
    h = x3.radio("Horizon", [7, 14], horizontal=True, key="mh_h")
    r = fc[(market, h)]
    out = r["out"].dropna(subset=["actual"])
    a = out["actual"].to_numpy()
    w = min(30, max(10, len(out) // 4))
    ae_m = pd.Series(np.abs(a - out["p_med"].to_numpy()), index=out.index)
    ae_n = pd.Series(np.abs(a - out["p_naive"].to_numpy()), index=out.index)
    ratio = ae_m.rolling(w).mean() / ae_n.rolling(w).mean()
    cov = ((out["actual"] >= out["p_lo"]) & (out["actual"] <= out["p_hi"])).astype(float).rolling(w).mean() * 100
    z = np.log(out["actual"].to_numpy() / out["p_med"].to_numpy())
    k0 = max(15, len(z) // 3)
    zs = (z - z[:k0].mean()) / (z[:k0].std() + 1e-9)
    pos, neg = np.zeros(len(z)), np.zeros(len(z))
    for i in range(k0, len(z)):
        pos[i] = max(0, pos[i - 1] + zs[i] - 0.5)
        neg[i] = max(0, neg[i - 1] - zs[i] - 0.5)
    cus = np.maximum(pos, neg)
    thr = 10.0
    hit = np.where(cus > thr)[0]
    drift = out.index[hit[0]] if len(hit) else None
    k = st.columns(4)
    kpi(k[0], "Stable" if drift is None else "Drift signal", "no sustained shift in forecast errors" if drift is None else f"first raised {drift.date()}, consider retraining")
    kpi(k[1], f"{ratio.dropna().iloc[-1]:.2f}" if ratio.notna().any() else "n/a", "recent error vs naive (below 1 is better)")
    kpi(k[2], f"{cov.dropna().iloc[-1]:.0f}%" if cov.notna().any() else "n/a", "recent interval coverage (target 80%)")
    kpi(k[3], len(out), "test-period forecasts monitored")
    st.write("")
    t1, t2, t3 = st.tabs(["Rolling accuracy", "Interval coverage", "Drift alarm (CUSUM)"])
    f1 = go.Figure(go.Scatter(x=ratio.index, y=ratio.values, line=dict(color=GREEN, width=2), name="Model error / naive error"))
    f1.add_hline(y=1, line_dash="dash", line_color=RED, annotation_text="same as no-change")
    f1.update_yaxes(title="Error ratio")
    t1.plotly_chart(_base(f1, 340, f"Rolling {w}-forecast error against the no-change forecast"), width="stretch")
    f2 = go.Figure(go.Scatter(x=cov.index, y=cov.values, line=dict(color=AMBER, width=2), name="Coverage"))
    f2.add_hline(y=80, line_dash="dash", line_color=DARK, annotation_text="target 80%")
    f2.update_yaxes(title="Coverage (%)", range=[0, 105])
    t2.plotly_chart(_base(f2, 340, f"Rolling {w}-forecast interval coverage"), width="stretch")
    f3 = go.Figure(go.Scatter(x=out.index, y=cus, line=dict(color=GREY, width=2), name="CUSUM"))
    f3.add_hline(y=thr, line_dash="dash", line_color=RED, annotation_text="alarm threshold")
    f3.update_yaxes(title="CUSUM statistic")
    t3.plotly_chart(_base(f3, 340, "Drift detector on standardised forecast errors"), width="stretch")
    t3.caption("CUSUM adds up small, persistent shifts in the forecast error against a reference period (the first third of the test window). An alarm means the market has changed and the model should be retrained.")
    st.subheader("What the model pays attention to")
    X, _y = build_features(S[(crop, market)], h)
    imp = np.asarray(r["model"].m[0.5].feature_importances_)
    names = list(X.columns)
    if len(imp) != len(names):
        names = [f"feature {i}" for i in range(len(imp))]
    fi = pd.DataFrame({"feature": [_FEAT.get(n, n) for n in names], "raw": names, "importance": imp}).sort_values("importance")
    fb = go.Figure(go.Bar(x=fi["importance"].tail(12), y=fi["feature"].tail(12), orientation="h", marker_color=GREEN, hovertemplate="%{y}: %{x:.3f}<extra></extra>"))
    fb.update_xaxes(title="Share of the model's splits (importance)")
    c1, c2 = st.columns([3, 2])
    c1.plotly_chart(_base(fb, 420, "Top drivers of the median forecast"), width="stretch")
    Xv = X.replace([np.inf, -np.inf], np.nan).dropna()
    cur = Xv.iloc[-1]
    zscore = ((cur - Xv.mean()) / (Xv.std() + 1e-12))
    top5 = fi.tail(5).iloc[::-1]
    c2.subheader("What it sees today")
    c2.dataframe(pd.DataFrame({"Driver": top5["feature"].values, "Today vs usual (z-score)": [round(float(zscore.get(n, np.nan)), 2) for n in top5["raw"]]}), hide_index=True, width="stretch")
    c2.caption("A z-score far from 0 means that driver is unusual right now. Importance is the gradient boosting split-gain share, not a causal effect.")


# ---------- supply intelligence: arrivals, glut early warning, price flexibility, market segmentation ----------
def _supply_series(d):
    import numpy as np
    a = pd.to_numeric(d["arrivals_qtl"], errors="coerce").where(lambda x: x > 0)
    la = np.log(a)
    med = la.rolling(60, min_periods=30).median()
    mad = (la - med).abs().rolling(60, min_periods=30).median() * 1.4826
    z = (la - med) / (mad + 0.05)
    lp = np.log(d["modal_price"].astype(float))
    return la, z, lp

@st.cache_data(show_spinner="Analysing supply and arrivals...")
def supply_tables(crop, zthr):
    import numpy as np
    S, _ = load_hist()
    mk = sorted(m for (c, m) in S if c == crop and "arrivals_qtl" in S[(c, m)].columns)
    now, ev, el, ft = [], [], [], []
    for m in mk:
        d = S[(crop, m)]
        la, z, lp = _supply_series(d)
        f7 = lp.shift(-7) - lp
        zz = z.dropna()
        if len(zz) < 100:
            continue
        zl = float(zz.iloc[-1])
        now.append(dict(market=m, z=zl, signal="Glut risk" if zl > zthr else ("Shortage" if zl < -zthr else "Normal"), date=zz.index[-1]))
        hit = z[(z > zthr)].index
        keep, lastd = [], None
        for t in hit:
            if lastd is None or (t - lastd).days >= 7:
                keep.append(t); lastd = t
        base = float(f7.mean())
        for t in keep:
            if not np.isnan(f7.get(t, np.nan)):
                ev.append(dict(market=m, date=t, fwd7=float(f7[t]) * 100, excess=(float(f7[t]) - base) * 100))
        dl = pd.DataFrame({"dp": lp.resample("W").mean().diff(), "da": la.resample("W").mean().diff()}).dropna()
        if len(dl) > 30:
            x = dl["da"].to_numpy(); y = dl["dp"].to_numpy()
            xc = x - x.mean(); b = float(xc @ (y - y.mean()) / (xc @ xc))
            r = (y - y.mean()) - b * xc
            se = float(np.sqrt((r @ r) / (len(x) - 2) / (xc @ xc)))
            el.append(dict(market=m, flex=b, lo=b - 1.96 * se, hi=b + 1.96 * se, n=len(x)))
        wk = lp.resample("W").mean().diff().dropna()
        dev = (lp - lp.rolling(90, min_periods=60).mean()).dropna()
        seas = dev.groupby(dev.index.month).mean().std()
        ft.append(dict(market=m, volatility=float(wk.std()), arrival_variability=float(la.std()), seasonality=float(seas), level=float(lp.mean())))
    return pd.DataFrame(now), pd.DataFrame(ev), pd.DataFrame(el), pd.DataFrame(ft)

def page_supply():
    import numpy as np
    hero("Supply intelligence", "Price is only half the story. This module reads how much produce reaches each market: it flags gluts early, measures how strongly price reacts to supply, and groups markets by behaviour.")
    try:
        S, crops = load_hist()
    except Exception as e:
        st.error(f"Could not load history: {e}"); return
    if not crops:
        st.error("No crop data found."); return
    c1, c2 = st.columns(2)
    crop = c1.selectbox("Crop", crops, key="sp_crop")
    zthr = c2.select_slider("Spike threshold (robust z-score)", [1.5, 2.0, 2.5, 3.0], 2.0, key="sp_z")
    now, ev, el, ft = supply_tables(crop, zthr)
    if now.empty:
        st.error("No arrival data for this crop."); return
    t1, t2, t3 = st.tabs(["Glut early warning", "Price flexibility", "Market segments"])
    with t1:
        k = st.columns(3)
        kpi(k[0], int((now.signal == "Glut risk").sum()), "markets with an arrival spike on the latest day")
        kpi(k[1], len(ev), "past spike events tested")
        if len(ev) >= 8:
            rng = np.random.default_rng(3)
            ex = ev["excess"].to_numpy()
            bs = [rng.choice(ex, len(ex)).mean() for _ in range(3000)]
            lo, hi = np.percentile(bs, [2.5, 97.5])
            kpi(k[2], f"{ex.mean():+.1f}%", f"price change over the next 7 days vs normal (95% CI {lo:+.1f} to {hi:+.1f})")
            verdict = "Arrival spikes are followed by a price drop larger than chance." if hi < 0 else "Not proven: the interval includes zero, so spikes do not reliably predict a drop in this data."
        else:
            kpi(k[2], "n/a", "too few events"); verdict = "Too few spike events to judge."
        st.write("")
        fig = go.Figure(go.Bar(x=[m.split("(")[0].title() for m in now.market], y=now.z, marker_color=[RED if s == "Glut risk" else (AMBER if s == "Shortage" else GREEN) for s in now.signal],
                               hovertemplate="%{x}: %{y:.2f}<extra></extra>"))
        fig.add_hline(y=zthr, line_dash="dash", line_color=RED); fig.add_hline(y=-zthr, line_dash="dash", line_color=AMBER)
        fig.update_yaxes(title="Arrival z-score (vs last 60 days)")
        st.plotly_chart(_base(fig, 320, "Supply signal on the latest day (red = glut risk, amber = shortage)"), width="stretch")
        st.info(verdict)
        if len(ev):
            e2 = ev.copy(); e2["date"] = e2["date"].dt.date
            st.dataframe(e2.round(2).rename(columns={"fwd7": "price change next 7d (%)", "excess": "vs normal (%)"}).tail(15), hide_index=True, width="stretch")
        st.caption("Method: a day is a spike when log arrivals exceed the 60-day median by the chosen number of robust standard deviations (median absolute deviation). Events are kept at least 7 days apart. Excess return = the next-7-day price change minus that market's average 7-day change. Arrival data on interpolated days is an approximation.")
    with t2:
        if el.empty:
            st.warning("Not enough weekly data."); 
        else:
            f2 = go.Figure(go.Bar(x=[m.split("(")[0].title() for m in el.market], y=el.flex, marker_color=GREEN,
                                  error_y=dict(type="data", symmetric=False, array=(el.hi - el.flex).tolist(), arrayminus=(el.flex - el.lo).tolist())))
            f2.add_hline(y=0, line_color=GREY)
            f2.update_yaxes(title="Price flexibility (log-price change per log-arrival change)")
            st.plotly_chart(_base(f2, 360, "How strongly price reacts to supply (with 95% intervals)"), width="stretch")
            neg = int((el.hi < 0).sum())
            st.info(f"In {neg} of {len(el)} markets a higher weekly supply is significantly linked to a lower price. A value of -0.2 means a 10% rise in arrivals goes with about a 2% fall in price.")
            st.caption("This is the economic concept of price flexibility. It is an association on weekly data, not proof of cause; demand shocks and common weather also move both series.")
    with t3:
        if len(ft) < 4:
            st.warning("Need at least 4 markets to segment."); 
        else:
            from sklearn.preprocessing import StandardScaler
            from sklearn.cluster import KMeans
            from sklearn.decomposition import PCA
            kk = st.slider("Number of segments", 2, min(4, len(ft) - 1), 2, key="sp_k")
            X = StandardScaler().fit_transform(ft[["volatility", "arrival_variability", "seasonality", "level"]])
            lab = KMeans(kk, n_init=10, random_state=0).fit_predict(X)
            pc = PCA(2).fit_transform(X)
            f3 = go.Figure()
            for g in range(kk):
                ix = np.where(lab == g)[0]
                f3.add_trace(go.Scatter(x=pc[ix, 0], y=pc[ix, 1], mode="markers+text", text=[ft.market[i].split("(")[0].title() for i in ix], textposition="top center",
                                        marker=dict(size=18, color=CYCLE[g]), name=f"Segment {g + 1}"))
            f3.update_xaxes(title="Component 1"); f3.update_yaxes(title="Component 2")
            st.plotly_chart(_base(f3, 400, "Market personalities (k-means on volatility, supply variability, seasonality, price level)"), width="stretch")
            ft2 = ft.assign(segment=lab + 1).sort_values("segment")
            st.dataframe(ft2.round(3), hide_index=True, width="stretch")
            st.caption("Markets in one segment behave alike, so a forecasting or selling rule tuned for one is more likely to transfer to the others. With few markets the segments are indicative only.")


# ---------- research module: storage as a real option (optimal stopping, Longstaff-Schwartz) ----------
def _ou_fit(x, look=500):
    import numpy as np
    x = np.asarray(x, float)[-look:]
    ma = pd.Series(x).rolling(90).mean().to_numpy()
    dx = np.diff(x)
    dev = (ma - x)[:-1]
    ok = ~np.isnan(dev)
    dx, dev = dx[ok], dev[ok]
    kappa = float(np.clip((dev @ dx) / (dev @ dev + 1e-12), 0.0, 0.2))
    return kappa, dx - kappa * dev

def _sim_paths(x0, mu, kappa, res, N, H, rng, blk=5):
    import numpy as np
    nb = -(-H // blk)
    st_ = rng.integers(0, len(res) - blk, size=(N, nb))
    eps = np.concatenate([res[st_[:, [j]] + np.arange(blk)] for j in range(nb)], axis=1)[:, :H]
    X = np.empty((N, H + 1)); X[:, 0] = x0
    for t in range(H):
        X[:, t + 1] = X[:, t] + kappa * (mu - X[:, t]) + eps[:, t]
    return np.exp(X)

def _g(p, d, spoil, store, comm, T=0.0):
    return p * (1 - spoil) ** d * (1 - comm) - T - store * d

def _lsm(P, spoil, store, comm, T=0.0):
    # Longstaff-Schwartz least-squares Monte Carlo for the best day to sell (day 0..H)
    import numpy as np
    N, H1 = P.shape; H = H1 - 1
    p0 = P[0, 0]
    V = _g(P[:, H], H, spoil, store, comm, T)
    stop = np.full(N, H)
    coef = {}
    for d in range(H - 1, 0, -1):
        z = P[:, d] / p0
        B = np.column_stack([np.ones(N), z, z * z])
        c = np.linalg.lstsq(B, V, rcond=None)[0]
        cont = B @ c
        g = _g(P[:, d], d, spoil, store, comm, T)
        ex = g >= cont
        V = np.where(ex, g, V)
        stop[ex] = d
        coef[d] = c
    g0 = float(_g(p0, 0, spoil, store, comm, T))
    cont0 = float(V.mean())
    return dict(coef=coef, p0=p0, g0=g0, cont0=cont0, value=max(g0, cont0), stop=stop, H=H)

def _hold_or_sell(m, d, p, spoil, store, comm, T=0.0):
    import numpy as np
    if d == 0:
        return m["g0"] >= m["cont0"]
    if d >= m["H"]:
        return True
    c = m["coef"][d]; z = p / m["p0"]
    return _g(p, d, spoil, store, comm, T) >= c[0] + c[1] * z + c[2] * z * z

def _fit_lsm(px_hist, H, spoil, store, comm, N, seed=0, T=0.0):
    import numpy as np
    x = np.log(np.asarray(px_hist, float))
    kappa, res = _ou_fit(x)
    mu = float(np.mean(x[-90:]))
    P = _sim_paths(x[-1], mu, kappa, res, N, H, np.random.default_rng(seed))
    return _lsm(P, spoil, store, comm, T), P, kappa

@st.cache_data(show_spinner="Walk-forward test of the optimal-stopping policy on real history...")
def lsm_backtest(crop, market, H, spoil, store, comm, step, N):
    import numpy as np
    S, _ = load_hist()
    px = S[(crop, market)]["modal_price"].astype(float).to_numpy()
    idx = S[(crop, market)].index
    n = len(px)
    rows = []
    for i in range(int(n * 0.6), n - H, step):
        m, _, _ = _fit_lsm(px[:i + 1], H, spoil, store, comm, N, seed=i)
        real = px[i:i + H + 1]
        d_sell = H
        for d in range(0, H + 1):
            if _hold_or_sell(m, d, real[d], spoil, store, comm):
                d_sell = d; break
        nets = np.array([_g(real[d], d, spoil, store, comm) for d in range(H + 1)])
        rows.append(dict(date=idx[i], sell_day=d_sell, sell_now=nets[0], wait_7=nets[min(7, H)], wait_H=nets[H],
                         policy=nets[d_sell], oracle=nets.max()))
    return pd.DataFrame(rows)

def _mbb_ci(d, blk=3, B=2000, seed=1):
    import numpy as np
    d = np.asarray(d, float); n = len(d); rng = np.random.default_rng(seed)
    nb = -(-n // blk)
    out = np.empty(B)
    for b in range(B):
        s = rng.integers(0, n - blk + 1, nb)
        out[b] = np.concatenate([d[j:j + blk] for j in s])[:n].mean()
    return np.percentile(out, [2.5, 97.5])

def page_option():
    import numpy as np
    hero("Storage as a real option", "New method: selling a stored crop is an optimal-stopping problem, the same maths as pricing an American option. We solve it with Longstaff-Schwartz Monte Carlo and test it on real history.")
    try:
        S, crops = load_hist()
    except Exception as e:
        st.error(f"Could not load history: {e}"); return
    if not crops:
        st.error("No crop data found."); return
    import src.config as C
    c1, c2, c3, c4 = st.columns(4)
    crop = c1.selectbox("Crop", crops, key="op_crop")
    mk = sorted(m for (c, m) in S if c == crop)
    market = c2.selectbox("Market", mk, index=mk.index(C.HOME) if C.HOME in mk else 0, key="op_m")
    H = c3.select_slider("Longest wait (days)", [7, 14, 21, 28], 14, key="op_H")
    qty = c4.number_input("Quantity (quintals)", 1, 5000, 50, key="op_q")
    d1, d2, d3 = st.columns(3)
    spoil = d1.slider("Spoilage per day (%)", 0.0, 2.0, 0.4, 0.1, key="op_s") / 100
    store = d2.slider("Storage cost (Rs per quintal per day)", 0.0, 10.0, 1.5, 0.5, key="op_k")
    comm = d3.slider("Commission (%)", 0.0, 5.0, 2.0, 0.5, key="op_c") / 100
    px = S[(crop, market)]["modal_price"].astype(float).to_numpy()
    m, P, kappa = _fit_lsm(px, H, spoil, store, comm, 4000)
    wait = m["cont0"] > m["g0"]
    k = st.columns(4)
    kpi(k[0], "HOLD" if wait else "SELL NOW", "optimal action today")
    kpi(k[1], f"Rs {m['value'] * qty:,.0f}", f"expected total with the optimal policy ({qty} qtl)")
    kpi(k[2], f"Rs {(m['value'] - m['g0']) * qty:,.0f}", "option value: extra earned by choosing the day well")
    kpi(k[3], f"{kappa:.3f}", "mean-reversion speed (per day)")
    st.write("")
    t1, t2, t3 = st.tabs(["Decision map", "When to sell", "Walk-forward proof"])
    lo, hi = np.percentile(P[:, 1:], [2, 98])
    grid = np.linspace(lo, hi, 60)
    days = list(range(1, H))
    Z = np.array([[1.0 if _hold_or_sell(m, d, p, spoil, store, comm) else 0.0 for d in days] for p in grid])
    hm = go.Figure(go.Heatmap(z=Z, x=days, y=grid, colorscale=[[0, "#F2E9C9"], [1, GREEN]], showscale=False,
                              hovertemplate="day %{x}, price Rs %{y:.0f}: %{z}<extra></extra>"))
    hm.update_xaxes(title="Days from today"); hm.update_yaxes(title="Price on that day (Rs per quintal)")
    t1.plotly_chart(_base(hm, 420, "Sell (green) or keep waiting (sand), learned from 4,000 simulated price paths"), width="stretch")
    t1.caption("Each cell is the optimal action if the price is that high on that day. The boundary rises with the day: early on you demand a high price to sell, near the deadline you accept less.")
    fig = go.Figure()
    for j in range(40):
        fig.add_trace(go.Scatter(y=P[j], mode="lines", line=dict(width=1, color="rgba(91,107,101,0.25)"), showlegend=False))
    fig.update_xaxes(title="Days from today"); fig.update_yaxes(title="Simulated price (Rs per quintal)")
    t2.plotly_chart(_base(fig, 300, "Simulated price paths (mean-reverting, bootstrapped real shocks)"), width="stretch")
    cnt = pd.Series(m["stop"]).value_counts(normalize=True).reindex(range(1, H + 1)).fillna(0) * 100
    hb = go.Figure(go.Bar(x=cnt.index, y=cnt.values, marker_color=GREEN))
    hb.update_xaxes(title="Optimal day to sell (if you hold)"); hb.update_yaxes(title="% of simulated paths")
    t2.plotly_chart(_base(hb, 300, "Which day the policy ends up selling"), width="stretch")
    step = 7
    bt = lsm_backtest(crop, market, H, spoil, store, comm, step, 1500)
    if len(bt) < 8:
        t3.warning("Not enough history for a walk-forward test."); return
    names = {"sell_now": "Sell now", "wait_7": "Always wait 7 days", "wait_H": f"Always wait {H} days", "policy": "Optimal-stopping policy", "oracle": "Hindsight best (upper bound)"}
    rows = []
    for key, nm in names.items():
        dlt = bt[key] - bt["sell_now"]
        ci = _mbb_ci(dlt.to_numpy()) if key != "sell_now" else (0.0, 0.0)
        rows.append({"Strategy": nm, "Mean net (Rs/qtl)": bt[key].mean(), "Gain vs sell now (Rs/qtl)": dlt.mean(), "95% CI low": ci[0], "95% CI high": ci[1]})
    tab = pd.DataFrame(rows)
    pol = tab.iloc[3]; orc = tab.iloc[4]
    cap = pol["Gain vs sell now (Rs/qtl)"] / orc["Gain vs sell now (Rs/qtl)"] * 100 if orc["Gain vs sell now (Rs/qtl)"] > 0 else float("nan")
    k2 = st.columns(3)
    kpi(k2[0], len(bt), "weekly decisions tested, each using only past data")
    kpi(k2[1], f"Rs {pol['Gain vs sell now (Rs/qtl)']:.0f}", f"mean gain vs sell now (95% CI {pol['95% CI low']:.0f} to {pol['95% CI high']:.0f})")
    kpi(k2[2], f"{cap:.0f}%", "share of the hindsight-best gain captured")
    fb = go.Figure(go.Bar(x=tab["Strategy"], y=tab["Mean net (Rs/qtl)"], marker_color=[GREY, SAND, SAND, GREEN, AMBER]))
    fb.update_yaxes(title="Mean net income (Rs per quintal)", range=[tab["Mean net (Rs/qtl)"].min() * 0.9, tab["Mean net (Rs/qtl)"].max() * 1.03])
    t3.plotly_chart(_base(fb, 330, "Realised income on real prices, same dates for every strategy"), width="stretch")
    t3.dataframe(tab.round(1), hide_index=True, width="stretch")
    t3.download_button("Download backtest (CSV)", bt.assign(**{c: bt[c].round(2) for c in bt.columns if c != "date"}).to_csv(index=False), "option_backtest.csv", "text/csv")
    t3.caption("Each week the model is refitted on past prices only, solved by Longstaff-Schwartz, then applied day by day to the prices that actually followed. Overlapping windows make decisions correlated, so the CI uses a moving-block bootstrap. Costs are assumptions you can change above. A CI that includes 0 means the gain is not proven.")


# ---------- farmer assistant: plain-language advice ----------
_TX = {
 "en": {"title": "Farmer assistant", "sub": "Tell us your crop and quantity. We tell you in simple words when and where to sell.",
        "crop": "Your crop", "qty": "How much do you have? (quintals)", "now": "SELL TODAY", "wait": "WAIT", "at": "at", "days": "days",
        "earn": "You can expect about", "worst": "Even in a bad case you should get about", "more": "more than selling today at your own market",
        "same": "No benefit from waiting. Selling today is as good as any other option.", "sure": "How sure are we?",
        "high": "High", "med": "Medium", "low": "Low", "price": "Price today", "week": "Likely price in 7 days", "range": "between",
        "alert": "Price alert", "target": "I want to sell at or above (Rs per quintal)", "when": "Within", "chance": "Chance of reaching it",
        "share": "Message to share (WhatsApp)", "compare": "Compare your options", "lang": "Language", "market": "Your nearest market"},
 "hi": {"title": "किसान सहायक", "sub": "अपनी फसल और मात्रा बताइए। हम आसान भाषा में बताएंगे कि कब और कहाँ बेचना है।",
        "crop": "आपकी फसल", "qty": "कितना माल है? (क्विंटल)", "now": "आज बेचें", "wait": "रुकें", "at": "मंडी", "days": "दिन",
        "earn": "आपको लगभग मिल सकता है", "worst": "खराब हालत में भी लगभग मिलना चाहिए", "more": "अपनी मंडी में आज बेचने से ज़्यादा",
        "same": "रुकने से कोई फ़ायदा नहीं। आज बेचना ठीक है।", "sure": "हम कितने निश्चित हैं?",
        "high": "ज़्यादा", "med": "मध्यम", "low": "कम", "price": "आज का भाव", "week": "7 दिन बाद का अनुमानित भाव", "range": "के बीच",
        "alert": "भाव अलर्ट", "target": "मैं इतने या उससे ऊपर बेचना चाहता हूँ (रु. प्रति क्विंटल)", "when": "इसके अंदर", "chance": "इतना भाव मिलने की संभावना",
        "share": "शेयर करने का संदेश (WhatsApp)", "compare": "अपने विकल्प देखें", "lang": "भाषा", "market": "आपकी नज़दीकी मंडी"},
}

def _prob_at_least(lo, med, hi, target):
    import numpy as np
    xs = np.log([lo, med, hi]); pr = np.array([0.1, 0.5, 0.9])
    xs = np.array([xs[0] - (xs[1] - xs[0]) * 0.2, *xs, xs[2] + (xs[2] - xs[1]) * 0.2]); pr = np.array([0.02, *pr, 0.98])
    xs = np.maximum.accumulate(xs + np.arange(5) * 1e-9)
    return float(1 - np.interp(np.log(target), xs, pr))

def _farmer_extras(crop, home, qty, fc, best_net, base_net, hi):
    import numpy as np
    S, _ = load_hist()
    d = S[(crop, home)]
    px = d["modal_price"].astype(float)
    st.markdown("<style>button[data-baseweb='tab']{font-size:1.05rem;font-weight:600;padding:10px 18px}</style>", unsafe_allow_html=True)
    names = ["भाव का रुख", "सबसे अच्छा समय", "मुनाफ़ा जाँच"] if hi else ["Price trend", "Best time of year", "Profit check"]
    t1, t2, t3 = st.tabs(names)
    with t1:
        h = px.tail(120)
        fig = go.Figure(go.Scatter(x=h.index, y=h.values, mode="lines", line=dict(color=GREEN, width=3), name="Price"))
        for hz, col in ((7, AMBER), (14, "#3C6E9F")):
            p0, lo, med, hh = fc[(home, hz)]["last"]
            x = h.index[-1] + pd.Timedelta(days=hz)
            fig.add_trace(go.Scatter(x=[x], y=[med], mode="markers", marker=dict(size=13, color=col), name=f"+{hz} days",
                                     error_y=dict(type="data", symmetric=False, array=[hh - med], arrayminus=[med - lo], color=col, thickness=3, width=8)))
        fig.update_yaxes(title="Rs per quintal")
        st.plotly_chart(_base(fig, 340, "Last 4 months and the next 2 weeks (dots show the likely price, bars show the 80% range)"), width="stretch")
    with t2:
        idx = (px / px.rolling(365, center=True, min_periods=180).mean()).dropna()
        mo = ((idx.groupby(idx.index.month).mean() - 1) * 100).reindex(range(1, 13))
        mn = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
        fig = go.Figure(go.Bar(x=mn, y=mo.values, marker_color=[GREEN if (v == v and v >= 0) else RED for v in mo.values],
                               hovertemplate="%{x}: %{y:+.1f}% vs the year's average<extra></extra>"))
        fig.update_yaxes(title="Price vs yearly average (%)")
        st.plotly_chart(_base(fig, 320, "Which months usually pay more (green) or less (red)"), width="stretch")
        if mo.notna().sum() >= 6:
            st.info(f"Highest on average: {mn[int(mo.idxmax()) - 1]}. Lowest: {mn[int(mo.idxmin()) - 1]}. Based on {len(idx) // 30} months of real prices at {str(home).split('(')[0].title()}; treat it as a pattern, not a rule.")
    with t3:
        cost = st.number_input("Your cost of growing (Rs per quintal)" if not hi else "आपकी लागत (रु. प्रति क्विंटल)", 0, 50000, 800, 50, key="fa_cost")
        a, b = best_net - cost, base_net - cost
        k = st.columns(3)
        kpi(k[0], f"Rs {a * qty:,.0f}", f"profit if you follow the advice ({qty} qtl)")
        kpi(k[1], f"Rs {b * qty:,.0f}", "profit if you sell today at your own market")
        kpi(k[2], f"{(a / cost * 100) if cost else 0:,.0f}%", "return on your cost")
        if a < 0:
            st.warning("At today's prices even the best option is below your cost. Consider storing longer if you can, or selling in a different market.")
        else:
            st.success("The advice covers your cost with a margin.")


def _live_advisor(crop, qty, hi):
    import difflib
    import numpy as np
    df = db_commodity_df(crop)
    if df.empty:
        st.warning("No recent prices for this crop yet."); return
    df = df[df.modal > 0]
    last = df.date.max()
    cur = df[df.date == last].copy()
    med_all = cur.modal.median()
    cur = cur[(cur.modal < med_all * 3) & (cur.modal > med_all / 3)]
    nm = lambda m: str(m).split("(")[0].strip().title()
    mk = cur.groupby(["market", "state"], as_index=False).modal.mean().sort_values("modal", ascending=False).reset_index(drop=True)
    if mk.empty:
        st.warning("No prices reported today."); return
    b = mk.iloc[0]; med = float(mk.modal.median())
    st.markdown(f"""<div style="background:white;border-radius:22px;padding:22px 26px;margin-bottom:14px;box-shadow:0 4px 20px rgba(20,35,31,.08);border-left:8px solid {GREEN}">
      <div style="color:{GREY};font-weight:600">{"आज सबसे अच्छा भाव" if hi else "Best price reported today"} &middot; {crop}</div>
      <div style="font-size:2rem;font-weight:800;color:{DARK}">{nm(b.market)} <span style="font-size:1.1rem;color:{GREY}">({b.state})</span> &nbsp; Rs {b.modal:,.0f}</div>
      <div style="color:{GREY}">Middle price in India: Rs {med:,.0f} &middot; lowest: Rs {mk.modal.min():,.0f} &middot; {len(mk)} markets reported on {last.date()}</div></div>""", unsafe_allow_html=True)
    q = st.text_input("अपनी मंडी ढूँढें (वैकल्पिक)" if hi else "Find your mandi (optional)", placeholder="Type your market or town, e.g. Agra", key="la_q")
    my = None
    if q.strip():
        m = mk[mk.market.str.contains(q.strip(), case=False, regex=False)]
        if m.empty:
            sug = difflib.get_close_matches(q.strip().title(), [nm(x) for x in mk.market], 3, 0.6)
            st.warning(f"No market matching '{q}' reported {crop} today." + (f" Did you mean: {', '.join(sug)}?" if sug else ""))
        else:
            opts = [f"{nm(r.market)} ({r.state})" for r in m.itertuples()]
            sel = st.selectbox("Select your mandi", opts, key="la_sel") if len(opts) > 1 else opts[0]
            my = m.iloc[opts.index(sel)]
    if my is not None:
        same = mk[mk.state == my.state].reset_index(drop=True)
        sb = same.iloc[0]; gap = float(sb.modal - my.modal); smed = float(same.modal.median())
        ok = gap <= max(0.03 * my.modal, 1)
        col = GREEN if ok else AMBER
        head = ("SELL TODAY" if ok else f"CHECK {nm(sb.market).upper()}")
        sub = (f"{nm(my.market)} already pays close to the best price in {my.state}." if ok else
               f"{nm(sb.market)} pays Rs {gap:,.0f} more per quintal (about Rs {gap * qty:,.0f} for {qty} quintals) before transport. Check the distance first.")
        st.markdown(f"""<div style="background:linear-gradient(135deg,{col},#1F5C42 140%);color:white;border-radius:22px;padding:24px 28px;margin:6px 0 14px">
          <div style="font-size:2rem;font-weight:800">{head}</div><div style="font-size:1.1rem;margin-top:6px">{sub}</div></div>""", unsafe_allow_html=True)
        k = st.columns(3)
        kpi(k[0], f"Rs {my.modal:,.0f}", f"today at {nm(my.market)}")
        kpi(k[1], f"Rs {smed:,.0f}", f"middle price in {my.state}")
        kpi(k[2], f"{(my.modal / smed - 1) * 100:+.0f}%", "your market vs state middle")
        top = same.head(8)
        if my.market not in set(top.market):
            top = pd.concat([top.head(7), same[same.market == my.market]])
        top = top.iloc[::-1]
        fig = go.Figure(go.Bar(y=[nm(x) for x in top.market], x=top.modal, orientation="h", marker_color=[AMBER if x == my.market else GREEN for x in top.market], hovertemplate="Rs %{x:,.0f}<extra></extra>"))
        fig.update_xaxes(title="Rs per quintal today")
        st.plotly_chart(_base(fig, 340, f"Markets in {my.state} today (yours in amber)"), width="stretch")
        mine_txt = f"{crop}: today at {nm(my.market)} Rs {my.modal:,.0f}/qtl. Best in {my.state}: {nm(sb.market)} Rs {sb.modal:,.0f}/qtl. (SmartAgri, {last.date()})"
    else:
        c1, c2 = st.columns(2)
        top = mk.head(10).iloc[::-1]
        f1 = go.Figure(go.Bar(y=[f"{nm(r.market)} ({r.state})" for r in top.itertuples()], x=top.modal, orientation="h", marker_color=GREEN, hovertemplate="Rs %{x:,.0f}<extra></extra>"))
        f1.update_xaxes(title="Rs per quintal")
        c1.plotly_chart(_base(f1, 400, "Top 10 markets today"), width="stretch")
        sg = mk.groupby("state").modal.agg(["median", "count"]).query("count >= 3").sort_values("median", ascending=False).head(8).iloc[::-1]
        f2 = go.Figure(go.Bar(y=sg.index, x=sg["median"], orientation="h", marker_color="#3C6E9F", hovertemplate="Rs %{x:,.0f}<extra></extra>"))
        f2.update_xaxes(title="Middle price, Rs per quintal")
        c2.plotly_chart(_base(f2, 400, "States paying the most (3+ markets)"), width="stretch")
        st.caption("Type your market above to see how it compares with the rest of your state.")
        mine_txt = f"{crop}: best price today {nm(b.market)} ({b.state}) Rs {b.modal:,.0f}/qtl; middle price Rs {med:,.0f}. (SmartAgri, {last.date()})"
    dm = df.groupby("date").modal.median()
    if len(dm) >= 5:
        f3 = go.Figure(go.Scatter(x=dm.index, y=dm.values, mode="lines+markers", line=dict(color=GREEN, width=3)))
        f3.update_yaxes(title="Median price, Rs per quintal")
        st.plotly_chart(_base(f3, 280, f"Price trend over the {len(dm)} days collected"), width="stretch")
    else:
        st.caption(f"{len(dm)} day(s) of prices collected for this crop so far. A trend line appears after 5 days.")
    st.code(mine_txt, language=None)
    st.caption(f"Reported mandi prices for {last.date()} from data.gov.in. Today's price, not a forecast. Forecasts need years of history, which we have for onion; they extend to more crops as daily collection grows.")


def page_assistant():
    import numpy as np
    L = st.radio("Language / भाषा", ["English", "हिन्दी"], horizontal=True, key="fa_lang")
    t = _TX["en" if L == "English" else "hi"]
    hero(t["title"], t["sub"])
    with st.expander("\u0915\u0948\u0938\u0947 \u0907\u0938\u094d\u0924\u0947\u092e\u093e\u0932 \u0915\u0930\u0947\u0902" if L != "English" else "How to use (30 seconds)"):
        if L == "English":
            st.markdown("1. Pick your **crop** and enter how many **quintals** you have.\n2. Read the big card: it says **when and where to sell**.\n3. Open the tabs to see the price trend, the best time of year and your profit.\n4. Use **Price alert** to see the chance of reaching your target price, and copy the **message** to share.")
        else:
            st.markdown("1. \u0905\u092a\u0928\u0940 **\u092b\u0938\u0932** \u091a\u0941\u0928\u0947\u0902 \u0914\u0930 **\u0915\u094d\u0935\u093f\u0902\u091f\u0932** \u092e\u0947\u0902 \u092e\u093e\u0924\u094d\u0930\u093e \u0932\u093f\u0916\u0947\u0902\u0964\n2. \u092c\u0921\u093c\u093e \u0915\u093e\u0930\u094d\u0921 \u092a\u0922\u093c\u0947\u0902: \u0907\u0938\u092e\u0947\u0902 \u0932\u093f\u0916\u093e \u0939\u0948 **\u0915\u092c \u0914\u0930 \u0915\u0939\u093e\u0901 \u092c\u0947\u091a\u0928\u093e \u0939\u0948**\u0964\n3. \u092d\u093e\u0935 \u0915\u093e \u0930\u0941\u0916, \u0938\u092c\u0938\u0947 \u0905\u091a\u094d\u091b\u093e \u0938\u092e\u092f \u0914\u0930 \u092e\u0941\u0928\u093e\u092b\u093c\u093e \u0926\u0947\u0916\u0928\u0947 \u0915\u0947 \u0932\u093f\u090f \u091f\u0948\u092c \u0916\u094b\u0932\u0947\u0902\u0964\n4. **\u092d\u093e\u0935 \u0905\u0932\u0930\u094d\u091f** \u0938\u0947 \u0905\u092a\u0928\u0947 \u0932\u0915\u094d\u0937\u094d\u092f \u092d\u093e\u0935 \u0915\u0940 \u0938\u0902\u092d\u093e\u0935\u0928\u093e \u0926\u0947\u0916\u0947\u0902\u0964")
    try:
        data = load_forecasts()
    except Exception as e:
        st.error(f"Could not build forecasts: {e}"); return
    if not data:
        st.error("No crop has enough real history yet."); return
    import src.config as C
    from src.decision import recommend
    a1, a2 = st.columns(2)
    _live = [c for c in db_commodities() if c not in data]
    crop = a1.selectbox(t["crop"], list(data) + _live, key="fa_crop", format_func=lambda c: c if c in data else c + "  (live prices)")
    qty = a2.number_input(t["qty"], 1, 5000, 50, key="fa_qty")
    if crop not in data:
        _live_advisor(crop, qty, L != "English")
        return
    mk, fc, last_date = data[crop]
    price_now = {m: fc[(m, 7)]["last"][0] for m in mk}
    latest = {k: v["last"][1:] for k, v in fc.items()}
    rec = recommend(crop, qty, mk, price_now, latest, lam=0.5).sort_values("risk_score", ascending=False).reset_index(drop=True)
    _S0 = load_hist()[0]
    _, _fl = _sane(_S0, crop, [m for m in C.MARKETS if (crop, m) in _S0], C.HOME)
    if _fl:
        st.warning("Left out of the advice because the data looks unreliable: " + "; ".join(f"{str(k).split('(')[0].title()} ({v})" for k, v in _fl.items()))
    best = rec.iloc[0]
    nm = lambda m: str(m).split("(")[0].title()
    d = int(best.sell_after_days)
    base = rec[(rec.market == C.HOME) & (rec.sell_after_days == 0)]
    base_net = float(base.exp_net_per_qtl.iloc[0]) if len(base) else float(best.exp_net_per_qtl)
    gain = (float(best.exp_net_per_qtl) - base_net) * qty
    if d in (7, 14):
        lo, med, hi = latest[(best.market, d)]
        rel = (hi - lo) / med
        conf, col = (t["high"], GREEN) if rel < 0.12 else ((t["med"], AMBER) if rel < 0.25 else (t["low"], RED))
    else:
        conf, col = t["high"], GREEN
    head = f"{t['now']} {t['at']} {nm(best.market)}" if d == 0 else f"{t['wait']} {d} {t['days']}, {t['at']} {nm(best.market)}"
    sub = f"{t['earn']} <b>Rs {best.expected_total_Rs:,.0f}</b>." + (f" {t['worst']} <b>Rs {best.worst_net_per_qtl * qty:,.0f}</b>." if d > 0 else "")
    sub2 = f"+Rs {gain:,.0f} {t['more']}" if gain > 1 else t["same"]
    st.markdown(f"""<div style="background:linear-gradient(135deg,{GREEN},#1F5C42);color:white;border-radius:22px;padding:28px 30px;margin:8px 0 16px">
      <div style="font-size:2.1rem;font-weight:800;letter-spacing:.3px">{head}</div>
      <div style="font-size:1.15rem;margin-top:10px;opacity:.95">{sub}</div>
      <div style="font-size:1.05rem;margin-top:6px;opacity:.9">{sub2}</div>
      <div style="margin-top:14px"><span style="background:{col};padding:5px 14px;border-radius:999px;font-weight:700">{t['sure']} {conf}</span></div></div>""", unsafe_allow_html=True)
    home = C.HOME if C.HOME in mk else mk[0]
    p0, lo7, med7, hi7 = fc[(home, 7)]["last"]
    k = st.columns(3)
    kpi(k[0], f"Rs {p0:,.0f}", f"{t['price']} ({nm(home)})")
    kpi(k[1], f"Rs {med7:,.0f}", f"{t['week']}")
    kpi(k[2], f"Rs {lo7:,.0f} - {hi7:,.0f}", f"{t['range']} (80%)")
    st.write("")
    top = rec.head(5).iloc[::-1]
    lab = [("Sell today" if r.sell_after_days == 0 else f"Wait {int(r.sell_after_days)} days") + f", {nm(r.market)}" for r in top.itertuples()]
    fig = go.Figure()
    fig.add_trace(go.Bar(y=lab, x=top.expected_total_Rs, orientation="h", marker_color=GREEN, name="Expected", hovertemplate="Rs %{x:,.0f}<extra></extra>"))
    fig.add_trace(go.Scatter(y=lab, x=top.worst_net_per_qtl * qty, mode="markers", marker=dict(symbol="diamond", size=12, color=AMBER), name="Bad case", hovertemplate="Bad case: Rs %{x:,.0f}<extra></extra>"))
    fig.update_xaxes(title="Money you receive (Rs)")
    st.plotly_chart(_base(fig, 330, t["compare"]), width="stretch")
    _farmer_extras(crop, home, qty, fc, float(best.exp_net_per_qtl), base_net, L != "English")
    s1, s2 = st.columns(2)
    with s1:
        st.subheader(t["alert"])
        tgt = st.number_input(t["target"], 100, 100000, int(round(med7 * 1.1, -1)), 10, key="fa_tgt")
        hz = st.radio(t["when"], [7, 14], horizontal=True, format_func=lambda x: f"{x} {t['days']}", key="fa_hz")
        _, lo_, med_, hi_ = fc[(home, hz)]["last"]
        pr = _prob_at_least(lo_, med_, hi_, tgt)
        st.markdown(f"<div style='font-size:2rem;font-weight:800;color:{GREEN if pr >= .5 else (AMBER if pr >= .2 else RED)}'>{pr * 100:.0f}%</div><div>{t['chance']} ({nm(home)})</div>", unsafe_allow_html=True)
    with s2:
        st.subheader(t["share"])
        msg = f"{crop}: {head}. Rs {best.expected_total_Rs:,.0f} expected for {qty} quintal. Today's price at {nm(home)}: Rs {p0:,.0f}. (SmartAgri advisory, not a guarantee)"
        st.code(msg, language=None)
    with st.expander(t["sure"]):
        st.write("The advice comes from past real mandi prices. It is a guide, not a promise: prices can change with weather, news and government rules. Transport and storage costs are estimates. Please also check the price at your own mandi before selling.")
        st.caption(f"Data up to {last_date}. Historical case study, not live prices.")


# ---------- AI advisor: tool-using agent + retrieval-augmented answers over real price records ----------
_MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
_KB = [
 ("kb/forecast-interval", "Forecast range: the 80 percent price range comes from conformalized quantile regression. About 8 out of 10 real future prices should fall inside it. In the author's evaluation the range covered about 84 percent of real prices across nine markets near Aligarh, but only about 60 percent for Delhi at 14 days, so it is less reliable there."),
 ("kb/sell-decision", "Selling advice: net income per quintal is price times (1 minus spoilage) to the power of days, times (1 minus commission), minus transport and minus storage cost per day. Options are ranked by expected income minus a penalty for the gap between expected and worst-case income, so a safer option can win."),
 ("kb/accuracy", "Accuracy: in the author's preliminary evaluation the forecast model beat the simple no-change baseline in 8 of 9 markets at 7 days and 7 of 9 at 14 days. The result is consistent in direction but not proof, and only about two and a half years of onion history were available."),
 ("kb/real-option", "Storage as a real option: choosing the day to sell a stored crop is an optimal-stopping problem solved with Longstaff-Schwartz Monte Carlo. On historical onion prices, always waiting lost money on average after spoilage and storage costs, and the optimal-stopping policy avoided most of that loss but did not reliably beat selling immediately."),
 ("kb/assumptions", "Assumptions: transport costs, distances, spoilage and storage costs are placeholder assumptions and should be replaced with local figures before real use. Results come from a historical case study, not live predictions."),
 ("kb/coverage-of-crops", "Crop coverage: full forecasts exist only for crops with several years of daily price history, currently onion. Other commodities show today's reported mandi prices without a forecast, because only a few days of history have been collected."),
 ("kb/supply", "Supply signal: a day counts as an arrival spike when arrivals are well above the 60-day normal. In the author's test, spikes were not reliably followed by price falls, so arrivals alone are not used as a selling signal."),
 ("kb/data-sources", "Data sources: daily mandi prices and arrivals from the Government of India open data portal (data.gov.in, Agmarknet), a public historical onion price archive for 2020 to 2022, and Open-Meteo rainfall."),
]

@st.cache_data(show_spinner="Building the knowledge index from real price records...")
def rag_index():
    import numpy as np
    from sklearn.feature_extraction.text import TfidfVectorizer
    S, _ = load_hist()
    docs = []
    for (c, m), d in S.items():
        p = d["modal_price"].astype(float)
        a = pd.to_numeric(d["arrivals_qtl"], errors="coerce") if "arrivals_qtl" in d else None
        mk = str(m).split("(")[0].strip().title()
        for (y, mo), x in p.groupby([p.index.year, p.index.month]):
            if len(x) < 10:
                continue
            txt = f"{c} at {mk} market in {_MONTHS[mo - 1]} {y}: modal price averaged Rs {x.mean():.0f} per quintal, ranging from Rs {x.min():.0f} to Rs {x.max():.0f}."
            if a is not None:
                av = a.loc[x.index].mean()
                if av == av:
                    txt += f" Arrivals averaged {av:.0f} quintals per day."
            docs.append(dict(src=f"{c}/{mk}/{y}-{mo:02d}", text=txt))
    docs += [dict(src=s, text=t) for s, t in _KB]
    vec = TfidfVectorizer(ngram_range=(1, 2), stop_words="english", sublinear_tf=True)
    X = vec.fit_transform([d["text"] for d in docs])
    return docs, vec, X

def _retrieve(q, k=3):
    docs, vec, X = rag_index()
    sc = (X @ vec.transform([q]).T).toarray().ravel()
    ix = sc.argsort()[::-1][:k]
    return [(docs[i], float(sc[i])) for i in ix if sc[i] > 0]

_HI_CROP = {"pyaaz": "onion", "pyaz": "onion", "kanda": "onion", "aloo": "potato", "tamatar": "tomato", "gehu": "wheat", "gehun": "wheat",
            "chawal": "rice", "makka": "maize", "lahsun": "garlic", "adrak": "ginger", "mirch": "chilli"}

def _fuzzy(q, names, cutoff=0.82):
    import re, difflib
    ql = q.lower()
    for n in sorted(names, key=len, reverse=True):
        if len(n) > 2 and re.search(r"\b" + re.escape(n.lower()) + r"\b", ql):
            return n
    low = {n.lower(): n for n in names}
    for w in re.findall(r"[a-z]+", ql):
        if len(w) >= 4:
            m = difflib.get_close_matches(w, list(low), 1, cutoff)
            if m:
                return low[m[0]]
    return None

def _agent(q, data, S, crops_all, hi_qty=50):
    import re
    import numpy as np
    import src.config as C
    ql = q.lower()
    for k, v in _HI_CROP.items():
        ql = re.sub(r"\b" + k + r"\b", v, ql)
    trace, parts = [], []
    crop = _fuzzy(ql, crops_all)
    mq = re.search(r"(\d+)\s*(?:quintal|qtl|kwintal)", ql)
    qty = int(mq.group(1)) if mq else hi_qty
    month_year = bool(re.search("|".join(m.lower() for m in _MONTHS), ql) and re.search(r"\b20\d\d\b", ql))
    w = lambda p: bool(re.search(p, ql))
    season = w(r"season|month|time of year|best time|mahine")
    explain = w(r"how |why |reliab|accura|explain|what is|meaning|confiden|trust|assumption|method|data source|limit")
    advice = w(r"should i|sell now|sell today|sell |bech|wait|hold|best market|where to|when to|when should|kab |kahan") and not (season and not w(r"now|wait|should|today"))
    price = w(r"price|rate|bhav|cost of|kitna|how much|today|current|aaj")
    fcast = w(r"predict|next week|next month|tomorrow|this week|will |going to|7 day|14 day|expected|kal ")
    intents = [n for n, f in (("history", month_year), ("season", season), ("advice", advice), ("price", price), ("forecast", fcast)) if f]
    if month_year:
        intents = ["history"]
    tool_wanted = bool(intents)
    if crop and not intents and not explain:
        intents = ["price", "advice"]
    mk_all = sorted({m for (_, m) in S})
    base_of = lambda m: str(m).split("(")[0].strip()
    nm = lambda m: base_of(m).title()
    mname = _fuzzy(ql, [base_of(m) for m in mk_all], 0.85)
    market = next((m for m in mk_all if mname and base_of(m).lower() == mname.lower()), None)
    trace.append(f"Understand: crop = {crop or 'not named'}, market = {nm(market) if market else 'not named'}, quantity = {qty} quintals, intents = {intents or ['explain']}")
    if not crop and tool_wanted and not month_year and not (explain and not (price or advice or fcast)):
        have = ", ".join([c for c in crops_all if c not in data][:6])
        parts.append(f"Which crop do you mean? Full forecasts and advice are available for: {', '.join(data) or 'none yet'}. Live prices are also available for crops such as {have}. Try: 'Should I sell 50 quintals of onion now?'")
        trace.append("Clarify: crop missing, asked the user instead of guessing")
    elif month_year:
        top = _retrieve(q + (f" {crop}" if crop else ""), 1)
        if top:
            trace.append(f"Tool lookup_history -> {top[0][0]['src']} (score {top[0][1]:.2f})")
            parts.append(top[0][0]["text"])
    elif crop in data and intents:
        mk, fc, last_date = data[crop]
        home = market if market in mk else (C.HOME if C.HOME in mk else mk[0])
        if market and market not in mk:
            parts.append(f"I have no forecast history for {nm(market)}; showing {nm(home)} instead.")
        if "price" in intents or "forecast" in intents:
            p0, lo, med, hi = fc[(home, 7)]["last"]
            _, lo14, med14, hi14 = fc[(home, 14)]["last"]
            trace.append(f"Tool forecast({crop}, {nm(home)}) -> today Rs {p0:,.0f}; 7d Rs {lo:,.0f}-{hi:,.0f}; 14d Rs {lo14:,.0f}-{hi14:,.0f}")
            parts.append(f"{crop} at {nm(home)} was Rs {p0:,.0f} per quintal on {last_date}. In 7 days it is likely near Rs {med:,.0f} (80% range Rs {lo:,.0f} to {hi:,.0f}); in 14 days near Rs {med14:,.0f} (Rs {lo14:,.0f} to {hi14:,.0f}).")
        if "advice" in intents:
            from src.decision import recommend
            pn = {m: fc[(m, 7)]["last"][0] for m in mk}
            lt = {k: v["last"][1:] for k, v in fc.items()}
            rec = recommend(crop, qty, mk, pn, lt, lam=0.5).sort_values("risk_score", ascending=False).reset_index(drop=True)
            b = rec.iloc[0]; d = int(b.sell_after_days)
            hrow = rec[(rec.market == home) & (rec.sell_after_days == 0)]
            trace.append(f"Tool recommend({crop}, {qty} qtl) -> best {nm(b.market)}, wait {d} d, expected Rs {b.expected_total_Rs:,.0f}, bad case Rs {b.worst_net_per_qtl * qty:,.0f}")
            when = "today" if d == 0 else f"after {d} days"
            txt = f"For {qty} quintals of {crop}, the best option is to sell at {nm(b.market)} {when}: about Rs {b.expected_total_Rs:,.0f} expected" + (f", and about Rs {b.worst_net_per_qtl * qty:,.0f} even in a bad case." if d > 0 else ".")
            if len(hrow):
                g = (float(b.exp_net_per_qtl) - float(hrow.exp_net_per_qtl.iloc[0])) * qty
                txt += f" Selling today at {nm(home)} would give about Rs {hrow.expected_total_Rs.iloc[0]:,.0f}" + (f", so the advice adds about Rs {g:,.0f}." if g > 1 else ", which is as good as the alternatives.")
            txt += f" Transport and storage use assumed costs, measured from {nm(C.HOME)}."
            parts.append(txt)
        if "season" in intents:
            px = S[(crop, home)]["modal_price"].astype(float)
            idx = (px / px.rolling(365, center=True, min_periods=180).mean()).dropna()
            mo = (idx.groupby(idx.index.month).mean() - 1) * 100
            trace.append(f"Tool seasonality({crop}, {nm(home)}) -> best {_MONTHS[int(mo.idxmax()) - 1]}, weakest {_MONTHS[int(mo.idxmin()) - 1]}")
            parts.append(f"At {nm(home)}, {crop} prices are usually highest in {_MONTHS[int(mo.idxmax()) - 1]} ({mo.max():+.0f}% vs the yearly average) and lowest in {_MONTHS[int(mo.idxmin()) - 1]} ({mo.min():+.0f}%). This is a pattern from about {len(idx) // 30} months of data, not a rule.")
    elif crop and intents:
        df = db_commodity_df(crop)
        if df.empty:
            parts.append(f"I have no recent prices for {crop}.")
        else:
            last = df.date.max(); cur = df[(df.date == last) & (df.modal > 0)]
            med = cur.modal.median(); cur = cur[(cur.modal < 3 * med) & (cur.modal > med / 3)]
            g = cur.groupby(["market", "state"], as_index=False).modal.mean().sort_values("modal", ascending=False)
            trace.append(f"Tool live_prices({crop}) -> {len(g)} markets on {last.date()}")
            lm = _fuzzy(ql, [nm(x) for x in g.market], 0.85)
            sel = g[g.market.str.lower().str.contains(lm.lower(), regex=False)] if lm else g.iloc[0:0]
            if len(sel):
                r = sel.iloc[0]; same = g[g.state == r.state].iloc[0]
                parts.append(f"{crop} at {nm(r.market)} ({r.state}) was about Rs {r.modal:,.0f} per quintal on {last.date()}. The best price in {r.state} that day was {nm(same.market)} at Rs {same.modal:,.0f}.")
            else:
                parts.append(f"The highest {crop} prices on {last.date()}: " + ", ".join(f"{nm(r.market)} ({r.state}) Rs {r.modal:,.0f}" for r in g.head(3).itertuples()) + f". The middle price across {len(g)} markets was Rs {g.modal.median():,.0f}.")
            if "advice" in intents:
                parts.append(f"Best place to sell {crop} today: {nm(g.iloc[0].market)} ({g.iloc[0].state}) at Rs {g.iloc[0].modal:,.0f}, before transport. I cannot say whether waiting would pay, because there is no forecast for {crop} yet.")
            if "forecast" in intents or "season" in intents:
                parts.append(f"There is no forecast or seasonal pattern for {crop} yet, because only a few days of history have been collected. Onion has years of history and full forecasts.")
    hits = _retrieve(q if not crop else f"{q} {crop}")
    trace.append("Retrieve: " + ("; ".join(f"{d['src']} ({s:.2f})" for d, s in hits) if hits else "no relevant record"))
    return parts, hits, trace


def _llm_polish(q, parts, hits):
    import os
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        return None
    try:
        import anthropic
        ctx = "\n".join(parts) + "\n" + "\n".join(f"[{i + 1}] {d['text']}" for i, (d, _) in enumerate(hits))
        r = anthropic.Anthropic(api_key=key).messages.create(model=os.environ.get("SA_LLM_MODEL", "claude-sonnet-4-5"), max_tokens=350,
            system="You are a mandi price advisor for Indian farmers. Answer in simple words using ONLY the context. Cite sources as [1], [2]. If the context lacks the answer, say so. Never promise profit.",
            messages=[{"role": "user", "content": f"Question: {q}\n\nContext:\n{ctx}"}])
        return r.content[0].text
    except Exception:
        return None

def page_ai():
    hero("AI advisor", "Ask in plain words. An agent decides which tool to run, then answers using the forecasts and real price records it retrieved, with sources.")
    st.markdown("""<section class="sa-agent-panel" aria-label="How the SmartAgri AI agent works">
      <div class="sa-agent-head">
        <div class="sa-agent-mark" aria-hidden="true">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
            <path d="M12 3v3M5.5 8h13a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2h-13a2 2 0 0 1-2-2v-8a2 2 0 0 1 2-2Z"/>
            <path d="M8 13h.01M16 13h.01M9 17h6M3.5 12H1M23 12h-2"/>
          </svg>
        </div>
        <div class="sa-agent-title">
          <span class="sa-agent-eyebrow">SMARTAGRI AI AGENT</span>
          <strong>Evidence-first market guidance</strong>
        </div>
        <span class="sa-agent-pill">TOOL-ASSISTED</span>
      </div>
      <div class="sa-agent-steps">
        <div class="sa-agent-step"><span>01 · UNDERSTAND</span><b>Read your question</b><small>Find crop, market and intent</small></div>
        <div class="sa-agent-step"><span>02 · SELECT</span><b>Choose the right tool</b><small>Price, forecast or selling advice</small></div>
        <div class="sa-agent-step"><span>03 · VERIFY</span><b>Retrieve evidence</b><small>Use project records and sources</small></div>
        <div class="sa-agent-step"><span>04 · RESPOND</span><b>Explain the result</b><small>Grounded answer, not a guess</small></div>
      </div>
    </section>""", unsafe_allow_html=True)
    try:
        data = load_forecasts()
        S, crops = load_hist()
    except Exception as e:
        st.error(f"Could not start the advisor: {e}"); return
    crops_all = list(dict.fromkeys(list(crops) + (db_commodities() if db_ok() else [])))
    if "ai_chat" not in st.session_state:
        st.session_state["ai_chat"] = []
    ex = ["Should I sell 50 quintals of onion now or wait?", "What will onion price be next week in Agra?", "Which month is best to sell onion?", "How reliable is the forecast range?"]
    cols = st.columns(len(ex)); picked = None
    for c, e in zip(cols, ex):
        if c.button(e, key="ex_" + e[:12], use_container_width=True):
            picked = e
    for role, text, extra in st.session_state["ai_chat"]:
        with st.chat_message(role):
            st.markdown(text)
            if extra:
                with st.expander("How the agent got this answer"):
                    st.markdown("\n".join(f"- {x}" for x in extra["trace"]))
                    for i, (d, s) in enumerate(extra["hits"]):
                        st.caption(f"[{i + 1}] {d['src']} (match {s:.2f}): {d['text']}")
    q = st.chat_input("Ask about prices, when to sell, or how the forecast works") or picked
    if q:
        st.session_state["ai_chat"].append(("user", q, None))
        parts, hits, trace = _agent(q, data, S, crops_all)
        ans = _llm_polish(q, parts, hits)
        if not ans:
            body = "\n\n".join(parts) if parts else "Here is what the project records say."
            if hits:
                body += "\n\n**Evidence**\n" + "\n".join(f"- [{i + 1}] {d['text']}" for i, (d, _) in enumerate(hits))
            ans = body
        ans += "\n\n*A guide, not a promise. Costs are assumptions and results are from historical data.*"
        st.session_state["ai_chat"].append(("assistant", ans, dict(trace=trace, hits=hits)))
        st.rerun()
    with st.expander("Retrieval self-test"):
        docs, vec, X = rag_index()
        rng = __import__("numpy").random.default_rng(0)
        pool = [d for d in docs if not d["src"].startswith("kb/")]
        samp = [pool[i] for i in rng.choice(len(pool), min(40, len(pool)), replace=False)]
        ok = 0
        for d in samp:
            c, mk_, ym = d["src"].split("/"); y, mo = ym.split("-")
            qq = f"{c} price at {mk_} in {_MONTHS[int(mo) - 1]} {y}"
            h = _retrieve(qq, 1)
            ok += int(bool(h) and h[0][0]["src"] == d["src"])
        st.metric("Top-1 retrieval accuracy on auto-generated questions", f"{ok / len(samp) * 100:.0f}%")
        st.caption(f"{len(docs)} records indexed (monthly price and arrival summaries plus {len(_KB)} project notes). Retrieval uses TF-IDF with bigrams. The test asks for a month and market and checks the right record comes first. Set ANTHROPIC_API_KEY to let Claude word the answer from the same retrieved context; without it the advisor answers from templates and never invents numbers.")


st.markdown("""<style>
/* sa-theme */
.stApp { background: radial-gradient(1100px 520px at 88% -8%, rgba(47,125,91,.18), transparent 62%), radial-gradient(900px 520px at -8% 8%, rgba(224,165,38,.15), transparent 58%), linear-gradient(180deg,#F8F9F3 0%,#EDF3EA 100%) !important; }
[data-testid="stHeader"] { background: transparent; }
.block-container { max-width: 1120px; padding-top: 1.2rem; }
h1, h2, h3 { color: #14231F; letter-spacing: -.2px; }
[data-testid="stMetric"], .stNumberInput, .stSelectbox, .stTextInput { background: transparent; }
div[data-testid="stTabs"] button[aria-selected="true"] { color: #2F7D5B; border-bottom: 3px solid #2F7D5B; }
[data-testid="stChatMessage"] { background: white; border-radius: 18px; box-shadow: 0 2px 14px rgba(20,35,31,.07); padding: 14px 18px; }
[data-testid="stSidebar"] { border-right: 1px solid #E1DED0; }
</style>""", unsafe_allow_html=True)
st.markdown("""<style>
/* sa-theme2 */
.stApp { background-color: #F4F7EF !important;
  background-image: radial-gradient(1000px 480px at 90% -6%, rgba(47,125,91,.28), transparent 62%), radial-gradient(800px 480px at -6% 6%, rgba(224,165,38,.24), transparent 58%),
  url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='90' height='90'><g fill='none' stroke='%232F7D5B' stroke-opacity='.10' stroke-width='1.6'><path d='M45 80 V30'/><path d='M45 52 q-14-4-16-18 q14 2 16 18z'/><path d='M45 42 q14-4 16-18 q-14 2-16 18z'/><path d='M45 62 q-12-3-14-15 q12 2 14 15z'/></g></svg>") !important;
  background-attachment: fixed !important; }
.block-container { background: rgba(255,255,255,.55); border-radius: 28px; padding: 1.6rem 2rem 2rem !important; margin-top: 1rem; box-shadow: 0 10px 40px rgba(20,35,31,.08); backdrop-filter: blur(6px); }
[data-testid="stSidebar"] > div { background: linear-gradient(185deg,#1F5C42 0%,#2F7D5B 60%,#4C9A73 100%) !important; }
[data-testid="stSidebar"] * { color: #F2F7F1 !important; }
[data-testid="stSidebarNav"] a[aria-current="page"] { background: rgba(255,255,255,.22) !important; }
[data-testid="stSidebarNav"] a:hover { background: rgba(255,255,255,.12) !important; }
</style>""", unsafe_allow_html=True)

st.markdown("""<style>
/* sa-polish */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"], .stMarkdown, button, input, textarea { font-family: 'Inter', sans-serif !important; }
.block-container { padding-top: 1.6rem; max-width: 1180px; }
[data-testid="stSidebar"] { background: linear-gradient(180deg, #F3F6F1 0%, #E6EEE6 100%); }
[data-testid="stSidebarNav"] a { border-radius: 12px; padding: 6px 10px; font-weight: 600; }
[data-testid="stSidebarNav"] a[aria-current="page"] { background: #2F7D5B; color: white !important; }
[data-testid="stSidebarNav"] span[data-testid="stSidebarNavSeparator"], [data-testid="stSidebarNav"] header { font-weight: 800; letter-spacing: .4px; }
.stButton > button, .stDownloadButton > button { border-radius: 12px; font-weight: 600; border: 0; background: #2F7D5B; color: white; padding: .55rem 1.1rem; }
.stButton > button:hover, .stDownloadButton > button:hover { background: #256548; color: white; }
[data-testid="stPlotlyChart"] { background: white; border-radius: 18px; padding: 6px; box-shadow: 0 2px 14px rgba(20,35,31,.07); }
[data-testid="stDataFrame"] { border-radius: 14px; overflow: hidden; }
[data-testid="stExpander"] { border-radius: 14px; border: 1px solid #E1DED0; }
[data-testid="stAlert"] { border-radius: 14px; }
input, [data-baseweb="select"] > div { border-radius: 12px !important; }
@media (max-width: 700px) { .block-container { padding: 1rem .8rem; } h1 { font-size: 1.6rem !important; } }
</style>""", unsafe_allow_html=True)

st.markdown("<style>@import url('https://fonts.googleapis.com/css2?family=Fraunces:wght@600;700&family=Inter:wght@400;500;600;700&display=swap');</style>", unsafe_allow_html=True)
st.markdown("""<style>
/* sa-theme3 */
:root { --g1:#143D2B; --g2:#1F5C42; --g3:#2F7D5B; --gold:#E0A526; --cream:#FBF8F0; --ink:#14231F; }
html, body, .stApp, .stMarkdown, p, label, input, textarea, button { font-family: 'Inter', 'Segoe UI', sans-serif !important; }
h1, h2, h3, .hero h1, .kpi .v { font-family: 'Fraunces', Georgia, serif !important; }
.stApp { background-color: var(--cream) !important;
  background-image: radial-gradient(900px 420px at 95% -5%, rgba(47,125,91,.22), transparent 60%), radial-gradient(700px 420px at -5% 0%, rgba(224,165,38,.20), transparent 60%),
  url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='120' height='120'><g fill='none' stroke='%232F7D5B' stroke-opacity='.07' stroke-width='1.5'><path d='M60 105 V40'/><path d='M60 70 q-16-5-19-22 q16 3 19 22z'/><path d='M60 56 q16-5 19-22 q-16 3-19 22z'/><path d='M60 84 q-14-4-17-18 q14 3 17 18z'/><path d='M60 40 q-5-14 0-26 q5 12 0 26z'/></g></svg>") !important;
  background-attachment: fixed !important; }
.block-container { background: rgba(255,255,255,.72); border-radius: 30px; padding: 1.2rem 2.2rem 2.4rem !important; margin-top: 0; box-shadow: 0 14px 50px rgba(20,35,31,.10); border: 1px solid rgba(255,255,255,.8); max-width: 1180px; }
.hero { background: linear-gradient(120deg, var(--g1) 0%, var(--g2) 55%, #4C9A73 100%) !important; border-radius: 26px !important; padding: 30px 36px !important; position: relative; overflow: hidden; box-shadow: 0 14px 34px rgba(20,61,43,.28) !important; border: 0 !important; margin-bottom: 20px !important; }
.hero::after { content: "\\1F33E"; position: absolute; right: 26px; top: -18px; font-size: 9rem; opacity: .13; }
.hero::before { content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 8px; background: linear-gradient(180deg, var(--gold), #F3D27A); }
.hero h1 { color: #fff !important; font-size: 2.3rem !important; font-weight: 700 !important; margin: 0 0 6px !important; letter-spacing: -.3px; }
.hero p { color: rgba(255,255,255,.92) !important; font-size: 1.08rem !important; max-width: 780px; margin: 0 !important; }
.kpi { background: #fff !important; border-radius: 20px !important; padding: 18px 20px !important; border: 0 !important; border-left: 6px solid var(--gold) !important; box-shadow: 0 6px 22px rgba(20,35,31,.08) !important; transition: transform .2s, box-shadow .2s; }
.kpi:hover { transform: translateY(-3px); box-shadow: 0 12px 28px rgba(20,35,31,.14) !important; }
.kpi .v { color: var(--g3) !important; font-size: 1.9rem !important; font-weight: 700 !important; line-height: 1.15; }
.kpi .l { color: #5B6B65 !important; font-size: .78rem !important; text-transform: uppercase; letter-spacing: .6px; font-weight: 600; margin-top: 4px; }
.card { background: #fff !important; border-radius: 20px !important; border: 0 !important; border-top: 5px solid var(--g3) !important; box-shadow: 0 6px 22px rgba(20,35,31,.08) !important; padding: 18px 20px !important; }
.card h4 { color: var(--g2) !important; font-family: 'Fraunces', Georgia, serif !important; }
h2, h3 { color: var(--g1) !important; font-weight: 700 !important; }
div[data-testid="stTabs"] [role="tablist"] { gap: 8px; border-bottom: 0 !important; }
div[data-testid="stTabs"] button[role="tab"] { background: #EAF1E7; border-radius: 999px; padding: 8px 20px; font-weight: 600; border: 0 !important; }
div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] { background: var(--g3); color: #fff !important; }
div[data-testid="stTabs"] [data-baseweb="tab-highlight"], div[data-testid="stTabs"] [data-baseweb="tab-border"] { display: none; }
.stButton > button, .stDownloadButton > button { background: linear-gradient(135deg, var(--g3), var(--g2)) !important; border-radius: 14px !important; box-shadow: 0 6px 16px rgba(31,92,66,.28); transition: transform .15s; }
.stButton > button:hover, .stDownloadButton > button:hover { transform: translateY(-2px); }
[data-testid="stPlotlyChart"] { background: #fff !important; border-radius: 22px !important; padding: 10px !important; box-shadow: 0 6px 24px rgba(20,35,31,.08) !important; }
[data-testid="stSidebar"] > div { background: linear-gradient(185deg, var(--g1) 0%, var(--g2) 55%, #3C8A66 100%) !important; }
[data-testid="stSidebar"] * { color: #F2F7F1 !important; }
[data-testid="stSidebarNav"]::before { content: "\\1F33E  SmartAgri"; display: block; font-family: 'Fraunces', Georgia, serif; font-size: 1.55rem; font-weight: 700; color: #fff; padding: 14px 18px 4px; }
[data-testid="stSidebarNav"] a { border-radius: 12px !important; margin: 2px 8px; }
[data-testid="stSidebarNav"] a[aria-current="page"] { background: rgba(255,255,255,.20) !important; box-shadow: inset 4px 0 0 var(--gold); }
[data-testid="stSidebarNav"] a:hover { background: rgba(255,255,255,.12) !important; }
.stAppDeployButton, [data-testid="stToolbar"] { display: none !important; }
[data-testid="stAlert"] { border-radius: 16px !important; border: 0 !important; box-shadow: 0 4px 16px rgba(20,35,31,.06); }
[data-testid="stExpander"] { background: #fff; border-radius: 16px !important; border: 1px solid #E5E2D3 !important; }
[data-testid="stChatMessage"] { background: #fff !important; border-radius: 20px !important; box-shadow: 0 4px 18px rgba(20,35,31,.07); }
[data-testid="stChatInput"] { border-radius: 18px !important; }
[data-testid="stDataFrame"] { border-radius: 16px; overflow: hidden; box-shadow: 0 4px 16px rgba(20,35,31,.06); }
@media (max-width: 700px) { .block-container { padding: 1rem .9rem !important; border-radius: 18px; } .hero h1 { font-size: 1.6rem !important; } }
[data-testid="stHeader"] { height: 1.6rem !important; min-height: 0 !important; }
</style>""", unsafe_allow_html=True)
def _banner(title, sub, hi):
    chips = ["असली मंडी डेटा", "80% भाव सीमा", "हिन्दी और English"] if hi else ["Real mandi data", "Forecast with 80% range", "Hindi and English"]
    ch = "".join(f"<span class='sa-pill'>{c}</span>" for c in chips)
    st.markdown(f'<div class="hero"><h1>{title}</h1><p>{sub}</p><div class="sa-pills">{ch}</div></div>', unsafe_allow_html=True)

def _sa_header():
    sec = next((k for k, v in _nav.items() if pg in v), "")
    try:
        s = db_summary(); dt = str(s["last"])[:10] if s and s.get("last") else None
    except Exception:
        dt = None
    chips = (f'<span class="sa-chip ok">&#9679; Prices to {dt}</span>' if dt else '<span class="sa-chip ok">&#9679; Historical case study</span>') + '<span class="sa-chip warn">Costs: assumed</span><span class="sa-chip ok">&#9679; A guide, not a promise</span>'
    st.markdown(f'<div class="sa-crumb"><span>{sec} / <b>{pg.title}</b></span><span class="sa-chips">{chips}</span></div>', unsafe_allow_html=True)

def _sa_footer():
    st.markdown("""<div class="sa-foot"><div><b>About</b><br>SmartAgri Market Intelligence Platform. AI/ML decision support for Indian mandi prices: forecasts, selling advice and market insight.<br>Final-year capstone, IILM University.</div>
    <div><b>Data</b><br>Daily mandi prices: data.gov.in (Agmarknet)<br>Historical onion archive 2020 to 2022<br>Rainfall: Open-Meteo</div>
    <div><b>Team</b><br>Mr. Vijay Dakadiya (guide)<br>Rishabh Jadaun &middot; Sanjog Saxena<br>Aaditya Saxena &middot; Kiran Shetty</div></div>
    <div class="sa-foot2">Costs and distances are assumptions. Forecasts are historical case-study results, not live predictions.</div>""", unsafe_allow_html=True)


st.markdown("""<style>
/* sa-theme6 */
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"], [data-testid="stExpandSidebarButton"] { display: none !important; }
[data-testid="stHeader"] { height: 3.4rem !important; min-height: 3.4rem !important; background: linear-gradient(90deg, #143D2B, #1F5C42) !important; box-shadow: 0 4px 18px rgba(20,61,43,.35); }
[data-testid="stHeader"] a, [data-testid="stHeader"] button, [data-testid="stHeader"] span, [data-testid="stHeader"] p { color: #F2F7F1 !important; font-weight: 600; }
[data-testid="stHeader"] a[aria-current="page"], [data-testid="stHeader"] a[kind="headerNoPadding"][aria-current="page"] { background: rgba(255,255,255,.22) !important; border-radius: 999px !important; }
[data-testid="stHeader"] a:hover { background: rgba(255,255,255,.14) !important; border-radius: 999px !important; }
.block-container, [data-testid='stMainBlockContainer'] { max-width: 1240px !important; padding-top: .4rem !important; margin-top: .3rem !important; }
[data-testid='stMain'] > div:first-child { padding-top: 0 !important; }
[data-testid='stAppViewContainer'] > .stMain, section.stMain { padding-top: 0 !important; }
.hero::before { display: none !important; }
.hero { padding: 28px 36px 56px !important; }
.hero::after { content: "" !important; position: absolute; left: 0; right: 0; bottom: -1px; top: auto !important; right: 0 !important; font-size: 0 !important; opacity: 1 !important; height: 38px; background: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 700 40' preserveAspectRatio='none'><path d='M0 22 Q175 -6 350 20 T700 14 V40 H0Z' fill='%23FDFDFB'/></svg>") bottom / 100% 100% no-repeat; }
.sa-pills { margin-top: 14px; }
.sa-pill { background: rgba(255,255,255,.18); border-radius: 999px; padding: 4px 14px; margin-right: 8px; font-size: .85rem; font-weight: 600; color: #fff; }
.sa-crumb { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px; background: #fff; border-radius: 14px; padding: 9px 16px; margin-bottom: 14px; box-shadow: 0 3px 14px rgba(20,35,31,.07); font-size: .88rem; color: #6B7A73; }
.sa-crumb b { color: #143D2B; }
.sa-chips { display: flex; gap: 8px; flex-wrap: wrap; }
.sa-chip { border-radius: 999px; padding: 3px 11px; font-size: .78rem; font-weight: 600; }
.sa-chip.ok { background: #E3F5E8; color: #1F7A3E; }
.sa-chip.warn { background: #FFF4D6; color: #8A6200; }
.sa-foot { margin-top: 36px; background: #143D2B; color: #DDEBE2; border-radius: 22px 22px 0 0; padding: 22px 30px; display: grid; grid-template-columns: repeat(3, 1fr); gap: 22px; font-size: .86rem; line-height: 1.55; }
.sa-foot b { color: #fff; font-size: .95rem; }
.sa-foot2 { background: #0E2A1E; color: #B9CFC2; border-radius: 0 0 22px 22px; padding: 10px 30px; font-size: .78rem; text-align: center; }
@media (max-width: 760px) { .sa-foot { grid-template-columns: 1fr; } }
[data-testid="stToolbar"] { display: flex !important; visibility: visible !important; }
[data-testid="stToolbar"] [data-testid="stAppDeployButton"], .stAppDeployButton, [data-testid="stMainMenu"] { display: none !important; }
[data-testid="stToolbar"] * { color: #F2F7F1 !important; }
[data-testid="stToolbar"] ul, [data-testid="stToolbar"] [role="listbox"], [data-baseweb="popover"] * { color: #14231F !important; }
[data-testid="stToolbar"] a, [data-testid="stToolbar"] button { border-radius: 999px !important; font-weight: 600 !important; }
</style>""", unsafe_allow_html=True)
st.markdown("""<style>
/* sa-ui-refresh */
:root {
  --sa-ink: #17352A;
  --sa-muted: #63756C;
  --sa-line: #E4EAE2;
  --sa-surface: #FFFFFF;
  --sa-soft: #F3F7F1;
  --sa-shadow: 0 8px 24px rgba(20, 61, 43, .08);
}
html { scroll-behavior: smooth; }
body, .stApp { color: var(--sa-ink); }
.block-container {
  box-shadow: 0 18px 56px rgba(20, 35, 31, .11);
  border-color: rgba(255, 255, 255, .92);
}
[data-testid="stHeader"] {
  backdrop-filter: blur(14px);
  border-bottom: 1px solid rgba(255, 255, 255, .12);
}
[data-testid="stHeader"] nav a {
  min-height: 2.45rem;
  padding: .5rem .85rem !important;
  border-radius: 999px !important;
  transition: background-color .18s ease, transform .18s ease;
}
[data-testid="stHeader"] nav a:hover { transform: translateY(-1px); }
.sa-crumb {
  min-height: 42px;
  padding: 10px 16px;
  border: 1px solid rgba(228, 234, 226, .8);
}
.sa-chip { line-height: 1.5; }
.hero {
  padding: 18px 28px 36px !important;
  margin-bottom: 14px !important;
  border: 1px solid rgba(255, 255, 255, .16) !important;
  border-radius: 23px !important;
  box-shadow: 0 18px 42px rgba(20, 61, 43, .24) !important;
  background-image:
    linear-gradient(110deg, #143D2B 0%, #1F5C42 58%, rgba(76, 154, 115, .78) 100%),
    url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 360 200'%3E%3Ccircle cx='280' cy='55' r='30' fill='%23F5D984' fill-opacity='.72'/%3E%3Cpath d='M0 126Q82 90 170 128T360 117V200H0Z' fill='%23A9D49A' fill-opacity='.52'/%3E%3Cpath d='M0 155Q95 119 188 157T360 145V200H0Z' fill='%2378B47D' fill-opacity='.48'/%3E%3Cpath d='M0 183Q92 151 184 184T360 174V200H0Z' fill='%23D4E7B5' fill-opacity='.42'/%3E%3C/svg%3E") !important;
  background-size: 100% 100%, 340px 100%;
  background-position: center, right center;
  background-repeat: no-repeat;
}
.hero::before {
  display: block !important;
  content: "";
  position: absolute;
  z-index: 1;
  left: 0;
  top: 0;
  bottom: 24px;
  width: 5px;
  background: linear-gradient(180deg, #F5D984, #D89D27);
}
.hero::after { height: 26px !important; }
.hero h1 { font-size: 1.95rem !important; line-height: 1.12 !important; }
.hero p { font-size: 1rem !important; line-height: 1.5 !important; }
.stMarkdown p { line-height: 1.62; }
.stMarkdown h2, .stMarkdown h3 {
  margin-top: 1.65rem;
  margin-bottom: .75rem;
}
.kpi, .card {
  box-shadow: var(--sa-shadow) !important;
  transition: transform .18s ease, box-shadow .18s ease;
}
.kpi:hover, .card:hover {
  transform: translateY(-2px);
  box-shadow: 0 14px 30px rgba(20, 61, 43, .13) !important;
}
div[data-testid="stMetric"] {
  padding: 1rem 1.1rem;
  border: 1px solid var(--sa-line);
  border-radius: 16px;
  background: linear-gradient(145deg, #FFFFFF, #F7FAF6);
  box-shadow: 0 5px 16px rgba(20, 61, 43, .06);
}
[data-testid="stSelectbox"] [data-baseweb="select"] > div,
[data-testid="stMultiSelect"] [data-baseweb="select"] > div,
[data-testid="stNumberInput"] input,
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea,
[data-testid="stChatInput"] textarea {
  border-color: #D8E2D8 !important;
  border-radius: 12px !important;
  background-color: #FFFFFF !important;
  transition: border-color .16s ease, box-shadow .16s ease;
}
[data-testid="stSelectbox"] [data-baseweb="select"] > div:focus-within,
[data-testid="stMultiSelect"] [data-baseweb="select"] > div:focus-within,
[data-testid="stNumberInput"] input:focus,
[data-testid="stTextInput"] input:focus,
[data-testid="stTextArea"] textarea:focus,
[data-testid="stChatInput"] textarea:focus {
  border-color: #2F7D5B !important;
  box-shadow: 0 0 0 3px rgba(47, 125, 91, .14) !important;
}
.stButton > button, .stDownloadButton > button {
  min-height: 2.7rem;
  box-shadow: 0 5px 14px rgba(31, 92, 66, .2) !important;
  transition: transform .16s ease, box-shadow .16s ease, filter .16s ease;
}
.stButton > button:hover, .stDownloadButton > button:hover {
  filter: brightness(1.05);
  box-shadow: 0 8px 18px rgba(31, 92, 66, .25) !important;
}
.stButton > button:focus-visible, .stDownloadButton > button:focus-visible {
  outline: 3px solid rgba(224, 165, 38, .72) !important;
  outline-offset: 2px;
}
div[data-testid="stTabs"] button[role="tab"] {
  transition: color .16s ease, background-color .16s ease, transform .16s ease;
}
div[data-testid="stTabs"] button[role="tab"]:hover { transform: translateY(-1px); }
[data-testid="stExpander"] {
  background: rgba(255, 255, 255, .9) !important;
  box-shadow: 0 4px 14px rgba(20, 61, 43, .045);
}
[data-testid="stAlert"] {
  border: 1px solid rgba(47, 125, 91, .12) !important;
  box-shadow: 0 5px 16px rgba(20, 61, 43, .06) !important;
}
[data-testid="stPlotlyChart"], [data-testid="stDataFrame"] {
  border: 1px solid var(--sa-line);
  box-shadow: 0 7px 20px rgba(20, 61, 43, .07) !important;
}
[data-testid="stChatMessage"] {
  border: 1px solid var(--sa-line);
}
.sa-foot {
  border: 1px solid rgba(255, 255, 255, .1);
  box-shadow: 0 14px 30px rgba(14, 42, 30, .16);
}
.sa-agent-panel {
  margin: 0 0 16px;
  padding: 16px 18px;
  border: 1px solid #E1EAE0;
  border-radius: 18px;
  background: linear-gradient(135deg, #FFFFFF 0%, #F2F7F1 100%);
  box-shadow: 0 8px 22px rgba(20, 61, 43, .07);
}
.sa-agent-head {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 14px;
}
.sa-agent-mark {
  display: grid;
  place-items: center;
  width: 42px;
  height: 42px;
  flex: 0 0 42px;
  border-radius: 14px;
  background: linear-gradient(145deg, #1F5C42, #3F966B);
  color: #FFFFFF;
}
.sa-agent-mark svg { width: 23px; height: 23px; }
.sa-agent-title { display: grid; gap: 2px; }
.sa-agent-title strong { color: #17352A; font-size: .98rem; }
.sa-agent-eyebrow {
  color: #638171;
  font-size: .66rem;
  font-weight: 800;
  letter-spacing: .12em;
}
.sa-agent-pill {
  margin-left: auto;
  padding: 5px 10px;
  border: 1px solid #D9EADF;
  border-radius: 999px;
  background: #EAF5EC;
  color: #26734D;
  font-size: .68rem;
  font-weight: 800;
  letter-spacing: .06em;
}
.sa-agent-steps {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 9px;
}
.sa-agent-step {
  min-width: 0;
  padding: 10px 12px;
  border: 1px solid #E7EDE5;
  border-radius: 13px;
  background: rgba(255, 255, 255, .86);
}
.sa-agent-step span {
  display: block;
  margin-bottom: 4px;
  color: #3D9167;
  font-size: .65rem;
  font-weight: 800;
  letter-spacing: .08em;
}
.sa-agent-step b {
  display: block;
  color: #234435;
  font-size: .83rem;
}
.sa-agent-step small {
  display: block;
  margin-top: 3px;
  color: #718078;
  font-size: .72rem;
  line-height: 1.4;
}
@media (max-width: 760px) {
  .block-container {
    padding: .9rem .9rem 1.6rem !important;
    border-radius: 20px;
  }
  .sa-crumb { align-items: flex-start; }
  .sa-chips { gap: 6px; }
  .hero { padding: 18px 18px 34px !important; border-radius: 20px !important; }
  .hero h1 { font-size: 1.55rem !important; }
  .hero p { font-size: .92rem !important; }
  .hero { background-size: 100% 100%, 160px 100%; }
  .sa-foot { padding: 20px; }
  .sa-agent-panel { padding: 13px; }
  .sa-agent-steps { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
@media (max-width: 420px) {
  .sa-agent-pill { display: none; }
  .sa-agent-steps { grid-template-columns: 1fr 1fr; }
}
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    scroll-behavior: auto !important;
    transition-duration: .01ms !important;
    animation-duration: .01ms !important;
  }
}
</style>""", unsafe_allow_html=True)
_nav = {
    "For farmers": [
        st.Page(page_home, title="Home", icon="🏠", default=True),
        st.Page(page_ai, title="AI advisor", icon="\U0001F916"),
        st.Page(page_assistant, title="Farmer assistant", icon="\U0001F33E"),
        st.Page(page_live, title="Live price", icon="💹"),
        st.Page(page_board, title="Price board", icon="📊"),
        st.Page(page_pulse, title="Market pulse", icon="\U0001F4C8"),
    ],
    "Expert tools": [
        st.Page(page_forecast, title="Forecast and decision", icon="🔮"),
        st.Page(page_research, title="Research results", icon="\U0001F9EA"),
        st.Page(page_health, title="Model health", icon="\U0001FA7A"),
        st.Page(page_supply, title="Supply intelligence", icon="\U0001F69A"),
        st.Page(page_option, title="Storage as a real option", icon="\U0001F9EA"),
    ],
    "Project": [
        st.Page(page_about, title="About and limits", icon="ℹ️"),
    ],
}
pg = st.navigation(_nav, position="top")
_sa_header()
pg.run()
_sa_footer()
