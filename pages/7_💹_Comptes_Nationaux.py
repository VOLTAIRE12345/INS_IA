"""pages/ui_comptes_nationaux.py -- Comptes Nationaux Trimestriels -- INS_IA v5
Palette INS v4 : vert fonce #1B5E20, jaune #F9A825, rouge #C62828
Modeles : mxbai-embed-large (embeddings), llama3:8b (generation)
CORRECTION v5 :
  - Un seul bouton "Importer" visible (Streamlit en rendait un second
    cache qui heritait aussi du texte injecte).
  - Espacement vertical resserre entre les blocs (gap applique au bon
    conteneur : stVerticalBlock, pas a ses enfants).
  - Onglet 2 : tableau Excel importe affiche a cote du texte genere.
"""
import streamlit as st
import os, sys, pathlib, tempfile, subprocess
from datetime import datetime
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.translations import t

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP_FILE  = pathlib.Path(tempfile.gettempdir()) / "ins_ia_comptes.txt"

for _k, _v in [("comptes_nationaux_texte", ""), ("comptes_nationaux_tableaux", []),
               ("comptes_nationaux_periode", ""), ("comptes_nationaux_dfs", {}),
               ("comptes_nationaux_dfs_export", {})]:
    if _k not in st.session_state:
        st.session_state[_k] = _v

_L      = st.session_state.get("langue_globale", "Francais")
_titre  = "Quarterly National Accounts" if _L == "English" else "Comptes Nationaux Trimestriels"
_desc   = "GDP and national accounts aggregates."  if _L == "English" else "PIB et agrégats de la comptabilité nationale."
_fpill  = "Quarterly"  if _L == "English" else "Trimestriel"
_btn_txt = "Upload" if _L == "English" else "Importer"

_CSS = """\
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600;700&family=Source+Sans+3:wght@400;600&display=swap');
h1,h2,h3,h4{font-family:'Playfair Display',serif!important;color:#F5F5F5!important}
body,p,div,span,label{font-family:'Source Sans 3',sans-serif!important}
.stButton>button{
    background:linear-gradient(135deg,#1B5E20,#2E7D32)!important;
    color:#FFFFFF!important;border:none!important;
    border-radius:8px!important;font-weight:700!important;
    letter-spacing:.03em!important;transition:all .2s!important}
.stButton>button:hover{
    background:linear-gradient(135deg,#2E7D32,#388E3C)!important;
    box-shadow:0 4px 12px rgba(27,94,32,.4)!important}
.stTabs [data-baseweb="tab-list"]{
    background:#0D1F0D!important;border-radius:10px!important;
    padding:4px!important;border:1px solid #2E7D32!important}
.stTabs [data-baseweb="tab"] p{color:#A5D6A7!important;font-weight:600!important}
.stTabs [aria-selected="true"]{background:#1B5E20!important;border-radius:7px!important}
.stTabs [aria-selected="true"] p{color:#FFFFFF!important;font-weight:700!important}
.stTabs [data-baseweb="tab-highlight"]{background:#1B5E20!important}
.page-header{
    background:linear-gradient(135deg,#0A1628 0%,#0D2B0D 100%);
    border-radius:14px;padding:1.6rem 2rem;
    border-left:5px solid #F9A825;margin-bottom:1.2rem;
    box-shadow:0 2px 16px rgba(0,0,0,.4)}
.page-header h2{color:#F5F5F5!important;margin:0!important;font-size:1.5rem!important}
.page-header p{color:#A5D6A7!important;margin:.35rem 0 0!important;font-size:.9rem!important}
.ins-badge{
    display:inline-block;background:#F9A825;color:#0D2B0D!important;
    font-weight:700;font-size:.68rem;padding:3px 12px;border-radius:20px;
    letter-spacing:.08em;text-transform:uppercase;margin-bottom:.5rem}
.freq-pill{display:inline-block;padding:3px 10px;border-radius:12px;
    font-size:.68rem;font-weight:700;text-transform:uppercase;
    letter-spacing:.06em;margin-left:8px;vertical-align:middle}
.freq-m{background:#3E1B0D;color:#FFCC80}
.freq-t{background:#0D1B3E;color:#90CAF9}
.freq-a{background:#0D2B0D;color:#A5D6A7}
.sec-label{display:inline-block;font-size:.72rem;font-weight:700;
    text-transform:uppercase;letter-spacing:.1em;color:#FFFFFF;
    background:linear-gradient(90deg,#1B5E20,transparent);
    padding:4px 14px;border-radius:3px;margin:.8rem 0 .5rem}
.theme-card{background:#132213;border:1px solid #2E7D32;border-radius:10px;
    border-left:4px solid #1B5E20;padding:.8rem 1rem;margin-bottom:.4rem}
.theme-card.done{border-left-color:#F9A825;background:#1A1A00}
.theme-card .tc-name{color:#F5F5F5;font-weight:700;font-size:.9rem;margin-bottom:.4rem}
.theme-card.done .tc-name{color:#FFF9C4}
[data-testid="stFileUploaderDropzone"]{
    background-color:#0D2B0D!important;
    border:1.5px dashed #2E7D32!important;border-radius:10px!important}
[data-testid="stFileUploaderDropzone"] *{color:#A5D6A7!important}
[data-testid="stFileUploaderDropzoneInstructions"] p,
[data-testid="stFileUploaderDropzoneInstructions"] small{
    color:#6A9F6A!important;font-size:.8rem!important}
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
[data-testid="stFileUploaderFile"]{
    background:#132213!important;border-radius:6px!important;
    border:1px solid #2E7D32!important}
[data-testid="stFileUploaderFile"] *{color:#A5D6A7!important}
[data-testid="stExpander"]{
    background:#132213!important;border:1px solid #2E7D32!important;
    border-radius:10px!important}
[data-testid="stExpander"] summary p{color:#F5F5F5!important;font-weight:600!important}
[data-testid="stIconMaterial"]{
    font-size:0!important;visibility:hidden!important;
    width:0!important;display:inline-block!important}
.result-box{background:#0D1F0D;border:1px solid #2E7D32;
    border-radius:10px;padding:1rem 1.25rem;margin-top:.5rem}
.metric-card{background:#132213;border:1px solid #2E7D32;
    border-radius:10px;padding:1rem 1.2rem;text-align:center}
.metric-val{font-size:1.8rem;font-weight:700;font-family:'Playfair Display',serif}
.metric-lbl{font-size:.75rem;color:#A5D6A7;text-transform:uppercase;
    letter-spacing:.05em;margin-top:4px}
.detail-card{background:#0D1F0D;border:1px solid #2E7D32;
    border-radius:10px;padding:1rem 1.2rem;margin-bottom:.5rem}
.detail-card h4{color:#F5F5F5!important;font-size:.9rem!important;margin:0 0 .5rem!important}
.metrique-row{display:flex;align-items:center;justify-content:space-between;
    padding:4px 0;border-bottom:.5px solid #132213;font-size:.85rem;color:#A5D6A7}
.metrique-row:last-child{border-bottom:none}
.metrique-val{font-weight:600;color:#A5D6A7}
.chap-card{background:#132213;border:1px solid #2E7D32;border-left:4px solid #1B5E20;
    border-radius:10px;padding:1rem 1.2rem;margin-bottom:.6rem;
    display:flex;align-items:center;justify-content:space-between}
.chap-card.validated{border-left-color:#F9A825;background:#1A1A00}
.chap-name{font-weight:600;color:#F5F5F5;font-size:.9rem}
.badge-val{display:inline-block;background:#1B5E20;color:#FFFFFF;
    padding:2px 10px;border-radius:20px;font-size:.72rem;font-weight:700}
.badge-wait{display:inline-block;background:#F9A825;color:#1A1000;
    padding:2px 10px;border-radius:20px;font-size:.72rem;font-weight:700}
.progress-bar-wrap{background:#0D2B0D;border-radius:10px;height:8px;margin:8px 0}
.progress-bar-fill{background:linear-gradient(90deg,#1B5E20,#4CAF50);
    height:8px;border-radius:10px;transition:width .4s}
.niveau-card{border-radius:10px;padding:.9rem 1.2rem;text-align:center;margin:1rem 0}

/* CORRECTION v6 : un seul bouton visible dans la zone d upload */
[data-testid="stFileUploaderDropzone"] button:not(:first-of-type){
    display:none!important}

/* CORRECTION v6 : espacement resserre -- couvre plusieurs conventions
   de nommage selon la version de Streamlit, gap ET marge pour ne
   rien manquer, et suppression complete des separateurs hr. */
[data-testid="stVerticalBlock"],
[data-testid="stVerticalBlockBorderWrapper"]{gap:.6rem!important}
[data-testid="element-container"],
[data-testid="stElementContainer"]{
    margin:0!important;margin-bottom:.5rem!important}
[data-testid="stFileUploader"],
[data-testid="stFileUploaderDropzone"]{margin-bottom:0!important}
hr, [data-testid="stMarkdownContainer"] hr{display:none!important}"""
_CSS_BTN = ('[data-testid="stFileUploaderDropzone"] button::after'
            '{content:"' + _btn_txt + '"!important}')

st.markdown(
    f"<style>{_CSS}{_CSS_BTN}</style>"
    f'<div class="page-header">'
    f'<span class="ins-badge">INS Cameroun</span>'
    f"<h2>{_titre} <span class='freq-pill freq-t'>{_fpill}</span></h2>"
    f"<p>{_desc}</p></div>",
    unsafe_allow_html=True)

_logo = os.path.join(BASE_DIR, "assets", "logos", "logo_INS.png")
if os.path.exists(_logo):
    import base64 as _b64
    with open(_logo, "rb") as _f_logo:
        _logo_row_b64 = _b64.b64encode(_f_logo.read()).decode()
    # CORRECTION : st.columns() ajoute son propre espacement, different
    # de celui du bandeau d entete (.page-header), ce qui desalignait
    # les logos. Un conteneur flex partage exactement les memes bords.
    st.markdown(
        f'<div style="display:flex;align-items:center;justify-content:space-between;'
        f'margin:0 0 1rem 0">'
        f'<img src="data:image/png;base64,{_logo_row_b64}" style="height:70px">'
        f'<img src="data:image/png;base64,{_logo_row_b64}" style="height:70px">'
        f'</div>',
        unsafe_allow_html=True)


def _sauvegarder(dfs, periode, type_doc):
    try:
        from modules.database import sauvegarder_donnees_mensuelles
        sauvegarder_donnees_mensuelles(type_doc, periode,
            {n: df.to_dict() for n, df in dfs.items()})
        st.success(t("sauvegarde_pg"))
    except Exception as _e:
        st.warning(str(_e))


def _info_v(msg):
    st.markdown(
        '<div style="background:#0D2B0D;border:1px solid #2E7D32;border-radius:8px;'
        'padding:.5rem 1rem;color:#A5D6A7;margin:.2rem 0">'
        + msg + '</div>', unsafe_allow_html=True)


_tab1 = "1. Data"       if _L == "English" else "1. Données"
_tab2 = "2. Generation"
_tab3 = "3. Export"
ong1, ong2, ong3 = st.tabs([_tab1, _tab2, _tab3])

# ONGLET 1
with ong1:
    _L = st.session_state.get("langue_globale", "Francais")
    c1, c2 = st.columns(2)
    with c1:
        trim = st.selectbox(t("trimestre"), ["T1","T2","T3","T4"],
                            index=(datetime.now().month - 1) // 3, key="trim_comptes_nationaux")
    with c2:
        annee = st.number_input(t("annee"), min_value=2000, max_value=2100,
                                value=min(datetime.now().year, 2030), key="ann_comptes_nationaux")
    periode = f"{trim} {annee}"
    st.session_state["comptes_nationaux_periode"] = periode
    _info_v(f"{t('periode')} : <strong>{periode}</strong>")
    st.markdown("---")

    _lbl_up = "Excel file -- National Accounts" if _L == "English" else "Fichier Excel Comptes Nationaux"
    st.markdown(f'<span class="sec-label">{_lbl_up}</span>', unsafe_allow_html=True)
    ficheiro = st.file_uploader(
        _lbl_up, type=["xlsx", "xls"],
        key="upload_comptes_nationaux", label_visibility="hidden"
    )
    if ficheiro is not None:
        from modules.extraction import lire_excel
        try:
            # AMELIORATION : relire et sauvegarder uniquement si le fichier
            # change. Avant, chaque clic relisait l'Excel (corrections
            # d'en-tetes/valeurs perdues) et le reinserait dans PostgreSQL.
            _id_fichier = f"{ficheiro.name}-{ficheiro.size}-{periode}"
            _nouveau = st.session_state.get("comptes_nationaux_fichier_id") != _id_fichier
            dfs = lire_excel(ficheiro) if _nouveau else st.session_state["comptes_nationaux_dfs"]
            st.session_state["comptes_nationaux_dfs"] = dfs
            # CORRECTION : sauvegarder pour l export graphique
            st.session_state["comptes_nationaux_dfs_export"] = dfs
            nb_s = "sheet(s)" if _L == "English" else "feuille(s)"
            _info_v(f"{ficheiro.name} -- {len(dfs)} {nb_s}")
            if _nouveau:
                _sauvegarder(dfs, periode, "comptes_nationaux")
                st.session_state["comptes_nationaux_fichier_id"] = _id_fichier
            with st.expander(t("apercu")):
                for _n, _df in list(dfs.items())[:3]:
                    st.caption(_n)
                    st.dataframe(_df.head(6), width="stretch")
        except Exception as _e:
            st.error(str(_e))

    st.markdown("---")
    # CORRECTION : le selectbox etait place sous le bouton et disparaissait
    # au clic suivant (la periode choisie n'etait jamais chargee).
    if st.button(t("charger_pg"), key="btn_pg_comptes_nationaux"):
        st.session_state["comptes_nationaux_pg_ouvert"] = True
    if st.session_state.get("comptes_nationaux_pg_ouvert"):
        try:
            from modules.database import charger_donnees_mensuelles
            import pandas as pd
            rows = charger_donnees_mensuelles("comptes_nationaux")
            if rows:
                choix = st.selectbox(t("periode"), [r["periode"] for r in rows], key="sel_comptes_nationaux")
                if choix and st.session_state.get("comptes_nationaux_pg_charge") != choix:
                    st.session_state["comptes_nationaux_pg_charge"] = choix
                    row   = next(r for r in rows if r["periode"] == choix)
                    dfs2  = {k: pd.DataFrame(v) for k, v in row["donnees_json"].items()}
                    st.session_state["comptes_nationaux_dfs"]        = dfs2
                    st.session_state["comptes_nationaux_dfs_export"] = dfs2
                    st.session_state["comptes_nationaux_periode"]    = choix
                    _info_v(f"{choix} chargé")
            else:
                st.info(t("aucune_donnee"))
        except Exception as _e:
            st.error(str(_e))

# ONGLET 2
with ong2:
    _L      = st.session_state.get("langue_globale", "Francais")
    periode = st.session_state.get("comptes_nationaux_periode", "")
    dfs     = st.session_state.get("comptes_nationaux_dfs", {})

    if not periode:
        st.warning(t("sel_periode"))
    elif not dfs:
        st.warning(t("sel_fichier"))
    else:
        nb_s = "sheet(s)" if _L == "English" else "feuille(s)"
        _info_v(f"<strong>{periode}</strong> -- {len(dfs)} {nb_s}")
        try:
            from modules.persistance import rag_comptes_nationaux
            _nb = rag_comptes_nationaux.nb_chunks
            if _nb > 0:
                _info_v(f"{t('base_chunks')} : <strong>{_nb} chunks</strong> (mxbai-embed-large)")
            else:
                st.warning(t("base_vide"))
        except Exception:
            pass

        _btn = ("Generate " if _L == "English" else "Générer ") + _titre
        if st.button(_btn, type="primary", width="stretch", key="btn_gen_comptes_nationaux"):
            from modules.persistance import rag_comptes_nationaux
            from modules.extraction import dataframe_vers_texte
            _donnees = ""
            _tabs    = []
            for _n, _df in dfs.items():
                if not _df.empty:
                    _donnees += dataframe_vers_texte(_df, _n) + "\n\n"
                    _tabs.append(_df)
            _ctx = rag_comptes_nationaux.obtenir_contexte("PIB comptes nationaux " + periode, top_k=5)
            # AMELIORATION : generation via generation_async (fichier JSON,
            # identifiant unique par generation, erreurs remontees).
            from modules.generation_async import lancer_generation
            _job, _proc = lancer_generation("comptes_nationaux", periode, _donnees, _ctx, langue=_L)
            st.session_state["comptes_nationaux_job"]  = _job
            st.session_state["comptes_nationaux_gen_erreur"] = None
            st.session_state["comptes_nationaux_proc"] = _proc
            st.session_state["comptes_nationaux_tableaux"] = _tabs
            st.session_state["comptes_nationaux_dfs_export"] = dfs
            _info_v(t("generation_lancee") + " -- llama3:8b")

        # AMELIORATION : suivi automatique toutes les 3 s (plus besoin de
        # cliquer sur "Verifier"), avec temps ecoule affiche.
        def _suivi_comptes_nationaux():
            from modules.generation_async import etat_generation
            _etat, _contenu, _duree = etat_generation(
                st.session_state.get("comptes_nationaux_job"), st.session_state.get("comptes_nationaux_proc"))
            if _etat == "en_cours":
                st.info((f"Generation in progress... {_duree} s" if _L == "English"
                         else f"Génération en cours... {_duree} s (llama3:8b)"))
            elif _etat == "pret":
                st.session_state["comptes_nationaux_texte"] = _contenu
                st.session_state.pop("edit_comptes_nationaux", None)   # rafraichit la zone de texte
                st.session_state["comptes_nationaux_job"] = None
                st.rerun()
            elif _etat == "erreur":
                st.session_state["comptes_nationaux_job"] = None
                st.session_state["comptes_nationaux_gen_erreur"] = _contenu
                st.rerun()

        if st.session_state.get("comptes_nationaux_job"):
            if hasattr(st, "fragment"):
                st.fragment(run_every=3)(_suivi_comptes_nationaux)()
            else:
                _suivi_comptes_nationaux()
                st.button(t("verifier"), width="stretch", key="verif_comptes_nationaux")
        if st.session_state.get("comptes_nationaux_gen_erreur"):
            st.error(st.session_state["comptes_nationaux_gen_erreur"])

    # CORRECTION v7 : tableau importe en pleine largeur, aligne avec le
    # texte genere (label_visibility=collapsed corrige le desalignement
    # de "Texte (modifiable)"), et en-tetes de colonnes editables.
    if st.session_state.get("comptes_nationaux_texte"):
        _lbl_comp = "Comparaison : données importées / texte généré" if _L == "Francais" else "Comparison: imported data / generated text"
        st.markdown(f'<span class="sec-label">{_lbl_comp}</span>', unsafe_allow_html=True)

        _lbl_tab = "Tableaux importés" if _L == "Francais" else "Imported table"
        st.markdown(f"**{_lbl_tab}**")
        if dfs:
            _noms_feuilles = list(dfs.keys())
            _onglets_feuilles = st.tabs(_noms_feuilles) if len(_noms_feuilles) > 1 else [st.container()]
            for _onglet_f, _nf in zip(_onglets_feuilles, _noms_feuilles):
                with _onglet_f:
                    _df_courant = dfs[_nf]

                    # Correction des en-tetes de colonnes
                    _lbl_entetes = "Corriger les en-têtes" if _L == "Francais" else "Fix column headers"
                    with st.expander(_lbl_entetes):
                        _nouv_noms = {}
                        _cols_edit = st.columns(min(len(_df_courant.columns), 4) or 1)
                        for _i, _col in enumerate(_df_courant.columns):
                            with _cols_edit[_i % len(_cols_edit)]:
                                _nouv_noms[_col] = st.text_input(
                                    f"Colonne {_i+1}", value=str(_col),
                                    key=f"entete_comptes_nationaux_{_nf}_{_i}")
                        if st.button(
                            "Appliquer les en-têtes" if _L == "Francais" else "Apply headers",
                            key=f"btn_entetes_comptes_nationaux_{_nf}"):
                            _df_renomme = _df_courant.rename(columns=_nouv_noms)
                            st.session_state["comptes_nationaux_dfs"][_nf] = _df_renomme
                            st.rerun()

                    # Edition des valeurs du tableau
                    _df_modifie = st.data_editor(
                        _df_courant, width="stretch", height=380,
                        num_rows="dynamic", key=f"editeur_comptes_nationaux_{_nf}")
                    if not _df_modifie.equals(_df_courant):
                        st.session_state["comptes_nationaux_dfs"][_nf] = _df_modifie
        else:
            st.info("Aucune donnée importée." if _L == "Francais" else "No imported data.")

        _lbl_edit = "Texte (modifiable)" if _L == "Francais" else "Text (editable)"
        # CORRECTION v8 : st.container(border=True) encadre reellement
        # les widgets qu'il contient, contrairement au precedent
        # <div>...</div> ecrit en deux st.markdown() separes, qui ne
        # "enveloppait" pas le text_area (ils sont rendus comme deux
        # elements independants dans le DOM, pas un seul bloc).
        with st.container(border=True):
            st.markdown(f"**{_lbl_edit}**")
            _te = st.text_area(_lbl_edit, value=st.session_state["comptes_nationaux_texte"],
                               height=300, key="edit_comptes_nationaux", label_visibility="collapsed")
            if st.button(t("valider"), type="primary", key="val_comptes_nationaux"):
                st.session_state["comptes_nationaux_texte"] = _te
                st.success(t("valide_ok"))


# ONGLET 3
with ong3:
    _L        = st.session_state.get("langue_globale", "Francais")
    texte     = st.session_state.get("comptes_nationaux_texte", "")
    periode   = st.session_state.get("comptes_nationaux_periode", "")
    tableaux  = st.session_state.get("comptes_nationaux_tableaux", [])
    _titre_doc = "Quarterly National Accounts" if _L == "English" else "Comptes Nationaux Trimestriels"

    if not texte:
        st.markdown('<div style="background:#0D1F0D;border:1px solid #2E7D32;border-radius:8px;'
                    'padding:1rem 1.5rem;color:#A5D6A7;text-align:center">'
                    + ('Generate the publication in tab 2.' if _L=='English'
                       else "Générez la publication dans l'onglet 2.")
                    + '</div>', unsafe_allow_html=True)
    else:
        _info_v(f"<strong>Publication prête</strong> : {_titre_doc} -- {periode}")
        with st.expander("Preview" if _L == "English" else "Aperçu"):
            st.markdown(texte)

        _c1, _c2, _c3 = st.columns(3)
        _ds   = datetime.now().strftime("%Y%m%d")
        _psaf = periode.replace(" ", "_")

        # CORRECTION v9 : selecteur du type de graphique
        from modules.graphiques import TYPES_GRAPHIQUES
        _lbl_type_graph = "Type de graphique" if _L == "Francais" else "Chart type"
        _choix_graph = st.selectbox(
            _lbl_type_graph, list(TYPES_GRAPHIQUES.keys()),
            format_func=lambda k: TYPES_GRAPHIQUES[k][0], key="type_graph_comptes_nationaux")

        with _c1:
            if st.button("Export Word" if _L=="English" else "Exporter Word",
                         type="primary", width="stretch", key="word_comptes_nationaux"):
                from modules.export_utils import exporter_rapport_word
                # CORRECTION : utiliser comptes_nationaux_dfs_export
                _dfs_export = st.session_state.get(
                    "comptes_nationaux_dfs_export",
                    st.session_state.get("comptes_nationaux_dfs", {})
                )
                buf = exporter_rapport_word(
                    _titre_doc, periode, texte, tableaux,
                    "comptes_nationaux",
                    donnees_excel=_dfs_export, type_graphique=_choix_graph
                )
                if buf:
                    st.download_button("Télécharger Word", data=buf,
                        file_name=f"comptes_nationaux_{_psaf}_{_ds}.docx",
                        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                        width="stretch")
                    try:
                        from modules.database import enregistrer_publication
                        enregistrer_publication("comptes_nationaux", periode,
                            f"comptes_nationaux_{_psaf}_{_ds}.docx", texte[:300])
                    except Exception: pass
                else: st.error(t("erreur_word"))
        with _c2:
            if st.button("Export PDF" if _L=="English" else "Exporter PDF",
                         width="stretch", key="pdf_comptes_nationaux"):
                from modules.export_utils import exporter_rapport_pdf
                with st.spinner("PDF..."):
                    buf = exporter_rapport_pdf(_titre_doc, periode, texte, tableaux)
                if buf:
                    st.download_button("Télécharger PDF", data=buf,
                        file_name=f"comptes_nationaux_{_psaf}_{_ds}.pdf",
                        mime="application/pdf", width="stretch")
                else: st.error(t("erreur_pdf"))
        with _c3:
            st.download_button("Export TXT" if _L=="English" else "Exporter TXT",
                data=texte, file_name=f"comptes_nationaux_{_psaf}.txt",
                mime="text/plain", width="stretch", key="txt_comptes_nationaux")
