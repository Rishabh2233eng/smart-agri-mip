# add_farmer_ui.py - run once from the project folder:  python add_farmer_ui.py
import re
PAGES = r'''# ---------- farmer assistant: plain-language advice ----------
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

def page_assistant():
    import numpy as np
    L = st.radio("Language / भाषा", ["English", "हिन्दी"], horizontal=True, key="fa_lang")
    t = _TX["en" if L == "English" else "hi"]
    hero(t["title"], t["sub"])
    try:
        data = load_forecasts()
    except Exception as e:
        st.error(f"Could not build forecasts: {e}"); return
    if not data:
        st.error("No crop has enough real history yet."); return
    import src.config as C
    from src.decision import recommend
    a1, a2 = st.columns(2)
    crop = a1.selectbox(t["crop"], list(data), key="fa_crop")
    qty = a2.number_input(t["qty"], 1, 5000, 50, key="fa_qty")
    mk, fc, last_date = data[crop]
    price_now = {m: fc[(m, 7)]["last"][0] for m in mk}
    latest = {k: v["last"][1:] for k, v in fc.items()}
    rec = recommend(crop, qty, mk, price_now, latest, lam=0.5).sort_values("risk_score", ascending=False).reset_index(drop=True)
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
    sub = f"{t['earn']} <b>Rs {best.expected_total_Rs:,.0f}</b>. {t['worst']} <b>Rs {best.worst_net_per_qtl * qty:,.0f}</b>."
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

'''

t = open("app.py", encoding="utf-8").read()
if "def page_assistant" in t:
    print("already added")
else:
    assert "pg = st.navigation([" in t, "app.py layout not recognised"
    a = t.index("pg = st.navigation([")
    b = t.index("pg.run()", a)
    block = t[a:b]
    lines = [ln.strip() for ln in block.splitlines() if ln.strip().startswith("st.Page(")]
    lines = [ln.replace(", default=True", "") for ln in lines]
    FARM = ("page_live", "page_board", "page_explorer", "page_pulse")
    PROJ = ("page_home", "page_about")
    def nm_(ln):
        return re.match(r"st\.Page\((\w+)", ln).group(1)
    farm = [ln for ln in lines if nm_(ln) in FARM]
    proj = [ln for ln in lines if nm_(ln) in PROJ]
    expert = [ln for ln in lines if ln not in farm and ln not in proj]
    assistant = 'st.Page(page_assistant, title="Farmer assistant", icon="\\U0001F33E", default=True),'
    def fmt(ls):
        return "\n".join("        " + x for x in ls)
    nav = ('pg = st.navigation({\n    "For farmers": [\n        ' + assistant + "\n" + fmt(farm) + '\n    ],\n    "Expert tools": [\n' + fmt(expert) +
           '\n    ],\n    "Project": [\n' + fmt(proj) + "\n    ],\n})\n")
    t = t[:a] + PAGES + "\n" + nav + t[b:]
    open("app.py", "w", encoding="utf-8").write(t)
    print("app.py updated: Farmer assistant added, pages grouped for farmers / experts / project")