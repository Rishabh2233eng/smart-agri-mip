# add_ai_advisor.py - run once:  python add_ai_advisor.py
EXTRA = r'''# ---------- AI advisor: tool-using agent + retrieval-augmented answers over real price records ----------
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

def _agent(q, data, S, crops_all, hi_qty=50):
    import re
    import numpy as np
    import src.config as C
    ql = q.lower()
    trace, parts = [], []
    crop = next((c for c in sorted(crops_all, key=len, reverse=True) if c.lower() in ql), None)
    mk_all = sorted({m for (_, m) in S})
    market = next((m for m in mk_all if str(m).split("(")[0].strip().lower() in ql), None)
    mq = re.search(r"(\d+)\s*(?:quintal|qtl)", ql)
    qty = int(mq.group(1)) if mq else hi_qty
    assumed = crop is None
    crop = crop or (list(data)[0] if data else None)
    home = market or (C.HOME if C.HOME in mk_all else mk_all[0])
    intents = []
    if re.search(r"should i|sell now|sell today|wait|hold|best market|where to sell|when to sell|when should", ql): intents.append("advice")
    if re.search(r"price|rate|bhav|cost|today|current", ql): intents.append("price")
    if re.search(r"predict|next week|next month|7 day|14 day|will |going to", ql): intents.append("forecast")
    if re.search(r"season|month|time of year|best time", ql): intents.append("season")
    hist = bool(re.search("|".join(m.lower() for m in _MONTHS), ql) and re.search(r"\b20\d\d\b", ql))
    if hist:
        intents = ["history"]
    trace.append(f"Understand: crop = {crop}, market = {str(home).split('(')[0].title()}, quantity = {qty} quintals, intents = {intents or ['explain']}")
    nm = lambda m: str(m).split("(")[0].strip().title()
    if hist:
        top = _retrieve(q if not crop else f"{q} {crop}", 1)
        if top:
            trace.append(f"Tool lookup_history -> {top[0][0]['src']}")
            parts.append(top[0][0]["text"])
    elif crop in data:
        mk, fc, last_date = data[crop]
        if home not in mk:
            home = mk[0]
        if "price" in intents or "forecast" in intents:
            p0, lo, med, hi = fc[(home, 7)]["last"]
            _, lo14, med14, hi14 = fc[(home, 14)]["last"]
            trace.append(f"Tool forecast({crop}, {nm(home)}) -> today Rs {p0:,.0f}; 7 days Rs {lo:,.0f}-{hi:,.0f}; 14 days Rs {lo14:,.0f}-{hi14:,.0f}")
            parts.append(f"At {nm(home)}, {crop} was Rs {p0:,.0f} per quintal on {last_date}. In 7 days it is likely around Rs {med:,.0f} (80% range Rs {lo:,.0f} to {hi:,.0f}); in 14 days around Rs {med14:,.0f} (Rs {lo14:,.0f} to {hi14:,.0f}).")
        if "advice" in intents:
            from src.decision import recommend
            pn = {m: fc[(m, 7)]["last"][0] for m in mk}
            lt = {k: v["last"][1:] for k, v in fc.items()}
            rec = recommend(crop, qty, mk, pn, lt, lam=0.5).sort_values("risk_score", ascending=False)
            b = rec.iloc[0]; d = int(b.sell_after_days)
            trace.append(f"Tool recommend({crop}, {qty} qtl) -> best = {nm(b.market)}, wait {d} days, expected Rs {b.expected_total_Rs:,.0f}, bad case Rs {b.worst_net_per_qtl * qty:,.0f}")
            when = "today" if d == 0 else f"after {d} days"
            parts.append(f"Best option for {qty} quintals: sell at {nm(b.market)} {when}. Expected about Rs {b.expected_total_Rs:,.0f}; in a bad case about Rs {b.worst_net_per_qtl * qty:,.0f}. Costs are assumptions.")
        if "season" in intents:
            px = S[(crop, home)]["modal_price"].astype(float)
            idx = (px / px.rolling(365, center=True, min_periods=180).mean()).dropna()
            mo = (idx.groupby(idx.index.month).mean() - 1) * 100
            trace.append(f"Tool seasonality({crop}, {nm(home)}) -> best {_MONTHS[int(mo.idxmax()) - 1]}, weakest {_MONTHS[int(mo.idxmin()) - 1]}")
            parts.append(f"At {nm(home)}, {crop} prices are usually highest in {_MONTHS[int(mo.idxmax()) - 1]} ({mo.max():+.0f}% vs yearly average) and lowest in {_MONTHS[int(mo.idxmin()) - 1]} ({mo.min():+.0f}%).")
    elif crop and ("price" in intents or "advice" in intents):
        df = db_commodity_df(crop)
        if not df.empty:
            cur = df[df.date == df.date.max()]
            cur = cur[cur.modal > 0]
            sel = cur[cur.market.str.lower().str.contains(str(home).split("(")[0].strip().lower())]
            trace.append(f"Tool live_prices({crop}) -> {len(cur)} markets on {df.date.max().date()}")
            if len(sel):
                parts.append(f"{crop} at {nm(home)} was about Rs {sel.modal.mean():,.0f} per quintal on {df.date.max().date()}.")
            top = cur.groupby("market").modal.mean().sort_values(ascending=False).head(3)
            parts.append("Highest prices that day: " + ", ".join(f"{nm(m)} Rs {v:,.0f}" for m, v in top.items()) + ". No forecast for this crop yet.")
    if assumed and parts:
        parts.insert(0, f"(You did not name a crop, so I assumed {crop}.)")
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

'''

t = open("app.py", encoding="utf-8").read()
if "def page_ai" in t:
    print("already added")
else:
    assert "pg = st.navigation(" in t and "page_about," in t, "app.py layout not recognised"
    t = t.replace("pg = st.navigation(", EXTRA + "\npg = st.navigation(", 1)
    entry = '        st.Page(page_ai, title="AI advisor", icon="\\U0001F916"),\n'
    if '    "For farmers": [\n' in t:
        t = t.replace('    "For farmers": [\n', '    "For farmers": [\n' + entry, 1)
        t = t.replace('st.Page(page_assistant, title="Farmer assistant", icon="\\U0001F33E", default=True),', 'st.Page(page_assistant, title="Farmer assistant", icon="\\U0001F33E", default=True),', 1)
    else:
        t = t.replace("    st.Page(page_about,", entry.replace("        ", "    ", 1) + "    st.Page(page_about,", 1)
    open("app.py", "w", encoding="utf-8").write(t)
    print("app.py updated: AI advisor page added")