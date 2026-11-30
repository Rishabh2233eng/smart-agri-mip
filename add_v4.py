# add_v4.py - run once:  python add_v4.py   (data-quality guard, clearer advice, visible new theme)
SANE = r'''def _sane(S, c, mk, home):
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

'''
CSS = r'''/* sa-theme2 */
.stApp { background-color: #F4F7EF !important;
  background-image: radial-gradient(1000px 480px at 90% -6%, rgba(47,125,91,.28), transparent 62%), radial-gradient(800px 480px at -6% 6%, rgba(224,165,38,.24), transparent 58%),
  url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='90' height='90'><g fill='none' stroke='%232F7D5B' stroke-opacity='.10' stroke-width='1.6'><path d='M45 80 V30'/><path d='M45 52 q-14-4-16-18 q14 2 16 18z'/><path d='M45 42 q14-4 16-18 q-14 2-16 18z'/><path d='M45 62 q-12-3-14-15 q12 2 14 15z'/></g></svg>") !important;
  background-attachment: fixed !important; }
.block-container { background: rgba(255,255,255,.55); border-radius: 28px; padding: 1.6rem 2rem 2rem !important; margin-top: 1rem; box-shadow: 0 10px 40px rgba(20,35,31,.08); backdrop-filter: blur(6px); }
[data-testid="stSidebar"] > div { background: linear-gradient(185deg,#1F5C42 0%,#2F7D5B 60%,#4C9A73 100%) !important; }
[data-testid="stSidebar"] * { color: #F2F7F1 !important; }
[data-testid="stSidebarNav"] a[aria-current="page"] { background: rgba(255,255,255,.22) !important; }
[data-testid="stSidebarNav"] a:hover { background: rgba(255,255,255,.12) !important; }
'''

import os, re
t = open("app.py", encoding="utf-8").read()
assert "def page_assistant" in t and "def _agent" in t, "run the earlier installers first"
def rep(a, b):
    global t
    assert a in t, "app.py layout not recognised: " + a[:50]
    t = t.replace(a, b, 1)
if "def _sane" in t:
    print("code already patched")
else:
    rep("def load_forecasts():", SANE + "\ndef load_forecasts():")
    rep("        fc = {(m, h): run_forecasts(S[(c, m)], h) for m in mk for h in HORIZONS}",
        "        mk, _ = _sane(S, c, mk, C.HOME)\n        fc = {(m, h): run_forecasts(S[(c, m)], h) for m in mk for h in HORIZONS}")
    rep("    best = rec.iloc[0]\n    nm = lambda m: str(m).split(\"(\")[0].title()\n    d = int(best.sell_after_days)",
        "    _S0 = load_hist()[0]\n    _, _fl = _sane(_S0, crop, [m for m in C.MARKETS if (crop, m) in _S0], C.HOME)\n    if _fl:\n        st.warning(\"Left out of the advice because the data looks unreliable: \" + \"; \".join(f\"{str(k).split('(')[0].title()} ({v})\" for k, v in _fl.items()))\n    best = rec.iloc[0]\n    nm = lambda m: str(m).split(\"(\")[0].title()\n    d = int(best.sell_after_days)")
    rep("""sub = f"{t['earn']} <b>Rs {best.expected_total_Rs:,.0f}</b>. {t['worst']} <b>Rs {best.worst_net_per_qtl * qty:,.0f}</b>.\"""",
        """sub = f"{t['earn']} <b>Rs {best.expected_total_Rs:,.0f}</b>." + (f" {t['worst']} <b>Rs {best.worst_net_per_qtl * qty:,.0f}</b>." if d > 0 else "")""")
    rep("""about Rs {b.expected_total_Rs:,.0f} expected, and about Rs {b.worst_net_per_qtl * qty:,.0f} even in a bad case.\"""",
        """about Rs {b.expected_total_Rs:,.0f} expected" + (f", and about Rs {b.worst_net_per_qtl * qty:,.0f} even in a bad case." if d > 0 else ".")""")
    print("app.py updated: unreliable markets are now excluded and explained")
if "sa-theme2" not in t:
    nav = "pg = st.navigation("
    rep(nav, 'st.markdown("""<style>\n' + CSS + '</style>""", unsafe_allow_html=True)\n' + nav)
    print("app.py updated: stronger theme")
open("app.py", "w", encoding="utf-8").write(t)
os.makedirs(".streamlit", exist_ok=True)
p = ".streamlit/config.toml"
cur = open(p, encoding="utf-8").read() if os.path.exists(p) else ""
cur = re.sub(r"\[theme\].*?(?=\n\[|\Z)", "", cur, flags=re.S).strip()
cur += '\n\n[theme]\nbase = "light"\nprimaryColor = "#2F7D5B"\nbackgroundColor = "#F4F7EF"\nsecondaryBackgroundColor = "#E4EDE0"\ntextColor = "#14231F"\nfont = "sans serif"\n'
open(p, "w", encoding="utf-8").write(cur.lstrip())
print("theme written to .streamlit/config.toml. Now STOP the app (Ctrl+C), start it again and press Ctrl+F5 in the browser.")