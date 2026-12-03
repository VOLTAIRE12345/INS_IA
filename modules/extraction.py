"""
extraction.py
Lecture des fichiers Excel et conversion en texte pour le RAG - INS_IA
Gestion automatique :
- Fichiers avec stylesheet corrompue (calamine)
- Lignes vides en debut de fichier (detection automatique du header)
- Valeurs NaN, Inf, colonnes mixtes
"""

import pandas as pd
import numpy as np
from io import BytesIO


def _nettoyer_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Remplace NaN/Inf par vide et convertit en string."""
    df = df.replace([np.nan, np.inf, -np.inf], "")
    for col in df.columns:
        if df[col].dtype == object:
            df[col] = df[col].astype(str).replace(
                {"nan": "", "None": "", "inf": "", "-inf": ""}
            )
    return df


def _detecter_header(source, engine: str) -> int:
    """
    Detecte la premiere ligne non-vide du fichier.
    Retourne l'index a utiliser comme header (0-based).
    """
    try:
        source.seek(0) if hasattr(source, "seek") else None
        df_brut = pd.read_excel(source, engine=engine, header=None, nrows=20)
        for i, row in df_brut.iterrows():
            if row.notna().sum() >= 2:
                return i
    except Exception:
        pass
    return 0


def lire_excel(fichier) -> dict:
    """
    Lit un fichier Excel et retourne {nom_feuille: DataFrame}.
    Detecte automatiquement les lignes vides en debut de fichier.
    Essaie plusieurs moteurs pour les fichiers corrompus.
    """
    if hasattr(fichier, "read"):
        contenu = fichier.read()
        nom_f   = getattr(fichier, "name", "fichier.xlsx")
    else:
        with open(fichier, "rb") as f:
            contenu = f.read()
        nom_f = str(fichier)

    ext    = nom_f.lower().split(".")[-1]
    source = BytesIO(contenu)

    # Ordre des moteurs
    moteurs = (["xlrd", "openpyxl", "calamine"] if ext == "xls"
               else ["calamine", "openpyxl", "xlrd"])

    derniere_erreur = None

    for moteur in moteurs:
        try:
            source.seek(0)

            # Detecter le header (lignes vides en debut)
            header_row = _detecter_header(source, moteur)
            source.seek(0)

            xls  = pd.ExcelFile(source, engine=moteur)
            dfs  = {}

            for feuille in xls.sheet_names:
                try:
                    source.seek(0)
                    df = pd.read_excel(
                        source,
                        sheet_name=feuille,
                        engine=moteur,
                        header=header_row
                    )
                    df = _nettoyer_dataframe(df)
                    # Supprimer lignes entierement vides
                    df = df[df.apply(
                        lambda r: any(str(v).strip() not in ("", "nan", "None")
                                      for v in r), axis=1
                    )]
                    if not df.empty:
                        dfs[str(feuille)] = df
                except Exception:
                    continue

            if dfs:
                return dfs

        except Exception as e:
            derniere_erreur = e
            continue

    # Dernier recours : lecture ZIP directe
    try:
        import zipfile, re
        source.seek(0)
        with zipfile.ZipFile(source) as z:
            shared_strings = []
            if "xl/sharedStrings.xml" in z.namelist():
                xml = z.read("xl/sharedStrings.xml").decode("utf-8", errors="ignore")
                shared_strings = re.findall(r'<t[^>]*>(.*?)</t>', xml)

            sheets = sorted([n for n in z.namelist()
                             if n.startswith("xl/worksheets/sheet")])
            dfs = {}
            for i, chemin in enumerate(sheets[:8]):
                xml_data = z.read(chemin).decode("utf-8", errors="ignore")
                rows_xml = re.findall(r'<row[^>]*>(.*?)</row>', xml_data, re.DOTALL)
                tableau  = []
                for row_xml in rows_xml:
                    cells = re.findall(r'<c[^>]*>(.*?)</c>', row_xml, re.DOTALL)
                    ligne = []
                    for cell in cells:
                        t_attr = re.search(r't="([^"]*)"', cell.split('>')[0] if '>' in cell else '')
                        val_m  = re.search(r'<v>(.*?)</v>', cell)
                        if val_m:
                            v = val_m.group(1)
                            if t_attr and t_attr.group(1) == 's':
                                try:
                                    v = shared_strings[int(v)]
                                except Exception:
                                    pass
                            ligne.append(v)
                        else:
                            ligne.append("")
                    if any(v.strip() for v in ligne):
                        tableau.append(ligne)

                if tableau:
                    max_cols = max(len(r) for r in tableau)
                    tableau  = [r + [""] * (max_cols - len(r)) for r in tableau]
                    df       = pd.DataFrame(tableau[1:], columns=tableau[0])
                    df       = _nettoyer_dataframe(df)
                    if not df.empty:
                        dfs[f"Feuille{i+1}"] = df

            if dfs:
                return dfs
    except Exception:
        pass

    raise ValueError(
        f"Impossible de lire le fichier. Dernière erreur : {derniere_erreur}. "
        "Conseil : ouvrez le fichier dans Excel et re-enregistrez-le en .xlsx."
    )


def dataframe_vers_texte(df: pd.DataFrame, nom: str = "") -> str:
    """Convertit un DataFrame en texte pour le prompt LLM."""
    df_propre = _nettoyer_dataframe(df.copy())
    lignes    = []

    if nom:
        lignes.append(f"Tableau : {nom}")

    cols = [str(c) for c in df_propre.columns]
    lignes.append(" | ".join(cols))
    lignes.append("-" * min(80, len(" | ".join(cols))))

    for _, row in df_propre.head(50).iterrows():
        valeurs = []
        for v in row:
            val = str(v).strip()
            valeurs.append("-" if val in ("", "nan", "None") else val)
        lignes.append(" | ".join(valeurs))

    if len(df) > 50:
        lignes.append(f"... ({len(df) - 50} lignes supplementaires)")

    return "\n".join(lignes)
