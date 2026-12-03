"""
generation_texte.py -- INS_IA v4
Modele : llama3:8b (Ollama local)
CORRECTIONS v4 :
  - MAX_DONNEES  300 -> 500  : plus de donnees Excel transmises
  - MAX_CONTEXTE 200 -> 400  : contexte RAG mxbai moins tronque
  - MAX_TOKENS   600 -> 1200 : publications completes 4 sections
  - num_ctx     2048 -> 4096 : fenetre llama3:8b avec 16 Go RAM
  - keep_alive   "0" -> "300": garde llama3 charge 5 min
  - stop  3 sauts -> 4 sauts : evite arret premature
  - SYSTEM FR/EN : instruction anti-hallucination explicite
  - generer_chapitre_annuaire() et generer_introduction_annuaire()
    retirees : module annuaire supprime du prototype
Confidentialite totale : zero appel cloud
"""
import requests, os, json
from dotenv import load_dotenv
load_dotenv()

OLLAMA_HOST  = os.getenv("OLLAMA_HOST",  "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3:8b")

MAX_DONNEES  = 500
MAX_CONTEXTE = 400
MAX_TOKENS   = 1200

PARAMS = {
    "num_predict":    MAX_TOKENS,
    "temperature":    0.1,
    "top_p":          0.85,
    "top_k":          30,
    "num_ctx":        4096,
    "repeat_penalty": 1.2,
    "keep_alive":     "300",
    "stop":           ["\n\n\n\n"],
}

SYSTEM_FR = (
    "Tu es un statisticien expert de l Institut National de la Statistique "
    "du Cameroun (INS). Tu rediges des publications statistiques officielles "
    "en francais, dans un style academique et factuel. "
    "REGLE ABSOLUE : utilise UNIQUEMENT les donnees et chiffres fournis dans le prompt. "
    "Si une donnee n est pas dans le prompt, ecris 'donnee non disponible' "
    "au lieu d inventer un chiffre. "
    "Ne complete jamais avec des informations issues de ta memoire. "
    "Tu ne mentionnes jamais d autres pays sauf comparaison explicite dans les donnees."
)

SYSTEM_EN = (
    "You are an expert statistician at the National Institute of Statistics "
    "of Cameroon (INS). You write official statistical publications in English, "
    "in an academic and factual style. "
    "ABSOLUTE RULE: use ONLY the data and figures provided in the prompt. "
    "If a figure is not in the prompt, write 'data not available' "
    "instead of inventing a number. "
    "Do not complete with invented or memorized information. "
    "Only mention other countries when explicitly comparing with provided data."
)



def _tronquer(texte: str, max_mots: int) -> str:
    mots = texte.split()
    if len(mots) <= max_mots:
        return texte
    return " ".join(mots[:max_mots]) + "..."


def _prompt_systeme_actif(type_rapport: str, langue: str = "Francais") -> str:
    """
    Retourne le prompt systeme a utiliser pour ce type de rapport :
    le prompt personnalise enregistre en base (table
    prompts_personnalises, valide=TRUE) s'il existe, sinon
    SYSTEM_FR/SYSTEM_EN par defaut. Comportement inchange tant
    qu'aucun agent n'a enregistre de personnalisation -- preserve la
    reproductibilite des generations deja mesurees.
    """
    if type_rapport:
        try:
            from modules.database import charger_prompt_personnalise
            perso = charger_prompt_personnalise(type_rapport)
            if perso and perso.get("prompt_systeme"):
                return perso["prompt_systeme"]
        except Exception as e:
            print(f"[prompt personnalise] non charge, prompt par defaut utilise : {e}")
    return SYSTEM_EN if langue == "English" else SYSTEM_FR


def _appeler_ollama(prompt: str, system: str = None,
                    langue: str = "Francais", type_rapport: str = None) -> str:
    """
    CORRECTIF : si `system` n'est pas fourni explicitement, le prompt
    systeme est resolu via _prompt_systeme_actif() -- personnalisable
    par type_rapport depuis l'interface (table prompts_personnalises),
    avec repli automatique sur SYSTEM_FR/SYSTEM_EN si rien n'a ete
    personnalise.
    """
    _sys = system or _prompt_systeme_actif(type_rapport, langue)
    try:
        payload = {
            "model":   OLLAMA_MODEL,
            "prompt":  prompt,
            "system":  _sys,
            "stream":  True,
            "options": PARAMS,
        }
        resp = requests.post(
            f"{OLLAMA_HOST}/api/generate",
            json=payload, stream=True, timeout=600
        )
        if resp.status_code != 200:
            return f"[Erreur Ollama {resp.status_code}]"
        texte_final = ""
        for line in resp.iter_lines():
            if line:
                try:
                    obj = json.loads(line)
                    texte_final += obj.get("response", "")
                    if obj.get("done"):
                        break
                except Exception:
                    continue
        result = texte_final.strip()
        return result if result else (
            "[Reponse vide, vérifier que llama3:8b est charge : "
            "ollama pull llama3:8b]"
        )
    except requests.exceptions.Timeout:
        return "[Timeout,llama3:8b trop lent. Fermez d'autres programmes et réessayez.]"
    except Exception as e:
        return f"[Erreur : {e}]"


# ---------------------------------------------------------------------------
# Modeles de prompt par defaut (editables par l'expert INS depuis
# Administration > Prompts). Variables disponibles :
#   {periode}  {donnees}  {contexte}  {frequence}
# Si rien n'est personnalise, ces modeles sont utilises tels quels :
# le comportement est identique a la version precedente.
# ---------------------------------------------------------------------------
PROMPTS_DEFAUT = {
    "prix": """Redige le Bulletin Mensuel des Prix a la Consommation (IPC) pour {periode} au Cameroun.

Donnees IPC fournies (utilise UNIQUEMENT ces chiffres) :
{donnees}

Reference style INS :
{contexte}

Structure (2-3 paragraphes par section) :
## Situation generale de l inflation
## Analyse par poste de consommation
## Disparites regionales
## Conclusion

Bulletin :""",

    "conjoncture": """Redige la Note de Conjoncture Economique {frequence} pour {periode} au Cameroun.

Indicateurs fournis (utilise UNIQUEMENT ces donnees) :
{donnees}

Reference INS :
{contexte}

Structure (2-3 paragraphes par section) :
## Situation economique generale
## Secteur reel
## Finances publiques et secteur exterieur
## Perspectives

Note :""",

    "ippi": """Redige la Note d Analyse de l IPPI (Indice des Prix a la Production Industrielle) du {periode} au Cameroun.

=== DONNEES IPPI (source unique autorisee) ===
Structure des donnees disponibles :
- Indices base 100 en 2016 par branche d activite pour plusieurs trimestres consecutifs
- Branches couvertes : Industries extractives, Extraction d hydrocarbures, Industries manufacturieres, Agro-alimentaire, Industries textiles, et autres branches
- Colonnes de variation : GLISSEMENT ANNUEL (trimestre courant vs meme trimestre annee precedente) et GLISSEMENT TRIMESTRIEL (trimestre courant vs trimestre precedent)

Donnees fournies :
{donnees}

=== STYLE DE REFERENCE INS ===
{contexte}

INSTRUCTIONS :
- Cite chaque indice avec sa branche et son trimestre exact
- Utilise les colonnes GLISSEMENT ANNUEL et GLISSEMENT TRIMESTRIEL telles quelles sans recalculer
- Identifie les branches en hausse et en baisse en te basant uniquement sur les glissements fournis
- N invente aucun chiffre absent des tableaux

Structure obligatoire (2-3 paragraphes par section) :
## Evolution globale de l IPPI
## Analyse par branche d activite
## Comparaison avec la periode precedente

Note :""",

    "ipi": """Redige la Note d Analyse de l IPI (Indice de la Production Industrielle) du {periode} au Cameroun.

Donnees IPI (utilise UNIQUEMENT ces chiffres) :
{donnees}

Reference INS :
{contexte}

Structure (2-3 paragraphes par section) :
## Evolution de la production industrielle
## Contributions sectorielles
## Perspectives

Note :""",

    "comptes_nationaux": """Redige la Note d Analyse des Comptes Nationaux Trimestriels du {periode} au Cameroun.

=== DONNEES OFFICIELLES INS (source unique autorisee) ===
Structure des donnees disponibles :
- PIB en volume chaine par secteur d activite : secteur primaire, secondaire, tertiaire avec valeurs en milliards FCFA et taux de variation
- PIB courant par secteur avec deflateurs implicites
- PIB en volume par composante de la demande : Consommation Finale, FBCF, Exportations, Importations avec valeurs en milliards FCFA et taux de variation
- PIB courant par composante avec deflateurs
- Contributions a la croissance du PIB reel par composante en points de pourcentage

Donnees fournies :
{donnees}

=== STYLE DE REFERENCE INS ===
{contexte}

INSTRUCTIONS :
- Cite chaque valeur avec sa periode exacte et son unite (milliards FCFA ou pourcentage)
- Pour les variations, utilise les colonnes Var_ ou Def_ telles quelles sans recalculer
- Compare le trimestre courant avec le meme trimestre de l annee precedente en utilisant uniquement les valeurs presentes
- Pour la demande, cite Consommation Finale, FBCF et Exportations avec leurs valeurs et taux de variation exacts
- N invente aucun chiffre absent des tableaux fournis

Structure obligatoire (2-3 paragraphes par section) :
## Evolution du PIB global
## Contributions sectorielles (primaire, secondaire, tertiaire)
## Composantes de la demande (consommation, FBCF, exportations)
## Perspectives economiques

Note d analyse :""",

    "commerce": """Redige la Note Annuelle sur le Commerce Exterieur du Cameroun pour {periode}.

Donnees echanges commerciaux (utilise UNIQUEMENT ces chiffres) :
{donnees}

Reference INS :
{contexte}

Structure (2-3 paragraphes par section) :
## Balance commerciale
## Analyse des exportations par produit et partenaire
## Analyse des importations
## Evolution et tendances

Note :""",
}

VARIABLES_PROMPT = ["{periode}", "{donnees}", "{contexte}", "{frequence}"]


def prompt_defaut(type_rapport: str) -> str:
    """Modele de prompt par defaut (pour pre-remplir l'editeur)."""
    return PROMPTS_DEFAUT.get(type_rapport, "")


def _modele_actif(type_rapport: str) -> str:
    """Modele de consignes personnalise et valide, sinon le defaut."""
    try:
        from modules.database import charger_prompt_personnalise
        perso = charger_prompt_personnalise(type_rapport)
        if perso and (perso.get("consignes") or "").strip():
            return perso["consignes"]
    except Exception as e:
        print(f"[consignes personnalisees] non chargees : {e}")
    return PROMPTS_DEFAUT[type_rapport]


def construire_prompt(modele: str, periode: str, donnees: str,
                      contexte: str, frequence: str = "") -> str:
    """Remplace les variables du modele (insensible aux accolades des donnees)."""
    p = modele.replace("{periode}", str(periode)).replace("{frequence}", frequence)
    p = p.replace("{contexte}", contexte)
    p = p.replace("{donnees}", donnees)
    return p


def _generer(type_rapport: str, periode: str, donnees: str,
             contexte: str, frequence: str = "") -> str:
    d = _tronquer(donnees, MAX_DONNEES)
    c = _tronquer(contexte, MAX_CONTEXTE)
    prompt = construire_prompt(_modele_actif(type_rapport), periode, d, c, frequence)
    return _appeler_ollama(prompt, type_rapport=type_rapport)


def generer_bulletin_prix(periode: str, donnees: str, contexte: str) -> str:
    return _generer("prix", periode, donnees, contexte)


def generer_note_conjoncture(periode: str, donnees: str,
                              contexte: str, freq: str = "mensuelle") -> str:
    label = "mensuelle" if freq == "mensuelle" else "trimestrielle"
    return _generer("conjoncture", periode, donnees, contexte, label)


def generer_note_ippi(periode: str, donnees: str, contexte: str) -> str:
    return _generer("ippi", periode, donnees, contexte)


def generer_note_ipi(periode: str, donnees: str, contexte: str) -> str:
    return _generer("ipi", periode, donnees, contexte)


def generer_comptes_nationaux(periode: str, donnees: str, contexte: str) -> str:
    return _generer("comptes_nationaux", periode, donnees, contexte)


def generer_note_commerce(periode: str, donnees: str, contexte: str) -> str:
    return _generer("commerce", periode, donnees, contexte)


def generer_en(type_pub: str, periode: str,
               donnees: str, contexte: str) -> str:
    d = _tronquer(donnees,  MAX_DONNEES)
    c = _tronquer(contexte, MAX_CONTEXTE)
    prompts = {
        "prix": (
            f"Write the Monthly Consumer Price Bulletin for {periode} "
            f"(Cameroon NIS).\n"
            f"CPI Data (use ONLY these figures):\n{d}\n"
            f"Reference:\n{c}\n"
            f"Sections (2-3 paragraphs each): "
            f"Overall Inflation | By Category | Regional disparities | Conclusion\n"
            f"Bulletin:"
        ),
        "conjoncture": (
            f"Write the Economic Situation Brief for {periode} (Cameroon NIS).\n"
            f"Data (use ONLY these figures):\n{d}\n"
            f"Reference:\n{c}\n"
            f"Sections (2-3 paragraphs each): "
            f"General Situation | Real Sector | Public Finance | Outlook\n"
            f"Brief:"
        ),
        "ippi": (
            f"Write the IPPI Note for {periode} (Cameroon NIS).\n"
            f"Data (use ONLY these figures):\n{d}\n"
            f"Reference:\n{c}\n"
            f"Sections: Global IPPI | By Branch | Comparison\n"
            f"Note:"
        ),
        "ipi": (
            f"Write the IPI Note for {periode} (Cameroon NIS).\n"
            f"Data (use ONLY these figures):\n{d}\n"
            f"Reference:\n{c}\n"
            f"Sections: Industrial Production | Sectors | Outlook\n"
            f"Note:"
        ),
        "comptes_nationaux": (
            f"Write the Quarterly National Accounts Note for {periode} "
            f"(Cameroon NIS).\n"
            f"GDP data (use ONLY these figures):\n{d}\n"
            f"Reference:\n{c}\n"
            f"Sections: GDP Growth | Sector Contributions | Demand | Outlook\n"
            f"Note:"
        ),
        "commerce": (
            f"Write the Annual Foreign Trade Note for {periode} "
            f"(Cameroon NIS).\n"
            f"Trade data (use ONLY these figures):\n{d}\n"
            f"Reference:\n{c}\n"
            f"Sections: Trade Balance | Exports | Imports | Evolution\n"
            f"Note:"
        ),
    }
    prompt = prompts.get(
        type_pub,
        f"Write a statistical note for {periode} (Cameroon NIS). "
        f"Use ONLY the provided data:\n{d}"
    )
    return _appeler_ollama(prompt, langue="English", type_rapport=type_pub)
