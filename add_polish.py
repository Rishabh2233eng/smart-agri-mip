# add_polish.py - run once:  python add_polish.py
CSS = r'''
st.markdown("""<style>
/* sa-polish */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"], .stMarkdown, button, input, textarea { font-family: 'Inter', sans-serif !important; }
.block-container { padding-top: 1.6rem; max-width: 1180px; }
[data-testid="stSidebar"] { background: linear-gradient(180deg, #F3F6F1 0%, #E6EEE6 100%); }
[data-testid="stSidebarNav"] a { border-radius: 12px; padding: 6px 10px; font-weight: 600; }
[data-testid="stSidebarNav"] a[aria-current="page"] { background: #2F7D5B; color: white !important; }
[data-testid="stSidebarNav"] span[data-testid="stSidebarNavSeparator"], [data-testid="stSidebarNav"] header { font-weight: 800; letter-spacing: .4px; }
.stButton > button, .stDownloadButton > button { border-radius: 12px; font-weight: 600; border: 0; background: #2F7D5B; color: white; padding: .55rem 1.1rem; }
.stButton > button:hover, .stDownloadButton > button:hover { background: #256548; color: white; }
[data-testid="stPlotlyChart"] { background: white; border-radius: 18px; padding: 6px; box-shadow: 0 2px 14px rgba(20,35,31,.07); }
[data-testid="stDataFrame"] { border-radius: 14px; overflow: hidden; }
[data-testid="stExpander"] { border-radius: 14px; border: 1px solid #E1DED0; }
[data-testid="stAlert"] { border-radius: 14px; }
input, [data-baseweb="select"] > div { border-radius: 12px !important; }
@media (max-width: 700px) { .block-container { padding: 1rem .8rem; } h1 { font-size: 1.6rem !important; } }
</style>""", unsafe_allow_html=True)
'''
GUIDE = r'''    with st.expander("\u0915\u0948\u0938\u0947 \u0907\u0938\u094d\u0924\u0947\u092e\u093e\u0932 \u0915\u0930\u0947\u0902" if L != "English" else "How to use (30 seconds)"):
        if L == "English":
            st.markdown("1. Pick your **crop** and enter how many **quintals** you have.\n2. Read the big card: it says **when and where to sell**.\n3. Open the tabs to see the price trend, the best time of year and your profit.\n4. Use **Price alert** to see the chance of reaching your target price, and copy the **message** to share.")
        else:
            st.markdown("1. \u0905\u092a\u0928\u0940 **\u092b\u0938\u0932** \u091a\u0941\u0928\u0947\u0902 \u0914\u0930 **\u0915\u094d\u0935\u093f\u0902\u091f\u0932** \u092e\u0947\u0902 \u092e\u093e\u0924\u094d\u0930\u093e \u0932\u093f\u0916\u0947\u0902\u0964\n2. \u092c\u0921\u093c\u093e \u0915\u093e\u0930\u094d\u0921 \u092a\u0922\u093c\u0947\u0902: \u0907\u0938\u092e\u0947\u0902 \u0932\u093f\u0916\u093e \u0939\u0948 **\u0915\u092c \u0914\u0930 \u0915\u0939\u093e\u0901 \u092c\u0947\u091a\u0928\u093e \u0939\u0948**\u0964\n3. \u092d\u093e\u0935 \u0915\u093e \u0930\u0941\u0916, \u0938\u092c\u0938\u0947 \u0905\u091a\u094d\u091b\u093e \u0938\u092e\u092f \u0914\u0930 \u092e\u0941\u0928\u093e\u092b\u093c\u093e \u0926\u0947\u0916\u0928\u0947 \u0915\u0947 \u0932\u093f\u090f \u091f\u0948\u092c \u0916\u094b\u0932\u0947\u0902\u0964\n4. **\u092d\u093e\u0935 \u0905\u0932\u0930\u094d\u091f** \u0938\u0947 \u0905\u092a\u0928\u0947 \u0932\u0915\u094d\u0937\u094d\u092f \u092d\u093e\u0935 \u0915\u0940 \u0938\u0902\u092d\u093e\u0935\u0928\u093e \u0926\u0947\u0916\u0947\u0902\u0964")
'''
t = open("app.py", encoding="utf-8").read()
if "sa-polish" in t:
    print("already added")
else:
    nav = "pg = st.navigation("
    assert nav in t, "app.py layout not recognised"
    t = t.replace(nav, CSS + "\n" + nav, 1)
    h = '    hero(t["title"], t["sub"])\n'
    if h in t and "How to use (30 seconds)" not in t:
        t = t.replace(h, h + GUIDE, 1)
    if "pg.run()\n" in t and "Something went wrong" not in t:
        t = t.replace("pg.run()", 'try:\n    pg.run()\nexcept Exception as _e:\n    st.error("Something went wrong while loading this page. Please refresh, or pick another page from the menu.")\n    with st.expander("Technical details"):\n        st.exception(_e)', 1)
    open("app.py", "w", encoding="utf-8").write(t)
    print("app.py updated: look and feel polished, quick guide added, friendly error message added")