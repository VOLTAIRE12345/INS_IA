"""pages/ui_administration.py -- Administration -- INS_IA v5
Palette INS v4 : vert fonce #1B5E20, jaune #F9A825, rouge #C62828
Modeles : mxbai-embed-large + llama3:8b
CORRECTION v6 :
  - Onglet Indexation : option pour enregistrer le PDF indexe comme
    maquette (mise en forme visuelle -- police, taille, marges --
    extraite automatiquement, cf. persistance.py
    indexer_pdf_comme_maquette). "Maquette" = mise en forme du Word
    exporte, pas une structure de sections.

RECONSTRUCTION PARTIELLE : TYPE_LABELS, DOSSIER_MAP et les fonctions
_box_v/_box_r/_box_n n'ont jamais ete transmises dans la conversation
qui a servi a reconstituer ce fichier -- elles sont reconstruites par
analogie avec le reste du prototype (memes 6 types de publication,
memes couleurs que _info_v/_info_r dans les autres pages). A VERIFIER
en priorite contre le fichier reel avant remplacement.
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
_btn_txt = "Upload" if _L == "English" else "Importer"
_CSS_BTN = ('[data-testid="stFileUploaderDropzone"] button::after'
            '{content:"' + _btn_txt + '"!important}')

# RECONSTRUCTION -- jamais transmises dans la conversation, a verifier
TYPE_LABELS = {
    "conjoncture":       "Conjoncture" if _L == "Francais" else "Economic Brief",
    "prix":              "Prix IPC" if _L == "Francais" else "Consumer Prices",
    "ippi":              "IPPI",
    "ipi":               "IPI",
    "commerce":          "Commerce Extérieur" if _L == "Francais" else "Foreign Trade",
    "comptes_nationaux": "Comptes Nationaux" if _L == "Francais" else "National Accounts",
}
DOSSIER_MAP = {
    "conjoncture":       os.path.join(BASE_DIR, "data", "conjoncture"),
    "prix":              os.path.join(BASE_DIR, "data", "prix"),
    "ippi":              os.path.join(BASE_DIR, "data", "ippi"),
    "ipi":               os.path.join(BASE_DIR, "data", "ipi"),
    "commerce":          os.path.join(BASE_DIR, "data", "commerce"),
    "comptes_nationaux": os.path.join(BASE_DIR, "data", "comptes_nationaux"),
}


def _box_v(msg):
    """Boite verte (succes). RECONSTRUCTION par analogie avec _info_v des autres pages."""
    st.markdown(
        '<div style="background:#0D2B0D;border:1px solid #2E7D32;border-radius:8px;'
        'padding:.6rem 1rem;color:#A5D6A7;margin:.4rem 0">' + msg + '</div>',
        unsafe_allow_html=True)


def _box_r(msg):
    """Boite rouge (erreur). RECONSTRUCTION par analogie avec _info_r des autres pages."""
    st.markdown(
        '<div style="background:#3E0D0D;border:1px solid #C62828;border-radius:8px;'
        'padding:.6rem 1rem;color:#EF9A9A;margin:.4rem 0">' + msg + '</div>',
        unsafe_allow_html=True)


def _box_n(msg):
    """Boite neutre (information). RECONSTRUCTION -- style non confirme."""
    st.markdown(
        '<div style="background:#0D1F0D;border:1px solid #2E7D32;border-radius:8px;'
        'padding:.6rem 1rem;color:#A5D6A7;margin:.4rem 0">' + msg + '</div>',
        unsafe_allow_html=True)


def _sec(label):
    st.markdown(f'<span class="sec-label">{label}</span>', unsafe_allow_html=True)


# RECONSTRUCTION -- en-tete de page, jamais transmise, style aligne sur les autres pages
_titre = "Administration" if _L == "English" else t("admin_titre")
_desc  = "Manage the PostgreSQL knowledge base." if _L == "English" else t("admin_desc")
st.markdown(
    f"<style>{_CSS}{_CSS_BTN}</style>"
    f'<div class="page-header">'
    f'<span class="ins-badge">INS Cameroun</span>'
    f"<h2>{_titre}</h2>"
    f"<p>{_desc}</p></div>",
    unsafe_allow_html=True)

_logo = os.path.join(BASE_DIR, "assets", "logos", "logo_INS.png")
if os.path.exists(_logo):
    _lc, _mc, _rc = st.columns([1, 4, 1])
    with _lc: st.image(_logo, width=70)
    with _rc: st.image(_logo, width=70)


onglets = st.tabs(["1. Stats", "2. Indexation", "3. Visualiser",
                   "4. Supprimer", "5. Historique", "6. RAG", "7. Prompts"])

# 1. STATS
with onglets[0]:
    _L = st.session_state.get("langue_globale", "Francais")
    if st.button("Actualiser" if _L == "Francais" else "Refresh", key="btn_refresh"):
        st.rerun()
    try:
        from modules.database import tester_connexion, stats_base_connaissances
        if not tester_connexion():
            _box_r("PostgreSQL non connecté." if _L == "Francais" else "PostgreSQL not connected.")
            st.stop()
        _box_v("PostgreSQL connecté, mxbai-embed-large + llama3:8b")
        try:
            import requests
            _r = requests.get("http://localhost:11434/api/tags", timeout=2)
            if _r.status_code == 200:
                _mods = [m["name"] for m in _r.json().get("models", [])]
                for _needed, _label in [("mxbai", "mxbai-embed-large"), ("llama3", "llama3:8b")]:
                    if any(_needed in m for m in _mods):
                        _box_v(f"{_label} OK")
                    else:
                        _box_r(f"{_label} absent -- ollama pull {_label}")
        except Exception:
            _box_r("Ollama non accessible" if _L == "Francais" else "Ollama not accessible")
        st.markdown("---")
        _sec("Base de connaissances" if _L == "Francais" else "Knowledge base")
        stats = stats_base_connaissances()
        if stats:
            import pandas as pd
            _rows = []
            for _tp, v in stats.items():
                _rows.append({
                    "Type": TYPE_LABELS.get(_tp, _tp),
                    ("Fichiers" if _L == "Francais" else "Files"): v.get("nb_fichiers", 0),
                    "Chunks": v.get("nb_chunks", 0)
                })
            _df = pd.DataFrame(_rows)
            st.dataframe(_df, width="stretch", hide_index=True)
            _tot = sum(v.get("nb_chunks", 0) for v in stats.values())
            st.markdown(
                f'<div style="background:#132213;border:1px solid #2E7D32;border-radius:8px;'
                f'padding:.6rem 1rem;text-align:center;margin-top:.5rem">'
                f'<span style="color:#F5F5F5;font-size:1.2rem;font-weight:700">{_tot:,}</span>'
                f'<span style="color:#A5D6A7;font-size:.85rem"> chunks (mxbai-embed-large)</span></div>',
                unsafe_allow_html=True)
        else:
            st.info("Base vide." if _L == "Francais" else "Empty database.")
    except Exception as _e:
        st.error(str(_e))

# 2. INDEXATION
with onglets[1]:
    _L = st.session_state.get("langue_globale", "Francais")
    _sec("Indexation des PDF" if _L == "Francais" else "PDF Indexing")
    _box_n("Indexez vos documents une fois, ils persistent entre les sessions."
           if _L == "Francais" else
           "Index documents once, they persist in PostgreSQL between sessions.")
    type_doc = st.selectbox(t("admin_type_doc"), list(TYPE_LABELS.keys()),
                             format_func=lambda x: TYPE_LABELS[x], key="idx_type")
    dossier  = DOSSIER_MAP[type_doc]
    os.makedirs(dossier, exist_ok=True)
    st.caption(f"{'Dossier cible' if _L=='Francais' else 'Target folder'} : {dossier}")
    st.markdown("---")
    _sec("Option 1 : Uploader des PDF" if _L == "Francais" else "Option 1 : Upload PDF")
    fichiers = st.file_uploader(
        "Sélectionner PDF" if _L == "Francais" else "Select PDF",
        type=["pdf"], accept_multiple_files=True, key=f"up_idx_{type_doc}")
    forcer = st.checkbox(t("admin_forcer"), value=False, key="forcer_idx")

    # CORRECTION v6 : option pour enregistrer le meme PDF comme maquette,
    # avec sa mise en forme visuelle (police, taille, marges) extraite
    # automatiquement (cf. persistance.indexer_pdf_comme_maquette).
    # "Maquette" designe la mise en forme du document Word exporte,
    # pas une structure de sections a respecter.
    aussi_maquette = st.checkbox(
        "Indexer aussi comme maquette (mise en forme extraite automatiquement)"
        if _L == "Francais" else
        "Also index as template (formatting auto-extracted)",
        key="idx_aussi_maquette")

    if fichiers:
        _box_n(f"{len(fichiers)} {'fichier(s) sélectionné(s)' if _L=='Francais' else 'file(s) selected'}")
        if st.button(t("admin_indexer"), type="primary", width="stretch"):
            from modules.persistance import indexer_pdf_vers_postgres, indexer_pdf_comme_maquette
            total = 0
            barre = st.progress(0)
            for i, _f in enumerate(fichiers):
                chemin = os.path.join(dossier, _f.name)
                with open(chemin, "wb") as fp:
                    fp.write(_f.getbuffer())

                if aussi_maquette:
                    res = indexer_pdf_comme_maquette(chemin, type_doc, forcer=True)
                    nb  = res["chunks_indexes"]
                    if res["maquette_enregistree"]:
                        _mef = res["mise_en_forme"]
                        _box_v(f"Maquette enregistrée pour {TYPE_LABELS[type_doc]} : "
                               f"police {_mef.get('police_corps','?')} "
                               f"{_mef.get('taille_corps_pt','?')}pt, marges mesurées.")
                    else:
                        _box_r(f"Aucune mise en forme détectée dans {_f.name} -- maquette non enregistrée.")
                else:
                    nb = indexer_pdf_vers_postgres(chemin, type_doc, forcer=True)

                total += nb
                barre.progress((i + 1) / len(fichiers))
                st.markdown(
                    f'<div style="background:#0D2B0D;border:1px solid #2E7D32;'
                    f'border-radius:6px;padding:.3rem .8rem;margin:.2rem 0">'
                    f'<span style="color:#A5D6A7;font-size:.85rem">{_f.name} -- {nb} chunks</span></div>',
                    unsafe_allow_html=True)
            _box_v(f"Total : {total} chunk(s) indexés.")
    st.markdown("---")
    _sec("Option 2 : Indexer le dossier" if _L == "Francais" else "Option 2 : Index entire folder")
    if st.button("Indexer le dossier" if _L == "Francais" else "Index folder", width="stretch"):
        from modules.persistance import indexer_dossier_vers_postgres
        with st.spinner("Indexation..." if _L == "Francais" else "Indexing..."):
            nb = indexer_dossier_vers_postgres(dossier, type_doc, forcer=forcer)
        if nb > 0:
            _box_v(f"{nb} chunk(s) indexés.")
        else:
            st.info("Aucun nouveau fichier." if _L == "Francais" else "No new files.")

# 3. VISUALISER
with onglets[2]:
    _L = st.session_state.get("langue_globale", "Francais")
    _sec("Visualiser les données indexées" if _L == "Francais" else "View indexed data")
    try:
        from modules.database import tester_connexion, get_connexion
        from psycopg2.extras import RealDictCursor
        if not tester_connexion():
            _box_r("PostgreSQL non connecté.")
            st.stop()
        _ct, _cs = st.columns([2, 3])
        with _ct:
            type_visu = st.selectbox(t("admin_type_doc"), list(TYPE_LABELS.keys()),
                                      format_func=lambda x: TYPE_LABELS[x], key="visu_type")
        with _cs:
            search_q = st.text_input("Rechercher" if _L == "Francais" else "Search",
                                      placeholder="ex: inflation, PIB...", key="visu_search")
        conn = get_connexion()
        cur  = conn.cursor(cursor_factory=RealDictCursor)
        if search_q:
            cur.execute(
                "SELECT id,nom_fichier,chunk_index,chunk_texte,date_import "
                "FROM base_connaissances WHERE type_doc=%s AND chunk_texte ILIKE %s "
                "ORDER BY nom_fichier,chunk_index LIMIT 50",
                (type_visu, f"%{search_q}%"))
        else:
            cur.execute(
                "SELECT id,nom_fichier,chunk_index,chunk_texte,date_import "
                "FROM base_connaissances WHERE type_doc=%s "
                "ORDER BY nom_fichier,chunk_index LIMIT 50", (type_visu,))
        rows = [dict(r) for r in cur.fetchall()]
        cur.close(); conn.close()
        st.markdown(
            f'<div style="background:#132213;border:1px solid #2E7D32;border-radius:8px;'
            f'padding:.5rem 1rem;margin-bottom:.8rem">'
            f'<span style="color:#A5D6A7">{len(rows)} chunk(s) affichés (max 50)</span></div>',
            unsafe_allow_html=True)
        if not rows:
            st.info("Aucun chunk trouvé." if _L == "Francais" else "No chunks found.")
        else:
            import re as _re
            for r in rows:
                _raw   = r["chunk_texte"]
                _clean = _re.sub(r'(None\s*){3,}', '...', _raw)
                _clean = _re.sub(r'\s+', ' ', _clean).strip()
                _txt   = _clean[:600]
                _suf   = "..." if len(_clean) > 600 else ""
                _nb_none  = _raw.lower().count("none")
                _pct_none = _nb_none / max(len(_raw.split()), 1)
                _q_color  = "#C62828" if _pct_none > 0.3 else "#1B5E20"
                _q_lbl    = "Tableau vide" if _pct_none > 0.3 else "OK"
                _exp_lbl  = f"{r['nom_fichier']} -- chunk {r['chunk_index']}"
                with st.expander(_exp_lbl):
                    st.markdown(
                        f'<div style="background:#0D1F0D;border:1px solid #2E7D32;'
                        f'border-radius:8px;padding:10px;color:#A5D6A7;font-size:.85rem;line-height:1.5">'
                        f'{_txt}{_suf}</div>', unsafe_allow_html=True)
                    _ci, _cb = st.columns([3, 1])
                    with _ci:
                        st.markdown(
                            f'<div style="color:#6A9F6A;font-size:.78rem;margin-top:.3rem">'
                            f'Importé : {r["date_import"]} | '
                            f'<span style="color:{_q_color}">{_q_lbl}</span></div>',
                            unsafe_allow_html=True)
                    with _cb:
                        _lbl_d = "Supprimer" if _L == "Francais" else "Delete"
                        if st.button(_lbl_d, key=f"del_{r['id']}"):
                            conn2 = get_connexion(); cur2 = conn2.cursor()
                            cur2.execute("DELETE FROM base_connaissances WHERE id=%s", (r["id"],))
                            conn2.commit(); cur2.close(); conn2.close()
                            st.success(f"Chunk {r['id']} supprimé."); st.rerun()
    except Exception as _e:
        st.error(str(_e))

# 4. SUPPRIMER
with onglets[3]:
    _L = st.session_state.get("langue_globale", "Francais")
    _sec("Suppression des données" if _L == "Francais" else "Delete data")
    _box_r("Les suppressions sont irréversibles." if _L == "Francais" else "Deletions are irreversible.")
    try:
        from modules.database import tester_connexion, get_connexion, supprimer_chunks_fichier
        from psycopg2.extras import RealDictCursor
        if not tester_connexion():
            st.stop()
        _sec("Supprimer par fichier" if _L == "Francais" else "Delete by file")
        type_supp = st.selectbox("Type", list(TYPE_LABELS.keys()),
                                  format_func=lambda x: TYPE_LABELS[x], key="supp_type")
        conn = get_connexion(); cur = conn.cursor(cursor_factory=RealDictCursor)
        cur.execute("SELECT DISTINCT nom_fichier, COUNT(*) as nb "
                    "FROM base_connaissances WHERE type_doc=%s "
                    "GROUP BY nom_fichier ORDER BY nom_fichier", (type_supp,))
        fich = [dict(r) for r in cur.fetchall()]
        cur.close(); conn.close()
        if fich:
            opts  = {f"{r['nom_fichier']} ({r['nb']} chunks)": r["nom_fichier"] for r in fich}
            choix = st.selectbox("Fichier" if _L == "Francais" else "File",
                                  list(opts.keys()), key="supp_fich")
            _lbl_d = ("Supprimer" if _L == "Francais" else "Delete") + f" '{opts[choix]}'"
            if st.button(_lbl_d, type="primary", width="stretch"):
                supprimer_chunks_fichier(opts[choix], type_supp)
                _box_v(f"'{opts[choix]}' supprimé."); st.rerun()
        else:
            st.info(f"Aucun fichier pour {TYPE_LABELS[type_supp]}")
        st.markdown("---")
        _sec("Vider toute la base" if _L == "Francais" else "Clear entire database")
        conn = get_connexion(); cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM base_connaissances")
        nb_tot = cur.fetchone()[0]; cur.close(); conn.close()
        _box_r(f"La base contient <strong>{nb_tot:,} chunks</strong>.")
        if st.checkbox("Je confirme" if _L == "Francais" else "Confirm", key="conf_del"):
            _cin = st.text_input("Tapez SUPPRIMER pour confirmer"
                                  if _L == "Francais" else "Type DELETE to confirm", key="cin_del")
            if _cin in ["DELETE", "SUPPRIMER"]:
                if st.button("Tout supprimer" if _L == "Francais" else "Clear all",
                              type="primary", width="stretch"):
                    conn = get_connexion(); cur = conn.cursor()
                    cur.execute("DELETE FROM base_connaissances")
                    conn.commit(); nb = cur.rowcount; cur.close(); conn.close()
                    _box_v(f"{nb} chunks supprimés."); st.rerun()
    except Exception as _e:
        st.error(str(_e))

# 5. HISTORIQUE
with onglets[4]:
    _L = st.session_state.get("langue_globale", "Francais")
    _sec("Historique des publications" if _L == "Francais" else "Publication history")
    try:
        from modules.database import charger_historique
        import pandas as pd
        hist = charger_historique(limit=100)
        if hist:
            _df   = pd.DataFrame(hist)
            _cols = [c for c in ["type_rapport","periode","statut","date_creation"] if c in _df.columns]
            _df   = _df[_cols]
            if "type_rapport" in _df.columns:
                _df["type_rapport"] = _df["type_rapport"].map(lambda x: TYPE_LABELS.get(x, x))
            _df.columns = (["Type","Period","Status","Date"] if _L == "English"
                           else ["Type","Période","Statut","Date"])[:len(_cols)]
            st.dataframe(_df, width="stretch", hide_index=True)
            st.markdown(
                f'<div style="background:#132213;border:1px solid #2E7D32;border-radius:8px;'
                f'padding:.5rem 1rem;text-align:center;margin-top:.5rem">'
                f'<span style="color:#F5F5F5;font-weight:700">{len(hist)}</span>'
                f'<span style="color:#A5D6A7"> publications</span></div>',
                unsafe_allow_html=True)
        else:
            st.info("Aucune publication." if _L == "Francais" else "No publications.")
    except Exception as _e:
        st.error(str(_e))

# 6. RAG
with onglets[5]:
    _L = st.session_state.get("langue_globale", "Francais")
    _sec("Enrichissement RAG" if _L == "Francais" else "RAG Enrichment")
    _box_n("Incorporez de nouveaux rapports pour améliorer les générations futures."
           if _L == "Francais" else
           "Incorporate new reports to improve future generations.")
    type_enr    = st.selectbox("Type", list(TYPE_LABELS.keys()),
                                format_func=lambda x: TYPE_LABELS[x], key="enr_type")
    dossier_enr = DOSSIER_MAP[type_enr]
    os.makedirs(dossier_enr, exist_ok=True)
    st.caption(f"Dossier : {dossier_enr}")
    _sec("Sélectionner PDF" if _L == "Francais" else "Select PDF to enrich RAG")
    fup = st.file_uploader("Sélectionner PDF" if _L == "Francais" else "Select PDF",
                            type=["pdf"], accept_multiple_files=True, key="enr_up")
    if fup:
        _box_n(f"{len(fup)} {'fichier(s) sélectionné(s)' if _L=='Francais' else 'file(s) selected'}")
        _lbl_inc = "Incorporer dans le RAG" if _L == "Francais" else "Incorporate into RAG"
        if st.button(_lbl_inc, type="primary", width="stretch"):
            from modules.persistance import indexer_pdf_vers_postgres
            total = 0; barre = st.progress(0)
            for i, _f in enumerate(fup):
                chemin = os.path.join(dossier_enr, _f.name)
                with open(chemin, "wb") as fp: fp.write(_f.getbuffer())
                nb = indexer_pdf_vers_postgres(chemin, type_enr, forcer=True)
                total += nb; barre.progress((i + 1) / len(fup))
                st.markdown(
                    f'<div style="background:#0D2B0D;border:1px solid #2E7D32;'
                    f'border-radius:6px;padding:.3rem .8rem;margin:.2rem 0">'
                    f'<span style="color:#A5D6A7;font-size:.85rem">{_f.name} -- {nb} chunks</span></div>',
                    unsafe_allow_html=True)
            _box_v(f"{total} chunks incorporés.")


# 7. PROMPTS (editables par l'expert INS)
with onglets[6]:
    _L = st.session_state.get("langue_globale", "Francais")
    _sec("Prompts de génération" if _L == "Francais" else "Generation prompts")
    _box_n("L'expert INS définit ici les consignes données au modèle : rôle, règles, "
           "structure des sections. Tant que rien n'est enregistré et activé, "
           "le prompt par défaut est utilisé."
           if _L == "Francais" else
           "The INS expert defines the instructions given to the model: role, rules, "
           "section structure. Until something is saved and activated, the default prompt is used.")

    from modules.generation_texte import (SYSTEM_FR, SYSTEM_EN, PROMPTS_DEFAUT,
                                          VARIABLES_PROMPT, prompt_defaut)
    from modules.database import (charger_prompt_personnalise,
                                  enregistrer_prompt_personnalise,
                                  supprimer_prompt_personnalise)

    type_p = st.selectbox("Publication", list(PROMPTS_DEFAUT.keys()),
                          format_func=lambda x: TYPE_LABELS.get(x, x), key="prm_type")
    _perso = charger_prompt_personnalise(type_p, valide_seulement=False) or {}
    _actif = bool(_perso.get("valide"))

    if _actif:
        _box_v("Prompt personnalisé ACTIF pour cette publication." if _L == "Francais"
               else "Custom prompt ACTIVE for this publication.")
    elif _perso:
        _box_n("Brouillon enregistré (non activé)." if _L == "Francais"
               else "Draft saved (not activated).")
    else:
        _box_n("Prompt par défaut en vigueur." if _L == "Francais"
               else "Default prompt in use.")

    _sec("Rôle et règles (prompt système)" if _L == "Francais" else "Role and rules (system prompt)")
    _sys_def = SYSTEM_EN if _L == "English" else SYSTEM_FR
    prompt_sys = st.text_area(
        "Prompt système", value=_perso.get("prompt_systeme") or _sys_def,
        height=170, key=f"prm_sys_{type_p}", label_visibility="collapsed")

    _sec("Consignes et structure des sections" if _L == "Francais" else "Instructions and section structure")
    st.caption("Variables disponibles : " + "  ".join(f"`{v}`" for v in VARIABLES_PROMPT)
               + "  — remplacées automatiquement à la génération."
               if _L == "Francais" else
               "Available variables: " + "  ".join(f"`{v}`" for v in VARIABLES_PROMPT))
    consignes = st.text_area(
        "Consignes", value=_perso.get("consignes") or prompt_defaut(type_p),
        height=420, key=f"prm_cons_{type_p}", label_visibility="collapsed")

    _manq = [v for v in ("{periode}", "{donnees}") if v not in consignes]
    if _manq:
        _box_r(("Variable(s) obligatoire(s) absente(s) : " if _L == "Francais"
                else "Missing required variable(s): ") + ", ".join(_manq))

    _c1, _c2, _c3 = st.columns(3)
    _auteur = st.session_state.get("utilisateur") or st.session_state.get("user") or None
    with _c1:
        if st.button("Enregistrer et activer" if _L == "Francais" else "Save and activate",
                     type="primary", width="stretch", key="prm_save",
                     disabled=bool(_manq) or not prompt_sys.strip()):
            ok = enregistrer_prompt_personnalise(
                type_p, prompt_sys.strip(),
                langue="English" if _L == "English" else "Francais",
                valide=True, modifie_par=_auteur, consignes=consignes.strip())
            (_box_v if ok else _box_r)("Prompt activé." if ok else "Échec de l'enregistrement.")
            if ok: st.rerun()
    with _c2:
        if st.button("Brouillon (sans activer)" if _L == "Francais" else "Save draft",
                     width="stretch", key="prm_draft",
                     disabled=not prompt_sys.strip()):
            ok = enregistrer_prompt_personnalise(
                type_p, prompt_sys.strip(),
                langue="English" if _L == "English" else "Francais",
                valide=False, modifie_par=_auteur, consignes=consignes.strip())
            (_box_v if ok else _box_r)("Brouillon enregistré." if ok else "Échec.")
    with _c3:
        if st.button("Réinitialiser (défaut)" if _L == "Francais" else "Reset to default",
                     width="stretch", key="prm_reset", disabled=not _perso):
            if supprimer_prompt_personnalise(type_p):
                for k in (f"prm_sys_{type_p}", f"prm_cons_{type_p}"):
                    st.session_state.pop(k, None)
                st.rerun()