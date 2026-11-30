# add_v6.py - layout: wave banner, top navigation, breadcrumb header, 3-column footer
PARTS = r'''def _banner(title, sub, hi):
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

'''
CSS = r'''/* sa-theme6 */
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
'''

t = open("app.py", encoding="utf-8").read()
NEED = [("def page_assistant", "add_farmer_ui.py"), ("def _farmer_extras", "add_farmer_v2.py"), ("def _live_advisor", "add_all_crops.py"),
        ("sa-polish", "add_polish.py"), ("def page_ai", "add_ai_advisor.py"), ("/* sa-theme */", "add_v3.py"), ("sa-theme2", "add_v4.py"), ("sa-theme3", "add_v5.py")]
missing = [f for m, f in NEED if m not in t]
if "sa-theme6" in t:
    print("already added")
elif missing or "pg = st.navigation({" not in t:
    print("Run these first, in this order, then run add_v6.py again:")
    for f in missing or ["add_farmer_ui.py"]:
        print("   python " + f)
else:
    a = t.index("pg = st.navigation({")
    b = t.index("\n})\n", a)
    if "def _banner(" in t and "def _live_advisor(" in t:
        x = t.index("def _banner("); y = t.index("def _live_advisor(")
        if x < y:
            t = t[:x] + t[y:]
    a = t.index("pg = st.navigation({"); b = t.index("\n})\n", a)
    style = 'st.markdown("""<style>\n' + CSS.replace(chr(92), chr(92) * 2) + '</style>""", unsafe_allow_html=True)\n'
    t = t[:b] + '\n}\npg = st.navigation(_nav, position="top")\n_sa_header()\n' + t[b + 4:]
    t = t.replace("pg = st.navigation({", PARTS + "\n" + style + "_nav = {", 1)
    t = t.rstrip("\n") + "\n_sa_footer()\n"
    open("app.py", "w", encoding="utf-8").write(t)
    print("app.py updated: wave banner, top navigation, breadcrumb header, footer. Stop the app, start it again, press Ctrl+F5.")