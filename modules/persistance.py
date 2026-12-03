"""
persistance.py -- INS_IA v8
RAG 100% embeddings mxbai-embed-large (Ollama local)
Endpoint : /api/embed (Ollama >= 0.3) avec fallback /api/embeddings

CORRECTIF v5 (conserve) :
  - Chargement explicite du fichier .env via python-dotenv
    avant lecture de OLLAMA_HOST et EMBED_MODEL.

CORRECTIF v6 :
  - Recherche par similarite cosinus deleguee a PostgreSQL/pgvector
    (rechercher_chunks_similaires, index HNSW) au lieu d'une boucle
    Python sur tous les embeddings charges en memoire.
  - similarite_cosinus() n'est plus utilisee pour la recherche RAG
    (deleguee a pgvector), mais reste definie ici : evaluateur_rag.py
    l'importe pour le calcul de la metrique cosinus du protocole a
    9 metriques.
  - mettre_a_jour_embedding est desormais correctement definie dans
    database.py (elle etait appelee mais absente -- echouait en
    silence via un try/except).

CORRECTIF v7 :
  - BATCH_SIZE reduit de 20 a 5 : evite la pression memoire sur Ollama
    qui causait des echecs silencieux de gros lots d embedding (seul
    le dernier chunk d un fichier obtenait un embedding, les autres
    restant a NULL en base).
  - Erreurs d embedding desormais loggees avec code HTTP / message reel.
  - Verification post-indexation automatique dans
    indexer_pdf_vers_postgres() : tout chunk reste sans embedding a la
    fin de l indexation est retente individuellement, avec un rapport
    explicite en cas d echec persistant.

CORRECTIF v8 :
  - Gestion de l erreur HTTP 400 "context length exceeded", frequente
    sur les chunks denses en tableaux numeriques (notes IPPI, IPI,
    ICA...) qui depassent la fenetre de 512 tokens du modele meme
    tronques a 2000 caracteres. obtenir_embedding() tronque desormais
    progressivement (2000/1000/500/250/120 caracteres) au lieu de
    retenter 3x un texte identique qui echouerait a chaque fois.
    obtenir_embeddings_batch() abandonne immediatement un lot en
    erreur 400 "context length" pour basculer sur le fallback
    unitaire, qui gere la troncature adaptative.
"""

import os, sys, re, time, requests
import numpy as np

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from modules.database import (
    sauvegarder_chunk, charger_chunks,
    fichier_deja_indexe, mettre_a_jour_embedding,
    rechercher_chunks_similaires
)

# Chargement explicite du .env
def _charger_dotenv():
    """
    Charge le fichier .env depuis la racine du projet.
    Priorite : python-dotenv si disponible, sinon lecture manuelle.
    Appele une seule fois au chargement du module.
    """
    _racine = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    _env    = os.path.join(_racine, ".env")
    if not os.path.exists(_env):
        return
    try:
        from dotenv import load_dotenv
        load_dotenv(_env, override=True)
    except ImportError:
        with open(_env, encoding="utf-8") as f:
            for ligne in f:
                ligne = ligne.strip()
                if not ligne or ligne.startswith("#") or "=" not in ligne:
                    continue
                cle, val = ligne.split("=", 1)
                os.environ.setdefault(cle.strip(), val.strip())

_charger_dotenv()

# Variables lues APRES chargement du .env
OLLAMA_HOST      = os.getenv("OLLAMA_HOST",  "http://localhost:11434")
EMBED_MODEL      = os.getenv("EMBED_MODEL",  "mxbai-embed-large")

print(f"[persistance] OLLAMA_HOST={OLLAMA_HOST}  EMBED_MODEL={EMBED_MODEL}")

BATCH_SIZE       = 5
BATCH_PAUSE      = 0.5
RETRY_MAX        = 3
RETRY_BASE_DELAY = 2.0
EMBED_TIMEOUT    = 120
EMBED_KEEP_ALIVE = 300


# Utilitaires texte
def nettoyer_texte(texte: str) -> str:
    texte = re.sub(r'\s+', ' ', texte)
    return texte.strip()


def decouper_en_chunks(texte: str,
                        taille: int = 400,
                        recouvrement: int = 80) -> list:
    mots   = texte.split()
    chunks = []
    i      = 0
    while i < len(mots):
        chunks.append(" ".join(mots[i:i + taille]))
        i += taille - recouvrement
    return chunks


# Embeddings via Ollama
def obtenir_embedding(texte: str) -> list:
    """
    Calcule l embedding via mxbai-embed-large (Ollama local).

    CORRECTIF v8 : gestion explicite de l erreur HTTP 400
    "the input length exceeds the context length", frequente sur les
    chunks denses en tableaux numeriques (ex. notes IPPI) qui
    depassent la fenetre de contexte du modele (512 tokens) meme
    tronques a 2000 caracteres -- un nombre tokenise souvent moins
    efficacement qu un texte courant.
    Au lieu de retenter 3x le meme texte identique (qui echoue
    forcement de la meme facon), le texte est desormais tronque
    progressivement (2000 -> 1000 -> 500 -> 250 -> 120 caracteres)
    jusqu a obtenir un embedding.
    """
    PALIERS_TRONCATURE = [2000, 1000, 500, 250, 120]

    for max_chars in PALIERS_TRONCATURE:
        texte_tronque = texte[:max_chars]
        if not texte_tronque.strip():
            continue

        for tentative in range(1, RETRY_MAX + 1):
            try:
                resp = requests.post(
                    f"{OLLAMA_HOST}/api/embed",
                    json={
                        "model":      EMBED_MODEL,
                        "input":      texte_tronque,
                        "keep_alive": EMBED_KEEP_ALIVE
                    },
                    timeout=EMBED_TIMEOUT
                )
                if resp.status_code == 200:
                    data       = resp.json()
                    embeddings = data.get("embeddings", [])
                    if embeddings:
                        return embeddings[0] if isinstance(embeddings[0], list) else embeddings
                elif resp.status_code == 400 and "context length" in resp.text:
                    # Inutile de retenter le meme texte : passer directement
                    # au palier de troncature suivant.
                    break
                elif resp.status_code == 500:
                    delai = RETRY_BASE_DELAY * (2 ** (tentative - 1))
                    if tentative < RETRY_MAX:
                        time.sleep(delai)
                    continue
            except requests.exceptions.Timeout:
                if tentative < RETRY_MAX:
                    time.sleep(RETRY_BASE_DELAY)
                continue
            except Exception:
                pass

            try:
                resp = requests.post(
                    f"{OLLAMA_HOST}/api/embeddings",
                    json={
                        "model":      EMBED_MODEL,
                        "prompt":     texte_tronque,
                        "keep_alive": EMBED_KEEP_ALIVE
                    },
                    timeout=EMBED_TIMEOUT
                )
                if resp.status_code == 200:
                    return resp.json().get("embedding", [])
                elif resp.status_code == 400 and "context length" in resp.text:
                    break
                elif resp.status_code == 500:
                    delai = RETRY_BASE_DELAY * (2 ** (tentative - 1))
                    if tentative < RETRY_MAX:
                        time.sleep(delai)
            except requests.exceptions.Timeout:
                if tentative < RETRY_MAX:
                    time.sleep(RETRY_BASE_DELAY)
            except Exception as e:
                print(f"Erreur embedding : {e}")

    print(f"Embedding echoue meme apres troncature progressive (paliers testes : {PALIERS_TRONCATURE})")
    return []


def obtenir_embeddings_batch(textes: list) -> list:
    """
    CORRECTIF v7 : batch reduit a 5 (au lieu de 20) pour eviter la
    pression memoire sur Ollama qui causait des echecs silencieux de
    gros lots (seul le dernier chunk d un fichier obtenait un embedding).
    Erreurs desormais loggees avec le code HTTP et le corps de reponse
    pour un diagnostic reel en cas de nouvel echec.

    CORRECTIF v8 : sur erreur HTTP 400 "context length" (chunk trop
    dense en tokens, frequent sur les tableaux numeriques), le lot est
    abandonne immediatement au profit du fallback unitaire -- inutile
    de retenter 3x un lot qui echouera identiquement a chaque fois.
    Le fallback unitaire (obtenir_embedding) gere lui-meme la
    troncature progressive necessaire pour ces chunks.
    """
    if not textes:
        return []
    textes_tronques = [t[:2000] for t in textes]
    for tentative in range(1, RETRY_MAX + 1):
        try:
            resp = requests.post(
                f"{OLLAMA_HOST}/api/embed",
                json={
                    "model":      EMBED_MODEL,
                    "input":      textes_tronques,
                    "keep_alive": EMBED_KEEP_ALIVE
                },
                timeout=EMBED_TIMEOUT * len(textes)
            )
            if resp.status_code == 200:
                embeddings = resp.json().get("embeddings", [])
                if embeddings and len(embeddings) == len(textes):
                    return embeddings
                print(f"[batch embedding] reponse 200 mais {len(embeddings)}/{len(textes)} embeddings recus")
            elif resp.status_code == 400 and "context length" in resp.text:
                print(f"[batch embedding] HTTP 400 context length -> abandon du lot, fallback unitaire immediat")
                break
            else:
                print(f"[batch embedding] HTTP {resp.status_code} : {resp.text[:300]}")
        except requests.exceptions.Timeout:
            print(f"[batch embedding] timeout (tentative {tentative}/{RETRY_MAX})")
            if tentative < RETRY_MAX:
                time.sleep(RETRY_BASE_DELAY)
        except Exception as e:
            print(f"[batch embedding] erreur : {e}")
    print(f"[batch embedding] echec du lot ({len(textes)} chunks) -> fallback unitaire")
    resultats = []
    for t in textes:
        emb = obtenir_embedding(t)
        resultats.append(emb)
        if not emb:
            print(f"[batch embedding] echec unitaire pour un chunk (texte tronque : {t[:60]!r}...)")
        time.sleep(0.2)
    return resultats


def similarite_cosinus(v1: list, v2: list) -> float:
    """
    Conservee comme utilitaire independant de la recherche RAG
    (qui passe desormais par pgvector). Utilisee par evaluateur_rag.py
    pour le calcul de la metrique cosinus du protocole d'evaluation
    a 9 metriques -- ne pas supprimer.
    """
    if not v1 or not v2:
        return 0.0
    try:
        a  = np.array(v1, dtype=float)
        b  = np.array(v2, dtype=float)
        na = np.linalg.norm(a)
        nb = np.linalg.norm(b)
        if na == 0 or nb == 0:
            return 0.0
        return float(np.dot(a, b) / (na * nb))
    except Exception:
        return 0.0


# Indexation vers PostgreSQL
def indexer_pdf_vers_postgres(chemin_pdf: str,
                               type_doc: str,
                               forcer: bool = False,
                               ignorer_premiere_page: bool = True) -> int:
    """
    CORRECTIF : ignore par defaut la premiere page (couverture) lors
    de l'indexation. Les couvertures des publications INS ne contiennent
    que de la charte graphique (bandeaux, numero de publication, titre)
    et aucun contenu analytique -- les indexer les rendait recuperables
    par la recherche RAG, et llama3:8b les recopiait telles quelles en
    debut de texte genere au lieu d'ecrire une vraie introduction
    (observe sur l'IPPI T2 2025 : "PUBLICATION TRIMESTRIELLE N deg02/25"
    recopie mot pour mot). Mettre ignorer_premiere_page=False si un
    document n'a pas de couverture separee.
    """
    nom = os.path.basename(chemin_pdf)
    if not forcer and fichier_deja_indexe(nom, type_doc):
        print(f"Deja indexe : {nom}")
        return 0
    try:
        import fitz
        doc         = fitz.open(chemin_pdf)
        texte_total = ""
        for num_page, page in enumerate(doc):
            if ignorer_premiere_page and num_page == 0 and len(doc) > 1:
                continue
            texte_total += page.get_text("text") + "\n"
            try:
                for table in page.find_tables():
                    df = table.to_pandas()
                    if not df.empty:
                        texte_total += df.to_string(index=False) + "\n"
            except Exception:
                pass
        doc.close()
    except Exception as e:
        print(f"Erreur lecture PDF {chemin_pdf} : {e}")
        return 0

    texte_total = nettoyer_texte(texte_total)
    import re as _re2
    texte_total = _re2.sub(r'(\bNone\b\s*){2,}', ' ', texte_total)
    texte_total = _re2.sub(r'\s+', ' ', texte_total).strip()
    chunks      = decouper_en_chunks(texte_total)
    nb_ok       = 0
    nb_total    = len(chunks)
    print(f"Debut indexation : {nom} ({nb_total} chunks)")

    for batch_start in range(0, nb_total, BATCH_SIZE):
        batch_chunks = chunks[batch_start:batch_start + BATCH_SIZE]
        batch_embeds = obtenir_embeddings_batch(batch_chunks)
        for j, (chunk, embed) in enumerate(zip(batch_chunks, batch_embeds)):
            i = batch_start + j
            if sauvegarder_chunk(type_doc, nom, chunk, i, {}, embed):
                nb_ok += 1
        if (batch_start + BATCH_SIZE) % 100 == 0:
            print(f"  {nom} : {min(batch_start + BATCH_SIZE, nb_total)}/{nb_total} chunks")
        if batch_start + BATCH_SIZE < nb_total:
            time.sleep(BATCH_PAUSE)

    print(f"Indexe : {nom} -> {nb_ok}/{nb_total} chunks ({type_doc})")

    # CORRECTIF v7 : verification finale -- retente individuellement tout
    # chunk du fichier reste sans embedding, quelle qu en soit la cause.
    from modules.database import get_connexion
    try:
        conn = get_connexion()
        cur  = conn.cursor()
        cur.execute("""
            SELECT id, chunk_texte FROM base_connaissances
            WHERE type_doc = %s AND nom_fichier = %s AND embedding_vector IS NULL
        """, (type_doc, nom))
        manquants = cur.fetchall()
        cur.close()
        conn.close()
        if manquants:
            print(f"[verification] {len(manquants)} chunk(s) sans embedding pour {nom} -- nouvelle tentative")
            nb_repares = 0
            for chunk_id, chunk_texte in manquants:
                emb = obtenir_embedding(chunk_texte)
                if emb:
                    from modules.database import mettre_a_jour_embedding
                    if mettre_a_jour_embedding(chunk_id, emb):
                        nb_repares += 1
                time.sleep(0.2)
            print(f"[verification] {nb_repares}/{len(manquants)} embedding(s) repares pour {nom}")
            if nb_repares < len(manquants):
                print(f"[verification] ATTENTION : {len(manquants) - nb_repares} chunk(s) restent sans embedding pour {nom} -- verifier qu Ollama tourne (ollama list)")
    except Exception as e:
        print(f"[verification] erreur lors de la verification finale pour {nom} : {e}")

    return nb_ok


def extraire_mise_en_forme_pdf(chemin_pdf: str) -> dict:
    """
    Extrait la mise en forme visuelle d'un PDF : police et taille du
    corps de texte, police des titres, marges de page. Un PDF n'a pas
    de "styles" reutilisables comme un .docx -- ces valeurs sont
    mesurees directement (statistiques de police par fragment de
    texte, position du texte par rapport aux bords de la page), puis
    appliquees comme parametres lors de l'export Word
    (cf. export_utils._init_document).
    """
    try:
        import fitz
    except ImportError:
        print("PyMuPDF (fitz) non installe -- extraction de mise en forme impossible")
        return {}

    try:
        doc = fitz.open(chemin_pdf)
    except Exception as e:
        print(f"Erreur ouverture PDF pour extraction de mise en forme : {e}")
        return {}

    if len(doc) == 0:
        doc.close()
        return {}

    tailles_globales = {}
    for num_page, page in enumerate(doc):
        if num_page == 0 and len(doc) > 1:
            continue  # page de couverture : charte graphique, pas representative du corps
        for bloc in page.get_text("dict").get("blocks", []):
            for ligne in bloc.get("lines", []):
                for span in ligne.get("spans", []):
                    texte = span.get("text", "").strip()
                    if texte:
                        taille = round(span.get("size", 0), 1)
                        tailles_globales[taille] = tailles_globales.get(taille, 0) + len(texte)

    if not tailles_globales:
        doc.close()
        return {}

    taille_corps = max(tailles_globales.items(), key=lambda kv: kv[1])[0]
    seuil_titre  = taille_corps * 1.15

    polices_corps, polices_titre = {}, {}
    for num_page, page in enumerate(doc):
        if num_page == 0 and len(doc) > 1:
            continue
        for bloc in page.get_text("dict").get("blocks", []):
            for ligne in bloc.get("lines", []):
                for span in ligne.get("spans", []):
                    texte = span.get("text", "").strip()
                    if not texte:
                        continue
                    taille     = round(span.get("size", 0), 1)
                    nom_police = (span.get("font", "") or "").split(",")[0].split("-")[0] or "Calibri"
                    cle        = (nom_police, taille)
                    if taille >= seuil_titre:
                        polices_titre[cle] = polices_titre.get(cle, 0) + len(texte)
                    else:
                        polices_corps[cle] = polices_corps.get(cle, 0) + len(texte)

    # Marges mesurees sur la deuxieme page (la couverture n'est pas
    # representative de la mise en page du corps du document)
    page_marges = doc[1] if len(doc) > 1 else doc[0]
    page_w, page_h = page_marges.rect.width, page_marges.rect.height
    min_x, min_y, max_x, max_y = page_w, page_h, 0, 0
    for bloc in page_marges.get_text("dict").get("blocks", []):
        bbox = bloc.get("bbox")
        if not bbox:
            continue
        x0, y0, x1, y1 = bbox
        min_x, min_y = min(min_x, x0), min(min_y, y0)
        max_x, max_y = max(max_x, x1), max(max_y, y1)
    doc.close()

    def _pt_vers_cm(pt):
        return round(pt / 28.3465, 2)

    def _clamp(v, lo, hi):
        return max(lo, min(hi, v))

    police_corps_nom, taille_corps_pt = (
        max(polices_corps.items(), key=lambda kv: kv[1])[0] if polices_corps
        else ("Times New Roman", taille_corps)
    )
    police_titre_nom, taille_titre_pt = (
        max(polices_titre.items(), key=lambda kv: kv[1])[0] if polices_titre
        else ("Arial", taille_corps * 1.3)
    )

    return {
        "police_corps":    police_corps_nom,
        "taille_corps_pt": _clamp(taille_corps_pt, 8, 14),
        "police_titre":    police_titre_nom,
        "taille_titre_pt": _clamp(round(taille_titre_pt, 1), 12, 28),
        "marge_haut_cm":   _clamp(_pt_vers_cm(min_y), 1.5, 5.0) if min_y < page_h else 2.5,
        "marge_bas_cm":    _clamp(_pt_vers_cm(page_h - max_y), 1.5, 5.0) if max_y > 0 else 2.5,
        "marge_gauche_cm": _clamp(_pt_vers_cm(min_x), 1.5, 5.0) if min_x < page_w else 2.5,
        "marge_droite_cm": _clamp(_pt_vers_cm(page_w - max_x), 1.5, 5.0) if max_x > 0 else 2.5,
    }


def indexer_pdf_comme_maquette(chemin_pdf: str, type_doc: str,
                                nom_maquette: str = None,
                                forcer: bool = False,
                                valider: bool = True) -> dict:
    """
    Indexe un PDF pour le RAG ET l'enregistre comme maquette pour ce
    type_doc, en extrayant automatiquement sa mise en forme visuelle
    (police, taille, marges -- cf. extraire_mise_en_forme_pdf). Le
    meme fichier sert donc aux deux usages sans double travail :
    recherche semantique (chunks + embeddings) d'un cote, reference de
    mise en forme pour l'export Word de l'autre (cf.
    export_utils._init_document / _page_titre).

    "Maquette" designe ici uniquement la mise en forme visuelle du
    document (police, taille, marges) -- pas une structure de sections
    a respecter, le texte genere garde sa propre organisation.

    Chaque type_doc n'a qu'une seule maquette a la fois (contrainte
    UNIQUE sur maquettes.type_rapport) : appeler cette fonction a
    nouveau pour un meme type_doc remplace la maquette precedente.

    Retourne {"chunks_indexes": int, "mise_en_forme": dict,
              "maquette_enregistree": bool}.
    """
    nom           = os.path.basename(chemin_pdf)
    nb_chunks     = indexer_pdf_vers_postgres(chemin_pdf, type_doc, forcer=forcer)
    mise_en_forme = extraire_mise_en_forme_pdf(chemin_pdf)

    resultat = {"chunks_indexes": nb_chunks,
                "mise_en_forme": mise_en_forme, "maquette_enregistree": False}

    if not mise_en_forme:
        print(f"[maquette] aucune mise en forme extraite de {nom} -- maquette non enregistree")
        return resultat

    try:
        from modules.database import enregistrer_maquette
        ok = enregistrer_maquette(
            type_doc, nom_maquette or nom, chemin_pdf,
            valide=valider,
            structure_json={"mise_en_forme": mise_en_forme}
        )
        resultat["maquette_enregistree"] = bool(ok)
        if ok:
            print(f"[maquette] mise en forme extraite pour {type_doc} : {mise_en_forme}")
    except Exception as e:
        print(f"[maquette] erreur enregistrement : {e}")

    return resultat


def indexer_dossier_vers_postgres(dossier: str,
                                   type_doc: str,
                                   forcer: bool = False) -> int:
    if not os.path.exists(dossier):
        return 0
    total = 0
    for f in sorted(os.listdir(dossier)):
        if f.lower().endswith(".pdf"):
            total += indexer_pdf_vers_postgres(
                os.path.join(dossier, f), type_doc, forcer
            )
    return total


# RAG via pgvector
class RAGPostgres:
    """
    La recherche par similarite passe par pgvector
    (rechercher_chunks_similaires, cote PostgreSQL avec index HNSW).
    Seuls les textes/sources sont conserves en memoire, pas les
    embeddings (le tri se fait desormais en base).
    """

    def __init__(self, type_doc: str = None):
        self.type_doc = type_doc
        self._chunks  = None
        self._sources = None
        self._nb      = None

    def _charger_si_besoin(self):
        if self._chunks is not None:
            return
        rows          = charger_chunks(self.type_doc)
        self._chunks  = [r["chunk_texte"] for r in rows]
        self._sources = [r["nom_fichier"]  for r in rows]
        self._nb      = len(rows)

        # Recalcul des embeddings vides (equivalent du CORRECTIF v5,
        # adapte a pgvector : embedding_vector IS NULL au lieu de "[]")
        nb_recalcules = 0
        for r in rows:
            if r.get("embedding_vector") is None and r.get("chunk_texte"):
                emb = obtenir_embedding(r["chunk_texte"])
                if emb:
                    mettre_a_jour_embedding(r.get("id"), emb)
                    nb_recalcules += 1
        if nb_recalcules > 0:
            print(f"[RAGPostgres] {nb_recalcules} embeddings recalcules pour {self.type_doc}")

    def rechercher(self, query: str, top_k: int = 5) -> list:
        self._charger_si_besoin()
        if not self._chunks:
            return []

        embed_query = obtenir_embedding(query)
        if not embed_query:
            query_lower = query.lower()
            resultats   = []
            for i, chunk in enumerate(self._chunks):
                if any(mot in chunk.lower() for mot in query_lower.split()):
                    resultats.append({
                        "texte":  chunk,
                        "source": self._sources[i],
                        "score":  1.0
                    })
                    if len(resultats) >= top_k:
                        break
            return resultats

        return rechercher_chunks_similaires(self.type_doc, embed_query, top_k)

    def obtenir_contexte(self, query: str, top_k: int = 5) -> str:
        resultats = self.rechercher(query, top_k)
        if not resultats:
            return ""
        return "\n\n".join(r["texte"] for r in resultats)

    @property
    def nb_chunks(self) -> int:
        self._charger_si_besoin()
        return self._nb or 0

    def recharger(self):
        self._chunks  = None
        self._sources = None
        self._nb      = None
        self._charger_si_besoin()


# Instances globales
rag_conjoncture       = RAGPostgres("conjoncture")
rag_prix              = RAGPostgres("prix")
rag_ippi              = RAGPostgres("ippi")
rag_ipi               = RAGPostgres("ipi")
rag_commerce          = RAGPostgres("commerce")
rag_comptes_nationaux = RAGPostgres("comptes_nationaux")


def obtenir_rag(type_doc: str) -> RAGPostgres:
    mapping = {
        "conjoncture":       rag_conjoncture,
        "prix":              rag_prix,
        "ippi":              rag_ippi,
        "ipi":               rag_ipi,
        "commerce":          rag_commerce,
        "comptes_nationaux": rag_comptes_nationaux,
    }
    return mapping.get(type_doc, RAGPostgres(type_doc))
