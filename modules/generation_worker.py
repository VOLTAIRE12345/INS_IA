"""
generation_worker.py -- INS_IA
Processus de generation lance par generation_async.lancer_generation().
Usage : python generation_worker.py <entree.json> <sortie.txt>
"""
import os
import sys
import json

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

FONCTIONS_FR = {
    "prix":              "generer_bulletin_prix",
    "conjoncture":       "generer_note_conjoncture",
    "ippi":              "generer_note_ippi",
    "ipi":               "generer_note_ipi",
    "comptes_nationaux": "generer_comptes_nationaux",
    "commerce":          "generer_note_commerce",
}


def _ecrire(chemin: str, texte: str):
    tmp = chemin + ".part"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(texte)
    os.replace(tmp, chemin)          # ecriture atomique


def main():
    entree, sortie = sys.argv[1], sys.argv[2]
    try:
        with open(entree, encoding="utf-8") as f:
            d = json.load(f)
        from modules import generation_texte as g
        if d.get("langue") == "English":
            texte = g.generer_en(d["type_pub"], d["periode"], d["donnees"], d["contexte"])
        else:
            fn = getattr(g, FONCTIONS_FR[d["type_pub"]])
            if d["type_pub"] == "conjoncture" and d.get("freq"):
                texte = fn(d["periode"], d["donnees"], d["contexte"], freq=d["freq"])
            else:
                texte = fn(d["periode"], d["donnees"], d["contexte"])
        texte = (texte or "").strip() or "[Réponse vide du modèle]"
    except Exception as e:
        texte = f"[Erreur de génération : {type(e).__name__} : {e}]"
    _ecrire(sortie, texte)


if __name__ == "__main__":
    main()
