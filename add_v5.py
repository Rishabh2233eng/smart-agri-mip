# add_v5.py - final look: python add_v5.py, then restart the app and press Ctrl+F5
CSS = r'''/* sa-theme3 */
:root { --g1:#143D2B; --g2:#1F5C42; --g3:#2F7D5B; --gold:#E0A526; --cream:#FBF8F0; --ink:#14231F; }
html, body, .stApp, .stMarkdown, p, label, input, textarea, button { font-family: 'Inter', 'Segoe UI', sans-serif !important; }
h1, h2, h3, .hero h1, .kpi .v { font-family: 'Fraunces', Georgia, serif !important; }
.stApp { background-color: var(--cream) !important;
  background-image: radial-gradient(900px 420px at 95% -5%, rgba(47,125,91,.22), transparent 60%), radial-gradient(700px 420px at -5% 0%, rgba(224,165,38,.20), transparent 60%),
  url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='120' height='120'><g fill='none' stroke='%232F7D5B' stroke-opacity='.07' stroke-width='1.5'><path d='M60 105 V40'/><path d='M60 70 q-16-5-19-22 q16 3 19 22z'/><path d='M60 56 q16-5 19-22 q-16 3-19 22z'/><path d='M60 84 q-14-4-17-18 q14 3 17 18z'/><path d='M60 40 q-5-14 0-26 q5 12 0 26z'/></g></svg>") !important;
  background-attachment: fixed !important; }
.block-container { background: rgba(255,255,255,.72); border-radius: 30px; padding: 1.2rem 2.2rem 2.4rem !important; margin-top: 0; box-shadow: 0 14px 50px rgba(20,35,31,.10); border: 1px solid rgba(255,255,255,.8); max-width: 1180px; }
.hero { background: linear-gradient(120deg, var(--g1) 0%, var(--g2) 55%, #4C9A73 100%) !important; border-radius: 26px !important; padding: 30px 36px !important; position: relative; overflow: hidden; box-shadow: 0 14px 34px rgba(20,61,43,.28) !important; border: 0 !important; margin-bottom: 20px !important; }
.hero::after { content: "\1F33E"; position: absolute; right: 26px; top: -18px; font-size: 9rem; opacity: .13; }
.hero::before { content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 8px; background: linear-gradient(180deg, var(--gold), #F3D27A); }
.hero h1 { color: #fff !important; font-size: 2.3rem !important; font-weight: 700 !important; margin: 0 0 6px !important; letter-spacing: -.3px; }
.hero p { color: rgba(255,255,255,.92) !important; font-size: 1.08rem !important; max-width: 780px; margin: 0 !important; }
.kpi { background: #fff !important; border-radius: 20px !important; padding: 18px 20px !important; border: 0 !important; border-left: 6px solid var(--gold) !important; box-shadow: 0 6px 22px rgba(20,35,31,.08) !important; transition: transform .2s, box-shadow .2s; }
.kpi:hover { transform: translateY(-3px); box-shadow: 0 12px 28px rgba(20,35,31,.14) !important; }
.kpi .v { color: var(--g3) !important; font-size: 1.9rem !important; font-weight: 700 !important; line-height: 1.15; }
.kpi .l { color: #5B6B65 !important; font-size: .78rem !important; text-transform: uppercase; letter-spacing: .6px; font-weight: 600; margin-top: 4px; }
.card { background: #fff !important; border-radius: 20px !important; border: 0 !important; border-top: 5px solid var(--g3) !important; box-shadow: 0 6px 22px rgba(20,35,31,.08) !important; padding: 18px 20px !important; }
.card h4 { color: var(--g2) !important; font-family: 'Fraunces', Georgia, serif !important; }
h2, h3 { color: var(--g1) !important; font-weight: 700 !important; }
div[data-testid="stTabs"] [role="tablist"] { gap: 8px; border-bottom: 0 !important; }
div[data-testid="stTabs"] button[role="tab"] { background: #EAF1E7; border-radius: 999px; padding: 8px 20px; font-weight: 600; border: 0 !important; }
div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] { background: var(--g3); color: #fff !important; }
div[data-testid="stTabs"] [data-baseweb="tab-highlight"], div[data-testid="stTabs"] [data-baseweb="tab-border"] { display: none; }
.stButton > button, .stDownloadButton > button { background: linear-gradient(135deg, var(--g3), var(--g2)) !important; border-radius: 14px !important; box-shadow: 0 6px 16px rgba(31,92,66,.28); transition: transform .15s; }
.stButton > button:hover, .stDownloadButton > button:hover { transform: translateY(-2px); }
[data-testid="stPlotlyChart"] { background: #fff !important; border-radius: 22px !important; padding: 10px !important; box-shadow: 0 6px 24px rgba(20,35,31,.08) !important; }
[data-testid="stSidebar"] > div { background: linear-gradient(185deg, var(--g1) 0%, var(--g2) 55%, #3C8A66 100%) !important; }
[data-testid="stSidebar"] * { color: #F2F7F1 !important; }
[data-testid="stSidebarNav"]::before { content: "\1F33E  SmartAgri"; display: block; font-family: 'Fraunces', Georgia, serif; font-size: 1.55rem; font-weight: 700; color: #fff; padding: 14px 18px 4px; }
[data-testid="stSidebarNav"] a { border-radius: 12px !important; margin: 2px 8px; }
[data-testid="stSidebarNav"] a[aria-current="page"] { background: rgba(255,255,255,.20) !important; box-shadow: inset 4px 0 0 var(--gold); }
[data-testid="stSidebarNav"] a:hover { background: rgba(255,255,255,.12) !important; }
.stAppDeployButton, [data-testid="stToolbar"] { display: none !important; }
[data-testid="stAlert"] { border-radius: 16px !important; border: 0 !important; box-shadow: 0 4px 16px rgba(20,35,31,.06); }
[data-testid="stExpander"] { background: #fff; border-radius: 16px !important; border: 1px solid #E5E2D3 !important; }
[data-testid="stChatMessage"] { background: #fff !important; border-radius: 20px !important; box-shadow: 0 4px 18px rgba(20,35,31,.07); }
[data-testid="stChatInput"] { border-radius: 18px !important; }
[data-testid="stDataFrame"] { border-radius: 16px; overflow: hidden; box-shadow: 0 4px 16px rgba(20,35,31,.06); }
@media (max-width: 700px) { .block-container { padding: 1rem .9rem !important; border-radius: 18px; } .hero h1 { font-size: 1.6rem !important; } }
[data-testid="stHeader"] { height: 1.6rem !important; min-height: 0 !important; }
'''

t = open("app.py", encoding="utf-8").read()
if "sa-theme3" in t:
    print("already added")
else:
    nav = "pg = st.navigation("
    assert nav in t, "app.py layout not recognised"
    block = ('st.markdown("<style>@import url(\'https://fonts.googleapis.com/css2?family=Fraunces:wght@600;700&family=Inter:wght@400;500;600;700&display=swap\');</style>", unsafe_allow_html=True)\n'
             'st.markdown("""<style>\n' + CSS.replace(chr(92), chr(92) * 2) + '</style>""", unsafe_allow_html=True)\n')
    t = t.replace(nav, block + nav, 1)
    open("app.py", "w", encoding="utf-8").write(t)
    print("app.py updated: new look added. Stop the app (Ctrl+C), start it again, then press Ctrl+F5 in the browser.")