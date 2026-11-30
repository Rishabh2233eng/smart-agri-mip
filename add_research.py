# add_research.py - run once from the project folder:  python add_research.py
PAGES = r'''# ---------- research module: storage as a real option (optimal stopping, Longstaff-Schwartz) ----------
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

'''
t = open("app.py", encoding="utf-8").read()
if "def page_option" in t:
    print("already added")
else:
    assert "pg = st.navigation([" in t and "    st.Page(page_about," in t, "app.py layout not recognised"
    t = t.replace("pg = st.navigation([", PAGES + "\npg = st.navigation([", 1)
    t = t.replace("    st.Page(page_about,", '    st.Page(page_option, title="Storage as a real option", icon="\\U0001F9EA"),\n    st.Page(page_about,', 1)
    open("app.py", "w", encoding="utf-8").write(t)
    print("app.py updated: research page added")