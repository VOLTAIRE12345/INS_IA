"""
export_utils.py -- INS_IA v5
CORRECTION v3 :
  - En-tete Word : premiere page differente activee (different_first_page_header_footer)
    -> en-tete INS uniquement sur la page 1, pages suivantes sans en-tete
  - En-tete PDF  : header() n'est appele que si self.page_no() == 1
    -> logo et texte institutionnel sur la page 1 uniquement
CORRECTION v4 :
  - exporter_annuaire_word() retiree : module annuaire supprime du prototype
CORRECTION v5 :
  - exporter_rapport_word() accepte desormais type_graphique, transmis a
    generer_graphiques() pour laisser l'utilisateur choisir le style de
    graphique (courbe/histogramme/aires, avec comparaison en histogramme
    ou camembert) plutot qu'un rendu fige.
"""
import os
import pathlib
import unicodedata
import pandas as pd
from io import BytesIO
from datetime import datetime

BLEU_INS     = "1F4E79"
VERT_INS     = "00B050"
POLICE_TITRE = "Arial Black"
POLICE_CORPS = "Times New Roman"
POLICE_TAB   = "Tahoma"
POLICE_SRC   = "Tw Cen MT"
TAILLE_H1    = 15
TAILLE_H2    = 14
TAILLE_NRM   = 12
TAILLE_TAB   = 8
TAILLE_SRC   = 8
TAILLE_FTR   = 10
MARGE_H      = 2.5
MARGE_TOP    = 4.0
MARGE_BOT    = 2.5

BASE_DIR = pathlib.Path(__file__).parent.parent


def _nettoyer_texte_pdf(texte: str) -> str:
    if not texte:
        return ""
    remplacements = {
        "\u2014": "-", "\u2013": "-", "\u2012": "-",
        "\u2018": "'", "\u2019": "'",
        "\u201C": '"', "\u201D": '"',
        "\u2026": "...", "\u00B0": " deg",
        "\u20AC": "EUR", "\u00AB": "<<", "\u00BB": ">>",
        "\u00A0": " ", "\u2022": "-",
    }
    for car, rempl in remplacements.items():
        texte = texte.replace(car, rempl)
    return texte.encode("latin-1", errors="replace").decode("latin-1")


def _trouver_logo() -> str:
    candidates = [
        str(BASE_DIR / "assets" / "logos" / "logo_INS.png"),
        str(BASE_DIR / "assets" / "logos" / "logo_INS.jpg"),
        str(BASE_DIR / "assets" / "logos" / "logo_ins.png"),
        str(BASE_DIR / "assets" / "logos" / "logo_INS.jpeg"),
        str(BASE_DIR / "data"   / "logos" / "logo_INS.png"),
        str(BASE_DIR / "data"   / "logos" / "logo_ins.png"),
        str(BASE_DIR / "data"   / "logos" / "logo_INS.jpg"),
        r"C:\Users\WALNER TECH\Desktop\INS_IA\assets\logos\logo_INS.png",
        r"C:\Users\WALNER TECH\Desktop\INS_IA\data\logos\logo_INS.png",
    ]
    for c in candidates:
        if os.path.exists(c):
            return c
    return ""


_LM  = 15.0
_RM  = 15.0
_TM  = 48.0
_BM  = 15.0


# PDF : en-tete premiere page uniquement

def _build_pdf(titre: str):
    from fpdf import FPDF

    _logo  = _trouver_logo()
    _titre = _nettoyer_texte_pdf(str(titre))

    class _PDF(FPDF):
        def header(self):
            # En-tete uniquement sur la page 1
            if self.page_no() != 1:
                self.set_xy(_LM, 15.0)
                return
            # Page 1 : en-tete institutionnel INS
            _pw = self.w - _LM - _RM
            _cw = _pw / 3.0
            _y0 = 6.0

            self.set_xy(_LM, _y0)
            self.set_font("Helvetica", "B", 8)
            self.set_text_color(0, 0, 0)
            self.cell(_cw, 5, "REPUBLIQUE DU CAMEROUN", align="C")

            self.set_xy(_LM, _y0 + 5)
            self.set_font("Helvetica", "I", 7)
            self.cell(_cw, 4, "Paix - Travail - Patrie", align="C")

            self.set_xy(_LM, _y0 + 9)
            self.set_font("Helvetica", "", 6)
            self.cell(_cw, 3, "- - - - - - - -", align="C")

            self.set_xy(_LM, _y0 + 13)
            self.set_font("Helvetica", "B", 7)
            self.cell(_cw, 4, "INSTITUT NATIONAL DE", align="C")

            self.set_xy(_LM, _y0 + 17)
            self.set_font("Helvetica", "B", 7)
            self.cell(_cw, 4, "LA STATISTIQUE", align="C")

            self.set_xy(_LM, _y0 + 21)
            self.set_font("Helvetica", "", 6)
            self.cell(_cw, 3, "- - - - - - - -", align="C")

            _xl = _LM + _cw + (_cw / 2.0) - 10.0
            if _logo:
                try:
                    self.image(_logo, x=_xl, y=_y0 + 1, w=20, h=22)
                except Exception:
                    self.set_xy(_LM + _cw, _y0 + 8)
                    self.set_font("Helvetica", "B", 11)
                    self.set_text_color(31, 78, 121)
                    self.cell(_cw, 10, "INS", align="C")
                    self.set_text_color(0, 0, 0)
            else:
                self.set_xy(_LM + _cw, _y0 + 8)
                self.set_font("Helvetica", "B", 11)
                self.set_text_color(31, 78, 121)
                self.cell(_cw, 10, "INS", align="C")
                self.set_text_color(0, 0, 0)

            _xe = _LM + 2.0 * _cw
            self.set_xy(_xe, _y0)
            self.set_font("Helvetica", "B", 8)
            self.set_text_color(0, 0, 0)
            self.cell(_cw, 5, "REPUBLIC OF CAMEROON", align="C")

            self.set_xy(_xe, _y0 + 5)
            self.set_font("Helvetica", "I", 7)
            self.cell(_cw, 4, "Peace - Work - Fatherland", align="C")

            self.set_xy(_xe, _y0 + 9)
            self.set_font("Helvetica", "", 6)
            self.cell(_cw, 3, "- - - - - - - -", align="C")

            self.set_xy(_xe, _y0 + 13)
            self.set_font("Helvetica", "B", 7)
            self.cell(_cw, 4, "NATIONAL INSTITUTE", align="C")

            self.set_xy(_xe, _y0 + 17)
            self.set_font("Helvetica", "B", 7)
            self.cell(_cw, 4, "OF STATISTICS", align="C")

            self.set_xy(_xe, _y0 + 21)
            self.set_font("Helvetica", "", 6)
            self.cell(_cw, 3, "- - - - - - - -", align="C")

            self.set_draw_color(31, 78, 121)
            self.set_line_width(0.8)
            self.line(_LM, _y0 + 27, self.w - _RM, _y0 + 27)
            self.set_xy(_LM, _TM)

        def footer(self):
            self.set_y(-12)
            self.set_draw_color(31, 78, 121)
            self.set_line_width(0.3)
            self.line(_LM, self.get_y(), self.w - _RM, self.get_y())
            self.set_font("Helvetica", "I", 8)
            self.set_text_color(100, 100, 100)
            self.cell(0, 6,
                _titre[:55] + " - INS Cameroun - Page " + str(self.page_no()),
                align="C")

    pdf = _PDF()
    pdf.set_margins(_LM, _TM, _RM)
    pdf.set_auto_page_break(auto=True, margin=_BM)
    return pdf


def _ecrire_corps_pdf(pdf, texte: str, pw: float):
    for para in texte.split("\n\n"):
        para = para.strip().replace("**", "").replace("*", "")
        if not para:
            continue
        try:
            p = _nettoyer_texte_pdf(para)
            if para.startswith("### "):
                pdf.ln(3)
                pdf.set_font("Helvetica", "B", 12)
                pdf.set_text_color(31, 78, 121)
                pdf.set_x(_LM)
                pdf.multi_cell(pw, 8, p[4:])
                pdf.set_font("Helvetica", "", 11)
                pdf.set_text_color(0, 0, 0)
                pdf.set_x(_LM)
            elif para.startswith("## "):
                pdf.ln(4)
                pdf.set_draw_color(31, 78, 121)
                pdf.set_line_width(0.3)
                pdf.line(_LM, pdf.get_y(), _LM + 30, pdf.get_y())
                pdf.ln(2)
                pdf.set_font("Helvetica", "B", 13)
                pdf.set_text_color(31, 78, 121)
                pdf.set_x(_LM)
                pdf.multi_cell(pw, 8, p[3:])
                pdf.set_font("Helvetica", "", 11)
                pdf.set_text_color(0, 0, 0)
                pdf.set_x(_LM)
            elif para.startswith("# "):
                pdf.ln(5)
                pdf.set_font("Helvetica", "B", 15)
                pdf.set_text_color(31, 78, 121)
                pdf.set_x(_LM)
                pdf.multi_cell(pw, 10, p[2:])
                pdf.set_font("Helvetica", "", 11)
                pdf.set_text_color(0, 0, 0)
                pdf.set_x(_LM)
            else:
                pdf.set_x(_LM)
                pdf.multi_cell(pw, 6.5, p)
                pdf.ln(2)
                pdf.set_x(_LM)
        except Exception:
            continue


def _ecrire_tableau_pdf(pdf, df: pd.DataFrame, pw: float, numero: int):
    if df.empty:
        return
    pdf.add_page()
    pdf.ln(2)
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(31, 78, 121)
    pdf.set_x(_LM)
    pdf.cell(pw, 8, f"Tableau {numero}", new_x="LMARGIN", new_y="NEXT")
    pdf.set_draw_color(31, 78, 121)
    pdf.set_line_width(0.5)
    pdf.line(_LM, pdf.get_y(), _LM + pw, pdf.get_y())
    pdf.ln(2)

    cols = df.columns.tolist()
    nc   = max(1, len(cols))
    cw   = min(pw / nc, 40.0)
    if cw * nc > pw:
        cw = pw / nc

    pdf.set_fill_color(31, 78, 121)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 8)
    pdf.set_x(_LM)
    for c in cols:
        try:
            pdf.cell(cw, 7, _nettoyer_texte_pdf(str(c)[:18]),
                     border=1, fill=True, align="C")
        except Exception:
            break
    pdf.ln()

    pdf.set_font("Helvetica", "", 7)
    for ri, (_, row) in enumerate(df.head(30).iterrows()):
        if ri % 2 == 1:
            pdf.set_fill_color(242, 245, 250)
        else:
            pdf.set_fill_color(255, 255, 255)
        pdf.set_text_color(0, 0, 0)
        pdf.set_x(_LM)
        for v in row:
            try:
                vt = _nettoyer_texte_pdf(str(v)[:18] if pd.notna(v) else "")
                pdf.cell(cw, 6, vt, border=1, fill=True)
            except Exception:
                break
        pdf.ln()

    if len(df) > 30:
        pdf.set_font("Helvetica", "I", 8)
        pdf.set_text_color(100, 100, 100)
        pdf.set_x(_LM)
        pdf.cell(pw, 6, f"... {len(df)-30} lignes supplementaires",
                 new_x="LMARGIN", new_y="NEXT")


def exporter_rapport_pdf(titre: str, periode: str,
                          texte: str, tableaux: list = None) -> BytesIO:
    try:
        pdf = _build_pdf(titre)
        pw  = pdf.w - _LM - _RM
        pdf.add_page()

        pdf.ln(4)
        pdf.set_draw_color(31, 78, 121)
        pdf.set_line_width(1.0)
        pdf.line(_LM, pdf.get_y(), pdf.w - _RM, pdf.get_y())
        pdf.ln(6)

        pdf.set_font("Helvetica", "B", 18)
        pdf.set_text_color(31, 78, 121)
        pdf.set_x(_LM)
        try:
            pdf.multi_cell(pw, 11, _nettoyer_texte_pdf(titre.upper()), align="C")
        except Exception:
            pdf.set_x(_LM)
            pdf.cell(pw, 11, _nettoyer_texte_pdf(titre[:45].upper()),
                     align="C", new_x="LMARGIN", new_y="NEXT")

        pdf.ln(3)
        pdf.set_font("Helvetica", "B", 14)
        pdf.set_text_color(80, 80, 80)
        pdf.set_x(_LM)
        pdf.cell(pw, 9, _nettoyer_texte_pdf(str(periode)),
                 align="C", new_x="LMARGIN", new_y="NEXT")

        pdf.ln(2)
        pdf.set_font("Helvetica", "I", 10)
        pdf.set_text_color(100, 100, 100)
        pdf.set_x(_LM)
        pdf.cell(pw, 7, "Institut National de la Statistique - Cameroun",
                 align="C", new_x="LMARGIN", new_y="NEXT")

        pdf.ln(6)
        pdf.set_draw_color(31, 78, 121)
        pdf.set_line_width(1.0)
        pdf.line(_LM, pdf.get_y(), pdf.w - _RM, pdf.get_y())
        pdf.ln(10)
        pdf.set_x(_LM)

        pdf.set_font("Helvetica", "", 11)
        pdf.set_text_color(0, 0, 0)
        _ecrire_corps_pdf(pdf, texte, pw)

        if tableaux:
            for i, df in enumerate(tableaux, 1):
                if not df.empty:
                    _ecrire_tableau_pdf(pdf, df, pw, i)

        pdf.ln(4)
        pdf.set_font("Helvetica", "I", 8)
        pdf.set_text_color(100, 100, 100)
        pdf.set_x(_LM)
        pdf.cell(pw, 6,
                 f"Source : INS Cameroun - {_nettoyer_texte_pdf(str(periode))}",
                 new_x="LMARGIN", new_y="NEXT")

        buf = BytesIO(pdf.output())
        buf.seek(0)
        return buf
    except ImportError:
        print("fpdf2 non installe. pip install fpdf2")
        return None
    except Exception as e:
        import traceback
        print(f"Erreur export PDF : {e}")
        traceback.print_exc()
        return None


# WORD : en-tete premiere page uniquement

def _ajouter_entete_ins(doc):
    """
    En-tete INS sur la PREMIERE PAGE UNIQUEMENT.
    CORRECTION v3 : different_first_page_header_footer = True
    -> first_page_header recoit l'en-tete INS
    -> header (pages suivantes) reste vide
    """
    from docx.shared import Pt, Inches
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement

    for section in doc.sections:
        section.header_distance = __import__("docx").shared.Cm(0.5)

        # Activer "premiere page differente"
        section.different_first_page_header_footer = True

        # Pages 2+ : en-tete vide (comportement par defaut apres activation)
        default_header = section.header
        for para in default_header.paragraphs:
            para.clear()

        # Page 1 : en-tete INS dans first_page_header
        first_header = section.first_page_header
        for para in first_header.paragraphs:
            para.clear()
        for p in first_header.paragraphs[1:]:
            p._element.getparent().remove(p._element)

        tbl = first_header.add_table(
            rows=1, cols=3,
            width=doc.sections[0].page_width
        )
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER

        # Supprimer bordures du tableau
        for row in tbl.rows:
            for cell in row.cells:
                tc   = cell._tc
                tcPr = tc.get_or_add_tcPr()
                tcBorders = OxmlElement("w:tcBorders")
                for bn in ["top","left","bottom","right","insideH","insideV"]:
                    b = OxmlElement(f"w:{bn}")
                    b.set(qn("w:val"),   "none")
                    b.set(qn("w:sz"),    "0")
                    b.set(qn("w:space"), "0")
                    b.set(qn("w:color"), "auto")
                    tcBorders.append(b)
                tcPr.append(tcBorders)

        # Colonne gauche : francais
        cell_fr = tbl.rows[0].cells[0]
        p1 = cell_fr.paragraphs[0]
        p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r1 = p1.add_run("REPUBLIQUE DU CAMEROUN")
        r1.font.name = "Arial"; r1.font.size = Pt(9); r1.font.bold = True

        p2 = cell_fr.add_paragraph(); p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r2 = p2.add_run("Paix - Travail - Patrie")
        r2.font.name = "Times New Roman"; r2.font.size = Pt(9); r2.font.italic = True

        p3 = cell_fr.add_paragraph(); p3.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r3 = p3.add_run("-" * 12); r3.font.name = "Arial"; r3.font.size = Pt(8)

        p4 = cell_fr.add_paragraph(); p4.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r4 = p4.add_run("INSTITUT NATIONAL DE LA\nSTATISTIQUE")
        r4.font.name = "Arial"; r4.font.size = Pt(9); r4.font.bold = True

        p5 = cell_fr.add_paragraph(); p5.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r5 = p5.add_run("-" * 12); r5.font.name = "Arial"; r5.font.size = Pt(8)

        # Colonne centrale : logo
        cell_logo = tbl.rows[0].cells[1]
        p_logo    = cell_logo.paragraphs[0]
        p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        logo = _trouver_logo()
        if logo:
            try:
                p_logo.add_run().add_picture(logo, width=Inches(1.0))
            except Exception as e:
                print(f"Logo Word non charge : {e}")
                r_ph = p_logo.add_run("[ INS ]")
                r_ph.font.name = "Arial"; r_ph.font.size = Pt(10); r_ph.font.bold = True
        else:
            r_ph = p_logo.add_run("[ INS ]")
            r_ph.font.name = "Arial"; r_ph.font.size = Pt(10); r_ph.font.bold = True

        # Colonne droite : anglais
        cell_en = tbl.rows[0].cells[2]
        p1e = cell_en.paragraphs[0]; p1e.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r1e = p1e.add_run("REPUBLIC OF CAMEROON")
        r1e.font.name = "Arial"; r1e.font.size = Pt(9); r1e.font.bold = True

        p2e = cell_en.add_paragraph(); p2e.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r2e = p2e.add_run("Peace - Work - Fatherland")
        r2e.font.name = "Times New Roman"; r2e.font.size = Pt(9); r2e.font.italic = True

        p3e = cell_en.add_paragraph(); p3e.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r3e = p3e.add_run("-" * 12); r3e.font.name = "Arial"; r3e.font.size = Pt(8)

        p4e = cell_en.add_paragraph(); p4e.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r4e = p4e.add_run("NATIONAL INSTITUTE\nOF STATISTICS")
        r4e.font.name = "Arial"; r4e.font.size = Pt(9); r4e.font.bold = True

        p5e = cell_en.add_paragraph(); p5e.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r5e = p5e.add_run("-" * 12); r5e.font.name = "Arial"; r5e.font.size = Pt(8)

        # Ligne de separation sous l'en-tete (premiere page uniquement)
        p_sep = first_header.add_paragraph()
        p_sep.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pPr  = p_sep._p.get_or_add_pPr()
        pBdr = OxmlElement("w:pBdr")
        bottom = OxmlElement("w:bottom")
        bottom.set(qn("w:val"),   "single")
        bottom.set(qn("w:sz"),    "6")
        bottom.set(qn("w:space"), "1")
        bottom.set(qn("w:color"), "1F4E79")
        pBdr.append(bottom)
        pPr.append(pBdr)


def _ajouter_pied_de_page(doc, titre: str, periode: str):
    from docx.shared import Pt
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement

    for section in doc.sections:
        footer = section.footer
        for para in footer.paragraphs:
            para.clear()
        for p in footer.paragraphs[1:]:
            p._element.getparent().remove(p._element)

        p_ftr = footer.paragraphs[0]
        p_ftr.alignment = WD_ALIGN_PARAGRAPH.CENTER

        pPr  = p_ftr._p.get_or_add_pPr()
        pBdr = OxmlElement("w:pBdr")
        top  = OxmlElement("w:top")
        top.set(qn("w:val"),   "single")
        top.set(qn("w:sz"),    "4")
        top.set(qn("w:space"), "1")
        top.set(qn("w:color"), "1F4E79")
        pBdr.append(top)
        pPr.append(pBdr)

        r1 = p_ftr.add_run(
            f"{titre} - Institut National de la Statistique du Cameroun"
        )
        r1.font.size = Pt(TAILLE_FTR); r1.font.italic = True
        p_ftr.add_run("   |   Page ").font.size = Pt(TAILLE_FTR)

        fldChar1  = OxmlElement("w:fldChar")
        fldChar1.set(qn("w:fldCharType"), "begin")
        instrText = OxmlElement("w:instrText")
        instrText.text = "PAGE"
        fldChar2  = OxmlElement("w:fldChar")
        fldChar2.set(qn("w:fldCharType"), "end")

        run_page = p_ftr.add_run()
        run_page.font.size = Pt(TAILLE_FTR)
        run_page._r.append(fldChar1)
        run_page._r.append(instrText)
        run_page._r.append(fldChar2)


def _init_document(doc, mise_en_forme: dict = None):
    """
    CORRECTION v7 : accepte desormais une mise en forme issue d'une
    maquette (police, taille, marges extraites d'un PDF de reference
    via persistance.extraire_mise_en_forme_pdf). Sans maquette,
    conserve les constantes par defaut du prototype (comportement
    inchange).
    """
    from docx.shared import Pt, Cm
    mef = mise_en_forme or {}
    for section in doc.sections:
        section.top_margin    = Cm(mef.get("marge_haut_cm",   MARGE_TOP))
        section.bottom_margin = Cm(mef.get("marge_bas_cm",    MARGE_BOT))
        section.left_margin   = Cm(mef.get("marge_gauche_cm", MARGE_H))
        section.right_margin  = Cm(mef.get("marge_droite_cm", MARGE_H))
    doc.styles["Normal"].font.name = mef.get("police_corps", POLICE_CORPS)
    doc.styles["Normal"].font.size = Pt(mef.get("taille_corps_pt", TAILLE_NRM))


def _bande_couleur(doc, texte: str, couleur_fond: str, couleur_texte: str,
                    taille_pt: float = 12, gras: bool = True):
    """
    Paragraphe avec fond colore pleine largeur (bandeau), pour se
    rapprocher de la couverture reelle des publications INS
    (bandeaux jaune/rouge/orange). Une photo de couverture ne peut pas
    etre reconstituee automatiquement, mais les bandeaux de couleur
    donnent deja une identite visuelle proche de l'original.
    """
    from docx.shared import Pt, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(0)
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), couleur_fond)
    pPr.append(shd)
    r = p.add_run(texte)
    r.font.size = Pt(taille_pt)
    r.font.bold = gras
    r.font.color.rgb = RGBColor.from_string(couleur_texte)
    return p


def _page_titre(doc, titre: str, sous_titre: str, annee: int,
                 mise_en_forme: dict = None, numero_publication: str = None):
    from docx.shared import Pt, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH

    mef          = mise_en_forme or {}
    police_titre = mef.get("police_titre", POLICE_TITRE)
    taille_titre = mef.get("taille_titre_pt", 20)
    police_corps = mef.get("police_corps", POLICE_CORPS)

    doc.add_paragraph()
    doc.add_paragraph()

    # Bandeaux couleur INS (jaune -- rouge -- orange), a defaut de la
    # photo de couverture qui ne peut pas etre generee automatiquement
    if numero_publication:
        _bande_couleur(doc, f"PUBLICATION TRIMESTRIELLE {numero_publication}",
                       "F9A825", "0D2B0D", taille_pt=11)
    p_t = doc.add_paragraph()
    p_t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_t = p_t.add_run(titre.upper())
    r_t.font.name = police_titre; r_t.font.size = Pt(taille_titre); r_t.font.bold = True
    r_t.font.color.rgb = RGBColor(0x1F, 0x4E, 0x79)

    if sous_titre:
        p_st = doc.add_paragraph()
        p_st.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r_st = p_st.add_run(sous_titre)
        r_st.font.name = police_titre; r_st.font.size = Pt(round(taille_titre * 0.7, 1))
        r_st.font.color.rgb = RGBColor(0x1F, 0x4E, 0x79)

    p_d = doc.add_paragraph()
    p_d.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_d = p_d.add_run(f"Yaounde, {datetime.now().strftime('%B %Y')}")
    r_d.font.name = police_corps; r_d.font.size = Pt(11); r_d.font.italic = True

    doc.add_page_break()


def inserer_tableau_word(doc, df: pd.DataFrame,
                          titre: str = "", max_lignes: int = 30):
    from docx.shared import Pt, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement

    df_a = df.head(max_lignes)
    if titre:
        p = doc.add_paragraph()
        r = p.add_run(titre)
        r.font.name = POLICE_TAB; r.font.size = Pt(9); r.font.bold = True
        r.font.color.rgb = RGBColor(0x1F, 0x4E, 0x79)

    nb_c  = len(df_a.columns)
    table = doc.add_table(rows=len(df_a) + 1, cols=nb_c)
    table.style = "Table Grid"

    for j, col in enumerate(df_a.columns):
        cell = table.rows[0].cells[j]
        cell.text = str(col)[:30]
        run  = cell.paragraphs[0].runs[0]
        run.font.name = POLICE_TAB; run.font.size = Pt(TAILLE_TAB); run.font.bold = True
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        tc   = cell._tc; tcPr = tc.get_or_add_tcPr()
        shd  = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), BLEU_INS)
        tcPr.append(shd)
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER

    for i, (_, row) in enumerate(df_a.iterrows()):
        for j, val in enumerate(row):
            cell      = table.rows[i + 1].cells[j]
            cell.text = str(val) if pd.notna(val) else ""
            runs      = cell.paragraphs[0].runs
            if runs:
                runs[0].font.name = POLICE_TAB; runs[0].font.size = Pt(TAILLE_TAB)
            if i % 2 == 1:
                tc   = cell._tc; tcPr = tc.get_or_add_tcPr()
                shd  = OxmlElement("w:shd")
                shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto")
                shd.set(qn("w:fill"), "F2F2F2")
                tcPr.append(shd)

    if len(df) > max_lignes:
        p = doc.add_paragraph()
        r = p.add_run(f"Note : tableau tronque a {max_lignes} lignes sur {len(df)}.")
        r.font.size = Pt(8); r.font.italic = True
    doc.add_paragraph()


def _ecrire_texte(doc, texte: str):
    """
    Ecrit le texte genere par llama3:8b dans le document Word.
    llama3:8b utilise souvent des sauts simples entre phrases.
    On normalise le texte pour creer de vrais paragraphes.

    CORRECTIF : la premiere phrase de chaque paragraphe de corps est
    mise en gras, le reste en texte normal -- reproduit la disposition
    des publications INS originales (phrase de synthese en gras suivie
    de l'explication chiffree), sans modifier le texte genere lui-meme.
    """
    from docx.shared import Pt
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    import re

    # Normalisation du texte llama3:8b
    texte = re.sub(r'\n(#{1,3} )', r'\n\n\1', texte)
    texte = re.sub(r'\n([A-ZA-U])', r'\n\n\1', texte)
    texte = re.sub(r'\n{3,}', '\n\n', texte)

    for para in texte.split("\n\n"):
        para = para.strip()
        if not para:
            continue
        para = re.sub(r'\n(?![#\-\*])', ' ', para).strip()
        para_propre = para.replace("**", "").replace("*", "")

        if para_propre.startswith("### "):
            doc.add_heading(para_propre[4:].strip(), level=3)
        elif para_propre.startswith("## "):
            doc.add_heading(para_propre[3:].strip(), level=2)
        elif para_propre.startswith("# "):
            doc.add_heading(para_propre[2:].strip(), level=1)
        elif para_propre.startswith("- ") or para_propre.startswith("* "):
            for ligne in para_propre.split("\n"):
                ligne = ligne.strip().lstrip("- *").strip()
                if ligne:
                    p = doc.add_paragraph(style="List Bullet")
                    p.add_run(ligne).font.size = Pt(TAILLE_NRM)
        else:
            p = doc.add_paragraph()
            p.paragraph_format.space_after  = Pt(6)
            p.paragraph_format.space_before = Pt(3)
            p.paragraph_format.line_spacing = Pt(18)
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

            # CORRECTION : premiere phrase du paragraphe en gras (phrase
            # de synthese), reste en texte normal -- reproduit la
            # disposition des publications INS originales (phrase-titre
            # en gras suivie de l'explication chiffree), sans modifier
            # le texte genere par llama3:8b lui-meme.
            m = re.match(r'^(.*?[.!?])(\s+.*)?$', para_propre, flags=re.DOTALL)
            if m and m.group(2):
                premiere_phrase = m.group(1).strip()
                reste           = m.group(2).strip()
                r1 = p.add_run(premiere_phrase + " ")
                r1.font.bold = True
                p.add_run(reste)
            else:
                p.add_run(para_propre)


def _normaliser_texte(texte: str) -> str:
    """Minuscules + accents retires, pour une comparaison tolerante."""
    texte = texte.lower()
    return ''.join(c for c in unicodedata.normalize('NFD', texte)
                   if unicodedata.category(c) != 'Mn')


def _correspond_branche(paragraphe: str, nom_branche: str) -> bool:
    """
    Teste si un paragraphe du texte genere parle de cette branche,
    de facon tolerante aux accents et au genre/nombre (compare des
    racines de mots, pas les mots exacts).

    CORRECTIF : exige que TOUS les mots significatifs du nom de
    branche soient retrouves (pas seulement la moitie), avec un
    prefixe de 7 caracteres. Un prefixe court (5 car.) et un critere
    "majorite" causaient des faux positifs : "industries" et
    "industrielle" partagent les memes 5 premiers caracteres, donc
    "Industries extractives" matchait n'importe quel paragraphe
    mentionnant juste "industrielle" en general.
    """
    import re as _re
    p_norm = _normaliser_texte(paragraphe)
    b_norm = _normaliser_texte(nom_branche)
    stopmots = {"de", "la", "du", "des", "et", "en", "le", "les", "d", "l", "a"}
    mots = [m for m in _re.split(r"[^a-z0-9]+", b_norm)
            if m and m not in stopmots and len(m) > 3]
    if not mots:
        return False
    return all(m[:7] in p_norm for m in mots)


def _inserer_image(doc, chemin_png: str, legende: str):
    from docx.shared import Pt, Inches
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.add_run().add_picture(chemin_png, width=Inches(5.5))
    p_leg = doc.add_paragraph()
    p_leg.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_leg = p_leg.add_run(legende)
    r_leg.font.size = Pt(9)
    r_leg.font.italic = True
    doc.add_paragraph()
    if os.path.exists(chemin_png):
        try:
            os.unlink(chemin_png)
        except Exception:
            pass


def _ecrire_texte_avec_graphiques(doc, texte: str, titre_pub: str, periode: str,
                                   graphiques: dict = None):
    """
    Variante de _ecrire_texte() qui insere chaque graphique de branche
    juste apres le paragraphe qui le commente (correspondance par nom
    de branche, cf. _correspond_branche), au lieu de regrouper tous
    les graphiques en fin de document. Le graphique de synthese est
    place apres la premiere section (generalement "evolution globale").

    graphiques : {"synthese": chemin_ou_None, "branches": {nom: chemin}}
                 -- cf. modules.graphiques.generer_graphiques_associes().
                 Si None ou vide, se comporte comme _ecrire_texte().
    """
    from docx.shared import Pt
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    import re

    graphiques       = graphiques or {}
    branches_restant = dict(graphiques.get("branches", {}))
    synthese_chemin  = graphiques.get("synthese")
    synthese_placee  = False
    premiere_section_close = False

    texte = re.sub(r'\n(#{1,3} )', r'\n\n\1', texte)
    texte = re.sub(r'\n([A-ZA-U])', r'\n\n\1', texte)
    texte = re.sub(r'\n{3,}', '\n\n', texte)

    for para in texte.split("\n\n"):
        para = para.strip()
        if not para:
            continue
        para = re.sub(r'\n(?![#\-\*])', ' ', para).strip()
        para_propre = para.replace("**", "").replace("*", "")

        est_titre = para_propre.startswith(("# ", "## ", "### "))

        # Le graphique de synthese est place a la fin de la premiere
        # section (avant le 2e titre rencontre), pour suivre la
        # section "evolution globale" typique de ces publications.
        if est_titre and not premiere_section_close and doc.paragraphs:
            premiere_section_close = True
            if synthese_chemin and not synthese_placee:
                _inserer_image(doc, synthese_chemin, f"Figure : {titre_pub} -- {periode}")
                synthese_placee = True

        if para_propre.startswith("### "):
            doc.add_heading(para_propre[4:].strip(), level=3)
        elif para_propre.startswith("## "):
            doc.add_heading(para_propre[3:].strip(), level=2)
        elif para_propre.startswith("# "):
            doc.add_heading(para_propre[2:].strip(), level=1)
        elif para_propre.startswith("- ") or para_propre.startswith("* "):
            for ligne in para_propre.split("\n"):
                ligne = ligne.strip().lstrip("- *").strip()
                if ligne:
                    p = doc.add_paragraph(style="List Bullet")
                    p.add_run(ligne).font.size = Pt(TAILLE_NRM)
        else:
            p = doc.add_paragraph()
            p.paragraph_format.space_after  = Pt(6)
            p.paragraph_format.space_before = Pt(3)
            p.paragraph_format.line_spacing = Pt(18)
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

            m = re.match(r'^(.*?[.!?])(\s+.*)?$', para_propre, flags=re.DOTALL)
            if m and m.group(2):
                r1 = p.add_run(m.group(1).strip() + " ")
                r1.font.bold = True
                p.add_run(m.group(2).strip())
            else:
                p.add_run(para_propre)

            # Le graphique de la branche commentee par CE paragraphe
            # est insere juste en dessous (donc juste au-dessus du
            # paragraphe suivant), au lieu d'attendre la fin du document.
            branche_trouvee = None
            for nom_branche in list(branches_restant.keys()):
                if _correspond_branche(para_propre, nom_branche):
                    branche_trouvee = nom_branche
                    break
            if branche_trouvee:
                chemin = branches_restant.pop(branche_trouvee)
                _inserer_image(doc, chemin, f"Figure : {branche_trouvee} -- {periode}")

    # Filet de securite : graphique de synthese ou branches non
    # associees (aucun paragraphe correspondant trouve) -- inseres en
    # fin de document plutot que perdus silencieusement.
    if synthese_chemin and not synthese_placee:
        _inserer_image(doc, synthese_chemin, f"Figure : {titre_pub} -- {periode}")
    if branches_restant:
        doc.add_heading(
            "Autres représentations graphiques", level=2)
        for nom_branche, chemin in branches_restant.items():
            _inserer_image(doc, chemin, f"Figure : {nom_branche} -- {periode}")


def _charger_maquette_active(type_rapport: str):
    """
    Charge la maquette validee pour ce type de rapport, si elle existe.
    Retourne None si aucune maquette n'est enregistree ou si elle n'a
    pas ete validee (evite qu'un brouillon de maquette influence les
    exports en production).
    """
    try:
        from modules.database import charger_maquette
        m = charger_maquette(type_rapport)
        if m and m.get("valide"):
            return m
    except Exception as e:
        print(f"Maquette non chargee : {e}")
    return None


def _mise_en_forme_active(maquette: dict) -> dict:
    """
    Extrait la mise en forme visuelle (police, taille, marges) depuis
    structure_json de la maquette. Convention :
    structure_json = {"mise_en_forme": {...}}
    (cf. persistance.extraire_mise_en_forme_pdf). Tolerant si le champ
    est vide, absent, ou stocke en texte JSON brut. "Maquette" designe
    ici la mise en forme visuelle du document, pas une structure de
    sections a respecter.
    """
    sj = maquette.get("structure_json") if maquette else None
    if not sj:
        return {}
    if isinstance(sj, str):
        import json
        try:
            sj = json.loads(sj)
        except Exception:
            return {}
    if isinstance(sj, dict):
        return sj.get("mise_en_forme", {}) or {}
    return {}


def exporter_rapport_word(titre: str, periode: str,
                           texte: str, tableaux: list = None,
                           type_rapport: str = "conjoncture",
                           donnees_excel: dict = None,
                           type_graphique: str = "ligne_barres") -> BytesIO:
    """
    Exporte un rapport Word avec en-tete INS, texte, tableaux et graphiques.
    donnees_excel  : dict {nom_feuille: DataFrame} utilise pour generer les graphiques.
    type_graphique : cle parmi graphiques.TYPES_GRAPHIQUES (ex. "ligne_barres",
                     "aires_camembert", ...), transmise telle quelle a
                     generer_graphiques() pour laisser le choix a l'utilisateur.

    CORRECTION v7 : applique la mise en forme visuelle (police, taille,
    marges) de la maquette validee pour ce type_rapport, si elle existe
    (table maquettes, structure_json.mise_en_forme -- cf.
    persistance.extraire_mise_en_forme_pdf). L'en-tete institutionnel
    INS (_ajouter_entete_ins) garde toujours la charte graphique fixe :
    seul le corps du rapport (texte, titre de couverture) suit la
    maquette. Sans maquette validee, comportement inchange (constantes
    par defaut du prototype).
    """
    try:
        from docx import Document
        from docx.shared import Pt, Inches
        doc = Document()

        maquette      = _charger_maquette_active(type_rapport)
        mise_en_forme = _mise_en_forme_active(maquette) if maquette else {}

        _init_document(doc, mise_en_forme)
        _ajouter_entete_ins(doc)
        _ajouter_pied_de_page(doc, titre, periode)
        _page_titre(doc, titre, periode, datetime.now().year, mise_en_forme)

        # CORRECTION v8 : chaque graphique de branche est insere juste
        # apres le paragraphe qui le commente (au lieu d'etre regroupe
        # en fin de document), via generer_graphiques_associes() +
        # _ecrire_texte_avec_graphiques(). Si aucune donnee Excel n'est
        # fournie, comportement inchange (_ecrire_texte seule).
        graphiques_associes = None
        if donnees_excel:
            try:
                import sys as _sys, os as _os
                _base_dir = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
                if _base_dir not in _sys.path:
                    _sys.path.insert(0, _base_dir)
                from modules.graphiques import generer_graphiques_associes
                graphiques_associes = generer_graphiques_associes(
                    type_pub=type_rapport,
                    donnees_excel=donnees_excel,
                    periode=periode,
                    type_graphique=type_graphique
                )
            except ImportError:
                print("Module graphiques non disponible; graphiques ignorés")
            except Exception as _e:
                print(f"Erreur generation graphiques : {_e}")

        _ecrire_texte_avec_graphiques(doc, texte, titre, periode, graphiques_associes)

        # Tableaux de donnees
        if tableaux:
            doc.add_heading("Tableaux de données", level=2)
            for i, df in enumerate(tableaux, 1):
                if not df.empty:
                    inserer_tableau_word(doc, df, f"Tableau {i}")

        from docx.shared import Pt
        p_s = doc.add_paragraph()
        r_s = p_s.add_run(f"Source : INS Cameroun - {periode}")
        r_s.font.size = Pt(TAILLE_SRC); r_s.font.italic = True

        buf = BytesIO()
        doc.save(buf)
        buf.seek(0)
        return buf
    except Exception as e:
        import traceback
        print(f"Erreur export rapport Word : {e}")
        traceback.print_exc()
        return None