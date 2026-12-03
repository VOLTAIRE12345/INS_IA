"""
graphiques.py -- INS_IA v3
Generation automatique de graphiques depuis les donnees Excel
pour insertion dans les exports Word et PDF.

CORRECTION v2 :
  - Remplace matplotlib par Plotly + Kaleido (rendu 100% local).
  - graphique_annuaire() et graphique_ica() retirees.

CORRECTION v3 :
  - Le type de graphique n'est plus fige : l'utilisateur choisit un
    style pour le panneau de tendance (gauche) et un style pour le
    panneau de comparaison (droite) via le parametre type_graphique.
    Voir TYPES_GRAPHIQUES pour les options disponibles (a utiliser
    dans un st.selectbox cote interface).

Necessite : pip install plotly "kaleido==0.2.1"
(la version 0.2.1 est requise : les versions >=1.0 de kaleido exigent
Chrome installe separement, ce qui casse le fonctionnement 100% local)
"""

import os
import tempfile
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Palette INS v4
VERT_INS    = "#1B5E20"
VERT_CLAIR  = "#4CAF50"
VERT_PALE   = "#C8E6C9"
JAUNE_INS   = "#F9A825"
ROUGE_INS   = "#C62828"
BLEU_INS    = "#1565C0"
GRIS_INS    = "#546E7A"
COULEURS    = [VERT_INS, JAUNE_INS, BLEU_INS, ROUGE_INS, GRIS_INS,
               "#6A1B9A", "#E65100", "#00838F", "#AD1457", "#2E7D32"]

LARGEUR_PX = 1300
HAUTEUR_PX = 500

TYPES_GRAPHIQUES = {
    "ligne_barres":    ("Courbe + Histogramme",      "ligne",  "barres"),
    "barres_barres":   ("Histogramme + Histogramme", "barres", "barres"),
    "aires_barres":    ("Aires + Histogramme",       "aires",  "barres"),
    "ligne_camembert": ("Courbe + Camembert",        "ligne",  "camembert"),
    "aires_camembert": ("Aires + Camembert",         "aires",  "camembert"),
}
TYPE_GRAPHIQUE_DEFAUT = "ligne_barres"


def _fig_double(titre_gauche: str, titre_droite: str, style_droite: str):
    specs = [[{"type": "xy"}, {"type": "domain" if style_droite == "camembert" else "xy"}]]
    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=(titre_gauche, titre_droite),
        horizontal_spacing=0.15,
        specs=specs
    )
    fig.update_layout(
        width=LARGEUR_PX, height=HAUTEUR_PX,
        plot_bgcolor="#FAFAFA", paper_bgcolor="white",
        font=dict(family="DejaVu Sans, Arial, sans-serif", size=11, color="#333333"),
        showlegend=True,
        legend=dict(font=dict(size=10), bgcolor="rgba(255,255,255,0.9)",
                    bordercolor="#CCCCCC", borderwidth=1),
        margin=dict(l=60, r=30, t=60, b=70),
    )
    for ann in fig["layout"]["annotations"]:
        ann["font"] = dict(size=13, color=VERT_INS, family="DejaVu Sans, Arial, sans-serif")
    return fig


def _style_axe(fig, row, col, xlabel="", ylabel=""):
    fig.update_xaxes(title_text=xlabel, title_font=dict(size=10, color="#333333"),
                     tickfont=dict(size=9, color="#444444"),
                     showgrid=False, showline=True, linecolor="#CCCCCC",
                     row=row, col=col)
    fig.update_yaxes(title_text=ylabel, title_font=dict(size=10, color="#333333"),
                     tickfont=dict(size=9, color="#444444"),
                     showgrid=True, gridcolor="#E0E0E0", gridwidth=0.5,
                     showline=True, linecolor="#CCCCCC",
                     row=row, col=col)


def _source(fig, texte_gauche: str, texte_droite: str = None):
    if texte_droite and texte_droite != texte_gauche:
        texte = f"Source : {texte_gauche} (gauche) -- {texte_droite} (droite)"
    else:
        texte = f"Source : {texte_gauche}"
    fig.add_annotation(
        text=texte, xref="paper", yref="paper",
        x=0, y=-0.16, showarrow=False,
        font=dict(size=9, color="#888888"), xanchor="left"
    )


def _texte_vide(fig, row, col, message="Données insuffisantes"):
    fig.add_annotation(
        text=message, xref=f"x{'' if col == 1 else col} domain",
        yref=f"y{'' if col == 1 else col} domain",
        x=0.5, y=0.5, showarrow=False,
        font=dict(size=11, color="#999999"), row=row, col=col
    )


def _sauvegarder(fig, prefixe="graphique") -> str:
    """
    Exporte la figure en PNG statique via Kaleido.

    CORRECTIF v3 : kaleido 0.2.x reutilise parfois le rendu precedent
    au lieu de regenerer l'image (bug de cache connu), produisant des
    fichiers identiques pour des figures pourtant differentes. Le
    scope global est force a se recreer avant chaque export.
    """
    import plotly.io as pio
    if hasattr(pio, "_kaleido_scope") and pio._kaleido_scope is not None:
        try:
            pio._kaleido_scope.close()
        except Exception:
            pass
        pio._kaleido_scope = None

    tmp = tempfile.NamedTemporaryFile(
        suffix=".png", prefix=f"ins_{prefixe}_", delete=False)
    tmp.close()
    try:
        fig.write_image(tmp.name, engine="kaleido")
        return tmp.name
    except Exception as e:
        print(f"Erreur export PNG (Kaleido) pour {prefixe} : {e}")
        if os.path.exists(tmp.name):
            os.unlink(tmp.name)
        return ""


def _colonnes_periodes(df: pd.DataFrame) -> list:
    """
    CORRECTIF : exclut aussi les colonnes de variation deja calculees
    (GLISSEMENT ANNUEL, GLISSEMENT TRIMESTRIEL, VARIATION...), qui ne
    sont pas des periodes temporelles mais des pourcentages derives --
    les inclure faussait la serie chronologique tracee.
    """
    exclus_mots = ["glissement", "variation", "var."]
    resultat = []
    for c in df.columns:
        if c in ["Indicateur", "Unite"]:
            continue
        if any(mot in str(c).lower() for mot in exclus_mots):
            continue
        resultat.append(c)
    return resultat


def _ligne_ensemble(df: pd.DataFrame, periodes_col: list, motifs: str):
    """
    Cherche une ligne "ensemble/global" via motifs regex sur la colonne
    Indicateur. CORRECTIF : si aucune ligne de ce type n'existe (cas
    frequent -- un tableau par branche sans ligne de synthese, comme
    les notes IPPI/IPI), calcule une moyenne synthetique sur toutes les
    branches disponibles plutot que de laisser le graphique vide.
    Retourne (serie, est_synthetique) ; serie est None si le
    dataframe est vide ou entierement non numerique.
    """
    row = df[df["Indicateur"].str.contains(motifs, case=False, na=False)]
    if not row.empty:
        return pd.to_numeric(row.iloc[0][periodes_col], errors="coerce"), False
    if df.empty:
        return None, False
    vals = df[periodes_col].apply(pd.to_numeric, errors="coerce")
    if vals.dropna(how="all").empty:
        return None, False
    return vals.mean(axis=0, skipna=True), True


def _trace_tendance(fig, x, y, style: str, nom: str = "",
                    couleur: str = VERT_INS, couleur_marqueur: str = None,
                    afficher_legende: bool = False, row=1, col=1):
    couleur_marqueur = couleur_marqueur or couleur
    if style == "barres":
        fig.add_trace(go.Bar(
            x=x, y=y, marker_color=couleur, marker_line_color="white",
            marker_line_width=1, name=nom, showlegend=afficher_legende,
            text=[f"{v:.1f}" if pd.notna(v) else "" for v in y],
            textposition="outside", textfont=dict(size=9, color="#333333")
        ), row=row, col=col)
    elif style == "aires":
        fig.add_trace(go.Scatter(
            x=x, y=y, mode="lines+markers", line=dict(color=couleur, width=2.2),
            marker=dict(color=couleur_marqueur, size=7),
            fill="tozeroy", fillcolor=_rgba(couleur, 0.18),
            name=nom, showlegend=afficher_legende
        ), row=row, col=col)
    else:
        fig.add_trace(go.Scatter(
            x=x, y=y, mode="lines+markers+text", line=dict(color=couleur, width=2.5),
            marker=dict(color=couleur_marqueur, size=9,
                        line=dict(color=couleur, width=1.5)),
            text=[f"{v:.1f}" if pd.notna(v) else "" for v in y],
            textposition="top center", textfont=dict(size=9, color=couleur),
            name=nom, showlegend=afficher_legende
        ), row=row, col=col)


def _trace_comparaison(fig, labels, valeurs, style: str,
                       couleurs=None, row=1, col=2):
    if couleurs is None:
        couleurs = [COULEURS[i % len(COULEURS)] for i in range(len(labels))]

    if style == "camembert":
        fig.add_trace(go.Pie(
            labels=list(labels), values=[abs(v) for v in valeurs],
            marker=dict(colors=couleurs, line=dict(color="white", width=1.5)),
            textinfo="label+percent", textfont=dict(size=9),
            showlegend=False
        ), row=row, col=col)
    else:
        fig.add_trace(go.Bar(
            y=list(labels), x=list(valeurs), orientation="h",
            marker_color=couleurs, marker_line_color="white", marker_line_width=1,
            text=[f"{v:,.1f}" for v in valeurs],
            textposition="outside", textfont=dict(size=9, color="#333333"),
            showlegend=False
        ), row=row, col=col)


def _rgba(hex_color: str, alpha: float) -> str:
    hex_color = hex_color.lstrip("#")
    r, g, b = int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16)
    return f"rgba({r},{g},{b},{alpha})"


def _lire_style(type_graphique: str):
    _, style_g, style_d = TYPES_GRAPHIQUES.get(
        type_graphique, TYPES_GRAPHIQUES[TYPE_GRAPHIQUE_DEFAUT])
    return style_g, style_d


# IPPI

def graphique_ippi_global(df: pd.DataFrame, periode: str,
                          type_graphique: str = TYPE_GRAPHIQUE_DEFAUT) -> str:
    """Tendance de l'IPPI global + comparaison par secteur."""
    style_g, style_d = _lire_style(type_graphique)
    periodes_col = _colonnes_periodes(df)
    fig = _fig_double(f"Évolution de l'IPPI -- {periode}",
                      f"Variations par secteur -- {periode}", style_d)

    try:
        valeurs, synthetique = _ligne_ensemble(df, periodes_col, "global|general|IPPI|ensemble")
        if valeurs is not None:
            _nom = "IPPI -- moyenne des branches" if synthetique else "IPPI global"
            _trace_tendance(fig, periodes_col, valeurs.values if hasattr(valeurs, "values") else valeurs,
                            style_g, nom=_nom, couleur=VERT_INS, couleur_marqueur=JAUNE_INS)
        else:
            _texte_vide(fig, 1, 1)
    except Exception:
        _texte_vide(fig, 1, 1)
    _style_axe(fig, 1, 1, xlabel="Période", ylabel="Indice (base 100)")

    try:
        derniere_col = periodes_col[-1] if periodes_col else None
        avant_col    = periodes_col[-2] if len(periodes_col) >= 2 else None
        if derniere_col and avant_col:
            mask = ~df["Indicateur"].str.contains("global|general|IPPI total", case=False, na=False)
            df_sect = df[mask].copy()
            df_sect["variation"] = (
                pd.to_numeric(df_sect[derniere_col], errors="coerce") -
                pd.to_numeric(df_sect[avant_col],    errors="coerce")
            )
            df_sect = df_sect.dropna(subset=["variation"]).head(8)
            couleurs_bar = [VERT_INS if v >= 0 else ROUGE_INS for v in df_sect["variation"]]
            _trace_comparaison(fig, df_sect["Indicateur"].str[:30], df_sect["variation"],
                               style_d, couleurs=couleurs_bar)
            if style_d != "camembert":
                fig.add_vline(x=0, line_color="#999999", line_width=0.8,
                              line_dash="dash", row=1, col=2)
        else:
            _texte_vide(fig, 1, 2)
    except Exception:
        _texte_vide(fig, 1, 2)
    if style_d != "camembert":
        _style_axe(fig, 1, 2, xlabel="Variation de l'indice", ylabel="")

    _source(fig, "INS Cameroun")
    return _sauvegarder(fig, "ippi")


# PRIX (IPC)

def graphique_prix(df: pd.DataFrame, periode: str,
                   type_graphique: str = TYPE_GRAPHIQUE_DEFAUT) -> str:
    """Tendance de l'inflation + comparaison par poste de consommation."""
    style_g, style_d = _lire_style(type_graphique)
    periodes_col = _colonnes_periodes(df)
    fig = _fig_double(f"Évolution de l'IPC -- {periode}",
                      f"IPC par poste de consommation -- {periode}", style_d)

    try:
        vals, synthetique = _ligne_ensemble(df, periodes_col, "global|general|inflation|IPC|ensemble")
        if vals is not None:
            _trace_tendance(fig, periodes_col, vals.values if hasattr(vals, "values") else vals,
                            style_g, couleur=VERT_INS, couleur_marqueur=JAUNE_INS)
        else:
            _texte_vide(fig, 1, 1)
    except Exception:
        _texte_vide(fig, 1, 1)
    _style_axe(fig, 1, 1, xlabel="Période", ylabel="Indice / Taux (%)")

    try:
        derniere_col = periodes_col[-1] if periodes_col else None
        if derniere_col:
            mask = ~df["Indicateur"].str.contains("global|general|IPC general", case=False, na=False)
            df_post = df[mask].copy()
            df_post["val"] = pd.to_numeric(df_post[derniere_col], errors="coerce")
            df_post = df_post.dropna(subset=["val"]).head(10)
            couleurs_bar = [COULEURS[i % len(COULEURS)] for i in range(len(df_post))]
            _trace_comparaison(fig, df_post["Indicateur"].str[:35], df_post["val"],
                               style_d, couleurs=couleurs_bar)
        else:
            _texte_vide(fig, 1, 2)
    except Exception:
        _texte_vide(fig, 1, 2)
    if style_d != "camembert":
        _style_axe(fig, 1, 2, xlabel="Indice / Variation (%)", ylabel="")

    _source(fig, "INS/DDS Cameroun")
    return _sauvegarder(fig, "prix")


# COMPTES NATIONAUX

def graphique_comptes_nationaux(df: pd.DataFrame, periode: str,
                                type_graphique: str = TYPE_GRAPHIQUE_DEFAUT) -> str:
    """PIB par secteur (toujours en barres) + tendance du taux de croissance."""
    style_g, style_d = _lire_style(type_graphique)
    periodes_col = _colonnes_periodes(df)
    derniere_col = periodes_col[-1] if periodes_col else None
    fig = _fig_double(f"PIB par secteur -- {periode}",
                      f"Taux de croissance reel du PIB -- {periode}", "xy")

    try:
        secteurs = ["primaire", "secondaire", "tertiaire"]
        vals_sect, labels_sect = [], []
        for s in secteurs:
            row = df[df["Indicateur"].str.contains(s, case=False, na=False)]
            if not row.empty and derniere_col:
                v = pd.to_numeric(row.iloc[0][derniere_col], errors="coerce")
                if pd.notna(v):
                    vals_sect.append(v)
                    labels_sect.append(s.capitalize())
        if vals_sect:
            couleurs_sect = [VERT_INS, JAUNE_INS, BLEU_INS][:len(vals_sect)]
            _trace_comparaison(fig, labels_sect, vals_sect, "barres",
                               couleurs=couleurs_sect, row=1, col=1)
        else:
            _texte_vide(fig, 1, 1)
    except Exception:
        _texte_vide(fig, 1, 1)
    _style_axe(fig, 1, 1, xlabel="Secteur", ylabel="Milliards FCFA")

    try:
        row_pib = df[df["Indicateur"].str.contains("taux.*croissance|croissance.*pib", case=False, na=False)]
        if not row_pib.empty:
            vals = pd.to_numeric(row_pib.iloc[0][periodes_col], errors="coerce")
            _trace_tendance(fig, periodes_col, vals.values, style_g,
                            couleur=JAUNE_INS, couleur_marqueur=JAUNE_INS, row=1, col=2)
            fig.add_hline(y=0, line_color="#999999", line_width=0.8, row=1, col=2)
        else:
            _texte_vide(fig, 1, 2)
    except Exception:
        _texte_vide(fig, 1, 2)
    _style_axe(fig, 1, 2, xlabel="Période", ylabel="Taux (%)")

    _source(fig, "INS/DSA Cameroun")
    return _sauvegarder(fig, "comptes_nationaux")


# CONJONCTURE

def graphique_conjoncture(df: pd.DataFrame, periode: str,
                          type_graphique: str = TYPE_GRAPHIQUE_DEFAUT) -> str:
    """Tendance de plusieurs indicateurs macroéconomiques + comparaison de la dernière période."""
    style_g, style_d = _lire_style(type_graphique)
    periodes_col = _colonnes_periodes(df)
    fig = _fig_double(f"Indicateurs macroéconomiques -- {periode}",
                      f"Indicateurs -- {periode}", style_d)

    try:
        cles = ["pib|croissance|taux", "inflation|prix|ipc", "emploi|chomage"]
        trouve = False
        for i, mot in enumerate(cles):
            row = df[df["Indicateur"].str.contains(mot, case=False, na=False)]
            if not row.empty:
                vals = pd.to_numeric(row.iloc[0][periodes_col], errors="coerce")
                _trace_tendance(fig, periodes_col, vals.values, style_g,
                                nom=str(row.iloc[0]["Indicateur"])[:30],
                                couleur=COULEURS[i], afficher_legende=True)
                trouve = True
        if not trouve:
            _texte_vide(fig, 1, 1)
    except Exception:
        _texte_vide(fig, 1, 1)
    _style_axe(fig, 1, 1, xlabel="Période", ylabel="Valeur / Taux (%)")

    try:
        derniere_col = periodes_col[-1] if periodes_col else None
        if derniere_col:
            df_bar = df.copy()
            df_bar["val"] = pd.to_numeric(df_bar[derniere_col], errors="coerce")
            df_bar = df_bar.dropna(subset=["val"]).head(8)
            _trace_comparaison(fig, df_bar["Indicateur"].str[:35], df_bar["val"], style_d)
        else:
            _texte_vide(fig, 1, 2)
    except Exception:
        _texte_vide(fig, 1, 2)
    if style_d != "camembert":
        _style_axe(fig, 1, 2, xlabel="Valeur", ylabel="")

    _source(fig, "INS Cameroun")
    return _sauvegarder(fig, "conjoncture")


# COMMERCE EXTERIEUR

def graphique_commerce(df: pd.DataFrame, periode: str,
                       type_graphique: str = TYPE_GRAPHIQUE_DEFAUT) -> str:
    """Tendance exportations/importations + comparaison des principaux produits."""
    style_g, style_d = _lire_style(type_graphique)
    periodes_col = _colonnes_periodes(df)
    fig = _fig_double(f"Exportations et importations -- {periode}",
                      f"Principaux produits -- {periode}", style_d)

    try:
        row_exp = df[df["Indicateur"].str.contains("export", case=False, na=False)]
        row_imp = df[df["Indicateur"].str.contains("import", case=False, na=False)]
        trouve = False
        if not row_exp.empty:
            vals_e = pd.to_numeric(row_exp.iloc[0][periodes_col], errors="coerce")
            _trace_tendance(fig, periodes_col, vals_e.values, style_g,
                            nom="Exportations", couleur=VERT_INS, afficher_legende=True)
            trouve = True
        if not row_imp.empty:
            vals_i = pd.to_numeric(row_imp.iloc[0][periodes_col], errors="coerce")
            _trace_tendance(fig, periodes_col, vals_i.values, style_g,
                            nom="Importations", couleur=ROUGE_INS, afficher_legende=True)
            trouve = True
        if not trouve:
            _texte_vide(fig, 1, 1)
    except Exception:
        _texte_vide(fig, 1, 1)
    _style_axe(fig, 1, 1, xlabel="Période", ylabel="Milliards FCFA")

    try:
        derniere_col = periodes_col[-1] if periodes_col else None
        mask = ~df["Indicateur"].str.contains(
            "total|export.*total|import.*total|balance", case=False, na=False)
        df_prod = df[mask].copy()
        if derniere_col:
            df_prod["val"] = pd.to_numeric(df_prod[derniere_col], errors="coerce")
            df_prod = df_prod.dropna(subset=["val"]).nlargest(8, "val")
            _trace_comparaison(fig, df_prod["Indicateur"].str[:35], df_prod["val"], style_d)
        else:
            _texte_vide(fig, 1, 2)
    except Exception:
        _texte_vide(fig, 1, 2)
    if style_d != "camembert":
        _style_axe(fig, 1, 2, xlabel="Valeur", ylabel="")

    _source(fig, "MINFI/DGD, INS Cameroun", "INS Cameroun")
    return _sauvegarder(fig, "commerce")


# IPI

def graphique_ipi(df: pd.DataFrame, periode: str,
                  type_graphique: str = TYPE_GRAPHIQUE_DEFAUT) -> str:
    """Tendance de l'IPI global + comparaison par secteur industriel."""
    style_g, style_d = _lire_style(type_graphique)
    periodes_col = _colonnes_periodes(df)
    fig = _fig_double(f"Évolution de l'IPI -- {periode}",
                      f"Variations par secteur -- {periode}", style_d)

    try:
        vals, synthetique = _ligne_ensemble(df, periodes_col, "global|general|ipi|ensemble")
        if vals is not None:
            _trace_tendance(fig, periodes_col, vals.values if hasattr(vals, "values") else vals,
                            style_g, couleur=VERT_INS, couleur_marqueur=JAUNE_INS)
        else:
            _texte_vide(fig, 1, 1)
    except Exception:
        _texte_vide(fig, 1, 1)
    _style_axe(fig, 1, 1, xlabel="Période", ylabel="Indice (base 100)")

    try:
        derniere_col = periodes_col[-1] if periodes_col else None
        avant_col    = periodes_col[-2] if len(periodes_col) >= 2 else None
        mask = ~df["Indicateur"].str.contains("global|general", case=False, na=False)
        df_s = df[mask].copy()
        if derniere_col and avant_col:
            df_s["var"] = (
                pd.to_numeric(df_s[derniere_col], errors="coerce") -
                pd.to_numeric(df_s[avant_col],    errors="coerce")
            )
            df_s = df_s.dropna(subset=["var"]).head(8)
            couleurs_bar = [VERT_INS if v >= 0 else ROUGE_INS for v in df_s["var"]]
            _trace_comparaison(fig, df_s["Indicateur"].str[:35], df_s["var"],
                               style_d, couleurs=couleurs_bar)
            if style_d != "camembert":
                fig.add_vline(x=0, line_color="#999999", line_width=0.8,
                              line_dash="dash", row=1, col=2)
        else:
            _texte_vide(fig, 1, 2)
    except Exception:
        _texte_vide(fig, 1, 2)
    if style_d != "camembert":
        _style_axe(fig, 1, 2, xlabel="Variation de l'indice", ylabel="")

    _source(fig, "INS Cameroun")
    return _sauvegarder(fig, "ipi")


# FONCTION PRINCIPALE

def graphiques_par_branche(df: pd.DataFrame, periode: str, prefixe: str,
                            type_graphique: str = TYPE_GRAPHIQUE_DEFAUT,
                            limite: int = 6) -> dict:
    """
    Genere un graphique individuel par branche/poste (au lieu d'un
    seul graphique de synthese a deux panneaux), pour se rapprocher du
    nombre de graphiques presents dans les publications originales de
    l'INS, qui illustrent generalement chaque section commentee dans
    le texte plutot qu'une seule vue combinee.

    CORRECTIF : retourne un dict {nom_branche: chemin_png} plutot
    qu'une simple liste, pour permettre a export_utils.py d'inserer
    chaque graphique juste apres le paragraphe qui le commente au lieu
    de tout regrouper en fin de document.

    Exclut les lignes "ensemble/global" deja couvertes par le
    graphique de synthese. Limite a `limite` branches (les premieres
    du tableau) pour ne pas alourdir excessivement le document.
    """
    resultat = {}
    periodes_col = _colonnes_periodes(df)
    if not periodes_col:
        return resultat

    style_g, _ = _lire_style(type_graphique)
    mask = ~df["Indicateur"].str.contains(
        "global|general|ensemble|total", case=False, na=False)
    df_branches = df[mask].dropna(subset=["Indicateur"]).head(limite)

    for _, row in df_branches.iterrows():
        nom_branche = str(row["Indicateur"]).strip()
        if not nom_branche:
            continue
        vals = pd.to_numeric(row[periodes_col], errors="coerce")
        if vals.dropna().empty:
            continue

        fig = make_subplots(rows=1, cols=1,
                            subplot_titles=(f"{nom_branche[:50]} -- {periode}",))
        fig.update_layout(
            width=800, height=380,
            plot_bgcolor="#FAFAFA", paper_bgcolor="white",
            font=dict(family="DejaVu Sans, Arial, sans-serif", size=11, color="#333333"),
            margin=dict(l=60, r=30, t=50, b=60), showlegend=False,
        )
        for ann in fig["layout"]["annotations"]:
            ann["font"] = dict(size=12, color=VERT_INS, family="DejaVu Sans, Arial, sans-serif")
        _trace_tendance(fig, periodes_col, vals.values, style_g,
                        couleur=VERT_INS, couleur_marqueur=JAUNE_INS)
        _style_axe(fig, 1, 1, xlabel="Période", ylabel="Valeur")
        _source(fig, "INS Cameroun")

        chemin = _sauvegarder(fig, f"{prefixe}_{nom_branche[:15].replace(' ', '_')}")
        if chemin:
            resultat[nom_branche] = chemin

    return resultat


def generer_graphiques(type_pub: str, donnees_excel: dict,
                       periode: str, theme: str = "",
                       region: str = "",
                       type_graphique: str = TYPE_GRAPHIQUE_DEFAUT,
                       graphiques_individuels: bool = True) -> list:
    """
    Point d'entree principal.
    Retourne une liste de chemins PNG a inserer dans le Word.

    type_pub : ippi | prix | comptes_nationaux | conjoncture | commerce | ipi
    donnees_excel : dict {nom_feuille: DataFrame}
    type_graphique : identifiant parmi TYPES_GRAPHIQUES (choix utilisateur,
                     ex. via st.selectbox cote interface). Par defaut :
                     TYPE_GRAPHIQUE_DEFAUT ("ligne_barres").
    graphiques_individuels : si True (defaut), ajoute un graphique par
                     branche/poste en plus du graphique de synthese,
                     pour les modules structures par branches (ippi,
                     prix, ipi) -- se rapproche du nombre de graphiques
                     des publications originales de l'INS.

    Pour associer chaque graphique de branche a son commentaire dans le
    texte (place au-dessus de l'image), utiliser
    generer_graphiques_associes() a la place -- cette fonction-ci reste
    utilisee telle quelle par les modules qui n'ont pas encore adopte
    l'insertion intercalee.
    """
    chemins = []
    if not donnees_excel:
        return chemins
    if type_graphique not in TYPES_GRAPHIQUES:
        type_graphique = TYPE_GRAPHIQUE_DEFAUT

    frames = []
    for nom, df in donnees_excel.items():
        if isinstance(df, pd.DataFrame) and not df.empty:
            frames.append(df)
    if not frames:
        return chemins
    df_all = pd.concat(frames, ignore_index=True)

    if "Indicateur" not in df_all.columns:
        cols = df_all.columns.tolist()
        df_all = df_all.rename(columns={cols[0]: "Indicateur"})
    if "Unite" not in df_all.columns:
        df_all.insert(1, "Unite", "")

    try:
        if type_pub == "ippi":
            chemins.append(graphique_ippi_global(df_all, periode, type_graphique))
            if graphiques_individuels:
                chemins += list(graphiques_par_branche(df_all, periode, "ippi", type_graphique).values())
        elif type_pub == "prix":
            chemins.append(graphique_prix(df_all, periode, type_graphique))
            if graphiques_individuels:
                chemins += list(graphiques_par_branche(df_all, periode, "prix", type_graphique).values())
        elif type_pub == "comptes_nationaux":
            chemins.append(graphique_comptes_nationaux(df_all, periode, type_graphique))
        elif type_pub == "conjoncture":
            chemins.append(graphique_conjoncture(df_all, periode, type_graphique))
        elif type_pub == "commerce":
            chemins.append(graphique_commerce(df_all, periode, type_graphique))
        elif type_pub == "ipi":
            chemins.append(graphique_ipi(df_all, periode, type_graphique))
            if graphiques_individuels:
                chemins += list(graphiques_par_branche(df_all, periode, "ipi", type_graphique).values())
    except Exception as e:
        print(f"Erreur generation graphique {type_pub} : {e}")

    return [c for c in chemins if c and os.path.exists(c)]


def generer_graphiques_associes(type_pub: str, donnees_excel: dict,
                                periode: str,
                                type_graphique: str = TYPE_GRAPHIQUE_DEFAUT) -> dict:
    """
    Variante de generer_graphiques() qui garde l'association entre
    chaque graphique de branche et son nom, pour permettre a
    export_utils._ecrire_texte_avec_graphiques() de placer chaque
    image juste apres le paragraphe qui la commente, plutot que de
    regrouper tous les graphiques en fin de document.

    Retourne {"synthese": chemin_png_ou_None, "branches": {nom: chemin}}.
    """
    resultat = {"synthese": None, "branches": {}}
    if not donnees_excel:
        return resultat
    if type_graphique not in TYPES_GRAPHIQUES:
        type_graphique = TYPE_GRAPHIQUE_DEFAUT

    frames = [d for d in donnees_excel.values() if isinstance(d, pd.DataFrame) and not d.empty]
    if not frames:
        return resultat
    df_all = pd.concat(frames, ignore_index=True)

    if "Indicateur" not in df_all.columns:
        cols = df_all.columns.tolist()
        df_all = df_all.rename(columns={cols[0]: "Indicateur"})
    if "Unite" not in df_all.columns:
        df_all.insert(1, "Unite", "")

    try:
        if type_pub == "ippi":
            resultat["synthese"] = graphique_ippi_global(df_all, periode, type_graphique)
            resultat["branches"] = graphiques_par_branche(df_all, periode, "ippi", type_graphique)
        elif type_pub == "prix":
            resultat["synthese"] = graphique_prix(df_all, periode, type_graphique)
            resultat["branches"] = graphiques_par_branche(df_all, periode, "prix", type_graphique)
        elif type_pub == "ipi":
            resultat["synthese"] = graphique_ipi(df_all, periode, type_graphique)
            resultat["branches"] = graphiques_par_branche(df_all, periode, "ipi", type_graphique)
        elif type_pub == "comptes_nationaux":
            resultat["synthese"] = graphique_comptes_nationaux(df_all, periode, type_graphique)
        elif type_pub == "conjoncture":
            resultat["synthese"] = graphique_conjoncture(df_all, periode, type_graphique)
        elif type_pub == "commerce":
            resultat["synthese"] = graphique_commerce(df_all, periode, type_graphique)
    except Exception as e:
        print(f"Erreur generation graphique {type_pub} : {e}")

    return resultat