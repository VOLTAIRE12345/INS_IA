"""
database.py
Connexion et operations PostgreSQL - INS_IA
Base de connaissances persistante entre sessions

CORRIGE : embeddings stockes nativement via pgvector (colonne
embedding_vector, type vector) au lieu d'un texte JSON. Recherche par
similarite cosinus deleguee a PostgreSQL (operateur <=>, index HNSW)
au lieu d'une boucle Python.
"""

import os
import json
import psycopg2
from psycopg2.extras import RealDictCursor
from pgvector.psycopg2 import register_vector
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

# Configuration
DB_CONFIG = {
    "host":     os.getenv("DB_HOST",     "localhost"),
    "port":     int(os.getenv("DB_PORT", "5432")),
    "user":     os.getenv("DB_USER",     "postgres"),
    "password": os.getenv("DB_PASSWORD", "ins2024"),
    "dbname":   os.getenv("DB_NAME",     "ins_annuaire_db"),
}


def get_connexion():
    """Retourne une connexion PostgreSQL avec le type pgvector enregistre."""
    conn = psycopg2.connect(**DB_CONFIG)
    try:
        register_vector(conn)
    except Exception as e:
        print(f"[database] register_vector a echoue (extension vector creee ?) : {e}")
    return conn


def tester_connexion() -> bool:
    """Teste si la base de donnees est accessible."""
    try:
        conn = get_connexion()
        conn.close()
        return True
    except Exception:
        return False


# Base de connaissances RAG

def sauvegarder_chunk(type_doc: str, nom_fichier: str,
                      chunk_texte: str, chunk_index: int,
                      vecteur_tf: dict = None,
                      embedding: list = None):
    """
    Sauvegarde un chunk dans PostgreSQL, embedding stocke nativement
    en pgvector. Ignore silencieusement les doublons grace a la
    contrainte UNIQUE (type_doc, nom_fichier, chunk_index).
    """
    try:
        conn = get_connexion()
        cur  = conn.cursor()
        cur.execute("""
            INSERT INTO base_connaissances
                (type_doc, nom_fichier, chunk_texte, chunk_index,
                 vecteur_tf, embedding_vector)
            VALUES (%s, %s, %s, %s, %s, %s)
            ON CONFLICT (type_doc, nom_fichier, chunk_index)
            DO NOTHING
        """, (
            type_doc, nom_fichier, chunk_texte, chunk_index,
            json.dumps(vecteur_tf or {}),
            embedding if embedding else None
        ))
        conn.commit()
        cur.close()
        conn.close()
        return True
    except Exception as e:
        print(f"Erreur sauvegarder_chunk : {e}")
        return False


def mettre_a_jour_embedding(chunk_id: int, embedding: list) -> bool:
    """
    Met a jour l'embedding d'un chunk existant.
    Utilisee par persistance.py pour recalculer les embeddings vides
    (chunks dont embedding_vector est NULL).
    """
    try:
        conn = get_connexion()
        cur  = conn.cursor()
        cur.execute(
            "UPDATE base_connaissances SET embedding_vector = %s WHERE id = %s",
            (embedding, chunk_id)
        )
        conn.commit()
        cur.close()
        conn.close()
        return True
    except Exception as e:
        print(f"Erreur mettre_a_jour_embedding : {e}")
        return False


def rechercher_chunks_similaires(type_doc: str, embedding_query: list, top_k: int = 5) -> list:
    """
    Recherche par similarite cosinus native pgvector.
    Le calcul de distance et le tri se font cote PostgreSQL, avec
    l'index HNSW cree dans setup_db.py.

    CORRECTIF v2 : embedding_query est converti en chaine au format
    texte natif pgvector ("[0.1,0.2,...]") avant d etre passe en
    parametre, plutot que de laisser psycopg2 adapter la liste Python.
    register_vector(conn) ne prepare l adaptation Python->SQL que
    lorsque le type de la colonne cible est connu (ex. INSERT dans une
    colonne "vector") ; dans une clause WHERE/ORDER BY sans colonne
    cible, psycopg2 adapte une liste en tableau generique "numeric[]",
    que Postgres ne sait pas comparer avec l operateur <=> (d ou
    l erreur "l'operateur n'existe pas : vector <=> numeric[]"). En
    passant directement le format texte pgvector et en le castant
    ::vector, l adaptation ambigue de psycopg2 est evitee entierement.
    """
    try:
        vecteur_texte = "[" + ",".join(str(float(x)) for x in embedding_query) + "]"
        conn = get_connexion()
        cur  = conn.cursor(cursor_factory=RealDictCursor)
        cur.execute("""
            SELECT chunk_texte, nom_fichier,
                   1 - (embedding_vector <=> %s::vector) AS score
            FROM base_connaissances
            WHERE type_doc = %s AND embedding_vector IS NOT NULL
            ORDER BY embedding_vector <=> %s::vector
            LIMIT %s
        """, (vecteur_texte, type_doc, vecteur_texte, top_k))
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return [
            {"texte": r["chunk_texte"], "source": r["nom_fichier"], "score": round(r["score"], 4)}
            for r in rows
        ]
    except Exception as e:
        print(f"Erreur rechercher_chunks_similaires : {e}")
        return []


def charger_chunks(type_doc: str = None) -> list:
    """
    Charge tous les chunks de la base de connaissances.
    Si type_doc est fourni, filtre par type ('annuaire', 'conjoncture', 'prix'...).
    """
    try:
        conn = get_connexion()
        cur  = conn.cursor(cursor_factory=RealDictCursor)
        if type_doc:
            cur.execute(
                "SELECT * FROM base_connaissances WHERE type_doc = %s "
                "ORDER BY nom_fichier, chunk_index",
                (type_doc,)
            )
        else:
            cur.execute(
                "SELECT * FROM base_connaissances "
                "ORDER BY type_doc, nom_fichier, chunk_index"
            )
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return [dict(r) for r in rows]
    except Exception as e:
        print(f"Erreur charger_chunks : {e}")
        return []


def fichier_deja_indexe(nom_fichier: str, type_doc: str) -> bool:
    """Verifie si un fichier a deja ete indexe dans la base."""
    try:
        conn = get_connexion()
        cur  = conn.cursor()
        cur.execute(
            "SELECT COUNT(*) FROM base_connaissances "
            "WHERE nom_fichier = %s AND type_doc = %s",
            (nom_fichier, type_doc)
        )
        count = cur.fetchone()[0]
        cur.close()
        conn.close()
        return count > 0
    except Exception:
        return False


def supprimer_chunks_fichier(nom_fichier: str, type_doc: str):
    """Supprime tous les chunks d'un fichier (pour reindexation)."""
    try:
        conn = get_connexion()
        cur  = conn.cursor()
        cur.execute(
            "DELETE FROM base_connaissances "
            "WHERE nom_fichier = %s AND type_doc = %s",
            (nom_fichier, type_doc)
        )
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        print(f"Erreur supprimer_chunks_fichier : {e}")


def stats_base_connaissances() -> dict:
    """Retourne les statistiques de la base de connaissances."""
    try:
        conn = get_connexion()
        cur  = conn.cursor(cursor_factory=RealDictCursor)
        cur.execute("""
            SELECT type_doc,
                   COUNT(DISTINCT nom_fichier) AS nb_fichiers,
                   COUNT(*) AS nb_chunks
            FROM base_connaissances
            GROUP BY type_doc
            ORDER BY type_doc
        """)
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return {r["type_doc"]: dict(r) for r in rows}
    except Exception:
        return {}


# Donnees mensuelles (memoire temporaire enrichissant le RAG)

def _nettoyer_nan(obj):
    """Remplace NaN, Inf et valeurs non-JSON par None recursivement."""
    import math
    if isinstance(obj, dict):
        return {k: _nettoyer_nan(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_nettoyer_nan(v) for v in obj]
    if isinstance(obj, float):
        if math.isnan(obj) or math.isinf(obj):
            return None
    return obj


def sauvegarder_donnees_mensuelles(type_rapport: str, periode: str,
                                    donnees: dict) -> int:
    """
    Sauvegarde les donnees Excel du mois en base.
    Retourne l'ID de l'enregistrement cree.
    """
    try:
        conn = get_connexion()
        cur  = conn.cursor()
        cur.execute("""
            INSERT INTO donnees_mensuelles (type_rapport, periode, donnees_json)
            VALUES (%s, %s, %s)
            RETURNING id
        """, (type_rapport, periode, json.dumps(_nettoyer_nan(donnees), default=str)))
        id_new = cur.fetchone()[0]
        conn.commit()
        cur.close()
        conn.close()
        return id_new
    except Exception as e:
        print(f"Erreur sauvegarder_donnees_mensuelles : {e}")
        return -1


def charger_donnees_mensuelles(type_rapport: str,
                                periode: str = None) -> list:
    """Charge les donnees mensuelles depuis la base."""
    try:
        conn = get_connexion()
        cur  = conn.cursor(cursor_factory=RealDictCursor)
        if periode:
            cur.execute(
                "SELECT * FROM donnees_mensuelles "
                "WHERE type_rapport = %s AND periode = %s "
                "ORDER BY date_import DESC LIMIT 1",
                (type_rapport, periode)
            )
        else:
            cur.execute(
                "SELECT * FROM donnees_mensuelles "
                "WHERE type_rapport = %s "
                "ORDER BY date_import DESC",
                (type_rapport,)
            )
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return [dict(r) for r in rows]
    except Exception:
        return []


# Historique des publications

def enregistrer_publication(type_rapport: str, periode: str,
                              chemin_rapport: str, contenu_resume: str = ""):
    """Enregistre une publication dans l'historique."""
    try:
        conn = get_connexion()
        cur  = conn.cursor()
        cur.execute("""
            INSERT INTO historique_publications
                (type_rapport, periode, chemin_rapport, contenu_resume, statut)
            VALUES (%s, %s, %s, %s, 'genere')
        """, (type_rapport, periode, chemin_rapport, contenu_resume))
        conn.commit()
        cur.close()
        conn.close()
        return True
    except Exception as e:
        print(f"Erreur enregistrer_publication : {e}")
        return False


def charger_historique(type_rapport: str = None, limit: int = 50) -> list:
    """Charge l'historique des publications."""
    try:
        conn = get_connexion()
        cur  = conn.cursor(cursor_factory=RealDictCursor)
        if type_rapport:
            cur.execute(
                "SELECT * FROM historique_publications "
                "WHERE type_rapport = %s "
                "ORDER BY date_creation DESC LIMIT %s",
                (type_rapport, limit)
            )
        else:
            cur.execute(
                "SELECT * FROM historique_publications "
                "ORDER BY date_creation DESC LIMIT %s",
                (limit,)
            )
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return [dict(r) for r in rows]
    except Exception:
        return []


def valider_publication(id_pub: int):
    """Marque une publication comme validee."""
    try:
        conn = get_connexion()
        cur  = conn.cursor()
        cur.execute(
            "UPDATE historique_publications "
            "SET statut = 'valide', date_publication = NOW() "
            "WHERE id = %s",
            (id_pub,)
        )
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        print(f"Erreur valider_publication : {e}")


# Maquettes

def enregistrer_maquette(type_rapport: str, nom_maquette: str,
                          chemin_fichier: str, valide: bool = False,
                          structure_json: dict = None):
    """
    Enregistre ou met a jour une maquette validee.
    structure_json : {"sections": [...]} -- liste des sections
    attendues, utilisee par export_utils._ajouter_note_conformite()
    pour verifier que le texte genere respecte la structure de
    reference. CORRECTIF : ce parametre existait dans le schema mais
    n'etait jamais ecrit -- ajoute ici.
    """
    try:
        conn = get_connexion()
        cur  = conn.cursor()
        cur.execute("""
            INSERT INTO maquettes (type_rapport, nom_maquette, chemin_fichier, structure_json, valide, date_validation)
            VALUES (%s, %s, %s, %s, %s, %s)
            ON CONFLICT (type_rapport)
            DO UPDATE SET
                nom_maquette    = EXCLUDED.nom_maquette,
                chemin_fichier  = EXCLUDED.chemin_fichier,
                structure_json  = EXCLUDED.structure_json,
                valide          = EXCLUDED.valide,
                date_validation = EXCLUDED.date_validation
        """, (
            type_rapport, nom_maquette, chemin_fichier,
            json.dumps(structure_json or {}),
            valide, datetime.now() if valide else None
        ))
        conn.commit()
        cur.close()
        conn.close()
        return True
    except Exception as e:
        print(f"Erreur enregistrer_maquette : {e}")
        return False


def charger_maquette(type_rapport: str) -> dict:
    """Charge la maquette validee pour un type de rapport."""
    try:
        conn = get_connexion()
        cur  = conn.cursor(cursor_factory=RealDictCursor)
        cur.execute(
            "SELECT * FROM maquettes WHERE type_rapport = %s",
            (type_rapport,)
        )
        row = cur.fetchone()
        cur.close()
        conn.close()
        return dict(row) if row else {}
    except Exception:
        return {}


# Prompts systeme personnalises

def enregistrer_prompt_personnalise(type_rapport: str, prompt_systeme: str,
                                     langue: str = "Francais",
                                     valide: bool = True,
                                     modifie_par: str = None,
                                     consignes: str = None) -> bool:
    """
    Enregistre ou met a jour le prompt systeme personnalise pour un
    type de rapport. valide=False permet de sauvegarder un brouillon
    sans l'activer immediatement (generation_texte.py n'utilise que
    les prompts avec valide=TRUE).
    """
    try:
        conn = get_connexion()
        cur  = conn.cursor()
        cur.execute("""
            INSERT INTO prompts_personnalises
                (type_rapport, prompt_systeme, consignes, langue, valide, modifie_par, date_modification)
            VALUES (%s, %s, %s, %s, %s, %s, NOW())
            ON CONFLICT (type_rapport)
            DO UPDATE SET
                prompt_systeme    = EXCLUDED.prompt_systeme,
                consignes         = EXCLUDED.consignes,
                langue            = EXCLUDED.langue,
                valide            = EXCLUDED.valide,
                modifie_par       = EXCLUDED.modifie_par,
                date_modification = NOW()
        """, (type_rapport, prompt_systeme, consignes, langue, valide, modifie_par))
        conn.commit()
        cur.close()
        conn.close()
        return True
    except Exception as e:
        print(f"Erreur enregistrer_prompt_personnalise : {e}")
        return False


def charger_prompt_personnalise(type_rapport: str, valide_seulement: bool = True) -> dict:
    """
    Charge le prompt systeme personnalise et valide pour un type de
    rapport. Retourne {} si aucun prompt personnalise valide n'existe
    -- generation_texte.py retombe alors sur SYSTEM_FR/SYSTEM_EN.
    """
    try:
        conn = get_connexion()
        cur  = conn.cursor(cursor_factory=RealDictCursor)
        cur.execute(
            "SELECT * FROM prompts_personnalises WHERE type_rapport = %s"
            + (" AND valide = TRUE" if valide_seulement else ""),
            (type_rapport,)
        )
        row = cur.fetchone()
        cur.close()
        conn.close()
        return dict(row) if row else {}
    except Exception:
        return {}


def supprimer_prompt_personnalise(type_rapport: str) -> bool:
    """Retire le prompt personnalise -- retour au comportement par defaut."""
    try:
        conn = get_connexion()
        cur  = conn.cursor()
        cur.execute("DELETE FROM prompts_personnalises WHERE type_rapport = %s", (type_rapport,))
        conn.commit()
        cur.close()
        conn.close()
        return True
    except Exception as e:
        print(f"Erreur supprimer_prompt_personnalise : {e}")
        return False


# Statistiques globales

def stats_globales() -> dict:
    """Retourne un tableau de bord des statistiques de la base."""
    try:
        conn = get_connexion()
        cur  = conn.cursor(cursor_factory=RealDictCursor)

        cur.execute("""
            SELECT type_rapport, statut, COUNT(*) AS nb
            FROM historique_publications
            GROUP BY type_rapport, statut
        """)
        pubs = cur.fetchall()

        cur.execute("""
            SELECT type_rapport, COUNT(*) AS nb
            FROM donnees_mensuelles
            WHERE traite = FALSE
            GROUP BY type_rapport
        """)
        en_attente = cur.fetchall()

        cur.execute(
            "SELECT COUNT(*) AS total FROM base_connaissances"
        )
        total_chunks = cur.fetchone()["total"]

        cur.close()
        conn.close()

        return {
            "publications":  [dict(r) for r in pubs],
            "en_attente":    [dict(r) for r in en_attente],
            "total_chunks":  total_chunks,
        }
    except Exception as e:
        print(f"Erreur stats_globales : {e}")
        return {}
