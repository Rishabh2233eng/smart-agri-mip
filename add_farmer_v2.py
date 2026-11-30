# add_farmer_v2.py - run once:  python add_farmer_v2.py
EXTRA = r'''def _farmer_extras(crop, home, qty, fc, best_net, base_net, hi):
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

'''

t = open("app.py", encoding="utf-8").read()
assert "def page_assistant" in t, "run add_farmer_ui.py first"
if "def _farmer_extras" in t:
    print("already added")
else:
    t = t.replace("def page_assistant():", EXTRA + "\ndef page_assistant():", 1)
    anchor = "    s1, s2 = st.columns(2)\n    with s1:"
    assert anchor in t, "assistant layout not recognised"
    t = t.replace(anchor, "    _farmer_extras(crop, home, qty, fc, float(best.exp_net_per_qtl), base_net, L != \"English\")\n" + anchor, 1)
    kept = [ln for ln in t.split("\n") if not any(k in ln for k in ("st.Page(page_risk", "st.Page(page_links", "st.Page(page_explorer"))]
    t = "\n".join(kept)
    open("app.py", "w", encoding="utf-8").write(t)
    print("app.py updated: 3 low-value pages removed from the menu; trend, best-time and profit tabs added")