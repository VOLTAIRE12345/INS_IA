# INS_IA

Système RAG (*Retrieval-Augmented Generation*) **entièrement local** pour automatiser la rédaction des publications statistiques officielles de l'**Institut National de la Statistique du Cameroun (INS)**.

Projet réalisé dans le cadre du mémoire d'Ingénieur Statisticien Économiste (ISSEA Yaoundé), en stage à l'INS, Division de la Coopération, de la Recherche et de la Diffusion.

## Principe

1. L'agent importe le fichier Excel de la publication (indices, glissements, agrégats).
2. Le système recherche dans les publications INS déjà parues les passages les plus proches (recherche vectorielle pgvector).
3. llama3:8b rédige le commentaire en s'appuyant **uniquement** sur les chiffres fournis et sur le style des publications passées.
4. L'agent relit, corrige le texte et le tableau, puis exporte la publication en Word ou PDF avec en-tête INS et graphiques.

Aucune donnée ne quitte la machine : pas d'appel à un service cloud.

## Publications couvertes

| Publication | Fréquence |
|---|---|
| Note de conjoncture | mensuelle / trimestrielle |
| Bulletin des prix à la consommation (IPC) | mensuelle |
| Indice des prix à la production industrielle (IPPI) | trimestrielle |
| Indice de la production industrielle (IPI) | trimestrielle |
| Comptes nationaux trimestriels | trimestrielle |
| Commerce extérieur | annuelle |

## Architecture

```
Streamlit (pages/)
   │
   ├── modules/extraction.py         lecture des fichiers Excel
   ├── modules/persistance.py        indexation des PDF et recherche (RAG)
   ├── modules/database.py           PostgreSQL + pgvector
   ├── modules/generation_texte.py   prompts et appel à llama3:8b
   ├── modules/generation_async.py   génération en arrière-plan
   ├── modules/graphiques.py         graphiques Plotly
   ├── modules/export_utils.py       export Word / PDF
   └── modules/evaluateur_rag.py     métriques d'évaluation
        │
        ├── Ollama : mxbai-embed-large (embeddings, 1024 dim.), llama3:8b (génération)
        └── PostgreSQL 16 + pgvector (index HNSW)
```

Fonctions notables :
- **Prompts éditables** : l'expert INS modifie le rôle, les règles et la structure des sections depuis *Administration → Prompts*, sans toucher au code.
- **Maquettes** : la mise en forme (polices, tailles, marges) d'une publication est extraite d'un PDF de référence et appliquée à l'export Word.
- **Évaluation** : précision@k, rappel@k, MRR, NDCG@k, ROUGE-1/2/L, similarité cosinus, taux d'hallucination.
- **Validation** : circuit de relecture avant diffusion.

## Installation

Prérequis : Python 3.10+, [Ollama](https://ollama.com), PostgreSQL 16 avec l'extension pgvector.

```bash
# 1. Environnement
conda create -n ins_ia python=3.10
conda activate ins_ia
pip install -r requirements.txt

# 2. Modèles
ollama pull llama3:8b
ollama pull mxbai-embed-large

# 3. Configuration
copy .env.example .env      # puis renseigner le mot de passe PostgreSQL

# 4. Base de données (tables + extension pgvector)
python setup_db.py

# 5. Lancement
streamlit run app.py
```

Les PDF de référence de l'INS ne sont pas inclus dans ce dépôt. Indexez-les depuis *Administration → Indexation*. En cas d'embeddings manquants après une indexation : `python setup_db.py reparer`.

## Auteur

**FONKOUA GANKE Voltaire**, Ingénieur Statisticien Economiste (Data Science, Marketing), ISSEA Yaoundé.
Encadrement professionnel : M. KANA KENFACK Christophe, INS Cameroun.
