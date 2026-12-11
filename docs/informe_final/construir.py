"""Construye el informe final (DOCX y PDF) a partir de Informe_Final_NexoPlay.md.

Requisitos: Pandoc 3 en PATH, `pip install python-docx pywin32` y Microsoft Word
(para actualizar el índice y exportar el PDF). Uso, desde la raíz del repositorio:

    python docs/informe_final/construir.py
"""
from __future__ import annotations

import subprocess
from pathlib import Path

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor, Cm

AQUI = Path(__file__).resolve().parent
FUENTE = AQUI / "Informe_Final_NexoPlay.md"
REFERENCIA = AQUI / "referencia.docx"
DOCX = AQUI / "Informe_Final_NexoPlay.docx"
PDF = AQUI / "Informe_Final_NexoPlay.pdf"

TINTA = RGBColor(0x17, 0x2B, 0x45)
AZUL = RGBColor(0x24, 0x4B, 0x75)
GRIS = RGBColor(0x52, 0x65, 0x7A)


def estilo(doc, nombre, tipo=WD_STYLE_TYPE.PARAGRAPH):
    try:
        return doc.styles[nombre]
    except KeyError:
        return doc.styles.add_style(nombre, tipo)


def preparar_referencia() -> None:
    subprocess.run(["pandoc", "-o", str(REFERENCIA), "--print-default-data-file", "reference.docx"], check=True)
    doc = Document(str(REFERENCIA))
    for section in doc.sections:
        section.page_height, section.page_width = Cm(29.7), Cm(21.0)
        section.top_margin = section.bottom_margin = Cm(2.3)
        section.left_margin = section.right_margin = Cm(2.4)

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    normal.font.color.rgb = TINTA
    for nombre in ("Body Text", "First Paragraph", "Compact"):
        s = estilo(doc, nombre)
        s.font.name = "Calibri"
        s.font.size = Pt(11)
        s.paragraph_format.space_after = Pt(6)
        s.paragraph_format.line_spacing = 1.15
        if nombre != "Compact":
            s.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    for nivel, tam, color in ((1, 16, AZUL), (2, 13, AZUL), (3, 11.5, TINTA)):
        s = doc.styles[f"Heading {nivel}"]
        s.font.name = "Calibri"
        s.font.size = Pt(tam)
        s.font.bold = True
        s.font.color.rgb = color
        s.paragraph_format.space_before = Pt(18 if nivel == 1 else 12)
        s.paragraph_format.space_after = Pt(6)
        s.paragraph_format.keep_with_next = True
        rpr = s.element.get_or_add_rPr()
        fuentes = rpr.find(qn("w:rFonts"))
        if fuentes is not None:
            for atributo in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
                fuentes.attrib.pop(qn(atributo), None)
        s.font.name = "Calibri"

    verbatim = estilo(doc, "Verbatim Char", WD_STYLE_TYPE.CHARACTER)
    verbatim.font.name = "Consolas"
    verbatim.font.size = Pt(9)
    codigo = estilo(doc, "Source Code")
    codigo.font.name = "Consolas"
    codigo.font.size = Pt(8.5)
    pf = codigo.paragraph_format
    pf.space_before, pf.space_after = Pt(4), Pt(8)

    leyenda = estilo(doc, "Image Caption")
    leyenda.font.size = Pt(9)
    leyenda.font.italic = True
    leyenda.font.color.rgb = GRIS
    leyenda.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    leyenda.paragraph_format.space_after = Pt(12)
    figura = estilo(doc, "Captioned Figure")
    figura.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    figura.paragraph_format.keep_with_next = True

    for nombre, tam, negrita, color, antes in (
        ("Portada logo", 11, False, TINTA, 40),
        ("Portada centro", 12, True, GRIS, 6),
        ("Portada titulo", 26, True, AZUL, 70),
        ("Portada subtitulo", 14, False, GRIS, 10),
        ("Portada datos", 12, False, TINTA, 4),
    ):
        s = estilo(doc, nombre)
        s.base_style = doc.styles["Normal"]
        s.font.size = Pt(tam)
        s.font.bold = negrita
        s.font.color.rgb = color
        s.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        s.paragraph_format.space_before = Pt(antes)
        s.paragraph_format.space_after = Pt(4)
    doc.styles["Portada datos"].paragraph_format.space_before = Pt(2)

    toc = estilo(doc, "TOC Heading")
    toc.font.size = Pt(16)
    toc.font.bold = True
    toc.font.color.rgb = AZUL
    doc.save(str(REFERENCIA))


def convertir() -> None:
    subprocess.run([
        "pandoc", str(FUENTE.name), "-o", str(DOCX.name),
        "--reference-doc", str(REFERENCIA.name),
        "--resource-path", ".",
        "--number-sections",
        "--syntax-highlighting", "pygments",
        "-f", "markdown+fenced_divs+raw_attribute",
    ], cwd=AQUI, check=True)


def ajustar_docx() -> None:
    """Quita el bloque de título que genera Pandoc (la portada es propia) y da formato a las tablas."""
    doc = Document(str(DOCX))
    for p in list(doc.paragraphs)[:3]:
        if p.style.name in ("Title", "Subtitle"):
            p._element.getparent().remove(p._element)
    for tabla in doc.tables:
        tabla.autofit = True
        tbl_pr = tabla._tbl.tblPr
        bordes = tbl_pr.find(qn("w:tblBorders"))
        if bordes is None:
            bordes = tbl_pr.makeelement(qn("w:tblBorders"), {})
            tbl_pr.append(bordes)
        for lado in ("top", "left", "bottom", "right", "insideH", "insideV"):
            e = bordes.makeelement(qn(f"w:{lado}"), {qn("w:val"): "single", qn("w:sz"): "4", qn("w:color"): "C9D5E2"})
            bordes.append(e)
        ultima = len(tabla.rows) - 1
        for i, fila in enumerate(tabla.rows):
            tr_pr = fila._tr.get_or_add_trPr()
            tr_pr.append(tr_pr.makeelement(qn("w:cantSplit"), {}))
            for celda in fila.cells:
                if i == 0:
                    tc_pr = celda._tc.get_or_add_tcPr()
                    sombra = tc_pr.makeelement(qn("w:shd"), {qn("w:val"): "clear", qn("w:fill"): "E6EEF6"})
                    tc_pr.append(sombra)
                for p in celda.paragraphs:
                    p.paragraph_format.space_after = Pt(2)
                    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
                    if len(tabla.rows) <= 14 and i < ultima:
                        p.paragraph_format.keep_with_next = True
                    for r in p.runs:
                        r.font.size = Pt(9.5)
                        if i == 0:
                            r.font.bold = True
    # Párrafos con URL o código largo: alineación izquierda para evitar espacios estirados.
    en_referencias = False
    for p in doc.paragraphs:
        if p.style.name.startswith("Heading"):
            en_referencias = "Referencias" in p.text
            continue
        largo = any(len(r.text) > 30 and r.style is not None and r.style.name == "Verbatim Char" for r in p.runs)
        if en_referencias or largo or "http" in p.text:
            p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    # Pie de página con número de página.
    seccion = doc.sections[-1]
    pie = seccion.footer.paragraphs[0]
    pie.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = pie.add_run("NexoPlay · Informe técnico final · ")
    run.font.size = Pt(8.5)
    run.font.color.rgb = GRIS
    for tipo, texto in (("begin", None), (None, " PAGE "), ("end", None)):
        r = pie.add_run()
        r.font.size = Pt(8.5)
        r.font.color.rgb = GRIS
        if tipo:
            fld = r._r.makeelement(qn("w:fldChar"), {qn("w:fldCharType"): tipo})
        else:
            fld = r._r.makeelement(qn("w:instrText"), {qn("xml:space"): "preserve"})
            fld.text = texto
        r._r.append(fld)
    seccion.different_first_page_header_footer = True
    doc.save(str(DOCX))


def exportar_pdf() -> None:
    import win32com.client  # pywin32

    word = win32com.client.DispatchEx("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    try:
        doc = word.Documents.Open(str(DOCX))
        for toc in doc.TablesOfContents:
            toc.Update()
        doc.Fields.Update()
        doc.Save()
        doc.ExportAsFixedFormat(str(PDF), 17, OpenAfterExport=False, OptimizeFor=0,
                                CreateBookmarks=1, DocStructureTags=True)
        paginas = doc.ComputeStatistics(2)
        doc.Close(False)
        print(f"PDF: {PDF.name} ({paginas} páginas)")
    finally:
        word.Quit()


if __name__ == "__main__":
    preparar_referencia()
    convertir()
    ajustar_docx()
    exportar_pdf()
    REFERENCIA.unlink(missing_ok=True)
    print(f"DOCX: {DOCX.name}")
