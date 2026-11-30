# add_endterm.py - run once from the project folder:  python add_endterm.py
import os
t = open("app.py", encoding="utf-8").read()
PAGES = r'''# ---------- page: risk simulator ----------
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
    crop = x1.selectbox("Crop", list(data), key="mh_crop")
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

'''
API = r'''# SmartAgri REST API.  Run:  python -m uvicorn api:app --reload   (docs at /docs)
from functools import lru_cache
import numpy as np
from fastapi import FastAPI, HTTPException
from src import casestudy, config as C
from src.forecast import run_forecasts
from src.decision import recommend, HORIZONS

app = FastAPI(title="SmartAgri Market Intelligence API", version="1.0",
              description="Real mandi prices, calibrated forecasts and cost-aware selling advice.")

@lru_cache(maxsize=1)
def _S():
    return casestudy.setup()[0]

def _key(crop, market):
    S = _S()
    k = (crop, market)
    if k not in S:
        raise HTTPException(404, f"No data for {crop}/{market}")
    return S[k]

@app.get("/health")
def health():
    return {"status": "ok", "series": len(_S())}

@app.get("/commodities")
def commodities():
    return sorted({c for c, _ in _S()})

@app.get("/prices/{commodity}")
def prices(commodity: str, market: str, days: int = 30):
    s = _key(commodity, market).tail(days)
    return [{"date": str(i.date()), "modal_price": float(r.modal_price)} for i, r in s.iterrows()]

@app.get("/forecast/{crop}/{market}")
def forecast(crop: str, market: str, h: int = 7):
    if h not in HORIZONS:
        raise HTTPException(400, f"h must be one of {list(HORIZONS)}")
    s = _key(crop, market)
    r = run_forecasts(s, h)
    p0, lo, med, hi = r["last"]
    return {"crop": crop, "market": market, "horizon_days": h, "price_today": p0,
            "p10": lo, "median": med, "p90": hi, "interval": "80% conformal"}

@app.get("/recommend")
def advise(crop: str, quantity_qtl: float = 50, risk_aversion: float = 0.5):
    S = _S()
    mk = sorted(m for (c, m) in S if c == crop)
    if not mk:
        raise HTTPException(404, f"No data for {crop}")
    price_now, latest = {}, {}
    for m in mk:
        for h in HORIZONS:
            r = run_forecasts(S[(crop, m)], h)
            price_now[m] = r["last"][0]
            latest[(m, h)] = r["last"][1:]
    rec = recommend(crop, quantity_qtl, mk, price_now, latest, lam=risk_aversion)
    return rec.head(5).round(2).to_dict("records")
'''
if "def page_risk" in t:
    print("app.py already has the new pages")
else:
    assert "pg = st.navigation([" in t and "    st.Page(page_about," in t, "app.py layout not recognised"
    t = t.replace("pg = st.navigation([", PAGES + "\npg = st.navigation([", 1)
    t = t.replace("    st.Page(page_about,", '    st.Page(page_risk, title="Risk simulator", icon="\\U0001F3B2"),\n    st.Page(page_links, title="Market linkages", icon="\\U0001F578"),\n    st.Page(page_health, title="Model health", icon="\\U0001FA7A"),\n    st.Page(page_about,', 1)
    open("app.py", "w", encoding="utf-8").write(t)
    print("app.py updated: 3 new pages")
if not os.path.exists("api.py"):
    open("api.py", "w", encoding="utf-8").write(API)
    print("api.py created")