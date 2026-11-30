# add_v3.py - run once:  python add_v3.py   (fixes the AI advisor, simplifies the farmer page, new theme)
LIVE = r'''def _banner(title, sub, hi):
    chips = ["असली मंडी डेटा", "80% भाव सीमा", "हिन्दी और English"] if hi else ["Real mandi data", "Forecast with 80% range", "Hindi and English"]
    ch = "".join(f"<span style='background:rgba(255,255,255,.18);border-radius:999px;padding:4px 14px;margin-right:8px;font-size:.85rem;font-weight:600'>{c}</span>" for c in chips)
    st.markdown(f"""<div style="background:linear-gradient(120deg,#1F5C42 0%,#2F7D5B 55%,#6FA37E 100%);color:white;border-radius:26px;padding:26px 32px;margin-bottom:18px;position:relative;overflow:hidden;box-shadow:0 10px 30px rgba(31,92,66,.25)">
      <div style="position:absolute;right:-30px;top:-40px;font-size:11rem;opacity:.10">&#127806;</div>
      <div style="font-size:2.2rem;font-weight:800;letter-spacing:.2px">&#127806; {title}</div>
      <div style="font-size:1.1rem;margin:6px 0 14px;opacity:.95;max-width:760px">{sub}</div>{ch}</div>""", unsafe_allow_html=True)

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

'''
AGENT = r'''_HI_CROP = {"pyaaz": "onion", "pyaz": "onion", "kanda": "onion", "aloo": "potato", "tamatar": "tomato", "gehu": "wheat", "gehun": "wheat",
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
            txt = f"For {qty} quintals of {crop}, the best option is to sell at {nm(b.market)} {when}: about Rs {b.expected_total_Rs:,.0f} expected, and about Rs {b.worst_net_per_qtl * qty:,.0f} even in a bad case."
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

'''
CSS = r'''/* sa-theme */
.stApp { background: radial-gradient(1100px 520px at 88% -8%, rgba(47,125,91,.18), transparent 62%), radial-gradient(900px 520px at -8% 8%, rgba(224,165,38,.15), transparent 58%), linear-gradient(180deg,#F8F9F3 0%,#EDF3EA 100%) !important; }
[data-testid="stHeader"] { background: transparent; }
.block-container { max-width: 1120px; padding-top: 1.2rem; }
h1, h2, h3 { color: #14231F; letter-spacing: -.2px; }
[data-testid="stMetric"], .stNumberInput, .stSelectbox, .stTextInput { background: transparent; }
div[data-testid="stTabs"] button[aria-selected="true"] { color: #2F7D5B; border-bottom: 3px solid #2F7D5B; }
[data-testid="stChatMessage"] { background: white; border-radius: 18px; box-shadow: 0 2px 14px rgba(20,35,31,.07); padding: 14px 18px; }
[data-testid="stSidebar"] { border-right: 1px solid #E1DED0; }
'''

t = open("app.py", encoding="utf-8").read()
assert "def page_assistant" in t and "def _live_advisor" in t and "def _agent" in t, "run the earlier installers first"
if "sa-theme" in t:
    print("already added")
else:
    a = t.index("def _live_advisor("); b = t.index("def page_assistant():")
    t = t[:a] + LIVE + "\n" + t[b:]
    a = t.index("def _agent("); b = t.index("def _llm_polish(")
    t = t[:a] + AGENT + "\n" + t[b:]
    old = 'hero(t["title"], t["sub"])\n    with st.expander('
    if old in t:
        t = t.replace(old, '_banner(t["title"], t["sub"], L != "English")\n    with st.expander(', 1)
    nav = "pg = st.navigation("
    t = t.replace(nav, 'st.markdown("""<style>\n' + CSS + '</style>""", unsafe_allow_html=True)\n' + nav, 1)
    open("app.py", "w", encoding="utf-8").write(t)
    print("app.py updated: smarter AI advisor, simpler farmer page, new theme")