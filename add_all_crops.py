# add_all_crops.py - run once:  python add_all_crops.py
EXTRA = r'''def _live_advisor(crop, qty, hi):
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
    states = sorted(s for s in cur.state.dropna().unique() if s)
    c1, c2 = st.columns(2)
    state = c1.selectbox("आपका राज्य" if hi else "Your state", states, key="la_state")
    ms = cur[cur.state == state].groupby("market").modal.mean().sort_values(ascending=False)
    if ms.empty:
        st.warning("No prices in this state today."); return
    mine = c2.selectbox("आपकी नज़दीकी मंडी" if hi else "Your nearest market", sorted(ms.index), key="la_mkt")
    my, best_m, best = float(ms[mine]), ms.index[0], float(ms.iloc[0])
    smed = float(ms.median()); nat = cur.groupby("market").modal.mean()
    gap = best - my
    if gap <= max(0.03 * my, 1):
        head, col, sub = ("आज बेचें" if hi else "SELL TODAY"), GREEN, (f"Your market already pays near the best price in {state}." if not hi else "आपकी मंडी का भाव राज्य में सबसे अच्छे भाव के करीब है।")
    else:
        head, col = (f"{nm(best_m)} में भाव देखें" if hi else f"CHECK {nm(best_m).upper()}"), AMBER
        sub = (f"Pays Rs {gap:,.0f} more per quintal (about Rs {gap * qty:,.0f} for {qty} quintals) before transport. Check the distance first." if not hi else f"यहाँ प्रति क्विंटल Rs {gap:,.0f} ज़्यादा मिल रहा है (भाड़ा अलग)।")
    st.markdown(f"""<div style="background:linear-gradient(135deg,{col},#1F5C42 140%);color:white;border-radius:22px;padding:26px 30px;margin:8px 0 16px">
      <div style="font-size:2rem;font-weight:800">{head}</div><div style="font-size:1.1rem;margin-top:8px">{sub}</div></div>""", unsafe_allow_html=True)
    k = st.columns(3)
    kpi(k[0], f"Rs {my:,.0f}", ("आज आपकी मंडी" if hi else f"today at {nm(mine)}"))
    kpi(k[1], f"Rs {smed:,.0f}", ("राज्य का मध्य भाव" if hi else f"middle price in {state}"))
    kpi(k[2], f"Rs {float(nat.median()):,.0f}", ("पूरे देश का मध्य भाव" if hi else "middle price in India"))
    st.write("")
    top = ms.head(8)
    if mine not in top.index:
        top = pd.concat([top.head(7), ms[[mine]]])
    top = top.iloc[::-1]
    fig = go.Figure(go.Bar(y=[nm(m) for m in top.index], x=top.values, orientation="h", marker_color=[AMBER if m == mine else GREEN for m in top.index],
                           hovertemplate="Rs %{x:,.0f}<extra></extra>"))
    fig.update_xaxes(title="Rs per quintal today")
    st.plotly_chart(_base(fig, 340, "Best prices in your state today (your market in amber)"), width="stretch")
    dm = df.groupby("date").modal.median()
    if len(dm) >= 5:
        f2 = go.Figure(go.Scatter(x=dm.index, y=dm.values, mode="lines+markers", line=dict(color=GREEN, width=3)))
        f2.update_yaxes(title="Median price, Rs per quintal")
        st.plotly_chart(_base(f2, 280, f"Price trend over the {len(dm)} days we have collected"), width="stretch")
    else:
        st.caption(f"We have {len(dm)} day(s) of prices for this crop so far. A trend line appears once we have 5 or more days.")
    cost = st.number_input("आपकी लागत (रु. प्रति क्विंटल)" if hi else "Your cost of growing (Rs per quintal)", 0, 100000, 0, 50, key="la_cost")
    if cost:
        st.metric("Profit at your market today", f"Rs {(my - cost) * qty:,.0f}", f"{(my / cost - 1) * 100:+.0f}% on cost")
    st.code(f"{crop}: today at {nm(mine)} Rs {my:,.0f}/qtl. Best in {state}: {nm(best_m)} Rs {best:,.0f}/qtl. (SmartAgri, mandi prices of {last.date()})", language=None)
    st.caption(f"Reported mandi prices for {last.date()} from data.gov.in. This is today's price, not a forecast. Forecasts need years of history, which we currently have only for onion; they extend to more crops as the daily collection grows.")

'''

t = open("app.py", encoding="utf-8").read()
assert "def page_assistant" in t, "run add_farmer_ui.py first"
if "def _live_advisor" in t:
    print("already added")
else:
    a1 = '    crop = a1.selectbox(t["crop"], list(data), key="fa_crop")\n'
    a2 = '    qty = a2.number_input(t["qty"], 1, 5000, 50, key="fa_qty")\n'
    assert a1 in t and a2 in t, "assistant layout not recognised"
    t = t.replace("def page_assistant():", EXTRA + "\ndef page_assistant():", 1)
    new1 = ('    _live = [c for c in db_commodities() if c not in data]\n'
            '    crop = a1.selectbox(t["crop"], list(data) + _live, key="fa_crop", format_func=lambda c: c if c in data else c + "  (live prices)")\n')
    t = t.replace(a1, new1, 1)
    t = t.replace(a2, a2 + '    if crop not in data:\n        _live_advisor(crop, qty, L != "English")\n        return\n', 1)
    open("app.py", "w", encoding="utf-8").write(t)
    print("app.py updated: all commodities now available in the Farmer assistant")