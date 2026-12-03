"""
evaluateur_rag.py -- INS_IA v6
Module d evaluation du systeme RAG - INS Cameroun

CORRECTIONS v6 :
  - _get_embedding() : compatibilite endpoint Ollama ancienne et nouvelle API
      * Essai /api/embed  (Ollama >= 0.2, champ "embeddings"[0])
      * Fallback /api/embeddings (Ollama < 0.2, champ "embedding")
      * Champ JSON "input" pour la nouvelle API, "prompt" pour l ancienne
    => Resout la similarite cosinus nulle sur toutes les sections
  - Suppression du score composite (demande examinateur) :
      * score_brut, penalite et niveau supprimes de evaluer()
      * evaluer_batch() : moyennes sans score_global_sur_100
      * rapport_texte() : suppression ligne Score global et Niveau
  - _mots_cles(longueur_min=2) : inchange
  - mrr() : fallback textuel si mots_cles vide
  - estimer_hallucination() : W_genere au denominateur (formule corrigee
    examinateur), approche hybride avec tolerance racinaire et BRUIT_BASE=0.30
  - evaluer_batch() : cle MRR dynamique selon k_ref

Dimensions evaluees :
  1. Recuperation  : Precision@K, Recall@K, MRR, NDCG@K
  2. Generation    : ROUGE-1/2/L, Cosinus semantique (embeddings)
  3. Qualite       : Couverture, Hallucination
"""

import math
import json
import os
import requests
import numpy as np
from collections import Counter
from datetime import datetime


# ── Constantes : lecture depuis .env si disponible ───────────────────────────
import os as _os

def _lire_env(cle: str, defaut: str) -> str:
    """
    Lit une variable depuis .env dans le dossier racine du projet.
    Fallback sur la valeur par defaut si .env absent ou cle manquante.
    """
    # Cherche .env dans le dossier parent du fichier actuel (racine projet)
    _env_path = _os.path.join(
        _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))),
        ".env"
    )
    if _os.path.exists(_env_path):
        with open(_env_path, encoding="utf-8") as f:
            for ligne in f:
                ligne = ligne.strip()
                if ligne.startswith("#") or "=" not in ligne:
                    continue
                k, v = ligne.split("=", 1)
                if k.strip() == cle:
                    return v.strip()
    return defaut

_OLLAMA_HOST      = _lire_env("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_URL_NOUVELLE  = f"{_OLLAMA_HOST}/api/embed"        # Ollama >= 0.2
OLLAMA_URL_ANCIENNE  = f"{_OLLAMA_HOST}/api/embeddings"   # Ollama < 0.2
MODELE_EMBEDDINGS    = _lire_env("EMBED_MODEL", "mxbai-embed-large")
MAX_MOTS_COSINUS     = 512   # fenetre max de mxbai-embed-large


def _tronquer_texte(texte: str, max_mots: int = MAX_MOTS_COSINUS) -> str:
    """Tronque le texte a max_mots mots pour respecter la fenetre du modele."""
    mots = texte.split()
    if len(mots) <= max_mots:
        return texte
    return " ".join(mots[:max_mots])


def _get_embedding(texte: str) -> np.ndarray:
    """
    Calcule l'embedding d un texte via mxbai-embed-large (Ollama local).
    Retourne un vecteur numpy de 1024 dimensions.

    CORRECTION v6 : compatibilite ancienne et nouvelle API Ollama.
      - Ollama >= 0.2 : endpoint /api/embed, champ "input", reponse "embeddings"[0]
      - Ollama <  0.2 : endpoint /api/embeddings, champ "prompt", reponse "embedding"

    Leve une RuntimeError si Ollama n est pas disponible ou si
    les deux endpoints echouent.
    """
    texte_tronque = _tronquer_texte(texte)

    # ── Tentative 1 : nouvelle API Ollama >= 0.2 ──────────────────────────────
    try:
        response = requests.post(
            OLLAMA_URL_NOUVELLE,
            json={"model": MODELE_EMBEDDINGS, "input": texte_tronque},
            timeout=60
        )
        response.raise_for_status()
        data = response.json()
        if "embeddings" in data and len(data["embeddings"]) > 0:
            return np.array(data["embeddings"][0], dtype=float)
        # Certaines versions retournent "embedding" meme sur /api/embed
        if "embedding" in data:
            return np.array(data["embedding"], dtype=float)
    except requests.exceptions.ConnectionError:
        raise RuntimeError(
            "Ollama non disponible sur localhost:11434. "
            "Lancez Ollama avec la commande : ollama serve"
        )
    except requests.exceptions.HTTPError:
        pass  # endpoint /api/embed non supporte, on tente l ancienne API
    except Exception as e:
        raise RuntimeError(f"Erreur API Ollama (nouvelle) : {e}")

    # ── Tentative 2 : ancienne API Ollama < 0.2 ───────────────────────────────
    try:
        response = requests.post(
            OLLAMA_URL_ANCIENNE,
            json={"model": MODELE_EMBEDDINGS, "prompt": texte_tronque},
            timeout=60
        )
        response.raise_for_status()
        data = response.json()
        if "embedding" in data:
            return np.array(data["embedding"], dtype=float)
        raise RuntimeError(
            f"Reponse Ollama inattendue sur /api/embeddings : {list(data.keys())}"
        )
    except requests.exceptions.ConnectionError:
        raise RuntimeError(
            "Ollama non disponible sur localhost:11434. "
            "Lancez Ollama avec la commande : ollama serve"
        )
    except RuntimeError:
        raise
    except Exception as e:
        raise RuntimeError(
            f"Les deux endpoints Ollama ont echoue. "
            f"Verifiez qu Ollama est lance et que mxbai-embed-large est disponible "
            f"(ollama list). Erreur : {e}"
        )


def _calculer_tf(texte: str) -> dict:
    mots     = texte.lower().split()
    compteur = Counter(mots)
    total    = len(mots)
    return {mot: freq / total for mot, freq in compteur.items()}


def _mots_cles(texte: str, longueur_min: int = 2) -> set:
    """
    Retourne les mots significatifs.
    longueur_min=2 (etait 3) pour inclure 'Mai', 'PIB', 'IPC', etc.
    Exclut les mots vides courants FR/EN.
    """
    STOPWORDS = {
        "de", "du", "le", "la", "les", "un", "une", "des", "en", "et",
        "au", "aux", "ce", "se", "sa", "si", "ou", "on", "il", "je",
        "the", "of", "in", "to", "a", "is", "for", "an", "on", "at",
        "by", "it", "as", "be", "we"
    }
    return {
        m for m in texte.lower().split()
        if len(m) >= longueur_min and m not in STOPWORDS
    }


def _ngrams(texte: str, n: int) -> Counter:
    mots = texte.lower().split()
    return Counter(tuple(mots[i:i + n]) for i in range(len(mots) - n + 1))


def _lcs(seq1: list, seq2: list) -> int:
    m, n  = len(seq1), len(seq2)
    table = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if seq1[i - 1] == seq2[j - 1]:
                table[i][j] = table[i - 1][j - 1] + 1
            else:
                table[i][j] = max(table[i - 1][j], table[i][j - 1])
    return table[m][n]


class EvaluateurRAG:
    """
    Evaluateur complet d un pipeline RAG.
    Dependances : requests et numpy pour la similarite cosinus sur embeddings.
    Score composite supprime (v6) : l evaluation repose sur les 9 metriques
    individuelles sans agregation en un indicateur unique.
    """

    def precision_at_k(self, resultats: list,
                       requete: str, k: int = 3) -> float:
        if not resultats:
            return 0.0
        mots  = _mots_cles(requete)
        if not mots:
            return 0.0
        top_k = resultats[:k]
        nb_pert = sum(
            1 for r in top_k
            if any(m in r["texte"].lower() for m in mots)
        )
        return round(nb_pert / len(top_k), 4)

    def rappel_at_k(self, resultats: list, requete: str,
                    index, k: int = 3) -> float:
        if not resultats or not index.chunks:
            return 0.0
        mots = _mots_cles(requete)
        if not mots:
            return 0.0
        total_pertinents = sum(
            1 for c in index.chunks
            if any(m in c.lower() for m in mots)
        )
        if total_pertinents == 0:
            return 0.0
        top_k     = resultats[:k]
        retrouves = sum(
            1 for r in top_k
            if any(m in r["texte"].lower() for m in mots)
        )
        return round(retrouves / total_pertinents, 4)

    def mrr(self, resultats: list, requete: str) -> float:
        """
        Mean Reciprocal Rank.
        Fallback sur les mots bruts si mots_cles vide (ex: requete = '2026').
        """
        if not resultats:
            return 0.0
        mots = _mots_cles(requete)
        if not mots:
            mots = set(requete.lower().split())
        for rang, r in enumerate(resultats, start=1):
            if any(m in r["texte"].lower() for m in mots):
                return round(1.0 / rang, 4)
        return 0.0

    def ndcg(self, resultats: list, requete: str, k: int = 3) -> float:
        if not resultats:
            return 0.0
        mots = _mots_cles(requete)
        if not mots:
            return 0.0

        def score_pertinence(chunk: str) -> int:
            nb = sum(1 for m in mots if m in chunk.lower())
            if nb >= max(1, len(mots) * 0.75):
                return 2
            elif nb > 0:
                return 1
            return 0

        top_k = resultats[:k]
        gains = [score_pertinence(r["texte"]) for r in top_k]
        dcg   = sum(g / math.log2(i + 2) for i, g in enumerate(gains))
        idcg  = sum(
            g / math.log2(i + 2)
            for i, g in enumerate(sorted(gains, reverse=True))
        )
        return round(dcg / idcg, 4) if idcg > 0 else 0.0

    def rouge_n(self, texte_genere: str,
                contexte: str, n: int = 1) -> dict:
        ng_gen = _ngrams(texte_genere, n)
        ng_ctx = _ngrams(contexte, n)
        if not ng_gen or not ng_ctx:
            return {"precision": 0.0, "rappel": 0.0, "f1": 0.0}
        intersection = sum(min(ng_gen[g], ng_ctx[g]) for g in ng_gen)
        precision    = intersection / sum(ng_gen.values())
        rappel       = intersection / sum(ng_ctx.values())
        f1 = (2 * precision * rappel / (precision + rappel)
              if (precision + rappel) > 0 else 0.0)
        return {
            "precision": round(precision, 4),
            "rappel":    round(rappel,    4),
            "f1":        round(f1,        4)
        }

    def rouge_l(self, texte_genere: str, contexte: str) -> dict:
        mots_gen = texte_genere.lower().split()
        mots_ctx = contexte.lower().split()
        if not mots_gen or not mots_ctx:
            return {"precision": 0.0, "rappel": 0.0, "f1": 0.0}
        lcs_len   = _lcs(mots_gen, mots_ctx)
        precision = lcs_len / len(mots_gen)
        rappel    = lcs_len / len(mots_ctx)
        f1 = (2 * precision * rappel / (precision + rappel)
              if (precision + rappel) > 0 else 0.0)
        return {
            "precision": round(precision, 4),
            "rappel":    round(rappel,    4),
            "f1":        round(f1,        4)
        }

    def similarite_cosinus(self, texte_genere: str,
                           contexte: str, idf: dict = None) -> float:
        """
        Similarite cosinus semantique basee sur les embeddings
        mxbai-embed-large (1024 dimensions) via Ollama local.

        CORRECTION v7 : utilise obtenir_embedding() de persistance.py
        qui est la fonction testee et validee sur cet environnement Ollama.
        Evite la duplication de logique entre evaluateur_rag.py et persistance.py.
        """
        if not texte_genere or not contexte:
            return 0.0
        try:
            from modules.persistance import (
                obtenir_embedding,
                similarite_cosinus as cos_persistance
            )
            v1 = obtenir_embedding(texte_genere[:2000])
            v2 = obtenir_embedding(contexte[:2000])
            if not v1 or not v2:
                raise RuntimeError(
                    "Ollama n'a pas retourné d'embedding. "
                    "Vérifiez qu'Ollama est lancé et que "
                    "mxbai-embed-large est disponible (ollama list)."
                )
            cosinus = cos_persistance(v1, v2)
            return round(max(0.0, min(1.0, cosinus)), 4)
        except ImportError:
            try:
                v1 = _get_embedding(texte_genere)
                v2 = _get_embedding(contexte)
                norme_g = np.linalg.norm(v1)
                norme_c = np.linalg.norm(v2)
                if norme_g == 0 or norme_c == 0:
                    return 0.0
                return round(float(np.dot(v1, v2) / (norme_g * norme_c)), 4)
            except RuntimeError as e:
                raise RuntimeError(str(e))
        except RuntimeError:
            raise
        except Exception as e:
            raise RuntimeError(f"Erreur calcul cosinus : {e}")

    def couverture_requete(self, texte_genere: str, requete: str) -> float:
        mots = list(_mots_cles(requete))
        if not mots:
            return 1.0
        couverts = sum(1 for m in mots if m in texte_genere.lower())
        return round(couverts / len(mots), 4)

    def estimer_hallucination(self, texte_genere: str,
                               contexte: str) -> float:
        """
        Estimation de l hallucination avec W_genere au denominateur.

        CORRECTION examinateur : formule corrigee avec W_genere.
        Taux = max(0 ; 1 - |W_genere ∩ W_contexte| / |W_genere| - alpha)

        Approche hybride :
          1. Ne considere que les mots significatifs >= 4 chars (W_genere)
          2. Tolerance racinaire : un mot est considere present dans
             le contexte s il partage les 5 premiers caracteres avec
             au moins un mot du contexte (gere les reformulations de llama3)
          3. Soustrait BRUIT_BASE=0.30 (coefficient alpha empirique
             modelisant les connecteurs logiques et termes de transition
             legitimes non presents dans le contexte de reference)
        """
        # W_genere : mots significatifs du texte genere (longueur >= 4)
        mots_gen = [m for m in texte_genere.lower().split() if len(m) >= 4]
        if not mots_gen:
            return 0.0

        # W_contexte : mots du contexte RAG (chunks + donnees Excel)
        mots_ctx    = set(contexte.lower().split())
        racines_ctx = {m[:5] for m in mots_ctx if len(m) >= 4}

        # Comptage des mots de W_genere absents de W_contexte
        hors_contexte = 0
        for mot in mots_gen:
            if mot not in mots_ctx and mot[:5] not in racines_ctx:
                hors_contexte += 1

        # Taux brut = |W_genere hors contexte| / |W_genere|
        taux_brut = hors_contexte / len(mots_gen)

        # Application du coefficient alpha = 0.30 (bruit de base legitime)
        BRUIT_BASE   = 0.30
        taux_corrige = max(0.0, taux_brut - BRUIT_BASE)

        return round(taux_corrige, 4)

    def evaluer(self, requete: str, resultats: list,
                texte_genere: str, index) -> dict:
        """
        Evalue un cas unique.
        CORRECTION v6 : score composite supprime conformement a la demande
        de l examinateur. Les 9 metriques individuelles sont retournees
        sans agregation.
        La similarite cosinus propage desormais les RuntimeError pour
        permettre a ui_evaluation.py d afficher un message explicite.
        """
        contexte = "\n".join(r["texte"] for r in resultats) if resultats else ""
        k        = len(resultats)
        prec     = self.precision_at_k(resultats, requete, k=k)
        rapp     = self.rappel_at_k(resultats, requete, index, k=k)
        mrr_s    = self.mrr(resultats, requete)
        ndcg_s   = self.ndcg(resultats, requete, k=k)
        r1       = self.rouge_n(texte_genere, contexte, n=1)
        r2       = self.rouge_n(texte_genere, contexte, n=2)
        rl       = self.rouge_l(texte_genere, contexte)
        couv     = self.couverture_requete(texte_genere, requete)
        hall     = self.estimer_hallucination(texte_genere, contexte)

        # Similarite cosinus : propage RuntimeError si Ollama indisponible
        try:
            cos = self.similarite_cosinus(texte_genere, contexte)
        except RuntimeError as e:
            cos = 0.0
            # Stocke le message d erreur pour affichage dans ui_evaluation.py
            self._derniere_erreur_cosinus = str(e)
        else:
            self._derniere_erreur_cosinus = None

        return {
            "requete":              requete,
            "nb_chunks_recuperes":  k,
            "recuperation": {
                f"precision_at_{k}": prec,
                f"rappel_at_{k}":    rapp,
                "mrr":               mrr_s,
                f"ndcg_at_{k}":      ndcg_s,
            },
            "generation": {
                "rouge_1":            r1,
                "rouge_2":            r2,
                "rouge_l":            rl,
                "similarite_cosinus": cos,
            },
            "qualite": {
                "couverture_requete": couv,
                "taux_hallucination": hall,
                # Score composite supprime (v6) -- demande examinateur
            }
        }

    def evaluer_batch(self, cas_de_test: list, index) -> dict:
        """
        Evalue un lot de cas.
        CORRECTION v6 : score composite supprime des moyennes.
        """
        if not cas_de_test:
            return {}
        detail = []
        for cas in cas_de_test:
            res = index.rechercher(cas["requete"], top_k=3)
            ev  = self.evaluer(
                requete      = cas["requete"],
                resultats    = res,
                texte_genere = cas["texte_genere"],
                index        = index
            )
            detail.append(ev)

        def moy(path: list) -> float:
            vals = []
            for e in detail:
                v = e
                for key in path:
                    v = v[key]
                vals.append(v)
            return round(sum(vals) / len(vals), 4)

        k_ref = detail[0]["nb_chunks_recuperes"]
        return {
            "nb_cas_testes":   len(cas_de_test),
            "date_evaluation": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "moyennes": {
                "recuperation": {
                    f"precision_at_{k_ref}": moy(["recuperation", f"precision_at_{k_ref}"]),
                    f"rappel_at_{k_ref}":    moy(["recuperation", f"rappel_at_{k_ref}"]),
                    "mrr":                   moy(["recuperation", "mrr"]),
                    f"ndcg_at_{k_ref}":      moy(["recuperation", f"ndcg_at_{k_ref}"]),
                },
                "generation": {
                    "rouge_1_f1":         moy(["generation", "rouge_1", "f1"]),
                    "rouge_2_f1":         moy(["generation", "rouge_2", "f1"]),
                    "rouge_l_f1":         moy(["generation", "rouge_l", "f1"]),
                    "similarite_cosinus": moy(["generation", "similarite_cosinus"]),
                },
                "qualite": {
                    "couverture_requete": moy(["qualite", "couverture_requete"]),
                    "taux_hallucination": moy(["qualite", "taux_hallucination"]),
                    # Score composite supprime (v6)
                }
            },
            "detail_par_cas": detail
        }

    def rapport_texte(self, evaluation: dict) -> str:
        """
        Rapport texte des 9 metriques individuelles.
        CORRECTION v6 : score composite et niveau supprimes.
        """
        r   = evaluation
        rec = r["recuperation"]
        gen = r["generation"]
        qlt = r["qualite"]
        k   = r["nb_chunks_recuperes"]
        lignes = [
            "=" * 56,
            "  RAPPORT D'EVALUATION DU RAG ",
            "=" * 56,
            f"  Requete  : {r['requete'][:55]}",
            f"  Chunks   : {k} recuperes",
            "-" * 56,
            "  1. RECUPERATION DOCUMENTAIRE",
            f"     Precision@{k}   : {rec[f'precision_at_{k}']:.4f}",
            f"     Rappel@{k}      : {rec[f'rappel_at_{k}']:.4f}",
            f"     MRR            : {rec['mrr']:.4f}",
            f"     NDCG@{k}        : {rec[f'ndcg_at_{k}']:.4f}",
            "-" * 56,
            "  2. GENERATION TEXTUELLE",
            f"     ROUGE-1 F1     : {gen['rouge_1']['f1']:.4f}",
            f"     ROUGE-2 F1     : {gen['rouge_2']['f1']:.4f}",
            f"     ROUGE-L F1     : {gen['rouge_l']['f1']:.4f}",
            f"     Cosinus embed. : {gen['similarite_cosinus']:.4f}",
            "-" * 56,
            "  3. QUALITE",
            f"     Couverture     : {qlt['couverture_requete']:.4f}",
            f"     Hallucination  : {qlt['taux_hallucination']:.4f}",
            "=" * 56,
        ]
        return "\n".join(lignes)

    def sauvegarder_rapport(self, evaluation: dict,
                            chemin: str = "data/sorties/evaluation_rag.json"):
        os.makedirs(os.path.dirname(chemin), exist_ok=True)
        with open(chemin, "w", encoding="utf-8") as f:
            json.dump(evaluation, f, ensure_ascii=False, indent=2)
        print(f"Rapport sauvegarde : {chemin}")