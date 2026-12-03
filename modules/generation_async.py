"""
generation_async.py -- INS_IA
Lancement de la generation llama3:8b dans un processus separe, sans
bloquer l'interface Streamlit.

Remplace l'ancien mecanisme "python -c <script>" :
  - plus de limite de longueur de commande Windows (WinError 206) :
    les donnees passent par un fichier JSON, pas par la ligne de commande ;
  - un fichier par generation (identifiant unique) : deux utilisateurs
    connectes en meme temps (partage ngrok) ne s'ecrasent plus ;
  - toute exception du processus est ecrite dans le fichier resultat,
    la page n'attend plus indefiniment sur "EN_COURS" ;
  - ecriture atomique du resultat (pas de lecture d'un texte a moitie ecrit).
"""
import os
import sys
import json
import time
import uuid
import pathlib
import tempfile
import subprocess

BASE_DIR   = pathlib.Path(__file__).resolve().parent.parent
DOSSIER    = pathlib.Path(tempfile.gettempdir()) / "ins_ia_generations"
WORKER     = pathlib.Path(__file__).resolve().parent / "generation_worker.py"
DELAI_MAX  = 30 * 60          # au-dela : generation consideree comme bloquee
EN_COURS   = "EN_COURS"


def _chemins(job_id: str):
    return DOSSIER / f"{job_id}_entree.json", DOSSIER / f"{job_id}_sortie.txt"


def lancer_generation(type_pub: str, periode: str, donnees: str,
                      contexte: str, langue: str = "Francais",
                      freq: str = None):
    """
    Lance la generation en arriere-plan.
    Retourne (job_id, processus) a conserver dans st.session_state.
    """
    DOSSIER.mkdir(parents=True, exist_ok=True)
    job_id = f"{type_pub}_{uuid.uuid4().hex[:10]}"
    entree, sortie = _chemins(job_id)
    entree.write_text(json.dumps({
        "type_pub": type_pub, "periode": periode, "donnees": donnees,
        "contexte": contexte, "langue": langue, "freq": freq,
        "debut": time.time(),
    }, ensure_ascii=False), encoding="utf-8")
    sortie.write_text(EN_COURS, encoding="utf-8")
    proc = subprocess.Popen(
        [sys.executable, str(WORKER), str(entree), str(sortie)],
        cwd=str(BASE_DIR),
    )
    return job_id, proc


def etat_generation(job_id: str, proc=None):
    """
    Retourne (etat, contenu, secondes_ecoulees) avec etat parmi :
    "aucune", "en_cours", "pret", "erreur".
    """
    if not job_id:
        return "aucune", "", 0
    entree, sortie = _chemins(job_id)
    if not sortie.exists():
        return "aucune", "", 0
    try:
        debut = json.loads(entree.read_text(encoding="utf-8")).get("debut", time.time())
    except Exception:
        debut = time.time()
    duree = int(time.time() - debut)

    contenu = sortie.read_text(encoding="utf-8").strip()
    if contenu == EN_COURS:
        if proc is not None and proc.poll() is not None:
            nettoyer(job_id)
            return "erreur", "[Le processus de génération s'est arrêté sans résultat.]", duree
        if duree > DELAI_MAX:
            nettoyer(job_id)
            return "erreur", "[Délai dépassé : vérifiez qu'Ollama est lancé (ollama serve).]", duree
        return "en_cours", "", duree

    nettoyer(job_id)
    if not contenu or contenu.startswith("["):
        return "erreur", contenu or "[Réponse vide]", duree
    return "pret", contenu, duree


def nettoyer(job_id: str):
    for p in _chemins(job_id):
        try:
            p.unlink(missing_ok=True)
        except Exception:
            pass
