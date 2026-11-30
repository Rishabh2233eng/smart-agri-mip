# add_supply.py - run once from the project folder:  python add_supply.py
PAGES = r'''# ---------- supply intelligence: arrivals, glut early warning, price flexibility, market segmentation ----------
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

'''
t = open("app.py", encoding="utf-8").read()
if "def page_supply" in t:
    print("already added")
else:
    assert "pg = st.navigation([" in t and "    st.Page(page_about," in t, "app.py layout not recognised"
    t = t.replace("pg = st.navigation([", PAGES + "\npg = st.navigation([", 1)
    t = t.replace("    st.Page(page_about,", '    st.Page(page_supply, title="Supply intelligence", icon="\\U0001F69A"),\n    st.Page(page_about,', 1)
    open("app.py", "w", encoding="utf-8").write(t)
    print("app.py updated: supply page added")