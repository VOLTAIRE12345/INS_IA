"""pages/ui_evaluation.py -- Evaluation RAG -- INS_IA v6
Palette INS v4 : vert fonce #1B5E20, jaune #F9A825, rouge #C62828
Modeles : mxbai-embed-large + llama3:8b
CORRECTIONS v5 :
  - Suppression du score composite (demande examinateur)
  - Affichage des 9 metriques individuelles sans agregation
  - Message d erreur explicite si Ollama non disponible (cosinus nul)
  - Verification disponibilite Ollama avant lancement evaluation
  - Synthese globale basee sur metriques individuelles uniquement
CORRECTIONS v6 :
  - Modules Annuaire et ICA retires (deja supprimes du reste du prototype)
  - Orthographe francaise complete retablie (accents, apostrophes)
"""
import streamlit as st
import os, sys, json
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from modules.translations import t

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_L = st.session_state.get("langue_globale", "Francais")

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
.alerte-cosinus{background:#3E1B0D;border:1px solid #F9A825;border-radius:8px;
    padding:.6rem 1rem;color:#FFCC80;margin:.4rem 0;font-size:.85rem}"""

_titre = "RAG System Evaluation" if _L == "English" else "Évaluation du Système RAG"
_desc  = ("ROUGE, MRR, NDCG metrics and hallucination rate."
          if _L == "English"
          else "Métriques ROUGE, MRR, NDCG et taux d'hallucination.")

st.markdown(
    f"<style>{_CSS}</style>"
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


def _info_v(msg):
    st.markdown(
        '<div style="background:#0D2B0D;border:1px solid #2E7D32;border-radius:8px;'
        'padding:.6rem 1rem;color:#A5D6A7;margin:.4rem 0">' + msg + '</div>',
        unsafe_allow_html=True)


def _info_r(msg):
    st.markdown(
        '<div style="background:#3E0D0D;border:1px solid #C62828;border-radius:8px;'
        'padding:.6rem 1rem;color:#EF9A9A;margin:.4rem 0">' + msg + '</div>',
        unsafe_allow_html=True)


def _info_g(msg):
    st.markdown(
        '<div style="background:#3E2A00;border:1px solid #F9A825;border-radius:8px;'
        'padding:.6rem 1rem;color:#FFF9C4;margin:.4rem 0">' + msg + '</div>',
        unsafe_allow_html=True)


def _sec(label):
    st.markdown(f'<span class="sec-label">{label}</span>', unsafe_allow_html=True)


# CORRECTION v5 : verification disponibilite Ollama avant evaluation
def _verifier_ollama() -> bool:
    """
    Vérifie qu'Ollama est disponible sur localhost:11434.
    Retourne True si disponible, False sinon.
    Affiche un message d'erreur explicite si Ollama est absent
    pour éviter les similarités cosinus silencieusement nulles.
    """
    import requests
    try:
        r = requests.get("http://localhost:11434/api/tags", timeout=5)
        return r.status_code == 200
    except Exception:
        return False


try:
    from modules.evaluateur_rag import EvaluateurRAG
    evaluateur = EvaluateurRAG()
except ImportError:
    _info_r("evaluateur_rag.py non trouvé dans modules/" if _L=="Francais"
            else "evaluateur_rag.py not found in modules/")
    st.stop()


MODULE_MAP = {
    "Conjoncture":        ("conjoncture_texte",        "conjoncture"),
    "Economic Brief":     ("conjoncture_texte",        "conjoncture"),
    "Prix IPC":           ("prix_texte",               "prix"),
    "Consumer Prices":    ("prix_texte",               "prix"),
    "IPPI":               ("ippi_texte",               "ippi"),
    "IPI":                ("ipi_texte",                "ipi"),
    "Commerce Extérieur": ("commerce_texte",           "commerce"),
    "Foreign Trade":      ("commerce_texte",           "commerce"),
    "Comptes Nationaux":  ("comptes_nationaux_texte",  "comptes_nationaux"),
    "National Accounts":  ("comptes_nationaux_texte",  "comptes_nationaux"),
}
PERIODE_MAP = {
    "Conjoncture":        "conjoncture_periode",
    "Economic Brief":     "conjoncture_periode",
    "Prix IPC":           "prix_periode",
    "Consumer Prices":    "prix_periode",
    "IPPI":               "ippi_periode",
    "IPI":                "ipi_periode",
    "Commerce Extérieur": "commerce_periode",
    "Foreign Trade":      "commerce_periode",
    "Comptes Nationaux":  "comptes_nationaux_periode",
    "National Accounts":  "comptes_nationaux_periode",
}
MODULES_FR = ["Conjoncture","Prix IPC","IPPI","IPI","Commerce Extérieur","Comptes Nationaux"]
MODULES_EN = ["Economic Brief","Consumer Prices","IPPI","IPI","Foreign Trade","National Accounts"]
MODULES    = MODULES_EN if _L == "English" else MODULES_FR


_sec("Module")
module = st.selectbox("Module", MODULES, key="eval_module", label_visibility="hidden")
key_data, type_doc = MODULE_MAP[module]

if "index_rag_eval" not in st.session_state:
    st.session_state["index_rag_eval"] = {}

_cl, _cs = st.columns([2, 3])
with _cl:
    _lbl_load = "Load RAG index" if _L == "English" else "Charger l'index RAG"
    if st.button(_lbl_load, key=f"load_{type_doc}"):
        with st.spinner("Chargement..." if _L == "Francais" else "Loading..."):
            try:
                from modules.persistance import obtenir_rag
                rag = obtenir_rag(type_doc)
                rag.recharger()
                st.session_state["index_rag_eval"][type_doc] = rag
                _info_v(f"{rag.nb_chunks} chunks chargés (mxbai-embed-large)")
            except Exception as _e:
                st.error(str(_e))
with _cs:
    rag = st.session_state["index_rag_eval"].get(type_doc)
    if rag:
        _info_v(f"<strong>{rag.nb_chunks} chunks</strong> : mxbai-embed-large")
    else:
        st.markdown(
            '<div style="background:#0D1F0D;border:1px solid #2E7D32;border-radius:8px;'
            'padding:.5rem 1rem;color:#6A9F6A">'
            + ("Load index first." if _L=="English" else "Chargez d'abord l'index.")
            + '</div>', unsafe_allow_html=True)

st.markdown("---")

rag = st.session_state["index_rag_eval"].get(type_doc)
if not rag:
    st.markdown(
        '<div style="background:#0D1F0D;border:1px solid #2E7D32;border-radius:8px;'
        'padding:1rem 1.5rem;color:#A5D6A7;text-align:center">'
        + ("Load the RAG index above." if _L=="English" else "Chargez l'index RAG ci-dessus.")
        + '</div>', unsafe_allow_html=True)
    st.stop()

if rag.nb_chunks == 0:
    st.markdown(
        '<div style="background:#3E2A00;border:1px solid #F9A825;border-radius:8px;'
        'padding:.6rem 1rem;color:#FFF9C4;margin-bottom:.5rem">'
        '<strong>Configuration A : Base vide (0 chunks)</strong> : '
        "évaluation sans contexte RAG. Les métriques de récupération seront nulles. "
        'Seuls ROUGE, cosinus et hallucination sont interprétables.'
        '</div>', unsafe_allow_html=True)

donnee = st.session_state.get(key_data, "")
if not donnee:
    st.markdown(
        f'<div style="background:#0D1F0D;border:1px solid #2E7D32;border-radius:8px;'
        f'padding:1rem 1.5rem;color:#A5D6A7;text-align:center">'
        + (f"No content for {module}." if _L=="English" else f"Aucun contenu pour {module}.")
        + '</div>', unsafe_allow_html=True)
    st.stop()

# CORRECTION v6 : branche Annuaire retiree (module supprime du prototype)
cas = []
texte   = donnee if isinstance(donnee, str) else ""
periode = st.session_state.get(PERIODE_MAP.get(module, ""), "")
if texte:
    cas.append({"requete": periode or module, "texte_genere": texte})

st.markdown(
    f'<div style="background:#132213;border:1px solid #2E7D32;border-radius:8px;'
    f'padding:.6rem 1rem;margin-bottom:1rem">'
    f'<span style="color:#F5F5F5;font-weight:600">{module}</span>'
    f'<span style="color:#A5D6A7"> : {len(cas)} '
    + ("case(s)" if _L=="English" else "cas") + '</span></div>',
    unsafe_allow_html=True)

if not cas:
    st.warning("No text available." if _L=="English" else "Aucun texte disponible.")
    st.stop()

with st.expander("Paramètres" if _L=="Francais" else "Parameters"):
    top_k_val = st.slider("top_k (chunks récupérés)", 1, 10, 5)
    st.markdown(
        '<div style="background:#0D1F0D;border:1px solid #2E7D32;border-radius:6px;'
        'padding:.4rem .8rem;color:#6A9F6A;font-size:.82rem">'
        "Moteur RAG : mxbai-embed-large (embeddings sémantiques 100%)"
        '</div>', unsafe_allow_html=True)

_lbl_run = "Run Evaluation" if _L=="English" else "Lancer l'évaluation"
if st.button(_lbl_run, type="primary", width="stretch"):
    # CORRECTION v5 : verification Ollama avant lancement
    if not _verifier_ollama():
        _info_r(
            "Ollama non disponible sur localhost:11434. "
            "La similarité cosinus sera nulle pour toutes les sections. "
            "Lancez Ollama avec la commande : ollama serve"
            if _L == "Francais" else
            "Ollama not available on localhost:11434. "
            "Cosine similarity will be zero for all sections. "
            "Start Ollama with: ollama serve"
        )
        st.markdown(
            '<div class="alerte-cosinus">'
            "Commande à exécuter dans un terminal : <code>ollama serve</code><br>"
            "Puis vérifiez que mxbai-embed-large est disponible : <code>ollama list</code>"
            '</div>',
            unsafe_allow_html=True
        )
        st.stop()

    class IndexAdaptateur:
        def __init__(self, rag_obj):
            self._rag    = rag_obj
            self._rag._charger_si_besoin()
            self.chunks  = self._rag._chunks
            self.sources = self._rag._sources
            self.idf     = {}
        def rechercher(self, q, top_k=5):
            return self._rag.rechercher(q, top_k)

    rapports = {}
    barre    = st.progress(0)
    cosinus_nuls = 0  # compteur pour détecter les similarités nulles
    for idx, cas_i in enumerate(cas):
        _req = cas_i["requete"]
        if len(_req.split()) <= 1:
            _req = f"{module} {_req}"
        ia  = IndexAdaptateur(rag)
        res = ia.rechercher(_req, top_k=top_k_val)
        ev  = evaluateur.evaluer(requete=_req, resultats=res,
                                  texte_genere=cas_i["texte_genere"], index=ia)
        # CORRECTION v5 : detection cosinus nuls anormaux
        cos_val = ev["generation"]["similarite_cosinus"]
        if cos_val == 0.0:
            cosinus_nuls += 1
        rapports[cas_i["requete"]] = {"nom": cas_i["requete"], "eval": ev}
        barre.progress((idx + 1) / len(cas))

    # CORRECTION v5 : alerte si toutes les similarites cosinus sont nulles
    if cosinus_nuls == len(cas) and len(cas) > 0:
        st.markdown(
            '<div class="alerte-cosinus">'
            "Attention : la similarité cosinus est nulle pour toutes les sections. "
            "Cela indique qu'Ollama était disponible mais que mxbai-embed-large "
            "n'a pas pu calculer les embeddings. Vérifiez que le modèle est bien "
            'chargé avec la commande : <code>ollama list</code>'
            '</div>',
            unsafe_allow_html=True
        )
    elif cosinus_nuls > 0:
        st.markdown(
            f'<div class="alerte-cosinus">'
            f'Attention : {cosinus_nuls} section(s) ont une similarité cosinus nulle. '
            f"Vérifiez la disponibilité de mxbai-embed-large via Ollama."
            f'</div>',
            unsafe_allow_html=True
        )
    st.session_state["rapports_eval_ins"] = rapports
    _info_v(f"Évaluation complète : {len(rapports)} cas traités avec mxbai-embed-large + llama3:8b")

rapports = st.session_state.get("rapports_eval_ins", {})
if not rapports:
    st.stop()

st.markdown("---")
# CORRECTION v5 : synthese basee sur metriques individuelles
# Le score composite est supprimé conformément à la demande de l'examinateur.
# La synthèse présente les moyennes de chaque métrique individuellement.
_sec("Synthèse globale (9 métriques individuelles)" if _L=="Francais" else "Global summary (9 individual metrics)")

def _moy_metrique(cle_path: list) -> float:
    """Calcule la moyenne d'une métrique sur tous les rapports."""
    vals = []
    for r in rapports.values():
        v = r["eval"]
        for k in cle_path:
            v = v[k]
        vals.append(float(v))
    return round(sum(vals) / len(vals), 4) if vals else 0.0

k_ref = list(rapports.values())[0]["eval"]["nb_chunks_recuperes"]

# Dimension 1 : Récupération
st.markdown(
    '<div style="background:#0D2B0D;border:1px solid #2E7D32;border-radius:8px;'
    'padding:.5rem 1rem;color:#A5D6A7;font-weight:700;margin:.5rem 0">'
    'Dimension 1 : Récupération documentaire'
    '</div>', unsafe_allow_html=True)
_c1, _c2, _c3, _c4 = st.columns(4)
_metriques_rec = [
    (_c1, f"Precision@{k_ref}", ["recuperation", f"precision_at_{k_ref}"], "#A5D6A7", "#0D2B0D"),
    (_c2, f"Rappel@{k_ref}",    ["recuperation", f"rappel_at_{k_ref}"],    "#A5D6A7", "#0D2B0D"),
    (_c3, "MRR",                 ["recuperation", "mrr"],                   "#A5D6A7", "#0D2B0D"),
    (_c4, f"NDCG@{k_ref}",      ["recuperation", f"ndcg_at_{k_ref}"],      "#A5D6A7", "#0D2B0D"),
]
for _col, _lbl, _path, _clr, _bg in _metriques_rec:
    _val = _moy_metrique(_path)
    with _col:
        st.markdown(
            f'<div style="background:{_bg};border:1px solid {_clr};border-radius:10px;'
            f'padding:.8rem 1rem;text-align:center">'
            f'<div style="color:{_clr};font-size:1.5rem;font-weight:700">{_val:.4f}</div>'
            f'<div style="color:{_clr};font-size:.72rem;text-transform:uppercase;'
            f'letter-spacing:.05em;margin-top:4px">{_lbl}</div></div>',
            unsafe_allow_html=True)

# Dimension 2 : Génération
st.markdown(
    '<div style="background:#0D1B3E;border:1px solid #1565C0;border-radius:8px;'
    'padding:.5rem 1rem;color:#90CAF9;font-weight:700;margin:.5rem 0">'
    'Dimension 2 : Génération textuelle'
    '</div>', unsafe_allow_html=True)
_c5, _c6, _c7, _c8, _c9 = st.columns(5)
# Détection cosinus nuls pour afficher alerte dans la synthèse
_cos_moy = _moy_metrique(["generation", "similarite_cosinus"])
_cos_clr = "#FFCC80" if _cos_moy == 0.0 else "#90CAF9"
_cos_bg  = "#3E1B0D" if _cos_moy == 0.0 else "#0D1B3E"
_metriques_gen = [
    (_c5, "ROUGE-1 F1",  ["generation", "rouge_1", "f1"],         "#90CAF9", "#0D1B3E"),
    (_c6, "ROUGE-2 F1",  ["generation", "rouge_2", "f1"],         "#90CAF9", "#0D1B3E"),
    (_c7, "ROUGE-L F1",  ["generation", "rouge_l", "f1"],         "#90CAF9", "#0D1B3E"),
    (_c8, "Cosinus",     ["generation", "similarite_cosinus"],    _cos_clr,  _cos_bg),
    (_c9, "Hallucination",["qualite",   "taux_hallucination"],    "#EF9A9A", "#3E0D0D"),
]
for _col, _lbl, _path, _clr, _bg in _metriques_gen:
    _val = _moy_metrique(_path)
    with _col:
        st.markdown(
            f'<div style="background:{_bg};border:1px solid {_clr};border-radius:10px;'
            f'padding:.8rem 1rem;text-align:center">'
            f'<div style="color:{_clr};font-size:1.5rem;font-weight:700">{_val:.4f}</div>'
            f'<div style="color:{_clr};font-size:.72rem;text-transform:uppercase;'
            f'letter-spacing:.05em;margin-top:4px">{_lbl}</div></div>',
            unsafe_allow_html=True)

# Alerte si cosinus nul en synthese
if _cos_moy == 0.0:
    st.markdown(
        '<div class="alerte-cosinus">'
        "La similarité cosinus moyenne est nulle. "
        "Vérifiez qu'Ollama est lancé (<code>ollama serve</code>) "
        "et que mxbai-embed-large est disponible (<code>ollama list</code>)."
        '</div>',
        unsafe_allow_html=True
    )

# Couverture seule
_couv_moy = _moy_metrique(["qualite", "couverture_requete"])
st.markdown(
    f'<div style="background:#132213;border:1px solid #2E7D32;border-radius:8px;'
    f'padding:.5rem 1rem;color:#A5D6A7;margin:.5rem 0">'
    f'Couverture moyenne : <strong>{_couv_moy:.1%}</strong>'
    f'</div>', unsafe_allow_html=True)

# Détail par section
_sec("Détail par section" if _L=="Francais" else "Detail per section")
for nom, rapport in rapports.items():
    ev  = rapport["eval"]
    qlt = ev["qualite"]
    gen = ev["generation"]
    rec = ev["recuperation"]
    k   = ev["nb_chunks_recuperes"]
    # Niveau base sur hallucination uniquement (sans score composite)
    _hall = qlt["taux_hallucination"]
    if   _hall < 0.10: _niveau_lbl = "Excellent (hallucination < 10%)"
    elif _hall < 0.30: _niveau_lbl = "Bon (hallucination 10-30%)"
    elif _hall < 0.50: _niveau_lbl = "Moyen (hallucination 30-50%)"
    else:              _niveau_lbl = "Insuffisant (hallucination > 50%)"
    _cos_section = gen["similarite_cosinus"]
    _cos_alerte  = " [Vérifier Ollama]" if _cos_section == 0.0 else ""
    with st.expander(f"{nom[:50]}  |  Hallucination : {_hall:.1%}  |  {_niveau_lbl}"):
        _d1, _d2 = st.columns(2)
        with _d1:
            st.markdown(
                f'<div class="detail-card">'
                f'<h4>{"Retrieval (RAG)" if _L=="English" else "Récupération (RAG)"}</h4>'
                f'<div class="metrique-row"><span>Precision@{k}</span>'
                f'<span class="metrique-val">{rec.get(f"precision_at_{k}",0):.4f}</span></div>'
                f'<div class="metrique-row"><span>Recall@{k}</span>'
                f'<span class="metrique-val">{rec.get(f"rappel_at_{k}",0):.4f}</span></div>'
                f'<div class="metrique-row"><span>MRR</span>'
                f'<span class="metrique-val">{rec.get("mrr",0):.4f}</span></div>'
                f'<div class="metrique-row"><span>NDCG@{k}</span>'
                f'<span class="metrique-val">{rec.get(f"ndcg_at_{k}",0):.4f}</span></div>'
                f'</div>', unsafe_allow_html=True)
        with _d2:
            _hall_clr = "#EF9A9A" if _hall > 0.5 else "#A5D6A7"
            _cos_clr_s = "#FFCC80" if _cos_section == 0.0 else "#A5D6A7"
            st.markdown(
                f'<div class="detail-card">'
                f'<h4>Génération (llama3:8b)</h4>'
                f'<div class="metrique-row"><span>ROUGE-1 F1</span>'
                f'<span class="metrique-val">{gen["rouge_1"]["f1"]:.4f}</span></div>'
                f'<div class="metrique-row"><span>ROUGE-2 F1</span>'
                f'<span class="metrique-val">{gen["rouge_2"]["f1"]:.4f}</span></div>'
                f'<div class="metrique-row"><span>ROUGE-L F1</span>'
                f'<span class="metrique-val">{gen["rouge_l"]["f1"]:.4f}</span></div>'
                f'<div class="metrique-row"><span>Cosinus{_cos_alerte}</span>'
                f'<span class="metrique-val" style="color:{_cos_clr_s}">{_cos_section:.4f}</span></div>'
                f'<div class="metrique-row"><span>Hallucination</span>'
                f'<span class="metrique-val" style="color:{_hall_clr}">{_hall:.4f}</span></div>'
                f'<div class="metrique-row"><span>Couverture</span>'
                f'<span class="metrique-val">{qlt["couverture_requete"]:.4f}</span></div>'
                f'</div>', unsafe_allow_html=True)

st.markdown("---")
import pandas as pd
_dl1, _dl2 = st.columns(2)
with _dl1:
    st.download_button(
        "Exporter JSON" if _L=="Francais" else "Export JSON",
        data=json.dumps({k: r["eval"] for k, r in rapports.items()},
                        ensure_ascii=False, indent=2),
        file_name=f"eval_rag_{type_doc}.json", mime="application/json",
        width="stretch")
with _dl2:
    _rows = []
    for nom, rapport in rapports.items():
        ev  = rapport["eval"]
        qlt = ev["qualite"]
        gen = ev["generation"]
        rec = ev["recuperation"]
        k   = ev["nb_chunks_recuperes"]
        _rows.append({
            "Section":        nom,
            f"Precision@{k}": round(rec.get(f"precision_at_{k}", 0), 4),
            f"Rappel@{k}":    round(rec.get(f"rappel_at_{k}", 0), 4),
            "MRR":            round(rec.get("mrr", 0), 4),
            f"NDCG@{k}":      round(rec.get(f"ndcg_at_{k}", 0), 4),
            "ROUGE1_F1":      round(gen["rouge_1"]["f1"], 4),
            "ROUGE2_F1":      round(gen["rouge_2"]["f1"], 4),
            "ROUGEL_F1":      round(gen["rouge_l"]["f1"], 4),
            "Cosinus":        round(gen["similarite_cosinus"], 4),
            "Hallucination":  round(qlt["taux_hallucination"], 4),
            "Couverture":     round(qlt["couverture_requete"], 4),
        })
    st.download_button(
        "Exporter CSV" if _L=="Francais" else "Export CSV",
        data=pd.DataFrame(_rows).to_csv(index=False, sep=";"),
        file_name=f"eval_synthese_{type_doc}.csv", mime="text/csv",
        width="stretch")
