"""pages/ui_validation.py -- Validation expert -- INS_IA v5
Palette INS v4 : vert fonce #1B5E20, jaune #F9A825, rouge #C62828
CORRECTION v5 :
  - Module annuaire retire (CLE_MAP, MODULES, bloc de validation complet)
  - ICA retire de MODULES_EN (decalage avec MODULES_FR corrige)
  - Orthographe francaise complete retablie
"""
import streamlit as st
import os, sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from modules.translations import t

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_L = st.session_state.get("langue_globale", "Francais")

_CSS = """\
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
.niveau-card{border-radius:10px;padding:.9rem 1.2rem;text-align:center;margin:1rem 0}"""

_titre = "Publication Validation" if _L == "English" else "Validation des Publications"
_desc  = "Review and validate generated publications before final export." if _L == "English" else "Relisez et validez les publications avant l'export final."

st.markdown(
    f"<style>{_CSS}</style>"
    f'<div class="page-header">'    f'<span class="ins-badge">INS Cameroun</span>'    f"<h2>{_titre}</h2>"    f"<p>{_desc}</p></div>",
    unsafe_allow_html=True)

_logo = os.path.join(BASE_DIR, "assets", "logos", "logo_INS.png")
if os.path.exists(_logo):
    _lc, _mc, _rc = st.columns([1, 4, 1])
    with _lc: st.image(_logo, width=70)
    with _rc: st.image(_logo, width=70)

MODULES_FR = ["Conjoncture","Prix IPC","IPPI","IPI","Commerce Extérieur","Comptes Nationaux"]
MODULES_EN = ["Economic Brief","Consumer Prices","IPPI","IPI","Foreign Trade","National Accounts"]
MODULES    = MODULES_EN if _L == "English" else MODULES_FR

# CORRECTION v5 : entrees Annuaire/Yearbook retirees (module supprime du prototype)
CLE_MAP = {
    "Conjoncture":        ("conjoncture_texte","conjoncture_tableaux","conjoncture_periode","conjoncture"),
    "Economic Brief":     ("conjoncture_texte","conjoncture_tableaux","conjoncture_periode","conjoncture"),
    "Prix IPC":           ("prix_texte","prix_tableaux","prix_periode","prix"),
    "Consumer Prices":    ("prix_texte","prix_tableaux","prix_periode","prix"),
    "IPPI":               ("ippi_texte","ippi_tableaux","ippi_periode","ippi"),
    "IPI":                ("ipi_texte","ipi_tableaux","ipi_periode","ipi"),
    "Commerce Extérieur": ("commerce_texte","commerce_tableaux","commerce_periode","commerce"),
    "Foreign Trade":      ("commerce_texte","commerce_tableaux","commerce_periode","commerce"),
    "Comptes Nationaux":  ("comptes_texte","comptes_tableaux","comptes_periode","comptes_nationaux"),
    "National Accounts":  ("comptes_texte","comptes_tableaux","comptes_periode","comptes_nationaux"),
}


def _info_v(msg):
    st.markdown(
        '<div style="background:#0D2B0D;border:1px solid #2E7D32;border-radius:8px;'        'padding:.6rem 1rem;color:#A5D6A7;margin:.4rem 0">' + msg + '</div>',
        unsafe_allow_html=True)


def _sec(label):
    st.markdown(f'<span class="sec-label">{label}</span>', unsafe_allow_html=True)


st.markdown('<span class="sec-label">' + ("Select module" if _L=="English" else "Sélectionner le module") + '</span>',
            unsafe_allow_html=True)
module = st.radio("", MODULES, horizontal=True, label_visibility="hidden")
st.markdown("---")


def valider_rapport(cle_texte, cle_tableaux, cle_periode, type_rapport):
    texte    = st.session_state.get(cle_texte, "")
    tableaux = st.session_state.get(cle_tableaux, [])
    periode  = st.session_state.get(cle_periode, "")
    if not texte:
        st.markdown(
            '<div style="background:#0D1F0D;border:1px solid #2E7D32;border-radius:8px;'            'padding:1rem 1.5rem;color:#A5D6A7;text-align:center">'            + (f"No content generated for {module}. Go to the corresponding module."
               if _L == "English"
               else f"Aucun contenu généré pour {module}. Allez dans le module correspondant.")
            + '</div>', unsafe_allow_html=True)
        return
    st.markdown(
        f'<div style="background:#132213;border:1px solid #2E7D32;border-radius:8px;'        f'padding:.6rem 1rem;margin-bottom:1rem">'        f'<span style="color:#F5F5F5;font-weight:700">{module}</span>'        f'<span style="color:#A5D6A7"> -- {periode}</span>'        f'<span style="color:#6A9F6A;font-size:.85rem"> -- {len(tableaux)} '        + ("table(s)" if _L=="English" else "tableau(x)") + '</span></div>',
        unsafe_allow_html=True)
    if tableaux:
        _sec("Tables" if _L == "English" else "Tableaux")
        for i, df in enumerate(tableaux):
            with st.expander(f"{'Table' if _L=='English' else 'Tableau'} {i+1} : {len(df)} lignes"):
                st.dataframe(df, width="stretch")
    _sec("Text" if _L == "English" else "Texte")
    _te = st.text_area(t("texte_edit"), value=texte, height=420, key=f"val_txt_{type_rapport}")
    _c1, _c2, _c3 = st.columns(3)
    with _c1:
        _lbl_save = "Save changes" if _L == "English" else "Enregistrer"
        if st.button(_lbl_save, type="primary", width="stretch", key=f"save_{type_rapport}"):
            st.session_state[cle_texte] = _te
            _info_v("Updated!" if _L == "English" else "Texte mis à jour !")
    with _c2:
        _lbl_pub = "Mark as published" if _L == "English" else "Marquer publié"
        if st.button(_lbl_pub, width="stretch", key=f"pub_{type_rapport}"):
            try:
                from modules.database import charger_historique, valider_publication
                hist = charger_historique(type_rapport, limit=5)
                if hist:
                    valider_publication(hist[0]["id"])
                    _info_v("Validé dans PostgreSQL." if _L=="Francais" else "Validated in PostgreSQL.")
                else:
                    st.warning(t("valid_aucune"))
            except Exception as _e:
                st.warning(str(_e))
    with _c3:
        try:
            from modules.export_utils import exporter_rapport_word
            buf = exporter_rapport_word(module, periode, _te, tableaux, type_rapport)
            if buf:
                st.download_button("Word", data=buf,
                    file_name=f"{type_rapport}_{periode.replace(' ','_')}.docx",
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    width="stretch")
        except Exception:
            pass


# CORRECTION v5 : le bloc "if module in [Annuaire, Yearbook]:" et tout son
# contenu (metriques, boucle de validation par section, boutons Tout
# valider/Reinitialiser) sont retires : le module annuaire n'existe plus
# dans MODULES, cette condition ne pouvait plus jamais se declencher.
if module in CLE_MAP and CLE_MAP[module]:
    cle_texte, cle_tableaux, cle_periode, type_rapport = CLE_MAP[module]
    valider_rapport(cle_texte, cle_tableaux, cle_periode, type_rapport)
