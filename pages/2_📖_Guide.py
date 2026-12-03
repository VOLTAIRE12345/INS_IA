"""pages/ui_guide.py -- Mode Operatoire INS_IA
Guide interactif etape par etape pour les nouveaux utilisateurs.
Palette INS : vert fonce #1B5E20, jaune #F9A825, bleu marine #0D2137
"""
import streamlit as st
import os, sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# ── CSS ────────────────────────────────────────────────────────────────────────
_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600;700&family=Source+Sans+3:wght@400;600&display=swap');

h1,h2,h3,h4{font-family:'Playfair Display',serif!important;color:#F5F5F5!important}
body,p,div,span,label{font-family:'Source Sans 3',sans-serif!important}

.page-header{
    background:linear-gradient(135deg,#0A1628 0%,#0D2B0D 100%);
    border-radius:14px;padding:1.6rem 2rem;
    border-left:5px solid #F9A825;margin-bottom:1.5rem;
    box-shadow:0 2px 16px rgba(0,0,0,.4)}
.page-header h2{color:#F5F5F5!important;margin:0!important;font-size:1.5rem!important}
.page-header p{color:#A5D6A7!important;margin:.35rem 0 0!important;font-size:.95rem!important}

.ins-badge{
    display:inline-block;background:#F9A825;color:#0D2B0D!important;
    font-weight:700;font-size:.68rem;padding:3px 12px;border-radius:20px;
    letter-spacing:.08em;text-transform:uppercase;margin-bottom:.5rem}

/* Carte d etape */
.etape-card{
    background:#0D1F0D;border:1px solid #2E7D32;
    border-radius:12px;padding:1.2rem 1.5rem;
    margin-bottom:1rem;position:relative;
    border-left:5px solid #1B5E20}
.etape-card.active{
    border-left-color:#F9A825;background:#1A1400;
    box-shadow:0 0 18px rgba(249,168,37,.15)}
.etape-card.done{
    border-left-color:#1B5E20;background:#0D2B0D;
    opacity:0.85}
.etape-numero{
    display:inline-flex;align-items:center;justify-content:center;
    width:32px;height:32px;border-radius:50%;
    background:#1B5E20;color:#FFFFFF;
    font-weight:700;font-size:.9rem;
    margin-right:10px;flex-shrink:0;vertical-align:middle}
.etape-numero.active{background:#F9A825;color:#0D2B0D}
.etape-numero.done{background:#2E7D32}
.etape-titre{
    font-weight:700;font-size:1rem;color:#F5F5F5;
    display:inline;vertical-align:middle}
.etape-titre.active{color:#FFF9C4}
.etape-desc{
    color:#A5D6A7;font-size:.88rem;
    margin-top:.6rem;line-height:1.6}
.etape-warning{
    background:#3E1B0D;border:1px solid #FF8F00;
    border-radius:8px;padding:.5rem .9rem;
    color:#FFCC80;font-size:.82rem;margin-top:.6rem}
.etape-tip{
    background:#0D2B0D;border:1px solid #2E7D32;
    border-radius:8px;padding:.5rem .9rem;
    color:#A5D6A7;font-size:.82rem;margin-top:.6rem}

/* Navigation etapes */
.stButton>button{
    background:linear-gradient(135deg,#1B5E20,#2E7D32)!important;
    color:#FFFFFF!important;border:none!important;
    border-radius:8px!important;font-weight:700!important;
    transition:all .2s!important}
.stButton>button:hover{
    background:linear-gradient(135deg,#2E7D32,#388E3C)!important;
    box-shadow:0 4px 12px rgba(27,94,32,.4)!important}

/* Barre de progression */
.prog-wrap{
    background:#0D2B0D;border-radius:10px;
    height:10px;margin:1rem 0;
    border:1px solid #2E7D32}
.prog-fill{
    background:linear-gradient(90deg,#1B5E20,#F9A825);
    height:100%;border-radius:10px;
    transition:width .4s ease}

/* Module card */
.module-card{
    background:#132213;border:1px solid #2E7D32;
    border-radius:10px;padding:.8rem 1rem;
    margin-bottom:.4rem;cursor:pointer}
.module-card:hover{border-color:#F9A825;background:#1A1A00}
.module-nom{color:#F5F5F5;font-weight:700;font-size:.9rem}
.module-desc{color:#A5D6A7;font-size:.78rem;margin-top:2px}

/* Checklist */
.check-item{
    display:flex;align-items:flex-start;gap:10px;
    padding:6px 0;border-bottom:.5px solid #132213;
    font-size:.88rem;color:#A5D6A7}
.check-item:last-child{border-bottom:none}
.check-icon{color:#4CAF50;font-weight:700;flex-shrink:0}
.check-icon.warn{color:#F9A825}
"""

st.markdown(f"<style>{_CSS}</style>", unsafe_allow_html=True)

# ── En-tete ────────────────────────────────────────────────────────────────────
st.markdown(
    '<div class="page-header">'
    '<span class="ins-badge">INS Cameroun</span>'
    '<h2>Mode Operatoire — Guide d utilisation</h2>'
    '<p>Suivez les etapes pour produire votre premiere publication statistique avec INS_IA.</p>'
    '</div>',
    unsafe_allow_html=True
)

# ── Session state ──────────────────────────────────────────────────────────────
if "guide_etape" not in st.session_state:
    st.session_state["guide_etape"] = 1
if "guide_module" not in st.session_state:
    st.session_state["guide_module"] = None

etape_courante = st.session_state["guide_etape"]
NB_ETAPES = 6

# ── Barre de progression ───────────────────────────────────────────────────────
pct = int((etape_courante - 1) / (NB_ETAPES - 1) * 100)
st.markdown(
    f'<div style="display:flex;align-items:center;gap:10px;margin-bottom:.3rem">'
    f'<span style="color:#A5D6A7;font-size:.82rem">Etape {etape_courante} sur {NB_ETAPES}</span>'
    f'<div class="prog-wrap" style="flex:1">'
    f'<div class="prog-fill" style="width:{pct}%"></div></div>'
    f'<span style="color:#F9A825;font-weight:700;font-size:.82rem">{pct}%</span>'
    f'</div>',
    unsafe_allow_html=True
)

st.markdown("---")

# ── Contenu des etapes ─────────────────────────────────────────────────────────

MODULES = {
    "IPPI"              : ("ui_ippi",             "Indice des Prix a la Production Industrielle",  "Trimestrielle"),
    "IPI"               : ("ui_ipi",              "Indice de la Production Industrielle",           "Trimestrielle"),
    "ICA"               : ("ui_ica",              "Indice du Chiffre d Affaires",                   "Trimestrielle"),
    "Comptes Nationaux" : ("ui_comptes_nationaux","Comptes Nationaux Trimestriels",                 "Trimestrielle"),
    "Conjoncture"       : ("ui_conjoncture",      "Note de Conjoncture Economique",                 "Trimestrielle"),
    "Commerce"          : ("ui_commerce",         "Note sur le Commerce Extérieur",                 "Annuelle"),
    "Prix IPC"          : ("ui_prix",             "Bulletin Mensuel des Prix a la Consommation",    "Mensuelle"),
    "Annuaire"          : ("ui_annuaire",         "Annuaire Statistique National",                  "Annuelle"),
}

def _carte(numero, titre, desc, statut="idle", warning=None, tip=None):
    cls_card = "etape-card" + (" active" if statut=="active" else " done" if statut=="done" else "")
    cls_num  = "etape-numero" + (" active" if statut=="active" else " done" if statut=="done" else "")
    cls_tit  = "etape-titre" + (" active" if statut=="active" else "")
    icone    = "✓" if statut=="done" else str(numero)
    bloc = (
        f'<div class="{cls_card}">'
        f'<span class="{cls_num}">{icone}</span>'
        f'<span class="{cls_tit}">{titre}</span>'
        f'<div class="etape-desc">{desc}</div>'
    )
    if warning:
        bloc += f'<div class="etape-warning">⚠️ {warning}</div>'
    if tip:
        bloc += f'<div class="etape-tip">💡 {tip}</div>'
    bloc += '</div>'
    st.markdown(bloc, unsafe_allow_html=True)


# ── ETAPE 1 : Préparation ──────────────────────────────────────────────────────
if etape_courante == 1:
    st.markdown("### Etape 1:Préparation de l'environnement")
    _carte(1,
        "Verifier que PostgreSQL est actif",
        "Avant de lancer INS_IA, PostgreSQL doit etre en cours d'execution. "
        "Ouvrez pgAdmin et vérifiez que le serveur affiche une connexion active. "
        "Sans PostgreSQL, la base de connaissances RAG n'est pas accessible et "
        "la génération se fera sans contexte documentaire.",
        statut="active",
        warning="Si pgAdmin affiche une erreur de connexion, lancez PostgreSQL depuis les Services Windows : "
                "Demarrer → Rechercher 'Services' → postgresql → Demarrer.",
        tip="Vérifiez aussi que le dossier INS_IA est bien à l'emplacement "
            "C:\\Users\\WALNER TECH\\Desktop\\INS_IA"
    )
    _carte(2,
        "Activer l'environnement conda",
        "Ouvrez le terminal Anaconda Prompt et tapez : conda activate annuaire_ia",
        tip="Si l'environnement n'existe pas encore : conda create -n annuaire_ia python=3.10"
    )
    _carte(3,
        "Verifier qu Ollama est lance",
        "Ollama doit etre actif pour que llama3:8b puisse générer du texte. "
        "Dans le terminal, tapez : ollama list — vous devez voir llama3:8b et mxbai-embed-large.",
        warning="Si llama3:8b n'apparait pas : ollama pull llama3:8b (telechargement ~4.7 Go)",
    )
    _carte(4,
        "Lancer Streamlit",
        "Dans le terminal, depuis le dossier INS_IA, tapez : streamlit run app.py — "
        "l application s'ouvre automatiquement dans votre navigateur à l'adresse http://localhost:8501",
    )

# ── ETAPE 2 : Choix du module ──────────────────────────────────────────────────
elif etape_courante == 2:
    st.markdown("### Etape 2:Choisir la publication a generer")
    st.markdown(
        '<p style="color:#A5D6A7;font-size:.9rem;margin-bottom:1rem">'
        'Sélectionnez le type de publication que vous souhaitez produire. '
        'Chaque module correspond à une publication officielle de l INS Cameroun.</p>',
        unsafe_allow_html=True
    )
    col1, col2 = st.columns(2)
    for i, (nom, (page, desc, freq)) in enumerate(MODULES.items()):
        col = col1 if i % 2 == 0 else col2
        with col:
            freq_color = "#FFCC80" if freq == "Mensuelle" else "#90CAF9" if freq == "Trimestrielle" else "#A5D6A7"
            selected = st.session_state["guide_module"] == nom
            bg = "#1A1A00" if selected else "#132213"
            bd = "#F9A825" if selected else "#2E7D32"
            st.markdown(
                f'<div class="module-card" style="background:{bg};border-color:{bd}">'
                f'<div class="module-nom">{nom}</div>'
                f'<div class="module-desc">{desc}</div>'
                f'<span style="display:inline-block;margin-top:4px;font-size:.72rem;'
                f'font-weight:700;color:{freq_color}">{freq}</span>'
                f'</div>',
                unsafe_allow_html=True
            )
            if st.button(f"Choisir {nom}", key=f"mod_{nom}", use_container_width=True):
                st.session_state["guide_module"] = nom

    if st.session_state["guide_module"]:
        nom_sel = st.session_state["guide_module"]
        st.markdown(
            f'<div style="background:#0D2B0D;border:1px solid #F9A825;border-radius:8px;'
            f'padding:.7rem 1rem;color:#FFF9C4;margin-top:.8rem">'
            f'<strong>Module selectionne :</strong> {nom_sel} — '
            f'{MODULES[nom_sel][1]}</div>',
            unsafe_allow_html=True
        )

# ── ETAPE 3 : Import des données ───────────────────────────────────────────────
elif etape_courante == 3:
    mod = st.session_state.get("guide_module", "votre module")
    st.markdown(f"### Etape 3:Importer les données Excel ({mod})")

    _carte(1,
        "Préparer votre fichier Excel",
        "Le fichier Excel doit contenir les données statistiques de la période à publier. "
        "Chaque feuille correspond à un tableau de données. "
        "La première ligne de chaque feuille doit etre l en-tete avec les noms de colonnes. "
        "Supprimez les lignes vides et les cellules fusionnées avant d'importer.",
        statut="active",
        tip="Format recommande : une feuille par tableau, colonnes nommées "
            "(ex: Indicateur | 2021 | 2022 | 2023 | Variation)"
    )
    _carte(2,
        "Aller dans l onglet 1: Import",
        "Dans le module sélectionné, cliquez sur l onglet '1. Import' ou 'Donnees'. "
        "Cliquez sur le bouton 'Importer' et selectionnez votre fichier Excel. "
        "Un aperçu des donnees s'affiche automatiquement pour vérification.",
        warning="Taille maximale : 200 Mo par fichier. Formats acceptés : .xlsx et .xls uniquement."
    )
    _carte(3,
        "Verifier l'aperçu",
        "Apres l import, un aperçu des 6 premières lignes s'affiche. "
        "Vérifiez que les colonnes sont bien détectées et que les valeurs sont correctes. "
        "Si l'aperçu est vide ou incorrect, vérifiez la structure de votre fichier Excel.",
        tip="Pour le module Annuaire, importez un fichier Excel par thème "
            "(ex: Population_NW_2024.xlsx, Sante_NW_2024.xlsx...)"
    )

# ── ETAPE 4 : Génération ───────────────────────────────────────────────────────
elif etape_courante == 4:
    mod = st.session_state.get("guide_module", "votre module")
    st.markdown(f"### Etape 4:Générer le texte analytique ({mod})")

    _carte(1,
        "Renseigner la période",
        "Dans l'onglet Génération, renseignez la période de la publication. "
        "Exemple : 'Troisième trimestre 2025' pour une note trimestrielle, "
        "'Octobre 2025' pour un bulletin mensuel, '2024' pour un annuaire.",
        statut="active"
    )
    _carte(2,
        "Cliquer sur Générer",
        "Cliquez sur le bouton 'Générer'. Le système récupère automatiquement "
        "le contexte documentaire dépuis la base de connaissances RAG, "
        "construit le prompt et envoie la requete a llama3:8b via Ollama.",
        warning="La génération dure en moyenne 12 minutes. Ne cliquez pas ailleurs "
                "pendant ce temps. Ne fermez pas le terminal Anaconda.",
        tip="Pour l'annuaire statistique, générez maximum 3 chapitres par session "
            "pour éviter les timeouts. Exportez le JSON après chaque session."
    )
    _carte(3,
        "Vérifier la génération",
        "Cliquez sur le bouton 'Vérifier' apres la génération. "
        "Si le message 'En cours' s affiche, la génération n'est pas terminée. "
        "Si un timeout s'affiche, cliquez a nouveau sur Générer — "
        "le second essai fonctionne généralement après libération de la memoire.",
    )

# ── ETAPE 5 : Validation et export ────────────────────────────────────────────
elif etape_courante == 5:
    mod = st.session_state.get("guide_module", "votre module")
    st.markdown(f"### Etape 5:Valider et exporter ({mod})")

    _carte(1,
        "Relire et corriger le texte généré",
        "Dans l onglet Generation, le texte produit s'affiche dans une zone d'édition. "
        "Relisez attentivement chaque section. Corrigez les chiffres si necessaire "
        "en les comparant avec votre fichier Excel source. "
        "Le systeme peut occasionnellement produire des formulations imprecises "
        "qui necessitent une correction manuelle.",
        statut="active",
        warning="Ne publiez jamais un texte généré sans validation humaine. "
                "La responsabilite de la publication officielle reste celle du statisticien."
    )
    _carte(2,
        "Valider les sections",
        "Pour chaque section ou chapitre, cliquez sur le bouton 'Valider' "
        "apres correction. La barre de progression indique le nombre de sections validées. "
        "Les sections non validées apparaissent en jaune, les validées en vert.",
        tip="Vous pouvez modifier le texte autant de fois que nécessaire "
            "avant de valider. Le bouton Réinitialiser annule la validation."
    )
    _carte(3,
        "Exporter la publication",
        "Dans l'onglet Export, trois formats sont disponibles. "
        "Word (.docx) : format principal avec en-tete INS, tableaux et graphiques automatiques. "
        "PDF : version mise en page avec en-tete institutionnel. "
        "JSON : sauvegarde intermediaire pour reprendre le travail ultérieurement.",
        tip="Exportez toujours en JSON après chaque session pour ne pas perdre "
            "le travail déjà effectué en cas de fermeture de l'application."
    )

# ── ETAPE 6 : Conseils avancés ─────────────────────────────────────────────────
elif etape_courante == 6:
    st.markdown("### Etape 6:Conseils pour une utilisation optimale")

    st.markdown(
        '<p style="color:#A5D6A7;font-size:.9rem;margin-bottom:1rem">'
        'Ces bonnes pratiques vous permettront dobtenir les meilleurs resultats '
        'avec le prototype INS_IA.</p>',
        unsafe_allow_html=True
    )

    conseils = [
        ("✓", "Fermez tous les programmes inutiles avant de lancer une génération (navigateur, Word, Excel) pour libérer la RAM."),
        ("✓", "Utilisez PostgreSQL actif en permanence pendant la génération : la base RAG améliore la qualité du texte de 28 points en moyenne."),
        ("✓", "Pour l'annuaire, générez par vagues de 3 chapitres maximum et exportez le JSON entre chaque vague."),
        ("✓", "Si un timeout survient au premier essai, attendez 2 minutes et reessayez : le second essai reussit dans la quasi-totalité des cas."),
        ("✓", "Vérifiez systématiquement les chiffres cites dans le texte genere en les comparant avec votre fichier Excel source."),
        ("⚠", "Ne jamais indexer dans la base RAG le PDF de la publication que vous etes en train de générer."),
        ("⚠", "Après une phase d'indexation, tapez 'ollama stop' dans le terminal avant de lancer la génération pour éviter les conflits mémoire."),
        ("✓", "Exportez toujours en JSON après chaque session comme sauvegarde intermediaire."),
    ]

    bloc = '<div style="background:#0D1F0D;border:1px solid #2E7D32;border-radius:10px;padding:1rem 1.2rem;">'
    for icone, texte in conseils:
        cls = "check-icon" if icone == "✓" else "check-icon warn"
        bloc += f'<div class="check-item"><span class="{cls}">{icone}</span><span>{texte}</span></div>'
    bloc += '</div>'
    st.markdown(bloc, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(
        '<div style="background:#132213;border:1px solid #F9A825;border-radius:10px;'
        'padding:1rem 1.5rem;text-align:center">'
        '<p style="color:#FFF9C4;font-weight:700;font-size:1rem;margin:0 0 .4rem">'
        'Vous etes pret a utiliser INS_IA !</p>'
        '<p style="color:#A5D6A7;font-size:.88rem;margin:0">'
        'Selectionnez un module dans la barre de navigation a gauche pour commencer.'
        '</p></div>',
        unsafe_allow_html=True
    )

# ── Navigation ─────────────────────────────────────────────────────────────────
st.markdown("---")
col_prec, col_mid, col_suiv = st.columns([1, 2, 1])

with col_prec:
    if etape_courante > 1:
        if st.button("← Précédent", use_container_width=True):
            st.session_state["guide_etape"] -= 1
            st.rerun()

with col_mid:
    # Miniature de toutes les etapes
    etapes_noms = [
        "Préparation",
        "Choisir module",
        "Importer données",
        "Générer",
        "Valider et exporter",
        "Conseils avancés"
    ]
    for i, nom in enumerate(etapes_noms, 1):
        statut = "done" if i < etape_courante else "active" if i == etape_courante else "idle"
        bg  = "#2E7D32" if statut == "done" else "#F9A825" if statut == "active" else "#132213"
        col = "#FFFFFF" if statut == "done" else "#0D2B0D" if statut == "active" else "#A5D6A7"
        brd = "#F9A825" if statut == "active" else "#2E7D32"
        st.markdown(
            f'<div style="display:flex;align-items:center;gap:8px;'
            f'padding:3px 0;font-size:.78rem">'
            f'<span style="display:inline-flex;align-items:center;justify-content:center;'
            f'width:20px;height:20px;border-radius:50%;background:{bg};'
            f'color:{col};font-size:.65rem;font-weight:700;flex-shrink:0">'
            f'{"✓" if statut=="done" else str(i)}</span>'
            f'<span style="color:{"#FFF9C4" if statut=="active" else "#A5D6A7"};'
            f'font-weight:{"700" if statut=="active" else "400"}">{nom}</span>'
            f'</div>',
            unsafe_allow_html=True
        )

with col_suiv:
    if etape_courante < NB_ETAPES:
        if st.button("Suivant →", use_container_width=True, type="primary"):
            st.session_state["guide_etape"] += 1
            st.rerun()
    else:
        if st.button("Recommencer", use_container_width=True):
            st.session_state["guide_etape"] = 1
            st.session_state["guide_module"] = None
            st.rerun()
