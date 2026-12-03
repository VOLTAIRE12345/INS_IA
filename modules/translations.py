"""
translations.py - Dictionnaire FR/EN pour INS_IA
CORRECTION : cles annuaire_* retirees (module annuaire supprime du prototype)
CORRECTION : orthographe Française complete retablie dans les libelles
affiches a l'ecran (accents, apostrophes) -- les cles du dictionnaire
restent en ASCII, ce sont des identifiants techniques, pas du texte
visible par l'utilisateur.
"""

TR = {
    # Interface generale
    "dashboard":         {"Français": "Tableau de bord - INS_IA",           "English": "Dashboard - INS_IA"},
    "app_desc":          {"Français": "Système de génération automatique des publications statistiques de l'Institut National de la Statistique du Cameroun. Confidentialité totale.",
                          "English":  "Automated statistical publication system of the National Institute of Statistics of Cameroon. Full confidentiality."},
    "modules_dispo":     {"Français": "Modules disponibles",                 "English": "Available modules"},
    "nav_info":          {"Français": "Utilisez la barre de navigation à gauche pour accéder aux modules.", "English": "Use the left navigation bar to access the modules."},
    "pub_annuelles":     {"Français": "Publications annuelles",              "English": "Annual publications"},
    "pub_trim":          {"Français": "Publications trimestrielles",         "English": "Quarterly publications"},
    "pub_mens":          {"Français": "Publications mensuelles",             "English": "Monthly publications"},
    "pub_recentes":      {"Français": "Publications récentes",               "English": "Recent publications"},
    "aucune_pub":        {"Français": "Aucune publication générée.",         "English": "No publications generated yet."},
    "pg_connecte":       {"Français": "PostgreSQL connecté",                 "English": "PostgreSQL connected"},
    "ollama_connecte":   {"Français": "Ollama connecté",                     "English": "Ollama connected"},
    "base_connaissances":{"Français": "Base de connaissances",               "English": "Knowledge base"},
    "chunks_base":       {"Français": "Chunks en base",                      "English": "Chunks in database"},
    "total_chunks":      {"Français": "Total chunks RAG",                    "English": "Total RAG chunks"},
    # Onglets
    "ong_donnees_m":     {"Français": "1. Données du mois",                  "English": "1. Monthly data"},
    "ong_donnees_t":     {"Français": "1. Données du trimestre",             "English": "1. Quarterly data"},
    "ong_donnees_a":     {"Français": "1. Données de l'année",               "English": "1. Annual data"},
    "ong_donnees_i":     {"Français": "1. Import des données",               "English": "1. Data import"},
    "ong_generation":    {"Français": "2. Génération",                       "English": "2. Generation"},
    "ong_export":        {"Français": "3. Export",                           "English": "3. Export"},
    # Labels communs
    "periode":           {"Français": "Période",                            "English": "Period"},
    "annee":             {"Français": "Année",                              "English": "Year"},
    "mois_label":        {"Français": "Mois",                                "English": "Month"},
    "trimestre":         {"Français": "Trimestre",                           "English": "Quarter"},
    "frequence":         {"Français": "Fréquence",                           "English": "Frequency"},
    "mensuelle":         {"Français": "Mensuelle",                           "English": "Monthly"},
    "trimestrielle":     {"Français": "Trimestrielle",                       "English": "Quarterly"},
    "charger_pg":        {"Français": "Charger depuis PostgreSQL",           "English": "Load from PostgreSQL"},
    "sauvegarde_pg":     {"Français": "Enregistré dans PostgreSQL.",         "English": "Saved to PostgreSQL."},
    "base_chunks":       {"Français": "Base de connaissances",               "English": "Knowledge base"},
    "base_vide":         {"Français": "Base vide. Indexez dans Administration.", "English": "Empty base. Index files in Administration."},
    "verifier":          {"Français": "Vérifier le résultat",                "English": "Check result"},
    "generation_lancee": {"Français": "Génération lancée ! Attendez 2 à 3 minutes puis cliquez sur Vérifier.", "English": "Generation started! Wait 2-3 minutes then click Check result."},
    "en_cours":          {"Français": "Génération en cours, patientez encore 1 minute.", "English": "Generation in progress - wait 1 more minute."},
    "valider":           {"Français": "Valider",                             "English": "Validate"},
    "valide_ok":         {"Français": "Validé !",                            "English": "Validated!"},
    "texte_edit":        {"Français": "Texte (modifiable)",                  "English": "Text (editable)"},
    "apercu":            {"Français": "Aperçu",                              "English": "Preview"},
    "exporter_word":     {"Français": "Exporter en Word",                    "English": "Export Word"},
    "exporter_pdf":      {"Français": "Exporter en PDF",                     "English": "Export PDF"},
    "exporter_txt":      {"Français": "Exporter en TXT",                     "English": "Export TXT"},
    "telecharger_word":  {"Français": "Télécharger le Word",                 "English": "Download Word"},
    "telecharger_pdf":   {"Français": "Télécharger le PDF",                  "English": "Download PDF"},
    "erreur_word":       {"Français": "Erreur lors de l'export Word.",       "English": "Word export error."},
    "erreur_pdf":        {"Français": "Erreur lors de l'export PDF.",        "English": "PDF export error."},
    "gen_pdf":           {"Français": "Génération du PDF en cours...",       "English": "Generating PDF..."},
    "sel_periode":       {"Français": "Sélectionnez la période dans l'onglet 1.", "English": "Select the period in tab 1."},
    "sel_fichier":       {"Français": "Chargez le fichier Excel dans l'onglet 1.", "English": "Load the Excel file in tab 1."},
    "aucune_gen":        {"Français": "Aucune génération en cours. Cliquez d'abord sur Générer.", "English": "No generation in progress. Click Generate first."},
    "gen_pdf_spin":      {"Français": "Génération du PDF en cours...",       "English": "Generating PDF..."},
    "aucune_donnee":     {"Français": "Aucune donnée en base.",              "English": "No data in database."},
    # Conjoncture
    "conj_titre":        {"Français": "Notes de Conjoncture",                "English": "Economic Situation Briefs"},
    "conj_desc":         {"Français": "Publication mensuelle et trimestrielle automatisée.", "English": "Automated monthly/quarterly publication."},
    "conj_upload":       {"Français": "Fichier Excel des données de conjoncture", "English": "Excel file with economic data"},
    "conj_generer":      {"Français": "Générer la note de conjoncture",      "English": "Generate Economic Brief"},
    "conj_prete":        {"Français": "Note prête",                          "English": "Brief ready"},
    "conj_doc":          {"Français": "Note de Conjoncture Économique",      "English": "Economic Situation Brief"},
    # Prix
    "prix_titre":        {"Français": "Bulletin Mensuel des Prix à la Consommation (IPC)", "English": "Monthly Consumer Price Bulletin (CPI)"},
    "prix_desc":         {"Français": "Publication mensuelle automatisée : IPC par poste, région et milieu.", "English": "Automated monthly publication - CPI by category, region and area."},
    "prix_upload":       {"Français": "Fichier Excel de l'IPC du mois",      "English": "Monthly CPI Excel file"},
    "prix_generer":      {"Français": "Générer le bulletin des prix",        "English": "Generate Price Bulletin"},
    "prix_pret":         {"Français": "Bulletin prêt",                       "English": "Bulletin ready"},
    "prix_doc":          {"Français": "Bulletin Mensuel des Prix à la Consommation", "English": "Monthly Consumer Price Bulletin"},
    # Comptes nationaux
    "comptes_titre":     {"Français": "Comptes Nationaux Trimestriels",      "English": "Quarterly National Accounts"},
    "comptes_desc":      {"Français": "PIB et agrégats de la comptabilité nationale. Publication trimestrielle.", "English": "GDP and national accounts aggregates - Quarterly publication."},
    "comptes_upload":    {"Français": "Fichiers Excel des comptes nationaux", "English": "National accounts Excel files"},
    "comptes_info":      {"Français": "Déposez les fichiers Excel : PIB par approche production, dépenses et revenus.", "English": "Upload Excel files: GDP production, expenditure, income approaches."},
    "comptes_generer":   {"Français": "Générer la note des Comptes Nationaux", "English": "Generate National Accounts Note"},
    "comptes_prete":     {"Français": "Note prête",                          "English": "Note ready"},
    "comptes_doc":       {"Français": "Comptes Nationaux Trimestriels",      "English": "Quarterly National Accounts"},
    # IPPI
    "ippi_titre":        {"Français": "Note Trimestrielle IPPI",             "English": "Quarterly IPPI Note"},
    "ippi_desc":         {"Français": "Indice des Prix à la Production Industrielle. Publication trimestrielle.", "English": "Industrial Producer Price Index - Quarterly publication."},
    "ippi_generer":      {"Français": "Générer la note IPPI",                "English": "Generate IPPI Note"},
    "ippi_doc":          {"Français": "Note Trimestrielle IPPI",             "English": "Quarterly IPPI Note"},
    # IPI
    "ipi_titre":         {"Français": "Note Trimestrielle IPI",              "English": "Quarterly IPI Note"},
    "ipi_desc":          {"Français": "Indice de la Production Industrielle. Publication trimestrielle.", "English": "Industrial Production Index - Quarterly publication."},
    "ipi_generer":       {"Français": "Générer la note IPI",                 "English": "Generate IPI Note"},
    "ipi_doc":           {"Français": "Note Trimestrielle IPI",              "English": "Quarterly IPI Note"},
    # Commerce
    "commerce_titre":    {"Français": "Commerce Extérieur",                  "English": "Foreign Trade"},
    "commerce_desc":     {"Français": "Exportations et importations. Publication annuelle.", "English": "Exports and imports - Annual publication."},
    "commerce_upload":   {"Français": "Fichier Excel du Commerce Extérieur", "English": "Foreign Trade Excel file"},
    "commerce_generer":  {"Français": "Générer la note du Commerce Extérieur", "English": "Generate Foreign Trade Note"},
    "commerce_doc":      {"Français": "Note Annuelle sur le Commerce Extérieur du Cameroun", "English": "Annual Foreign Trade Note - Cameroon"},
    "progression":       {"Français": "Progression",                         "English": "Progress"},
    # Administration
    "admin_titre":       {"Français": "Administration",                      "English": "Administration"},
    "admin_desc":        {"Français": "Gérez la base de connaissances PostgreSQL.", "English": "Manage the PostgreSQL knowledge base."},
    "admin_stats":       {"Français": "Statistiques",                        "English": "Statistics"},
    "admin_index":       {"Français": "Indexation",                          "English": "Indexing"},
    "admin_visualiser":  {"Français": "Visualiser et valider",               "English": "View / Validate"},
    "admin_supprimer":   {"Français": "Supprimer",                           "English": "Delete"},
    "admin_historique":  {"Français": "Historique",                          "English": "History"},
    "admin_enrichissement":{"Français":"Enrichissement RAG",                 "English": "RAG Enrichment"},
    "admin_type_doc":    {"Français": "Type de document",                    "English": "Document type"},
    "admin_indexer":     {"Français": "Indexer les fichiers",                "English": "Index files"},
    "admin_forcer":      {"Français": "Forcer la réindexation",              "English": "Force reindexing"},
    # Validation
    "valid_titre":       {"Français": "Validation des publications",         "English": "Publication validation"},
    "valid_desc":        {"Français": "Validez et gérez les publications générées.", "English": "Validate and manage generated publications."},
    "valid_valider":     {"Français": "Marquer comme validé",                "English": "Mark as valid"},
    "valid_rejeter":     {"Français": "Rejeter",                             "English": "Reject"},
    "valid_aucune":      {"Français": "Aucune publication à valider.",       "English": "No publications to validate."},
    "valid_type":        {"Français": "Type",                                "English": "Type"},
    "valid_periode_col": {"Français": "Période",                             "English": "Period"},
    "valid_statut":      {"Français": "Statut",                              "English": "Status"},
    "valid_date":        {"Français": "Date",                                "English": "Date"},
    # Evaluation
    "eval_titre":        {"Français": "Évaluation du système RAG",           "English": "RAG system evaluation"},
    "eval_desc":         {"Français": "Métriques ROUGE, MRR, NDCG et taux d'hallucination.", "English": "ROUGE, MRR, NDCG metrics and hallucination rate."},
    "eval_lancer":       {"Français": "Lancer l'évaluation",                 "English": "Run evaluation"},
    "eval_type":         {"Français": "Type de publication à évaluer",       "English": "Publication type to evaluate"},
    "eval_resultats":    {"Français": "Résultats",                           "English": "Results"},
    "eval_exporter":     {"Français": "Exporter les résultats en CSV",       "English": "Export results CSV"},
    "eval_nb_tests":     {"Français": "Nombre de tests",                     "English": "Number of tests"},
    "eval_score_moyen":  {"Français": "Score moyen",                         "English": "Average score"},
    "eval_hallucination":{"Français": "Taux d'hallucination",                "English": "Hallucination rate"},
    "eval_rouge":        {"Français": "Score ROUGE",                         "English": "ROUGE score"},
    "eval_mrr":          {"Français": "MRR",                                 "English": "MRR"},
    "eval_ndcg":         {"Français": "NDCG",                                "English": "NDCG"},
}


def t(cle: str, langue: str = None) -> str:
    """Retourne la traduction d'une clé. Lit la langue depuis session_state si non spécifiée."""
    try:
        import streamlit as st
        if langue is None:
            langue = st.session_state.get("langue_globale", "Français")
    except Exception:
        langue = langue or "Français"
    if not cle or cle not in TR:
        return str(cle) if cle else ""
    entree = TR[cle]
    if isinstance(entree, dict):
        return entree.get(langue, entree.get("Français", str(cle)))
    return str(entree)