"""
setup_db.py -- INS_IA
Initialisation de la base PostgreSQL ins_annuaire_db pour INS_IA
Executez une seule fois : python setup_db.py

CORRIGE :
  - embedding stocke nativement en pgvector (vector(1024)), plus en JSON texte
  - modeles corriges : mxbai-embed-large (embeddings) + llama3:8b (generation),
    coherents avec persistance.py et le memoire (l'ancienne version generait
    un .env pour nomic-embed-text/phi3:mini, obsolete)
  - CREATE EXTENSION vector + index HNSW crees directement a l'initialisation
"""

import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
import sys, os, time

CONFIG = {
    "host":     "localhost",
    "port":     5432,
    "user":     "postgres",
    "password": "ins2024",
    "dbname":   "ins_annuaire_db",
}

SQL = """
-- Extension pgvector
CREATE EXTENSION IF NOT EXISTS vector;

-- Base de connaissances RAG avec embeddings natifs pgvector (mxbai-embed-large, 1024 dim)
CREATE TABLE IF NOT EXISTS base_connaissances (
    id               SERIAL PRIMARY KEY,
    type_doc         VARCHAR(50)  NOT NULL,
    nom_fichier      VARCHAR(255) NOT NULL,
    chunk_texte      TEXT         NOT NULL,
    chunk_index      INTEGER      DEFAULT 0,
    vecteur_tf       JSONB        DEFAULT '{}',
    embedding_vector vector(1024),
    date_import      TIMESTAMP    DEFAULT NOW(),
    UNIQUE (type_doc, nom_fichier, chunk_index)
);

CREATE INDEX IF NOT EXISTS idx_base_connaissances_type_doc
    ON base_connaissances (type_doc);

CREATE INDEX IF NOT EXISTS idx_base_connaissances_nom_fichier
    ON base_connaissances (nom_fichier, type_doc);

-- Index HNSW pour la recherche par similarite cosinus
CREATE INDEX IF NOT EXISTS idx_base_connaissances_embedding_hnsw
    ON base_connaissances USING hnsw (embedding_vector vector_cosine_ops);

-- Maquettes validees par type de rapport
CREATE TABLE IF NOT EXISTS maquettes (
    id              SERIAL PRIMARY KEY,
    type_rapport    VARCHAR(50)  NOT NULL UNIQUE,
    nom_maquette    VARCHAR(255) NOT NULL,
    chemin_fichier  VARCHAR(500),
    structure_json  JSONB        DEFAULT '{}',
    valide          BOOLEAN      DEFAULT FALSE,
    date_validation TIMESTAMP
);

-- Prompts systeme personnalises par type de rapport (par defaut,
-- generation_texte.py utilise SYSTEM_FR/SYSTEM_EN codes en dur ; si une
-- ligne validee existe ici pour un type_rapport, elle prend le dessus.
-- Absence de ligne ou valide=FALSE -> comportement par defaut inchange.
CREATE TABLE IF NOT EXISTS prompts_personnalises (
    id              SERIAL PRIMARY KEY,
    type_rapport    VARCHAR(50)  NOT NULL UNIQUE,
    prompt_systeme  TEXT         NOT NULL,
    consignes       TEXT,
    langue          VARCHAR(20)  DEFAULT 'Francais',
    valide          BOOLEAN      DEFAULT FALSE,
    modifie_par     VARCHAR(255),
    date_modification TIMESTAMP  DEFAULT NOW()
);
-- Migration pour les bases deja creees (consignes = modele de prompt
-- avec structure des sections, saisi par l'expert INS)
ALTER TABLE prompts_personnalises ADD COLUMN IF NOT EXISTS consignes TEXT;

-- Historique de toutes les publications generees
CREATE TABLE IF NOT EXISTS historique_publications (
    id               SERIAL PRIMARY KEY,
    type_rapport     VARCHAR(50),
    periode          VARCHAR(50),
    chemin_rapport   VARCHAR(500),
    contenu_resume   TEXT,
    statut           VARCHAR(20)  DEFAULT 'genere',
    date_creation    TIMESTAMP    DEFAULT NOW(),
    date_publication TIMESTAMP
);

-- Donnees mensuelles ou trimestrielles importees
-- Couvre : conjoncture, prix, ippi, ipi, ica, commerce, comptes_nationaux
CREATE TABLE IF NOT EXISTS donnees_mensuelles (
    id           SERIAL PRIMARY KEY,
    type_rapport VARCHAR(50),
    periode      VARCHAR(50),
    donnees_json JSONB        DEFAULT '{}',
    traite       BOOLEAN      DEFAULT FALSE,
    date_import  TIMESTAMP    DEFAULT NOW()
);

-- Notes de conjoncture importees
CREATE TABLE IF NOT EXISTS conjoncture_importee (
    id          SERIAL PRIMARY KEY,
    nom_fichier VARCHAR(255) NOT NULL,
    periode     VARCHAR(50),
    nb_chunks   INTEGER      DEFAULT 0,
    indexe      BOOLEAN      DEFAULT FALSE,
    date_import TIMESTAMP    DEFAULT NOW()
);

-- Bulletins des prix importes
CREATE TABLE IF NOT EXISTS prix_importes (
    id          SERIAL PRIMARY KEY,
    nom_fichier VARCHAR(255) NOT NULL,
    periode     VARCHAR(50),
    nb_chunks   INTEGER      DEFAULT 0,
    indexe      BOOLEAN      DEFAULT FALSE,
    date_import TIMESTAMP    DEFAULT NOW()
);

-- Notes IPPI importees
CREATE TABLE IF NOT EXISTS ippi_importe (
    id          SERIAL PRIMARY KEY,
    nom_fichier VARCHAR(255) NOT NULL,
    periode     VARCHAR(50),
    nb_chunks   INTEGER      DEFAULT 0,
    indexe      BOOLEAN      DEFAULT FALSE,
    date_import TIMESTAMP    DEFAULT NOW()
);

-- Notes IPI importees
CREATE TABLE IF NOT EXISTS ipi_importe (
    id          SERIAL PRIMARY KEY,
    nom_fichier VARCHAR(255) NOT NULL,
    periode     VARCHAR(50),
    nb_chunks   INTEGER      DEFAULT 0,
    indexe      BOOLEAN      DEFAULT FALSE,
    date_import TIMESTAMP    DEFAULT NOW()
);

-- Notes ICA importees
CREATE TABLE IF NOT EXISTS ica_importe (
    id          SERIAL PRIMARY KEY,
    nom_fichier VARCHAR(255) NOT NULL,
    periode     VARCHAR(50),
    nb_chunks   INTEGER      DEFAULT 0,
    indexe      BOOLEAN      DEFAULT FALSE,
    date_import TIMESTAMP    DEFAULT NOW()
);

-- Notes commerce exterieur importees
CREATE TABLE IF NOT EXISTS commerce_importe (
    id          SERIAL PRIMARY KEY,
    nom_fichier VARCHAR(255) NOT NULL,
    annee       VARCHAR(10),
    nb_chunks   INTEGER      DEFAULT 0,
    indexe      BOOLEAN      DEFAULT FALSE,
    date_import TIMESTAMP    DEFAULT NOW()
);

-- Comptes nationaux importes
CREATE TABLE IF NOT EXISTS comptes_nationaux_importe (
    id          SERIAL PRIMARY KEY,
    nom_fichier VARCHAR(255) NOT NULL,
    periode     VARCHAR(50),
    nb_chunks   INTEGER      DEFAULT 0,
    indexe      BOOLEAN      DEFAULT FALSE,
    date_import TIMESTAMP    DEFAULT NOW()
);
"""

def reparer_embeddings():
    """
    CORRECTIF v7 (persistance.py) : repare tout chunk sans embedding,
    tous modules confondus -- utile apres une indexation ou le batch
    Ollama a echoue partiellement.
    Usage : python setup_db.py reparer
    """
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from modules.database import get_connexion, mettre_a_jour_embedding
    from modules.persistance import obtenir_embedding

    conn = get_connexion()
    cur  = conn.cursor()
    cur.execute("""
        SELECT type_doc, COUNT(*) FROM base_connaissances
        WHERE embedding_vector IS NULL
        GROUP BY type_doc ORDER BY type_doc
    """)
    par_module = cur.fetchall()

    if not par_module:
        print("Aucun chunk sans embedding. Rien a reparer.")
        cur.close()
        conn.close()
        return

    print("Chunks sans embedding par module :")
    for type_doc, nb in par_module:
        print(f"  - {type_doc} : {nb}")

    cur.execute("""
        SELECT id, type_doc, nom_fichier, chunk_texte
        FROM base_connaissances WHERE embedding_vector IS NULL
        ORDER BY type_doc, nom_fichier, chunk_index
    """)
    chunks = cur.fetchall()
    cur.close()
    conn.close()

    nb_ok, nb_echec = 0, 0
    for idx, (chunk_id, type_doc, nom_fichier, chunk_texte) in enumerate(chunks, start=1):
        emb = obtenir_embedding(chunk_texte)
        if emb and mettre_a_jour_embedding(chunk_id, emb):
            nb_ok += 1
        else:
            nb_echec += 1
            print(f"  [ECHEC] id={chunk_id} ({type_doc}/{nom_fichier})")
        if idx % 20 == 0:
            print(f"  {idx}/{len(chunks)} traites...")
        time.sleep(0.2)

    print(f"\nTermine : {nb_ok} repares, {nb_echec} echecs sur {len(chunks)}.")
    if nb_echec:
        print("Verifie qu Ollama tourne (ollama list) et relance : python setup_db.py reparer")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "reparer":
        reparer_embeddings()
        sys.exit(0)

    print("=" * 60)
    print("  INITIALISATION BASE DE DONNEES - INS_IA")
    print("  Support : annuaire, conjoncture, prix, IPPI, IPI,")
    print("            ICA, commerce, comptes nationaux")
    print("  Embeddings : mxbai-embed-large (1024 dim, pgvector)")
    print("  Generation : llama3:8b")
    print("=" * 60)

    print("\n1. Test de connexion...")
    try:
        conn = psycopg2.connect(**CONFIG)
        conn.close()
        print("   Connexion reussie !")
    except Exception as e:
        print(f"   ERREUR : {e}")
        print("   Verifiez que PostgreSQL est demarre et le mot de passe.")
        exit(1)

    print("\n2. Creation de l'extension pgvector, des tables et de l'index HNSW...")
    try:
        conn = psycopg2.connect(**CONFIG)
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cur = conn.cursor()
        cur.execute(SQL)
        print("   Tables et index crees.")
    except Exception as e:
        print(f"   ERREUR creation tables : {e}")
        print("   Si l'erreur mentionne 'extension vector', pgvector n'est")
        print("   pas installe sur ce serveur PostgreSQL (voir Stack Builder).")
        exit(1)

    print("\n3. Verification des tables creees...")
    try:
        cur.execute("""
            SELECT table_name FROM information_schema.tables
            WHERE table_schema = 'public' ORDER BY table_name;
        """)
        tables = [t[0] for t in cur.fetchall()]
        print(f"   {len(tables)} table(s) :")
        for t in tables:
            print(f"   - {t}")
        cur.close()
        conn.close()
    except Exception as e:
        print(f"   ERREUR : {e}")

    print("\n4. Creation du fichier .env...")
    with open(".env", "w") as f:
        f.write(f"""DB_HOST={CONFIG['host']}
DB_PORT={CONFIG['port']}
DB_USER={CONFIG['user']}
DB_PASSWORD={CONFIG['password']}
DB_NAME={CONFIG['dbname']}
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=llama3:8b
EMBED_MODEL=mxbai-embed-large
""")
    print("   .env cree avec EMBED_MODEL=mxbai-embed-large, OLLAMA_MODEL=llama3:8b")

    print("\n" + "=" * 60)
    print("  INITIALISATION TERMINEE AVEC SUCCES !")
    print("=" * 60)
    print("""
  Prochaines etapes :
  1. ollama pull mxbai-embed-large
  2. ollama pull llama3:8b
  3. streamlit run app.py
""")