from __future__ import annotations

import html
import re
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path

import markdown
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Flowable,
    Frame,
    Image,
    KeepTogether,
    PageBreak,
    PageTemplate,
    Paragraph,
    Preformatted,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parent
DEFAULT_SOURCE = ROOT / "Volumen_01.md"
OUTPUT = ROOT / "Volumen_01.pdf"
ASSETS = ROOT / "assets"
CONTENT_WIDTH = A4[0] - 32 * mm
INK = colors.HexColor("#1f2328")
MUTED = colors.HexColor("#59636e")
ACCENT = colors.HexColor("#6639ba")
RULE = colors.HexColor("#d1d9e0")
PALE = colors.HexColor("#f6f8fa")

FONT_DIR = Path("C:/Windows/Fonts")
pdfmetrics.registerFont(TTFont("BookSans", str(FONT_DIR / "arial.ttf")))
pdfmetrics.registerFont(TTFont("BookSans-Bold", str(FONT_DIR / "arialbd.ttf")))
pdfmetrics.registerFont(TTFont("BookSans-Italic", str(FONT_DIR / "ariali.ttf")))
pdfmetrics.registerFont(TTFont("BookSans-BoldItalic", str(FONT_DIR / "arialbi.ttf")))
pdfmetrics.registerFont(TTFont("BookMono", str(FONT_DIR / "consola.ttf")))
pdfmetrics.registerFontFamily(
    "BookSans",
    normal="BookSans",
    bold="BookSans-Bold",
    italic="BookSans-Italic",
    boldItalic="BookSans-BoldItalic",
)


@dataclass
class Element:
    tag: str
    attrs: dict[str, str] = field(default_factory=dict)
    children: list[Element | str] = field(default_factory=list)


class FragmentParser(HTMLParser):
    VOID = {"br", "hr", "img"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.root = Element("root")
        self.stack = [self.root]

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        node = Element(tag, {key: value or "" for key, value in attrs})
        self.stack[-1].children.append(node)
        if tag not in self.VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.stack[-1].children.append(
            Element(tag, {key: value or "" for key, value in attrs})
        )

    def handle_endtag(self, tag: str) -> None:
        for position in range(len(self.stack) - 1, 0, -1):
            if self.stack[position].tag == tag:
                del self.stack[position:]
                return

    def handle_data(self, data: str) -> None:
        if data:
            self.stack[-1].children.append(data)


def plain_text(node: Element | str) -> str:
    if isinstance(node, str):
        return node
    return "".join(plain_text(child) for child in node.children)


def inline_markup(node: Element | str) -> str:
    if isinstance(node, str):
        return html.escape(node, quote=False)
    content = "".join(inline_markup(child) for child in node.children)
    if node.tag in {"strong", "b"}:
        return f"<b>{content}</b>"
    if node.tag in {"em", "i"}:
        return f"<i>{content}</i>"
    if node.tag == "code":
        return f'<font name="BookMono">{content}</font>'
    if node.tag == "a":
        href = html.escape(node.attrs.get("href", ""), quote=True)
        return f'<link href="{href}" color="#0969da">{content}</link>'
    if node.tag == "br":
        return "<br/>"
    if node.tag == "sup":
        return f"<super>{content}</super>"
    if node.tag == "sub":
        return f"<sub>{content}</sub>"
    if node.tag == "del":
        return f"<strike>{content}</strike>"
    if node.tag in {"p", "div", "span"}:
        return content
    return content


def paragraph_markup(node: Element) -> str:
    return inline_markup(node).strip()


def numbered_canvas_factory(start_page: int, volume_label: str):
    from reportlab.pdfgen.canvas import Canvas

    page_stats = {"physical_page_count": 0, "final_global_page": start_page - 1}

    class NumberedCanvas(Canvas):
        def __init__(self, *canvas_args, **canvas_kwargs):
            super().__init__(*canvas_args, **canvas_kwargs)
            self._saved_page_states = []
            self.physical_page_count = 0
            self.final_global_page = start_page - 1

        def showPage(self):
            self._saved_page_states.append(dict(self.__dict__))
            self._startPage()

        def save(self):
            local_page_count = len(self._saved_page_states)
            final_global_page = start_page + local_page_count - 1
            page_stats["physical_page_count"] = local_page_count
            page_stats["final_global_page"] = final_global_page
            for state in self._saved_page_states:
                self.__dict__.update(state)
                page = start_page + self._pageNumber - 1
                self.saveState()
                self.setStrokeColor(RULE)
                self.setLineWidth(0.45)
                self.line(16 * mm, 13 * mm, A4[0] - 16 * mm, 13 * mm)
                self.setFont("BookSans", 7.5)
                self.setFillColor(MUTED)
                self.drawString(16 * mm, 8.5 * mm, f"DATA ENGINEERING - {volume_label}")
                label = f"Página {page} / {final_global_page}"
                self.drawRightString(A4[0] - 16 * mm, 8.5 * mm, label)
                self.restoreState()
                Canvas.showPage(self)
            Canvas.save(self)

    NumberedCanvas.page_stats = page_stats
    return NumberedCanvas


class BookDocTemplate(BaseDocTemplate):
    def __init__(self, filename: str, start_page: int = 1, volume_label: str = "VOLUMEN 01"):
        super().__init__(
            filename,
            pagesize=A4,
            leftMargin=16 * mm,
            rightMargin=16 * mm,
            topMargin=17 * mm,
            bottomMargin=18 * mm,
            title=f"Data Engineering - {volume_label.title()}",
            author="Apuntes de estudio · ICARO",
            subject="Fundamentos, pipelines y arquitecturas de datos",
        )
        frame = Frame(
            self.leftMargin,
            self.bottomMargin,
            self.width,
            self.height,
            id="book",
            leftPadding=0,
            rightPadding=0,
            topPadding=0,
            bottomPadding=0,
        )
        self.addPageTemplates([PageTemplate(id="normal", frames=[frame])])
        self._heading_counter = 0
        self.start_page = start_page
        self.entries: list[tuple[int, str, int]] = []

    def afterFlowable(self, flowable: Flowable) -> None:
        if not isinstance(flowable, Paragraph):
            return
        style_name = flowable.style.name
        if style_name not in {"BookChapter", "BookSection"}:
            return
        level = 0 if style_name == "BookChapter" else 1
        text = flowable.getPlainText()
        key = f"book-heading-{self._heading_counter}"
        self._heading_counter += 1
        self.canv.bookmarkPage(key)
        self.canv.addOutlineEntry(text[:100], key, level=level, closed=level > 0)
        global_page = self.start_page + self.page - 1
        self.entries.append((level, text, global_page))


styles = getSampleStyleSheet()
styles.add(
    ParagraphStyle(
        name="CoverTitle",
        parent=styles["Title"],
        fontName="BookSans-Bold",
        fontSize=30,
        leading=35,
        textColor=INK,
        alignment=TA_LEFT,
        spaceAfter=12,
    )
)
styles.add(
    ParagraphStyle(
        name="CoverSubtitle",
        parent=styles["Normal"],
        fontName="BookSans",
        fontSize=16,
        leading=21,
        textColor=ACCENT,
        spaceAfter=14,
    )
)
styles.add(
    ParagraphStyle(
        name="BookChapter",
        parent=styles["Heading1"],
        fontName="BookSans-Bold",
        fontSize=19,
        leading=23,
        textColor=INK,
        spaceBefore=4,
        spaceAfter=12,
        keepWithNext=True,
    )
)
styles.add(
    ParagraphStyle(
        name="CoverTOCHeading",
        parent=styles["BookChapter"],
    )
)
styles.add(
    ParagraphStyle(
        name="BookSection",
        parent=styles["Heading2"],
        fontName="BookSans-Bold",
        fontSize=14,
        leading=17,
        textColor=ACCENT,
        spaceBefore=13,
        spaceAfter=7,
        keepWithNext=True,
    )
)
styles.add(
    ParagraphStyle(
        name="BookSubsection",
        parent=styles["Heading3"],
        fontName="BookSans-Bold",
        fontSize=11,
        leading=14,
        textColor=INK,
        spaceBefore=9,
        spaceAfter=5,
        keepWithNext=True,
    )
)
styles.add(
    ParagraphStyle(
        name="BookBody",
        parent=styles["BodyText"],
        fontName="BookSans",
        fontSize=9.2,
        leading=12.4,
        textColor=INK,
        spaceAfter=6,
        alignment=TA_LEFT,
        allowWidows=0,
        allowOrphans=0,
    )
)
styles.add(
    ParagraphStyle(
        name="BookSmall",
        parent=styles["BodyText"],
        fontName="BookSans",
        fontSize=7.6,
        leading=9.3,
        textColor=INK,
        spaceAfter=0,
    )
)
styles.add(
    ParagraphStyle(
        name="BookBullet",
        parent=styles["BodyText"],
        fontName="BookSans",
        fontSize=9.2,
        leading=12,
        textColor=INK,
        leftIndent=13,
        firstLineIndent=-9,
        spaceAfter=3,
    )
)
styles.add(
    ParagraphStyle(
        name="BookQuote",
        parent=styles["BodyText"],
        fontName="BookSans-Italic",
        fontSize=9.4,
        leading=13,
        textColor=INK,
        leftIndent=6,
        spaceAfter=2,
    )
)
styles.add(
    ParagraphStyle(
        name="BookCode",
        fontName="BookMono",
        fontSize=7.6,
        leading=9.5,
        textColor=INK,
    )
)
styles.add(
    ParagraphStyle(
        name="TOCChapter",
        fontName="BookSans-Bold",
        fontSize=10,
        leading=14,
        leftIndent=0,
        firstLineIndent=0,
        spaceBefore=4,
        textColor=INK,
    )
)
styles.add(
    ParagraphStyle(
        name="TOCSection",
        fontName="BookSans",
        fontSize=8.5,
        leading=11,
        leftIndent=12,
        firstLineIndent=0,
        textColor=MUTED,
    )
)


def as_paragraph(node: Element, style=styles["BookBody"]) -> Paragraph:
    return Paragraph(paragraph_markup(node), style)


def make_table(node: Element):
    rows = []

    def find_rows(parent: Element):
        for child in parent.children:
            if not isinstance(child, Element):
                continue
            if child.tag == "tr":
                yield child
            else:
                yield from find_rows(child)

    for row_node in find_rows(node):
        cells = [
            cell for cell in row_node.children
            if isinstance(cell, Element) and cell.tag in {"th", "td"}
        ]
        if cells:
            rows.append(cells)
    if not rows:
        return None
    column_count = max(len(row) for row in rows)
    column_width = CONTENT_WIDTH / column_count
    data = []
    for row in rows:
        converted = []
        for cell in row:
            cell_markup = "<br/>".join(
                paragraph_markup(child)
                for child in cell.children
                if isinstance(child, Element) and child.tag == "p"
            )
            if not cell_markup:
                cell_markup = inline_markup(cell)
            converted.append(Paragraph(cell_markup.strip(), styles["BookSmall"]))
        converted.extend(
            Paragraph("", styles["BookSmall"])
            for _ in range(column_count - len(converted))
        )
        data.append(converted)
    result = Table(data, repeatRows=1, colWidths=[column_width] * column_count, hAlign="LEFT")
    result.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#eef2f6")),
                ("TEXTCOLOR", (0, 0), (-1, 0), INK),
                ("GRID", (0, 0), (-1, -1), 0.4, RULE),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    return result


def code_block(node: Element):
    text = plain_text(node).strip("\n")
    if not text:
        return None
    code = Preformatted(
        html.escape(text, quote=False),
        styles["BookCode"],
        maxLineLength=100,
    )
    table = Table([[code]], colWidths=[CONTENT_WIDTH], hAlign="LEFT")
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), PALE),
                ("BOX", (0, 0), (-1, -1), 0.5, RULE),
                ("LEFTPADDING", (0, 0), (-1, -1), 7),
                ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    return table


def image_block(node: Element):
    image_node = next(
        (
            child
            for child in node.children
            if isinstance(child, Element) and child.tag == "img"
        ),
        None,
    )
    if image_node is None:
        return None
    src = image_node.attrs.get("src", "")
    target = (ROOT / src).resolve()
    if target.parent != ASSETS.resolve():
        raise ValueError(f"La imagen Markdown debe apuntar a libro/assets/: {src}")
    if not target.is_file():
        raise FileNotFoundError(f"No se encontró la imagen referenciada: {target}")
    image = Image(str(target), width=CONTENT_WIDTH, height=92 * mm, kind="proportional")
    image.hAlign = "CENTER"
    return image


def emit_list(node: Element, story: list, depth: int = 0) -> None:
    ordered = node.tag == "ol"
    for number, item in enumerate(
        (child for child in node.children if isinstance(child, Element) and child.tag == "li"),
        start=1,
    ):
        prefix = f"{number}." if ordered else "•"
        direct_nodes = [
            child
            for child in item.children
            if not isinstance(child, Element) or child.tag not in {"ul", "ol"}
        ]
        content = "".join(inline_markup(child) for child in direct_nodes).strip()
        if content:
            story.append(
                Paragraph(
                    content,
                    ParagraphStyle(
                        f"ListDepth{depth}",
                        parent=styles["BookBullet"],
                        leftIndent=13 + depth * 10,
                        firstLineIndent=-9,
                    ),
                    bulletText=prefix,
                )
            )
        for child in item.children:
            if isinstance(child, Element) and child.tag in {"ul", "ol"}:
                emit_list(child, story, depth + 1)


def callout(node: Element):
    content = []
    for child in node.children:
        if isinstance(child, Element) and child.tag == "p":
            content.append(as_paragraph(child, styles["BookQuote"]))
        elif isinstance(child, Element):
            markup = inline_markup(child).strip()
            if markup:
                content.append(Paragraph(markup, styles["BookQuote"]))
    if not content:
        content = [Paragraph(inline_markup(node).strip(), styles["BookQuote"])]
    box = Table([[content]], colWidths=[CONTENT_WIDTH], hAlign="LEFT")
    box.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f6f3fb")),
                ("LINEBEFORE", (0, 0), (0, 0), 3, ACCENT),
                ("LEFTPADDING", (0, 0), (-1, -1), 9),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    return box


def split_toc_entries(
    entries: list[tuple[int, str, int]],
) -> list[list[tuple[int, str, int]]]:
    if len(entries) < 2:
        return [entries]
    section_starts = [
        index
        for index, (level, _, _) in enumerate(entries)
        if level == 0 and index > 0
    ]
    split_at = (
        min(section_starts, key=lambda index: abs(index - len(entries) / 2))
        if section_starts
        else (len(entries) + 1) // 2
    )
    return [entries[:split_at], entries[split_at:]]


def make_cover(
    story: list,
    entries: list[tuple[int, str, int]],
    volume_label: str,
    edition_date: str,
    cover_subtitle: str,
) -> None:
    story.extend(
        [
            Spacer(1, 34 * mm),
            Paragraph("DATA ENGINEERING", styles["CoverTitle"]),
            Paragraph(html.escape(cover_subtitle), styles["CoverSubtitle"]),
            Spacer(1, 6 * mm),
        ]
    )
    summary = Table(
        [
            [
                Paragraph(
                    f"<b>{html.escape(volume_label)}</b><br/><br/>"
                    "Apuntes de estudio<br/>"
                    "Curso de Data Engineering en Azure<br/><br/>"
                    "ICARO",
                    styles["BookBody"],
                )
            ]
        ],
        colWidths=[CONTENT_WIDTH],
        rowHeights=[45 * mm],
    )
    summary.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f3effa")),
                ("BOX", (0, 0), (-1, -1), 0.8, ACCENT),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 14),
                ("RIGHTPADDING", (0, 0), (-1, -1), 14),
            ]
        )
    )
    story.extend(
        [
            summary,
            Spacer(1, 10 * mm),
            Paragraph(
                f"Edición de trabajo · {html.escape(edition_date)}"
                if edition_date
                else "",
                ParagraphStyle(
                    "CoverDate",
                    parent=styles["BookBody"],
                    fontSize=9,
                    textColor=MUTED,
                ),
            ),
            PageBreak(),
        ]
    )
    toc_pages = split_toc_entries(entries)
    for page_index, page_entries in enumerate(toc_pages):
        if page_index:
            story.append(PageBreak())
        heading = (
            f"Contenido ({page_index + 1}/{len(toc_pages)})"
            if len(toc_pages) > 1
            else "Contenido"
        )
        story.append(Paragraph(heading, styles["CoverTOCHeading"]))
        toc_rows = []
        for level, text, page in page_entries:
            title_style = styles["TOCChapter"] if level == 0 else styles["TOCSection"]
            title = Paragraph(html.escape(text, quote=False), title_style)
            page_number = Paragraph(
                str(page),
                ParagraphStyle(
                    f"TOCPage{level}",
                    parent=title_style,
                    alignment=2,
                    leftIndent=0,
                ),
            )
            toc_rows.append([title, page_number])
        if not toc_rows:
            toc_rows.append(
                [
                    Paragraph("Índice del volumen", styles["BookBody"]),
                    Paragraph("", styles["BookBody"]),
                ]
            )
        toc_table = Table(
            toc_rows,
            colWidths=[CONTENT_WIDTH - 12 * mm, 12 * mm],
            hAlign="LEFT",
        )
        toc_table.setStyle(
            TableStyle(
                [
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 0),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 2),
                    ("TOPPADDING", (0, 0), (-1, -1), 2),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
                ]
            )
        )
        story.append(toc_table)
    story.append(PageBreak())


def make_story(
    entries: list[tuple[int, str, int]],
    source_path: Path,
    volume_label: str,
) -> list:
    source = source_path.read_text(encoding="utf-8")
    edition_match = re.search(
        r"\*\*Edici[oó]n de trabajo:\*\*\s*(.+)",
        source,
    )
    edition_date = edition_match.group(1).strip() if edition_match else ""
    subtitle_match = re.search(r"^##\s+(.+)$", source, re.MULTILINE)
    cover_subtitle = subtitle_match.group(1).strip() if subtitle_match else ""
    fragment = markdown.markdown(
        source,
        extensions=["tables", "fenced_code", "sane_lists", "toc"],
    )
    parser = FragmentParser()
    parser.feed(fragment)

    story: list = []
    make_cover(story, entries, volume_label, edition_date, cover_subtitle)
    skip_title = True
    skip_subtitle = True
    skip_metadata = 2
    skip_manual_toc_list = False

    nodes = parser.root.children
    node_index = 0
    while node_index < len(nodes):
        node = nodes[node_index]
        if isinstance(node, str):
            node_index += 1
            continue
        if node.tag == "h1" and skip_title:
            skip_title = False
            node_index += 1
            continue
        if node.tag == "h2" and skip_subtitle:
            skip_subtitle = False
            node_index += 1
            continue
        text = plain_text(node).strip()
        if node.tag == "p" and skip_metadata and (
            text.startswith("Apuntes de estudio") or text.startswith("Edición de trabajo")
        ):
            skip_metadata -= 1
            node_index += 1
            continue
        if node.tag == "h2" and text == "Contenido":
            skip_manual_toc_list = True
            node_index += 1
            continue
        if node.tag == "ol" and skip_manual_toc_list:
            skip_manual_toc_list = False
            node_index += 1
            continue

        if node.tag == "h1":
            story.append(PageBreak())
            story.append(Paragraph(inline_markup(node), styles["BookChapter"]))
        elif node.tag == "h2":
            story.append(Paragraph(inline_markup(node), styles["BookSection"]))
        elif node.tag in {"h3", "h4"}:
            story.append(Paragraph(inline_markup(node), styles["BookSubsection"]))
        elif node.tag == "p":
            image = image_block(node)
            if image is not None:
                figure = [image]
                if (
                    node_index + 1 < len(nodes)
                    and isinstance(nodes[node_index + 1], Element)
                    and nodes[node_index + 1].tag == "p"
                    and image_block(nodes[node_index + 1]) is None
                ):
                    figure.extend(
                        [Spacer(1, 3), as_paragraph(nodes[node_index + 1])]
                    )
                    node_index += 1
                story.append(KeepTogether(figure))
            else:
                story.append(as_paragraph(node))
        elif node.tag in {"ul", "ol"}:
            emit_list(node, story)
        elif node.tag == "table":
            table = make_table(node)
            if table is not None:
                story.extend([table, Spacer(1, 5)])
        elif node.tag == "pre":
            block = code_block(node)
            if block is not None:
                story.extend([block, Spacer(1, 6)])
        elif node.tag == "blockquote":
            story.extend([callout(node), Spacer(1, 5)])
        elif node.tag == "hr":
            rule = Table([[""]], colWidths=[CONTENT_WIDTH], rowHeights=[0.6])
            rule.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), RULE)]))
            story.extend([Spacer(1, 5), rule, Spacer(1, 5)])
        node_index += 1
    return story


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Genera un PDF A4 paginado desde una fuente Markdown del libro."
    )
    parser.add_argument(
        "--source",
        type=Path,
        default=DEFAULT_SOURCE,
        help="Manuscrito Markdown (predeterminado: libro/Volumen_01.md).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=OUTPUT,
        help="Ruta del PDF de salida (predeterminado: libro/Volumen_01.pdf).",
    )
    parser.add_argument(
        "--start-page",
        type=int,
        default=1,
        help=(
            "Primer número de página global. El total mostrado será "
            "start-page + páginas físicas del PDF - 1."
        ),
    )
    args = parser.parse_args()
    if args.start_page < 1:
        parser.error("--start-page debe ser mayor o igual que 1.")

    source_path = args.source.resolve()
    output_path = args.output.resolve()
    volume_label = source_path.stem.replace("_", " ").upper()
    entries: list[tuple[int, str, int]] = []
    for _ in range(6):
        canvasmaker = numbered_canvas_factory(args.start_page, volume_label)
        document = BookDocTemplate(
            str(output_path),
            start_page=args.start_page,
            volume_label=volume_label,
        )
        document.build(
            make_story(entries, source_path, volume_label),
            canvasmaker=canvasmaker,
        )
        if document.entries == entries:
            break
        entries = document.entries
    else:
        raise RuntimeError("El índice no estabilizó su paginación en seis pasadas.")
    physical_pages = canvasmaker.page_stats["physical_page_count"]
    if physical_pages < 1:
        raise RuntimeError("No se pudo determinar la cantidad de páginas generadas.")
    print(f"PDF generado: {output_path}")
    print(f"Páginas físicas: {physical_pages}")
    print(f"Numeración global: {args.start_page}-{args.start_page + physical_pages - 1}")
