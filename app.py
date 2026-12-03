"""app.py -- INS_IA v4
Palette INS v4 : couleurs logo INS Cameroun (vert #1B5E20, jaune #F9A825)
Modeles : mxbai-embed-large + llama3:8b
"""
import streamlit as st
import os, sys, requests
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

st.set_page_config(
    page_title="INS_IA : Publications statistiques",
    page_icon="INS", layout="wide",
    initial_sidebar_state="expanded"
)

from modules.translations import t

if "langue_globale" not in st.session_state:
    st.session_state["langue_globale"] = "Francais"

_CSS_APP = """\
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600;700&family=Source+Sans+3:wght@400;600&display=swap');
/* Polices INS */
h1,h2,h3,h4{font-family:'Playfair Display',serif!important;color:#F5F5F5!important}
body,p,div,span,label{font-family:'Source Sans 3',sans-serif!important}

/* Boutons principaux : vert INS sur fond vert foncé, texte blanc */
.stButton>button{
    background:linear-gradient(135deg,#1B5E20,#2E7D32)!important;
    color:#FFFFFF!important;border:none!important;
    border-radius:8px!important;font-weight:700!important;
    letter-spacing:.03em!important;transition:all .2s!important}
.stButton>button:hover{
    background:linear-gradient(135deg,#2E7D32,#388E3C)!important;
    box-shadow:0 4px 12px rgba(27,94,32,.4)!important}

/* Onglets : fond vert très foncé, texte vert clair, actif fond vert INS texte blanc */
.stTabs [data-baseweb="tab-list"]{
    background:#0D1F0D!important;border-radius:10px!important;
    padding:4px!important;border:1px solid #2E7D32!important}
.stTabs [data-baseweb="tab"] p{color:#A5D6A7!important;font-weight:600!important}
.stTabs [aria-selected="true"]{background:#1B5E20!important;border-radius:7px!important}
.stTabs [aria-selected="true"] p{color:#FFFFFF!important;font-weight:700!important}
.stTabs [data-baseweb="tab-highlight"]{background:#1B5E20!important}

/* Page header : fond vert très foncé, titre blanc, desc vert clair */
.page-header{
    background:linear-gradient(135deg,#0A1628 0%,#0D2B0D 100%);
    border-radius:14px;padding:1.6rem 2rem;
    border-left:5px solid #F9A825;margin-bottom:1.2rem;
    box-shadow:0 2px 16px rgba(0,0,0,.4)}
.page-header h2{color:#F5F5F5!important;margin:0!important;font-size:1.5rem!important}
.page-header p{color:#A5D6A7!important;margin:.35rem 0 0!important;font-size:.9rem!important}

/* Badge INS : fond jaune doré, texte vert foncé (contraste fort) */
.ins-badge{
    display:inline-block;background:#F9A825;color:#0D2B0D!important;
    font-weight:700;font-size:.68rem;padding:3px 12px;border-radius:20px;
    letter-spacing:.08em;text-transform:uppercase;margin-bottom:.5rem}

/* Pills fréquence */
.freq-pill{display:inline-block;padding:3px 10px;border-radius:12px;
    font-size:.68rem;font-weight:700;text-transform:uppercase;
    letter-spacing:.06em;margin-left:8px;vertical-align:middle}
.freq-m{background:#3E1B0D;color:#FFCC80}
.freq-t{background:#0D1B3E;color:#90CAF9}
.freq-a{background:#0D2B0D;color:#A5D6A7}

/* Section labels : fond vert dégradé, texte blanc */
.sec-label{display:inline-block;font-size:.72rem;font-weight:700;
    text-transform:uppercase;letter-spacing:.1em;color:#FFFFFF;
    background:linear-gradient(90deg,#1B5E20,transparent);
    padding:4px 14px;border-radius:3px;margin:.8rem 0 .5rem}

/* Cartes thèmes : fond vert sombre, texte blanc, bordure verte */
.theme-card{background:#132213;border:1px solid #2E7D32;border-radius:10px;
    border-left:4px solid #1B5E20;padding:.8rem 1rem;margin-bottom:.4rem}
.theme-card.done{border-left-color:#F9A825;background:#1A1A00}
.theme-card .tc-name{color:#F5F5F5;font-weight:700;font-size:.9rem;margin-bottom:.4rem}
.theme-card.done .tc-name{color:#FFF9C4}

/* Upload zone : fond vert très foncé, bordure verte pointillée, texte vert clair */
[data-testid="stFileUploaderDropzone"]{
    background-color:#0D2B0D!important;
    border:1.5px dashed #2E7D32!important;border-radius:10px!important}
[data-testid="stFileUploaderDropzone"] *{color:#A5D6A7!important}
[data-testid="stFileUploaderDropzoneInstructions"] p,
[data-testid="stFileUploaderDropzoneInstructions"] small{
    color:#6A9F6A!important;font-size:.8rem!important}
/* Bouton upload : fond vert INS, texte blanc */
[data-testid="stFileUploaderDropzone"] button *{
    font-size:0!important;color:transparent!important;line-height:0!important}
[data-testid="stFileUploaderDropzone"] button{
    background-color:#1B5E20!important;color:#FFFFFF!important;
    border:none!important;font-weight:700!important;border-radius:6px!important;
    padding:.4rem 1.1rem!important;position:relative!important;min-width:110px!important}
[data-testid="stFileUploaderDropzone"] button::after{
    font-size:.85rem!important;font-weight:700!important;
    color:#FFFFFF!important;display:block!important;
    position:absolute!important;top:50%!important;left:50%!important;
    transform:translate(-50%,-50%)!important;white-space:nowrap!important}
/* Fichier chargé : fond vert foncé, texte vert clair */
[data-testid="stFileUploaderFile"]{
    background:#132213!important;border-radius:6px!important;
    border:1px solid #2E7D32!important}
[data-testid="stFileUploaderFile"] *{color:#A5D6A7!important}

/* Expanders : fond vert sombre, titre blanc */
[data-testid="stExpander"]{
    background:#132213!important;border:1px solid #2E7D32!important;
    border-radius:10px!important}
[data-testid="stExpander"] summary p{color:#F5F5F5!important;font-weight:600!important}
/* Masquer icône Material Icons (keyboard_double_arrow, arrow_right) */
[data-testid="stIconMaterial"]{
    font-size:0!important;visibility:hidden!important;
    width:0!important;display:inline-block!important}

/* Result box : fond vert sombre, bordure verte */
.result-box{background:#0D1F0D;border:1px solid #2E7D32;
    border-radius:10px;padding:1rem 1.25rem;margin-top:.5rem}

/* Metric cards : fond vert sombre, valeur vert clair, label gris */
.metric-card{background:#132213;border:1px solid #2E7D32;
    border-radius:10px;padding:1rem 1.2rem;text-align:center}
.metric-val{font-size:1.8rem;font-weight:700;font-family:'Playfair Display',serif}
.metric-lbl{font-size:.75rem;color:#A5D6A7;text-transform:uppercase;
    letter-spacing:.05em;margin-top:4px}

/* Detail cards évaluation */
.detail-card{background:#0D1F0D;border:1px solid #2E7D32;
    border-radius:10px;padding:1rem 1.2rem;margin-bottom:.5rem}
.detail-card h4{color:#F5F5F5!important;font-size:.9rem!important;margin:0 0 .5rem!important}
.metrique-row{display:flex;align-items:center;justify-content:space-between;
    padding:4px 0;border-bottom:.5px solid #132213;font-size:.85rem;color:#A5D6A7}
.metrique-row:last-child{border-bottom:none}
.metrique-val{font-weight:600;color:#A5D6A7}

/* Validation chapitres */
.chap-card{background:#132213;border:1px solid #2E7D32;border-left:4px solid #1B5E20;
    border-radius:10px;padding:1rem 1.2rem;margin-bottom:.6rem;
    display:flex;align-items:center;justify-content:space-between}
.chap-card.validated{border-left-color:#F9A825;background:#1A1A00}
.chap-name{font-weight:600;color:#F5F5F5;font-size:.9rem}
/* Badges : vert avec texte blanc, orange avec texte sombre */
.badge-val{display:inline-block;background:#1B5E20;color:#FFFFFF;
    padding:2px 10px;border-radius:20px;font-size:.72rem;font-weight:700}
.badge-wait{display:inline-block;background:#F9A825;color:#1A1000;
    padding:2px 10px;border-radius:20px;font-size:.72rem;font-weight:700}
/* Progress bar */
.progress-bar-wrap{background:#0D2B0D;border-radius:10px;height:8px;margin:8px 0}
.progress-bar-fill{background:linear-gradient(90deg,#1B5E20,#4CAF50);
    height:8px;border-radius:10px;transition:width .4s}
/* Niveau card */
.niveau-card{border-radius:10px;padding:.9rem 1.2rem;text-align:center;margin:1rem 0}
/* Sidebar : fond vert INS tres fonce, texte blanc */
[data-testid="stSidebar"]{background:#0D2B0D!important}
[data-testid="stSidebar"] *{color:#F5F5F5!important}
.status-ok{color:#A5D6A7!important;font-weight:700}
.status-err{color:#EF9A9A!important;font-weight:700}
/* Masquer icones Material Icons */
[data-testid="stIconMaterial"]{font-size:0!important;visibility:hidden!important;width:0!important;display:inline-block!important}
[data-testid="collapsedControl"],[data-testid="stSidebarCollapseButton"]{display:none!important}
/* KPI cards */
.kpi-card{border-radius:12px;padding:1.2rem 1.5rem;text-align:center;margin-bottom:.5rem;background:linear-gradient(135deg,#0D2B0D,#1B5E20)}
.kpi-card.red{background:linear-gradient(135deg,#3E0D0D,#C62828)}
.kpi-card.gold{background:linear-gradient(135deg,#3E2A00,#F9A825)}
.kpi-card .kpi-val{color:#F5F5F5!important;font-size:2.2rem!important;font-weight:700!important;line-height:1.1!important}
.kpi-card .kpi-lbl{color:#A5D6A7!important;font-size:.80rem!important;text-transform:uppercase;letter-spacing:.06em;margin-top:.3rem}
.kpi-card.red .kpi-lbl{color:#EF9A9A!important}
.kpi-card.gold .kpi-lbl{color:#FFF9C4!important}
/* Pub cards */
.pub-card{background:#132213;border:1px solid #2E7D32;border-radius:12px;padding:1.1rem 1.2rem;margin-bottom:.6rem;border-left:4px solid #1B5E20}
.pub-card h4{color:#A5D6A7!important;font-size:1.0rem!important;margin:0 0 .4rem 0!important}
.pub-card p{color:#B0BEC5!important;font-size:.82rem!important;margin:0 0 .5rem 0!important}

/* CORRECTION v6 : espacement resserre, coherent avec les autres pages --
   couvre plusieurs conventions de nommage selon la version de Streamlit,
   et suppression complete des separateurs hr. */
[data-testid="stVerticalBlock"],
[data-testid="stVerticalBlockBorderWrapper"]{gap:.6rem!important}
[data-testid="element-container"],
[data-testid="stElementContainer"]{
    margin:0!important;margin-bottom:.5rem!important}
hr, [data-testid="stMarkdownContainer"] hr{display:none!important}
"""

st.markdown(f"<style>{_CSS_APP}</style>", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown("## INS_IA")
    st.markdown("*" + t("app_desc")[:60] + "...*")
    st.markdown("---")
    _L_cur = st.session_state.get("langue_globale", "Francais")
    _idx   = 0 if _L_cur == "Francais" else 1
    _lang  = st.radio("Langue / Language", ["Francais", "English"],
                      index=_idx, horizontal=True, key="radio_langue_sidebar")
    if _lang != _L_cur:
        st.session_state["langue_globale"] = _lang
    st.markdown("---")
    try:
        from modules.database import tester_connexion
        if tester_connexion():
            st.markdown('<p class="status-ok">PostgreSQL OK</p>', unsafe_allow_html=True)
        else:
            st.markdown('<p class="status-err">PostgreSQL KO</p>', unsafe_allow_html=True)
    except Exception:
        st.markdown('<p class="status-err">PostgreSQL KO</p>', unsafe_allow_html=True)
    try:
        _r = requests.get("http://localhost:11434/api/tags", timeout=2)
        if _r.status_code == 200:
            _mods = [m["name"] for m in _r.json().get("models", [])]
            st.markdown('<p class="status-ok">Ollama OK</p>', unsafe_allow_html=True)
            _has_embed = any("mxbai" in m for m in _mods)
            _has_llm   = any("llama3" in m for m in _mods)
            if _has_embed:
                st.markdown('<p class="status-ok">mxbai-embed-large OK</p>', unsafe_allow_html=True)
            else:
                st.markdown('<p class="status-err">mxbai-embed-large manquant</p>', unsafe_allow_html=True)
                st.caption("ollama pull mxbai-embed-large")
            if _has_llm:
                st.markdown('<p class="status-ok">llama3:8b OK</p>', unsafe_allow_html=True)
            else:
                st.markdown('<p class="status-err">llama3:8b manquant</p>', unsafe_allow_html=True)
                st.caption("ollama pull llama3:8b")
        else:
            st.markdown('<p class="status-err">Ollama KO</p>', unsafe_allow_html=True)
    except Exception:
        st.markdown('<p class="status-err">Ollama KO</p>', unsafe_allow_html=True)

# Corps
_L = st.session_state.get("langue_globale", "Francais")
_logo_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "logos", "logo_INS.png")

# Filigrane texte "INS" en oblique, comme dans un document Word
st.markdown("""
<style>
.stApp { position: relative; }
.stApp::before {
    content: "INS";
    position: fixed;
    top: 50%; left: 50%;
    transform: translate(-50%, -50%) rotate(-35deg);
    font-family: 'Playfair Display', serif;
    font-weight: 700;
    font-size: 20rem;
    letter-spacing: .05em;
    color: #A5D6A7;
    opacity: 0.045;
    pointer-events: none;
    white-space: nowrap;
    z-index: 0;
}
/* Le contenu doit rester au-dessus du filigrane */
[data-testid="stAppViewContainer"], [data-testid="stSidebar"], [data-testid="stHeader"] {
    position: relative;
    z-index: 1;
}
</style>
""", unsafe_allow_html=True)

_badge = "Institut National de la Statistique du Cameroun"
_hero_titre = "INS_IA Dashboard" if _L == "English" else "Tableau de bord INS_IA"
_hero_desc  = ("Automated statistical publication system. Fully local. mxbai-embed-large + llama3:8b."
               if _L == "English" else
               "Système de génération automatique des publications statistiques. "
               "Entièrement local. mxbai-embed-large + llama3:8b.")

st.markdown(
    f'<div class="page-header">'        f'<span class="ins-badge">{_badge}</span>'        f"<h2>{_hero_titre}</h2>"        f"<p>{_hero_desc}</p></div>",
    unsafe_allow_html=True)

if os.path.exists(_logo_path):
    import base64 as _b64
    with open(_logo_path, "rb") as _f_logo:
        _logo_row_b64 = _b64.b64encode(_f_logo.read()).decode()
    _ins = "Institut National de la Statistique" if _L=="Francais" else "National Institute of Statistics"
    _pays = "Republic of Cameroon" if _L=="English" else "République du Cameroun"
    # CORRECTION : st.columns() ajoute son propre espacement, different
    # de celui du bandeau d entete (.page-header), ce qui desalignait les
    # logos. Un unique conteneur flex partage exactement les memes bords.
    st.markdown(
        f'<div style="display:flex;align-items:center;justify-content:space-between;'
        f'margin:0 0 1rem 0">'
        f'<img src="data:image/png;base64,{_logo_row_b64}" style="height:70px">'
        f'<div style="text-align:center">'
        f'<span style="color:#A5D6A7;font-weight:700;font-size:1.05rem">{_ins}</span><br>'
        f'<span style="color:#6A9F6A;font-size:.85rem">{_pays}</span>'
        f'</div>'
        f'<img src="data:image/png;base64,{_logo_row_b64}" style="height:70px">'
        f'</div>',
        unsafe_allow_html=True)

st.markdown("")

# KPIs
_k1, _k2, _k3 = st.columns(3)
with _k1:
    try:
        from modules.database import tester_connexion, stats_base_connaissances
        if tester_connexion():
            _stats = stats_base_connaissances()
            _total = sum(s.get("nb_chunks", 0) for s in _stats.values())
            st.markdown(
                f'<div class="kpi-card"><div class="kpi-val">{_total:,}</div>'                f'<div class="kpi-lbl">{t("chunks_base")}</div></div>',
                unsafe_allow_html=True)
        else:
            st.error("PostgreSQL KO")
    except Exception as _e:
        st.error(str(_e))
with _k2:
    try:
        _r2 = requests.get("http://localhost:11434/api/tags", timeout=2)
        if _r2.status_code == 200:
            _mods2 = [m["name"] for m in _r2.json().get("models", [])]
            _nb_m  = len(_mods2)
            _lbl2  = "Models" if _L == "English" else "Modeles"
            st.markdown(
                f'<div class="kpi-card gold"><div class="kpi-val">{_nb_m}</div>'                f'<div class="kpi-lbl">{_lbl2}</div></div>',
                unsafe_allow_html=True)
            st.caption(", ".join(_mods2[:3]))
        else:
            st.error("Ollama KO")
    except Exception:
        st.error("Ollama KO")
with _k3:
    try:
        from modules.database import stats_globales
        _sg = stats_globales()
        st.markdown(
            f'<div class="kpi-card red"><div class="kpi-val">{_sg.get("total_chunks",0):,}</div>'            f'<div class="kpi-lbl">{t("total_chunks")}</div></div>',
            unsafe_allow_html=True)
    except Exception:
        pass

st.markdown("")

# Publications annuelles
_sec_a = "Annual Publications" if _L == "English" else "Publications annuelles"
st.markdown(f'<span class="sec-label">{_sec_a}</span>', unsafe_allow_html=True)
st.markdown(
    f'<div class="pub-card">'        f'<h4>{"Foreign Trade" if _L=="English" else "Commerce Extérieur"}</h4>'        f'<p>{"Exports and imports by product and partner." if _L=="English" else "Exportations et importations par produit et partenaire."}</p>'        f'<span class="freq-pill freq-a">{"Annual" if _L=="English" else "Annuel"}</span></div>',
    unsafe_allow_html=True)

# Publications trimestrielles
_sec_t = "Quarterly Publications" if _L == "English" else "Publications trimestrielles"
st.markdown(f'<span class="sec-label">{_sec_t}</span>', unsafe_allow_html=True)
_ct1, _ct2, _ct3, _ct4 = st.columns(4)
_pubs_t = [
    (_ct1, "Conjoncture" if _L=="Francais" else "Economic Brief", "Indicateurs macroéconomiques." if _L=="Francais" else "Macroeconomic indicators."),
    (_ct2, "Comptes Nationaux" if _L=="Francais" else "National Accounts", "PIB trimestriel." if _L=="Francais" else "Quarterly GDP."),
    (_ct3, "IPPI", "Prix à la production." if _L=="Francais" else "Producer prices."),
    (_ct4, "IPI", "Production industrielle." if _L=="Francais" else "Industrial production."),
]
for _col, _tt, _dd in _pubs_t:
    with _col:
        st.markdown(
            f'<div class="pub-card"><h4>{_tt}</h4><p>{_dd}</p>'
            f'<span class="freq-pill freq-t">{"Quarterly" if _L=="English" else "Trimestriel"}</span></div>',
            unsafe_allow_html=True)

# Publications mensuelles
_sec_m = "Monthly Publications" if _L == "English" else "Publications mensuelles"
st.markdown(f'<span class="sec-label">{_sec_m}</span>', unsafe_allow_html=True)
_cm1, _cm2 = st.columns(2)
with _cm1:
    st.markdown(
        f'<div class="pub-card" style="border-left-color:#F9A825">'        f'<h4 style="color:#FFF9C4!important">{"CPI Bulletin" if _L=="English" else "Bulletin des Prix (IPC)"}</h4>'        f'<p>{"Consumer Price Index." if _L=="English" else "Indice des Prix a la Consommation."}</p>'        f'<span class="freq-pill freq-m">{"Monthly" if _L=="English" else "Mensuel"}</span></div>',
        unsafe_allow_html=True)
with _cm2:
    st.markdown(
        f'<div class="pub-card" style="border-left-color:#F9A825">'        f'<h4 style="color:#FFF9C4!important">{"Economic Brief" if _L=="English" else "Note de Conjoncture"}</h4>'        f'<p>{"Monthly economic note." if _L=="English" else "Note mensuelle de conjoncture."}</p>'        f'<span class="freq-pill freq-m">{"Monthly" if _L=="English" else "Mensuel"}</span></div>',
        unsafe_allow_html=True)

# Historique
st.markdown("")
_sec_r = "Recent Publications" if _L == "English" else "Publications récentes"
st.markdown(f'<span class="sec-label">{_sec_r}</span>', unsafe_allow_html=True)
try:
    from modules.database import charger_historique
    import pandas as pd
    _hist = charger_historique(limit=10)
    if _hist:
        _dfh  = pd.DataFrame(_hist)
        _cols = [c for c in ["type_rapport","periode","statut","date_creation"] if c in _dfh.columns]
        _dfh  = _dfh[_cols]
        _dfh.columns = (["Type","Period","Status","Date"] if _L=="English" else ["Type","periode","Statut","Date"])[:len(_cols)]
        st.dataframe(_dfh, width="stretch", hide_index=True)
    else:
        st.info(t("aucune_pub"))
except Exception:
    st.info(t("aucune_pub"))

_footer = ("INS_IA : National Institute of Statistics of Cameroon "
           if _L == "English" else
           "INS_IA : Institut National de la Statistique du Cameroun ")
st.markdown(f'<p style="text-align:center;color:#6A9F6A;font-size:.75rem;margin-top:2rem">{_footer}</p>',
            unsafe_allow_html=True)
