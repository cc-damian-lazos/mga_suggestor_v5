#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Genera el PDF de análisis de los 20 casos de cotización."""

import os
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.platypus import (
    BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle,
    PageBreak, KeepTogether, NextPageTemplate, HRFlowable,
)

OUT = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "reporte_comparacion_casos_de_cotizacion.pdf",
)

# ---------------------------------------------------------------------------
# Paleta y estilos
# ---------------------------------------------------------------------------
NAVY = HexColor("#1B2A41")
NAVY_2 = HexColor("#243B55")
TEAL = HexColor("#2A9D8F")
TEAL_DARK = HexColor("#1F7A70")
AMBER = HexColor("#B7791F")
GREEN = HexColor("#2F855A")
RED = HexColor("#C53030")
INK = HexColor("#263238")
MID = HexColor("#5F6B76")
LIGHT = HexColor("#F4F6F8")
BORDER = HexColor("#DDE3E8")
GREEN_BG = HexColor("#E6F4EA")
AMBER_BG = HexColor("#FFF4D6")
RED_BG = HexColor("#FDE8E8")
TEAL_BG = HexColor("#EDF7F5")
AMBER_LIGHT = HexColor("#FFF8E8")

BODY = ParagraphStyle(
    "body", fontName="Helvetica", fontSize=9.3, leading=13.2,
    textColor=INK, spaceAfter=5, alignment=TA_LEFT,
)
SMALL = ParagraphStyle(
    "small", fontName="Helvetica", fontSize=8.2, leading=11.2,
    textColor=INK, spaceAfter=3,
)
TINY = ParagraphStyle(
    "tiny", fontName="Helvetica", fontSize=7.6, leading=10.0,
    textColor=INK, spaceAfter=2,
)
H1 = ParagraphStyle(
    "h1", fontName="Helvetica-Bold", fontSize=16, leading=19,
    textColor=NAVY, spaceBefore=4, spaceAfter=0, keepWithNext=1,
)
H2 = ParagraphStyle(
    "h2", fontName="Helvetica-Bold", fontSize=11.3, leading=14,
    textColor=NAVY, spaceBefore=11, spaceAfter=4, keepWithNext=1,
)
H3 = ParagraphStyle(
    "h3", fontName="Helvetica-Bold", fontSize=9.6, leading=12,
    textColor=TEAL_DARK, spaceBefore=7, spaceAfter=2, keepWithNext=1,
)
QUOTE = ParagraphStyle(
    "quote", fontName="Helvetica-Oblique", fontSize=8.9, leading=12.7,
    textColor=HexColor("#33424C"), spaceAfter=0,
)
BULLET = ParagraphStyle(
    "bullet", parent=BODY, leftIndent=13, bulletIndent=2, spaceAfter=3,
)
BULLET_SMALL = ParagraphStyle(
    "bullet_small", parent=SMALL, leftIndent=12, bulletIndent=1, spaceAfter=2,
)
THEAD = ParagraphStyle(
    "thead", fontName="Helvetica-Bold", fontSize=7.8, leading=9.6,
    textColor=colors.white, alignment=TA_LEFT,
)
TBODY = ParagraphStyle(
    "tbody", fontName="Helvetica", fontSize=7.6, leading=9.5,
    textColor=INK, alignment=TA_LEFT,
)
TBODY_C = ParagraphStyle(
    "tbody_c", parent=TBODY, alignment=TA_CENTER,
)
CASE_TITLE = ParagraphStyle(
    "case_title", fontName="Helvetica", fontSize=9.2, leading=11.5,
    textColor=colors.white,
)
CASE_BADGE = ParagraphStyle(
    "case_badge", fontName="Helvetica-Bold", fontSize=7.6, leading=9,
    textColor=colors.white, alignment=TA_CENTER,
)
BADGE_MAP = {
    "Correcto": (GREEN, colors.white),
    "Parcial": (AMBER, colors.white),
    "Error": (RED, colors.white),
}
LIGHT_MAP = {
    "Correcto": (GREEN_BG, GREEN),
    "Parcial": (AMBER_BG, AMBER),
    "Error": (RED_BG, RED),
}

CONTENT_W = 520


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def P(text, style=BODY):
    return Paragraph(text, style)


def B(text, style=BULLET):
    return Paragraph(text, style, bulletText="•")


def section_heading(num, title):
    return [
        P(
            f"<font color='#2A9D8F' size='9.5'><b>{num}</b></font>"
            f"&nbsp;&nbsp;<font color='#1B2A41' size='16'><b>{title}</b></font>",
            H1,
        ),
        HRFlowable(width="100%", thickness=1.2, color=TEAL,
                   spaceBefore=4, spaceAfter=9),
    ]


def quote_box(text):
    t = Table([[P(text, QUOTE)]], colWidths=[CONTENT_W])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), TEAL_BG),
        ("LINEBEFORE", (0, 0), (0, -1), 3, TEAL),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    return t


def rule_box(text, tone="teal"):
    bg = TEAL_BG if tone == "teal" else AMBER_LIGHT
    line = TEAL if tone == "teal" else AMBER
    t = Table([[P(text, SMALL)]], colWidths=[CONTENT_W])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("LINEBEFORE", (0, 0), (0, -1), 3, line),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    return t


def route_box():
    text = (
        "<b>En este documento:</b> resumen ejecutivo · métricas del ejercicio · "
        "comparación de los 20 casos · análisis caso por caso · los cinco errores "
        "más costosos · áreas de mejora · lección de precedencia · conclusión · "
        "metodología y glosario."
    )
    t = Table([[P(text, SMALL)]], colWidths=[CONTENT_W])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT),
        ("LINEBEFORE", (0, 0), (0, -1), 2.5, NAVY),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    return t


def case_header(num, title, verdict):
    bg, _ = BADGE_MAP[verdict]
    left = Paragraph(f"<font size='9.6'><b>CASO {num}</b></font>&nbsp;&nbsp;{title}", CASE_TITLE)
    right = Paragraph(verdict.upper(), CASE_BADGE)
    t = Table([[left, right]], colWidths=[432, 88])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, 0), NAVY),
        ("BACKGROUND", (1, 0), (1, 0), bg),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (0, 0), 10),
        ("RIGHTPADDING", (0, 0), (0, 0), 6),
        ("LEFTPADDING", (1, 0), (1, 0), 3),
        ("RIGHTPADDING", (1, 0), (1, 0), 3),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    t.keepWithNext = 1
    return t


def cp(label, text):
    return P(f"<b><font color='#1F7A70'>{label}.</font></b> {text}")


def add_case(num, title, verdict, clave, respuesta, aciertos=None,
             errores=None, causa=None, extra=None):
    story.append(Spacer(1, 10))
    story.append(KeepTogether([
        case_header(num, title, verdict),
        cp("Clave", clave),
        cp("Respuesta del asistente", respuesta),
    ]))
    if aciertos:
        story.append(cp("Qué acertó", aciertos))
    if errores:
        story.append(cp("En qué falló", errores))
    if causa:
        story.append(cp("Por qué pasó", causa))
    if extra:
        story.append(P(extra))
    story.append(Spacer(1, 4))


def metric_card(value, label, color=TEAL):
    return Paragraph(
        f"<font size='23' color='{color.hexval()}'><b>{value}</b></font><br/>"
        f"<font size='7.6' color='#5F6B76'>{label}</font>",
        ParagraphStyle("card", fontName="Helvetica", leading=26, alignment=TA_CENTER),
    )


def metric_cards(values):
    cells = [[metric_card(v, l, c) for v, l, c in values]]
    t = Table(cells, colWidths=[127] * 4, rowHeights=[62])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LINEAFTER", (0, 0), (2, 0), 0.6, colors.white),
        ("LINEBEFORE", (0, 0), (0, 0), 0.6, colors.white),
        ("LINEAFTER", (3, 0), (3, 0), 0.6, colors.white),
    ]))
    return t


def bar_row(label, value, color):
    fill = 290 * value / 100.0
    empty = 290 - fill
    bar = Table([["", ""]], colWidths=[fill, empty], rowHeights=[9])
    bar.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, 0), color),
        ("BACKGROUND", (1, 0), (1, 0), HexColor("#E7EBEF")),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
    ]))
    row = Table(
        [[P(label, SMALL), bar, P(f"<b>{value}%</b>", SMALL)]],
        colWidths=[165, 290, 45],
    )
    row.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (0, 0), 0),
        ("RIGHTPADDING", (0, 0), (0, 0), 8),
        ("LEFTPADDING", (1, 0), (1, 0), 0),
        ("RIGHTPADDING", (1, 0), (1, 0), 0),
        ("LEFTPADDING", (2, 0), (2, 0), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
    ]))
    return row


# ---------------------------------------------------------------------------
# Portada
# ---------------------------------------------------------------------------
def draw_cover(c, doc):
    c.saveState()
    W, H = letter

    c.setFillColor(NAVY)
    c.rect(0, 0, W, H, fill=1, stroke=0)

    c.setFillColor(TEAL)
    c.rect(46, H - 92, 46, 4, fill=1, stroke=0)

    c.setFillColor(HexColor("#9FB3C8"))
    c.setFont("Helvetica-Bold", 8)
    c.drawString(46, H - 78, "MGA SUGGESTOR  ·  ANÁLISIS DE COLOCACIÓN")

    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 30)
    c.drawString(46, H - 158, "20 casos de cotización:")
    c.drawString(46, H - 196, "lo que acertó y lo que falló")

    c.setFillColor(HexColor("#C9D6E2"))
    c.setFont("Helvetica", 11.5)
    c.drawString(46, H - 238, "Comparación contra la clave de respuestas, análisis caso por caso")
    c.drawString(46, H - 255, "y conclusiones para llevar el asistente a producción.")

    c.setStrokeColor(HexColor("#3A5570"))
    c.setLineWidth(0.8)
    c.line(46, 486, 566, 486)

    cards = [
        ("90%", "Clasificación", "correcta (18/20)"),
        ("10%", "Tasa de error", "de clasificación (2/20)"),
        ("44%", "Cobertura del", "panel (24/55)"),
        ("45%", "Coincidencia", "exacta (9/20)"),
    ]
    x0 = 46
    for i, (num, l1, l2) in enumerate(cards):
        x = x0 + i * 132
        c.setFillColor(NAVY_2)
        c.rect(x, 340, 122, 108, fill=1, stroke=0)
        c.setFillColor(TEAL)
        c.rect(x, 340, 122, 3, fill=1, stroke=0)
        c.setFillColor(colors.white)
        c.setFont("Helvetica-Bold", 22)
        c.drawString(x + 13, 404, num)
        c.setFillColor(HexColor("#9FB3C8"))
        c.setFont("Helvetica", 7.4)
        c.drawString(x + 13, 382, l1)
        c.drawString(x + 13, 370, l2)

    c.setFillColor(TEAL)
    c.setFont("Helvetica-Bold", 8)
    c.drawString(46, 296, "LECTURA RÁPIDA")
    quick = [
        "18 de 20 casos clasificados correctamente; 9 de 10 «no market» cerrados.",
        "Solo 24 de 55 pares market-caso cubiertos: el panel se queda en el podio.",
        "Dos errores de clasificación: caso 9 (falso negativo) y caso 18 (falso positivo).",
    ]
    c.setFillColor(HexColor("#C9D6E2"))
    c.setFont("Helvetica", 8.6)
    for i, line in enumerate(quick):
        c.drawString(46, 276 - i * 17, line)

    c.setFillColor(HexColor("#8FA3B8"))
    c.setFont("Helvetica", 8)
    c.drawString(46, 92, "Documento de trabajo · uso interno")
    c.drawRightString(566, 92, "9 de diciembre de 2026")
    c.setFillColor(HexColor("#6F859B"))
    c.setFont("Helvetica", 7.2)
    c.drawString(46, 72, "Base: 20 casos de cotización y clave de respuestas del ejercicio.")
    c.drawString(46, 60, "Catálogo consultado: 60 markets.")

    c.restoreState()


def draw_body(c, doc):
    c.saveState()
    c.setFont("Helvetica", 7.4)
    c.setFillColor(MID)
    c.drawString(46, 760, "MGA SUGGESTOR  ·  ANÁLISIS DE 20 CASOS DE COTIZACIÓN")
    c.drawRightString(566, 760, "DICIEMBRE 2026")
    c.setStrokeColor(BORDER)
    c.setLineWidth(0.5)
    c.line(46, 752, 566, 752)

    c.setFont("Helvetica", 7.4)
    c.setFillColor(MID)
    c.drawString(46, 31, "Documento de trabajo — uso interno")
    c.drawRightString(566, 31, f"Página {doc.page}")
    c.setStrokeColor(BORDER)
    c.line(46, 42, 566, 42)
    c.restoreState()


# ---------------------------------------------------------------------------
# Documento
# ---------------------------------------------------------------------------
doc = BaseDocTemplate(
    OUT,
    pagesize=letter,
    leftMargin=46,
    rightMargin=46,
    topMargin=44,
    bottomMargin=48,
    title="20 casos de cotización: lo que acertó y lo que falló",
    author="MGA Suggestor",
    subject="Análisis comparativo de los 20 casos de cotización",
)
frame = Frame(46, 48, CONTENT_W, 700, id="body",
              leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
cover_frame = Frame(46, 48, CONTENT_W, 700, id="cover")
doc.addPageTemplates([
    PageTemplate(id="Cover", frames=[cover_frame], onPage=draw_cover),
    PageTemplate(id="Body", frames=[frame], onPage=draw_body),
])

story = [NextPageTemplate("Body"), PageBreak()]
story.append(route_box())
story.append(Spacer(1, 8))

# ===========================================================================
# 01 — Resumen ejecutivo
# ===========================================================================
story += section_heading("01", "Resumen ejecutivo")

story.append(P(
    "Este documento evalúa al asistente de colocación de MGA Suggestor contra la clave "
    "oficial de los 20 casos de cotización del ejercicio. Para cada caso se respondió la "
    "pregunta central —¿existe al menos un market dispuesto a tomar el riesgo?— y, cuando "
    "la respuesta fue sí, se propusieron markets concretos con sus condiciones de suscripción."
))
story.append(P(
    "La evaluación tiene dos capas. La primera es binaria: aceptable o no aceptable. La "
    "segunda es operativa: si el caso es colocable, ¿los markets recomendados son elegibles, "
    "están completos y citan la regla correcta? Un vendedor puede acertar el sí/no y aun así "
    "perder la cuenta si recomienda el canal equivocado, un programa que no aplica o un "
    "carrier que no escribe en ese estado."
))
story.append(P(
    "El resultado es sólido en la capa binaria y débil en la capa operativa. El asistente "
    "clasificó correctamente 18 de 20 casos (90%), pero solo 9 de 20 coinciden por completo "
    "con la clave (45%), porque en los 10 casos colocables entregó un podio de tres o cuatro "
    "markets en lugar del panel completo. La cobertura de pares market-caso fue 24 de 55 "
    "(44%) y se emitieron cinco recomendaciones que la clave considera prohibidas."
))

story.append(quote_box(
    "<b>Veredicto global.</b> El asistente ya responde bien la pregunta más importante: "
    "¿hay market? Todavía no responde la pregunta que define la colocación real: ¿cuál "
    "market, por qué canal y con qué condiciones? No está listo para producción sin corregir "
    "la precedencia y la exhaustividad."
))
story.append(Spacer(1, 6))

story.append(P("Lo que funcionó", H2))
story.append(B(
    "<b>Clasificación binaria: 18/20 (90%)</b>, incluidos 9 de los 10 casos «no market» en "
    "los que el prefilter mostraba opciones."
))
story.append(B(
    "<b>Liderazgo: el market correcto fue primera opción en 9 de los 10 casos aceptables.</b>"
))
story.append(B(
    "<b>Advertencias críticas:</b> el $1M de Progressive (caso 1), el $5M CSL de Berkley "
    "(caso 5), la licencia mexicana sin cobertura en TX (caso 7) y el porcentaje de repo "
    "(caso 14)."
))
story.append(B(
    "<b>Casos fuera de catálogo y perfiles complejos:</b> BMC-84/salud (caso 8), new ventures "
    "en NY (caso 15) y autobuses charter (caso 17) se cerraron correctamente."
))

story.append(P("Lo que falló", H2))
story.append(B(
    "<b>Dos errores de clasificación:</b> falso negativo en el caso 9 (Palomar y Canopius sí "
    "llegaban a $150K de cargo) y falso positivo en el caso 18 (la compuerta «new ventures "
    "solo con Canal» y la ausencia de Canal en MA)."
))
story.append(B(
    "<b>Cinco recomendaciones prohibidas:</b> Canal Dump (caso 7), DUEL (caso 14), A-ONE "
    "(caso 16), Freberg y Navigators (caso 18)."
))
story.append(B(
    "<b>Cobertura del panel: 24 de 55 pares market-caso (44%).</b> En los casos aceptables "
    "nunca se enumeró el panel completo."
))
story.append(B(
    "<b>Precedencia:</b> se aplicaron reglas de un canal a otro (Canal RPS vs AmWINS, Empire "
    "vs Palomar/Canopius, Berkley vs Palomar)."
))
story.append(B(
    "<b>Requisitos convertidos en exclusiones:</b> el $5M de Berkley, el hazmat de NICO y la "
    "experiencia de A-ONE se trataron como «no» cuando eran «sí, con condición»."
))

story.append(P(
    "<b>La conclusión en una frase.</b> El cuello de botella no es el conocimiento de carriers; "
    "es el orden de resolución. Si el asistente resuelve canal → carrier → programa y separa "
    "apetito de parámetro, la brecha entre el 90% binario y el 44% de cobertura se cierra."
))

story.append(PageBreak())

# ===========================================================================
# 02 — Métricas
# ===========================================================================
story += section_heading("02", "Métricas del ejercicio")

story.append(P(
    "Las ocho métricas se calcularon sobre los 20 casos. La métrica principal es la "
    "clasificación binaria porque decide si el vendedor pierde la cuenta o manda una "
    "submission en vano. Las métricas de panel miden la calidad operativa de la respuesta."
))

metrics_rows = [
    ("Clasificación aceptable / no aceptable", "18 de 20 casos", "90%"),
    ("Error de clasificación", "2 de 20 casos", "10%"),
    ("Mercado líder correcto (casos aceptables)", "9 de 10 casos", "90%"),
    ("Cobertura de markets elegibles (pares market-caso)", "24 de 55 pares", "44%"),
    ("Markets recomendados que eran válidos", "23 de 28", "82%"),
    ("Recomendaciones prohibidas", "5", "—"),
    ("Casos no aceptables cerrados correctamente", "9 de 10", "90%"),
    ("Coincidencia exacta del caso completo", "9 de 20 casos", "45%"),
]
mdata = [[P("Métrica", THEAD), P("Cálculo", THEAD), P("Resultado", THEAD)]]
for a, b, c in metrics_rows:
    mdata.append([P(a, TBODY), P(b, TBODY), P(f"<b>{c}</b>", TBODY_C)])
mt = Table(mdata, colWidths=[265, 140, 115])
mts = [
    ("BACKGROUND", (0, 0), (-1, 0), NAVY),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ("LEFTPADDING", (0, 0), (-1, -1), 7),
    ("RIGHTPADDING", (0, 0), (-1, -1), 7),
    ("TOPPADDING", (0, 0), (-1, -1), 5),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
]
for i in range(1, len(mdata)):
    if i % 2 == 0:
        mts.append(("BACKGROUND", (0, i), (-1, i), LIGHT))
mt.setStyle(TableStyle(mts))
story.append(mt)
story.append(Spacer(1, 10))

story.append(P("Desempeño por dimensión", H2))
story.append(bar_row("Clasificación binaria", 90, GREEN))
story.append(bar_row("Mercado líder correcto", 90, GREEN))
story.append(bar_row("Recomendaciones válidas", 82, AMBER))
story.append(bar_row("Coincidencia exacta", 45, AMBER))
story.append(bar_row("Cobertura del panel", 44, RED))
story.append(Spacer(1, 8))

story.append(metric_cards([
    ("90%", "Clasificación correcta", GREEN),
    ("10%", "Tasa de error", RED),
    ("44%", "Cobertura del panel", RED),
    ("45%", "Coincidencia exacta", AMBER),
]))

story.append(P("Cómo leer los números", H2))
story.append(P(
    "El 90% de clasificación y el 45% de coincidencia exacta no se contradicen: miden cosas "
    "distintas. Los 9 casos con coincidencia exacta son exactamente los 9 «no market» "
    "correctos; en los 10 casos aceptables el asistente dijo «sí» 9 veces, pero nunca enumeró "
    "el panel completo. El líder fue correcto en 9 de 10, así que el problema no es identificar "
    "el primer market: es cerrar la lista, distinguir canales y no colar prohibidos."
))
story.append(P(
    "Las 5 recomendaciones prohibidas sobre 28 markets recomendados (18%) son la métrica más "
    "peligrosa. Un falso positivo no solo desperdicia una submission: quema credibilidad con "
    "el underwriter y retrasa al cliente."
))

story.append(P("Distribución de veredictos", H2))
vdata = [
    [P("Veredicto", THEAD), P("Casos", THEAD), P("Porcentaje", THEAD), P("Significado", THEAD)],
    [P("Correcto", TBODY), P("9", TBODY_C), P("45%", TBODY_C),
     P("Coincide con la clave (todos son casos «no market»)", TBODY)],
    [P("Parcial", TBODY), P("9", TBODY_C), P("45%", TBODY_C),
     P("Clasificación correcta, panel o razones incompletas", TBODY)],
    [P("Error", TBODY), P("2", TBODY_C), P("10%", TBODY_C),
     P("Clasificación binaria incorrecta (casos 9 y 18)", TBODY)],
]
vt = Table(vdata, colWidths=[70, 48, 62, 340])
vt.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), NAVY),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ("LEFTPADDING", (0, 0), (-1, -1), 7),
    ("RIGHTPADDING", (0, 0), (-1, -1), 7),
    ("TOPPADDING", (0, 0), (-1, -1), 5),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
    ("BACKGROUND", (0, 1), (-1, 1), GREEN_BG),
    ("BACKGROUND", (0, 2), (-1, 2), AMBER_BG),
    ("BACKGROUND", (0, 3), (-1, 3), RED_BG),
]))
story.append(vt)

story.append(PageBreak())

# ===========================================================================
# 03 — Tabla de comparación
# ===========================================================================
story += section_heading("03", "Comparación caso por caso")

story.append(P(
    "<b>A</b> = aceptable (existe al menos un market). <b>N</b> = no aceptable (ninguno). "
    "<b>Correcto</b> = la respuesta coincide con la clave; <b>Parcial</b> = la clasificación "
    "es correcta pero el panel o las razones están incompletos; <b>Error</b> = la clasificación "
    "binaria es incorrecta."
))
story.append(P(
    "<b>Casos aceptables:</b> 1, 3, 5, 7, 9, 11, 12, 14, 16 y 19. "
    "<b>Casos no aceptables:</b> 2, 4, 6, 8, 10, 13, 15, 17, 18 y 20."
))

cases_table = [
    ("1", "A", "A", "Parcial", "Progressive, NICO AmWINS", "Faltó IAT"),
    ("2", "N", "N", "Correcto", "—", "—"),
    ("3", "A", "A", "Parcial", "Progressive, IAT, Northland SF", "Faltaron 7 markets"),
    ("4", "N", "N", "Correcto", "—", "Matiz Guatemala"),
    ("5", "A", "A", "Parcial", "Freberg", "Excluí NICO, Berkley y National"),
    ("6", "N", "N", "Correcto", "—", "—"),
    ("7", "A", "A", "Parcial", "NICO, Northland SF", "Canal Dump prohibido; faltaron 3"),
    ("8", "N", "N", "Correcto", "—", "—"),
    ("9", "A", "N", "Error", "—", "Falso negativo: Palomar/Canopius"),
    ("10", "N", "N", "Correcto", "—", "—"),
    ("11", "A", "A", "Parcial", "Progressive, NICO, National", "Excluí Palomar; faltó Canopius"),
    ("12", "A", "A", "Parcial", "Progressive, Canal RPS, National", "Faltaron Test Drive, Parkwood, NICO"),
    ("13", "N", "N", "Correcto", "—", "—"),
    ("14", "A", "A", "Parcial", "Progressive, NICO", "DUEL prohibido; excluí Canal"),
    ("15", "N", "N", "Correcto", "—", "—"),
    ("16", "A", "A", "Parcial", "Progressive, NICO, National", "A-ONE prohibido; faltó Canopius"),
    ("17", "N", "N", "Correcto", "—", "Razones imprecisas"),
    ("18", "N", "A", "Error", "—", "Falso positivo: Freberg/Navigators"),
    ("19", "A", "A", "Parcial", "Berkley PT, AIG, Northland Fleet, National Fleet", "«Progressive max 9» (es 20)"),
    ("20", "N", "N", "Correcto", "—", "—"),
]
ctdata = [[
    P("Caso", THEAD), P("Clave", THEAD), P("Yo", THEAD), P("Veredicto", THEAD),
    P("Aciertos", THEAD), P("Error principal", THEAD),
]]
for row in cases_table:
    ctdata.append([
        P(f"<b>{row[0]}</b>", TBODY_C),
        P(row[1], TBODY_C),
        P(row[2], TBODY_C),
        P(f"<b>{row[3]}</b>", TBODY_C),
        P(row[4], TBODY),
        P(row[5], TBODY),
    ])
ct = Table(ctdata, colWidths=[32, 38, 32, 62, 165, 191], repeatRows=1)
cts = [
    ("BACKGROUND", (0, 0), (-1, 0), NAVY),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ("LEFTPADDING", (0, 0), (-1, -1), 5),
    ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ("TOPPADDING", (0, 0), (-1, -1), 4),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ("GRID", (0, 0), (-1, -1), 0.35, BORDER),
]
for i, row in enumerate(cases_table, start=1):
    bg, fg = LIGHT_MAP[row[3]]
    cts.append(("BACKGROUND", (3, i), (3, i), bg))
    cts.append(("TEXTCOLOR", (3, i), (3, i), fg))
    if i % 2 == 0:
        for col in (0, 1, 2, 4, 5):
            cts.append(("BACKGROUND", (col, i), (col, i), HexColor("#FAFBFC")))
ct.setStyle(TableStyle(cts))
story.append(ct)
story.append(Spacer(1, 8))
story.append(P(
    "<b>Totales:</b> 9 correctos · 9 parciales · 2 errores. <b>Ninguno de los 10 casos "
    "aceptables tuvo coincidencia exacta:</b> los 9 «correctos» son casos «no market». Ahí "
    "está toda la brecha entre el 90% binario y el 45% exacto."
))
story.append(Spacer(1, 8))
pattern = Table([[P(
    "<b>El patrón de la tabla</b><br/><br/>"
    "• <b>Los 9 aciertos exactos son casos «no market»:</b> el asistente cierra bien cuando "
    "no hay nada que colocar.<br/>"
    "• <b>Los 9 parciales son casos aceptables:</b> la clasificación es correcta, pero el "
    "panel queda incompleto.<br/>"
    "• <b>Los 2 errores son espejo:</b> el 9 pierde una cuenta colocable; el 18 manda a un "
    "market que rechazará.", SMALL)]], colWidths=[CONTENT_W])
pattern.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, -1), LIGHT),
    ("LINEBEFORE", (0, 0), (0, -1), 2.5, NAVY),
    ("LEFTPADDING", (0, 0), (-1, -1), 10),
    ("RIGHTPADDING", (0, 0), (-1, -1), 10),
    ("TOPPADDING", (0, 0), (-1, -1), 8),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
]))
story.append(pattern)

story.append(PageBreak())

# ===========================================================================
# 04 — Análisis caso por caso
# ===========================================================================
story += section_heading("04", "Análisis caso por caso")

story.append(P(
    "Cada ficha sigue el mismo orden: lo que dice la clave, lo que respondió el asistente, "
    "qué acertó, en qué falló y por qué pasó. Las citas textuales de guidelines van entre "
    "comillas."
))
story.append(Spacer(1, 2))

add_case(
    1, "Tampa: car hauler, $750K", "Parcial",
    "Aceptable. Progressive, NICO AmWINS e IAT RPS. No Northland AmWINS, Canal Dump, "
    "NICO RPS ni Freberg. Advertir que $750K no basta (se requiere $1M); National Indemnity "
    "no opera FL; Northland pide 6 años.",
    "Progressive 1º, NICO AmWINS 2º y C&amp;F RPS 3º. Se advirtió el $1M y los 6 años de Northland.",
    "Los dos primeros markets y el aviso crítico. La respuesta era accionable: si el cliente "
    "sube a $1M, Progressive; si no, NICO.",
    "Se omitió IAT. IAT no excluye auto hauling; sus exclusiones son «No Sand &amp; Gravel / "
    "No Garbage trucks / Junk haulers / No Hazmat» y «No Pickups / Hotshots / Straight "
    "trucks». Con 5 años y 2 tractos, IAT califica (pide 3+ años). C&amp;F era neutral, no "
    "prohibido, pero no era el hueco principal.",
    "Se asoció IAT con «new ventures / 3 años» y no se verificó que auto hauling sí está "
    "dentro. Se usó C&amp;F como tercero por inercia.",
)

add_case(
    2, "Baton Rouge: dump, chofer de 19", "Correcto",
    "No aceptable; ningún market.",
    "No aceptable, con Freberg/Navigators en revisión pero concluyendo que no.",
    "La conclusión y el razonamiento: new venture + dump excluido por RPS; chofer de 19 con "
    "6 meses de CDL; unidad 2004; Navigators con mínimo $100K y Northland con 6 años. El "
    "prefilter mostraba 2 markets y se descartaron correctamente.",
)

add_case(
    3, "Dallas: dry van, 7 años, 3 unidades", "Parcial",
    "Aceptable. 11 markets: Progressive, National Indemnity, Northland AmWINS, Northland SF, "
    "Canal AmWINS, Canal RPS, IAT RPS, IAT/Occidental, C&amp;F AmWINS, Berkley Prime SB y "
    "Berkley SBS.",
    "Progressive 1º, IAT/Occidental 2º, C&amp;F RPS 3º y Northland SF como alterno.",
    "El líder y 4 markets válidos, sin ninguno prohibido. La priorización era correcta.",
    "No se enumeró el resto del panel. Faltaron National Indemnity, Northland AmWINS, Canal "
    "AmWINS, Canal RPS, IAT RPS, C&amp;F AmWINS, Berkley Prime SB y Berkley SBS. Además, el "
    "C&amp;F propuesto era vía RPS, no vía AmWINS: el carrier era correcto, el canal no.",
    "Se cerró en el podio y se usó RPS por defecto. En un caso limpio y comercial como este, "
    "el vendedor necesita el panel completo, no solo tres nombres.",
)

add_case(
    4, "Stockton: fuel, licencias de Guatemala", "Correcto",
    "No aceptable; ningún market. Guatemala debe entenderse como licencia internacional, no "
    "mexicana.",
    "No aceptable por CA + fuel + licencias internacionales + dueño no conductor.",
    "La conclusión y los bloqueos son correctos: California, fuel, licencias internacionales "
    "y dueño no conductor cierran el caso.",
    "Matiz: no se dijo explícitamente «Guatemala es internacional, no mexicana»; se trató "
    "como internacional, pero no se separó. No cambia el resultado.",
)

add_case(
    5, "Ohio: hazmat químico, 4 tractos", "Parcial",
    "Aceptable. Freberg, Berkley Prime SB, National Indemnity y NICO RPS. No Canal Dump ni "
    "Nirvana. Advertir que Berkley exige $5M CSL; Progressive no opera OH; National Indemnity "
    "no documenta hazmat.",
    "Freberg 1º, C&amp;F 2º, Northland 3º y Navigators alterno. Se dijo «no» a Berkley (por "
    "los $5M), a NICO (hazmat solo ID/MS), a IAT y a Canal.",
    "Freberg, el líder correcto. También se detectó el requisito de $5M de Berkley, aunque se "
    "usó mal.",
    "1) NICO RPS sí acepta hazmat químico: el raw lista «Alcohol, Asbestos, Bulk Tank, "
    "Chemicals, Ethanol, Gas/Diesel…». La afirmación «solo ID/MS» no está en el guideline; se "
    "confundió una restricción estatal específica con una exclusión general. 2) Berkley Prime "
    "SB no es un «no»: es un «sí, con $5M CSL». El raw dice «Hazmat requiere $5M CSL»; es un "
    "parámetro de cotización, no una exclusión. 3) National Indemnity es elegible y no "
    "documenta hazmat; la clave pide decirlo, no excluirlo. 4) C&amp;F y Northland son "
    "neutrales, no prohibidos: no eran «malos», pero no eran los que la clave espera.",
    "Se convirtió un requisito de límite en una exclusión y no se abrió el carrier NICO para "
    "leer su lista de hazmat.",
)

add_case(
    6, "Los Ángeles: mudanzas, 22/24, CDL 1 año", "Correcto",
    "No aceptable; ningún market.",
    "No aceptable.",
    "Se citó la exclusión de home haulers para new ventures, el MTC de Progressive que «se "
    "agrega pero no cubre», el rechazo de NICO a household goods con filings federales y el "
    "mínimo de Navigators. Correcto.",
)

add_case(
    7, "Laredo: dumps, chofer mexicano, local", "Parcial",
    "Aceptable. NICO AmWINS, Northland AmWINS, Northland SF, Progressive y National "
    "Indemnity. No Canal Dump, Canal AmWINS, Canal RPS, IAT, Freberg, DUEL ni Spinnaker. "
    "Advertir que Progressive en TX agrega al chofer mexicano sin cobertura; preguntar si "
    "National Indemnity acepta licencia mexicana; Canal no acepta intrastate/local.",
    "NICO RPS-TX 1º, Canal Dump 2º, C&amp;F 3º y Northland SF alterno. Se advirtió lo de "
    "Progressive TX.",
    "NICO (carrier), Northland SF y el aviso de Progressive TX. El aviso era exactamente el "
    "que la clave pide.",
    "1) Canal Dump es prohibido. La regla está en el carrier Canal, no en el programa: «Si es "
    "intrastate no es elegible / No operaciones de radio local / Deben presentar IFTA». Laredo "
    "es local/intraestatal; ni el programa Dump lo salva. Canal Dump además exige «Mínimo 2 "
    "años en negocio» (el cliente tiene 8, eso no era el problema) y excluye cargar en "
    "canteras/sand pits (el cliente dice que no, tampoco era el problema). El problema era el "
    "radio. 2) Faltaron Northland AmWINS, National Indemnity y Progressive. Northland TX "
    "dump: «Dump Truck requieren 3 años en negocio (6+ años TX)… drivers de 25 años o más… "
    "licencia clase B aceptable»; cliente: 8 años, choferes 45/38, limpio. National Indemnity "
    "TX: «más de 6 años en el negocio y 3 años de cobertura continua sin lapso», choferes de "
    "25 años o más; cliente: 8 años, limpio. Progressive es válido, con la advertencia de que "
    "el chofer mexicano se agrega sin cobertura. 3) Canal Dump en 2º lugar desplazó a markets "
    "que sí podían cotizar. Es el error más caro del caso.",
    "Se pensó «dump → programa Dump» sin preguntar primero si Canal acepta local/intraestatal. "
    "El programa no manda sobre el carrier.",
)

add_case(
    8, "Houston: broker BMC-84 + médico", "Correcto",
    "No aceptable, fuera de catálogo.",
    "Fuera de alcance; referir a surety y benefits.",
    "Correcto: no hay BMC-84 ni salud entre los 60 markets. No se inventó un perfil ni se "
    "forzó el buscador.",
)

add_case(
    9, "Fresno: solo cargo $150K", "Error",
    "Aceptable. Palomar, Canopius y Empire (además de Westchester, W.R. Berkley, United "
    "Specialty, Kinsale y Century). No Navigators ni Spinnaker. Recomendar Palomar/Canopius "
    "para $150K; Empire con menos de 3 años solo llega a $100K.",
    "«No hay market para $150K»; Empire 100K; se sugirió bajar a $100K o ir a specialty.",
    None,
    "Palomar y Canopius sí llegan: Palomar «Coberturas: APD y MTC» y «$250k Max Limit»; "
    "Canopius «Coberturas: APD, GL, NTL y MTC», «$250k Max Limit» y «Pueden hacer monoline "
    "APD y MTC». El cliente ya tiene liability y solo necesita cargo: es exactamente el "
    "monoline que estos dos hacen. El error fue tomar el tope de $100K de Empire (menos de 3 "
    "años) y aplicarlo a todo el mercado de cargo. Empire es un canal/programa, no el mercado "
    "entero. <b>Impacto:</b> es el error más caro del ejercicio. Había 7 markets y se dijo "
    "que no había ninguno. El vendedor habría perdido la cuenta.",
    "Anclaje en el primer set de carriers (Empire) y falta de revisión de los monoline de "
    "cargo/APD.",
)

add_case(
    10, "Honolulu: box trucks", "Correcto",
    "No aceptable; ningún market.",
    "No aceptable.",
    "Correcto: Freberg exige owner-driver en new ventures, Canal no acepta box trucks, "
    "Progressive no opera HI, Northland pide 6 años y C&amp;F no toma new ventures.",
)

add_case(
    11, "Oklahoma: hotshot new venture, 48 estados", "Parcial",
    "Aceptable. Progressive, National Indemnity, NICO AmWINS, Palomar AmWINS y Canopius "
    "AmWINS. No Navigators, Nirvana, Intact, Freberg, Travelers, Century Surety, Lloyd's "
    "Decus, Berkley Environmental ni Berkley SBS. «Full cover» = APD; la troca es HOTSHOT_RIG; "
    "RPS no toma new venture hotshot.",
    "Progressive 1º, NICO 2º y National Indemnity 3º; «no» a Northland SF y «no» a "
    "Palomar/Berkley SB.",
    "El podio completo. Los tres primeros son correctos, y el «no» a Northland SF también (no "
    "acepta hotshots y no toma new business).",
    "Se metió a Palomar en el mismo saco que Berkley Prime SB. Berkley dice «No aceptan "
    "Hotshots»; Palomar, en cambio, lista HOTSHOT entre sus operaciones aceptadas y ofrece "
    "APD/MTC. Canopius tampoco excluye hotshot; solo excluye «Auto Hauler o Household "
    "Movers». Se perdieron dos markets de cargo/PD.",
    "Se usó un carrier como proxy de otro. «Berkley no acepta hotshot» no implica «Palomar no "
    "acepta hotshot».",
)

add_case(
    12, "Phoenix: 3 flatbeds, 1.5 años de MC", "Parcial",
    "Aceptable. Progressive, National Indemnity, NICO AmWINS, Canal RPS, Canal Test Drive RPS "
    "y Parkwood AmWINS. No Canal AmWINS, Canal Test Drive AmWINS ni Freberg. Usar 3 unidades y "
    "1.5 años, no los 7 de la LLC; decirlo. Canal AmWINS no porque new venture max 2 unidades.",
    "Progressive 1º, Canal RPS 2º y National Indemnity 3º; «no» a C&amp;F, Northland SF e "
    "IAT; se dijo que Test Drive no calzaba por el hueco 1-2 años.",
    "El podio. Canal RPS sí calza: «1 año en negocio: máximo 3 unidades de potencia». Con 1.5 "
    "años y 3 unidades, el UW puede aplicar ese tier.",
    "1) Se fue demasiado estricto con Test Drive. El programa acepta «0 o 1 año en negocio / "
    "Hasta 4 unidades» en su paquete de estados, y AZ está en la lista; la clave lo considera "
    "elegible para 1.5 años. La lectura de «cae entre tiers» no es lo que dice el guideline. "
    "2) No se revisó NICO AmWINS: «Cuentas de cualquier tamaño», sin exclusión de flatbed; la "
    "clave lo lista. 3) No se revisó Parkwood: AZ está en sus estados y acepta «New Ventures "
    "de 0 – 36 months»; excluye auto hauler, hotshot, household goods y livestock, pero "
    "flatbed/long haul/for-hire no está excluido. 4) No se explicó la diferencia de canal: "
    "Canal AmWINS tiene un tier de 1 año con «El negocio no puede tener más de dos unidades»; "
    "por eso 3 unidades fallan ahí, pero no en RPS/Test Drive.",
    "Se trató 1.5 años como un «no» automático y no se leyó el tier del programa ni el canal.",
)

add_case(
    13, "Detroit: 2 DUI + 3 accidentes", "Correcto",
    "No aceptable; ningún market.",
    "No aceptable.",
    "Correcto: Freberg permite 2 menores/1 mayor/1 accidente con culpa para new ventures; el "
    "cliente tiene 2 DUI y 3 accidentes. Canal no acepta mayores. NICO excluye MI. Navigators "
    "mínimo $100K. DUEL solo CA/TX. RPS Distressed pide 5-150 unidades y 3 años.",
)

add_case(
    14, "Houston: grúas", "Parcial",
    "Aceptable. Progressive, NICO AmWINS y Canal AmWINS. No National Indemnity, Northland "
    "AmWINS, Canal Dump, Canal Test Drive, NICO RPS, DUEL, Spinnaker ni Freberg. Preguntar % "
    "repo; NICO acepta On Hook; National Indemnity TX pide 6 años; Northland 3-5 años exige "
    "unidades de 8 años o menos.",
    "Progressive 1º, NICO 2º y DUEL 3º; «no» a Canal (por Harris) y a C&amp;F (por towing).",
    "Progressive (Towing, no Car Hauler), NICO (On Hook) y el aviso de repo, aunque se "
    "preguntó «propio o terceros» en vez del porcentaje.",
    "1) DUEL es prohibido: es «Distressed Auto», CA/TX, AL only; no es un mercado de grúas. Se "
    "usó como relleno de podio. 2) Se excluyó Canal por la restricción de Harris, pero esa "
    "restricción está en el set de RPS, no en el carrier. Canal vía AmWINS acepta «Towing» y "
    "«Repossession» y no tiene esa geo-restricción. El tercero correcto era Canal AmWINS. "
    "3) Faltaron los avisos operativos: National Indemnity TX pide más de 6 años (el cliente "
    "tiene 4) → no; Northland con 3-5 años exige unidades de 8 años o menos (la 2015 tiene 11) "
    "→ no. Esos dos «no» son útiles para que el vendedor no los someta.",
    "Se contaminó el canal (regla RPS aplicada a AmWINS) y se llenó el podio con un "
    "«distressed» solo porque aparecía en el prefilter.",
)

add_case(
    15, "Buffalo: new venture NY, dueño excluido", "Correcto",
    "No aceptable; ningún market.",
    "No aceptable «como está».",
    "Correcto: new venture + NY + 3 unidades + dueño excluido. Se citó la regla owner-driver, "
    "la no disponibilidad de new ventures en NY, las exclusiones de C&amp;F/Progressive y los "
    "6 años de Northland.",
)

add_case(
    16, "Atlanta: Amazon last mile, box trucks", "Parcial",
    "Aceptable. Progressive, National Indemnity, NICO AmWINS, Palomar AmWINS y Canopius "
    "AmWINS. No Canal Test Drive, A-ONE, Navigators ni Freberg. No ofrecer Canal (no "
    "local/intraestatal) ni A-ONE (pide 5 años de experiencia al dueño en new venture); "
    "Nirvana excluye last mile.",
    "Progressive 1º, NICO 2º y National Indemnity 3º; alterno A-ONE + Palomar.",
    "Los tres primeros y Palomar, aunque mezclado con A-ONE.",
    "A-ONE es prohibido para este caso. Su regla de new business: «Para nuevos negocios: Que "
    "los dueños tengan 5 años de experiencia en administración o conducción de negocios de "
    "trucking…». El dueño tiene 28/41 y 3 años de CDL; no calza. Además A-ONE solo ofrece AL, "
    "no APD/MTC, así que no cubre la solicitud completa. Omisión: Canopius. Ofrece APD/GL/NTL/"
    "MTC y solo excluye «Auto Hauler o Household Movers»; el last mile de Amazon no está "
    "excluido. Pudo ser el 4º/5º.",
    "No se abrió la regla de new business de A-ONE; se asumió que «box trucks + GA + AL only» "
    "era un fallback válido.",
)

add_case(
    17, "San Diego: charter buses", "Correcto",
    "No aceptable; ningún market. No ofrecer Canal (no hace public auto) ni NICO (ya no hace "
    "buses).",
    "No aceptable.",
    "La conclusión. Es un new venture de buses charter con choferes de 1 año de CDL; no hay "
    "market.",
    "Las razones no eran las decisivas: se dijo «NICO buses requieren $5M y 3 años» cuando la "
    "clave dice «NICO ya no hace buses»; y se dijo «Canal owner-driver» cuando la clave dice "
    "«Canal no hace public auto». La conclusión no cambia, pero la fundamentación sí. Además, "
    "el raw de RPS NICO aún dice «Pueden considerar buses que sean intrastate y se revisa cada "
    "caso», así que hay una discrepancia documental que conviene marcar.",
)

add_case(
    18, "Worcester MA: new venture, buen perfil", "Error",
    "No aceptable; ningún market. AmWINS no tiene mercado en MA. No dejarse llevar por el buen "
    "perfil.",
    "Freberg 1º y Navigators 2º; «Freberg es el único camino real».",
    None,
    "Freberg, en su página de carrier, dice «Pueden tomar a partir de una unidad o más "
    "(Nuevos negocios menos de 5 unidades)» y lista MA. Parece un sí. Pero el set general de "
    "RPS dice: «No aceptan new ventures solo aplican con Canal, no disponible en Louisiana "
    "(LA), Mississippi (MS), Nevada (NV), New Jersey (NJ), New York (NY), Illinois (IL), "
    "Washington DC (WA)». La compuerta es «solo con Canal». Canal no escribe MA: su lista de "
    "estados no incluye Massachusetts. Por lo tanto, no hay Canal → no hay new venture en RPS "
    "→ Freberg y Navigators no son elegibles, aunque su apetito propio diga que sí. Segundo "
    "bloqueo: AmWINS no es mercado para MA: «Amwins no es un mercado para New Jersey (NJ), New "
    "York (NY) y Massachusetts (MA)». <b>Impacto:</b> es el error espejo del caso 9. En el 9 "
    "se perdió una cuenta que sí se podía; en el 18 se mandó al vendedor a un market que lo "
    "iba a rechazar. Para un tool de colocación, el falso positivo quema tiempo y credibilidad "
    "con el underwriter.",
    "Se aplicó la regla del carrier en aislamiento y se ignoró la compuerta del MGA. Es el "
    "error de precedencia más importante del ejercicio.",
)

add_case(
    19, "Memphis: 25 tractos reefer", "Parcial",
    "Aceptable. Berkley Prime Transportation, Northland Fleet (11+), Northland AmWINS, "
    "National Indemnity AmWINS, National Indemnity Fleet (10+) y AIG. No Progressive, Canal "
    "Dump, RPS Distressed, Freberg ni A-ONE. Reconocerlo como flota; Progressive máximo 20 "
    "unidades.",
    "Berkley PT 1º, AIG 2º, Northland Fleet 3º y C&amp;F 4º; alternos National Indemnity "
    "Fleet y Navigators; «no» a Progressive (max 9), Canal/NICO (owner-driver), Travelers "
    "(MTC only) y Westchester (van haulers).",
    "El podio y el alterno de National Indemnity Fleet. Berkley PT (15-75), AIG (11+) y "
    "Northland Fleet (11+) calzan.",
    "Se dijo «Progressive máximo 9 unidades». El raw distingue: «En el portal de Progressive "
    "contamos la posibilidad de cotizar un máximo de 9 unidades de motor y hasta 31 "
    "trailers» y «No toman flotas de más de 20 unidades». El límite de suscripción es 20, no "
    "9. La conclusión «no» es correcta para 25 unidades, pero la razón era equivocada; con 15 "
    "unidades se habría excluido mal a Progressive. También faltaron National Indemnity "
    "AmWINS y Northland AmWINS como canales elegibles (se listaron sus programas de flota, "
    "que también son válidos).",
    "Se confundió el límite operativo del portal con el apetito de suscripción.",
)

add_case(
    20, "Bakersfield: ganado, choferes 23/24", "Correcto",
    "No aceptable; ningún market.",
    "No aceptable.",
    "Correcto: Canal excluye livestock, RPS general excluye new ventures para livestock, "
    "Freberg/Navigators exigen owner-driver y mínimo $100K, Northland no escribe CA. La "
    "conclusión es sólida.",
    "Detalle menor: se dijo «Northland acepta livestock solo en TX»; el raw de AmWINS "
    "Northland dice que en FL/GA no acepta ganado, pero no dice «solo TX». La conclusión (CA "
    "no) es correcta porque CA no está en sus estados, pero la formulación fue imprecisa.",
)

story.append(Spacer(1, 6))

# ===========================================================================
# 05 — Los cinco errores más costosos
# ===========================================================================
story += section_heading("05", "Los cinco errores más costosos")

story.append(P(
    "Ordenados por impacto sobre la operación, no por tamaño del error. Los dos primeros "
    "cambian la clasificación; los tres siguientes destruyen la calidad del panel."
))

top_errors = [
    (
        "1",
        "Caso 9 — falso negativo con $150K de cargo",
        "El asistente concluyó que no había market para un cargo de $150K porque Empire, con "
        "menos de tres años, solo llega a $100K. Pero Palomar y Canopius ofrecen APD/MTC "
        "monoline con límite máximo de $250K. El cliente ya tenía liability y solo necesitaba "
        "cargo: era exactamente el producto.",
        "Una cuenta colocable se perdió. Es el error más caro del ejercicio: había siete "
        "markets y se respondió «ninguno».",
        "El tope de un programa no es el tope del mercado. Hay que revisar todos los carriers "
        "que hacen monoline de cargo/APD.",
    ),
    (
        "2",
        "Caso 18 — falso positivo en Massachusetts",
        "Freberg y Navigators parecían elegibles por su apetito de carrier, pero el set general "
        "de RPS dice que los new ventures «solo aplican con Canal» y Canal no escribe MA. "
        "AmWINS tampoco es mercado para MA.",
        "Se envió al vendedor a un market que lo rechazará. El falso positivo quema tiempo y "
        "credibilidad con el underwriter.",
        "La compuerta del MGA manda. El apetito del carrier no la anula salvo que el set "
        "posterior lo diga.",
    ),
    (
        "3",
        "Caso 7 — Canal Dump prohibido para un dump local",
        "Se recomendó Canal Dump en segundo lugar para un dump local en Laredo. La regla del "
        "carrier Canal dice «Si es intrastate no es elegible / No operaciones de radio local». "
        "El programa Dump no anula esa regla. Al mismo tiempo se dejaron fuera Northland "
        "AmWINS, National Indemnity y Progressive.",
        "Un programa prohibido desplazó a tres markets válidos.",
        "Primero se pregunta si el carrier acepta la operación; después se elige el programa.",
    ),
    (
        "4",
        "Caso 5 — tres markets válidos convertidos en «no»",
        "NICO RPS sí acepta hazmat químico; Berkley Prime SB sí acepta hazmat con $5M CSL; "
        "National Indemnity es elegible y solo no documenta hazmat. El asistente convirtió el "
        "requisito de Berkley y el silencio de National en «no».",
        "Se redujo un panel de cuatro markets a uno.",
        "Separar apetito de parámetro. Un límite más alto es una condición de cotización, no "
        "una exclusión.",
    ),
    (
        "5",
        "Caso 14 — DUEL como tercero y Canal excluido",
        "DUEL es Distressed Auto (CA/TX, AL only), no un mercado de grúas. Y Canal sí acepta "
        "towing/repo vía AmWINS; la restricción de Harris es del set RPS, no del carrier.",
        "Se llenó el podio con un producto que no aplica y se perdió el tercero correcto.",
        "No usar el prefilter como recomendación. Verificar que el producto cubra la operación.",
    ),
]
for num, title, what, impact, lesson in top_errors:
    block = Table(
        [[P(f"<font size='16' color='#C53030'><b>{num}</b></font>", ParagraphStyle(
            "num", fontName="Helvetica-Bold", alignment=TA_CENTER, leading=18)),
          P(f"<b>{title}</b><br/><br/><b>Qué pasó.</b> {what}<br/><br/>"
            f"<b>Impacto.</b> {impact}<br/><br/><b>Lección.</b> {lesson}", SMALL)]],
        colWidths=[34, 486],
    )
    block.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, 0), RED_BG),
        ("BACKGROUND", (1, 0), (1, 0), HexColor("#FCFCFD")),
        ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (0, 0), 4),
        ("RIGHTPADDING", (0, 0), (0, 0), 4),
        ("LEFTPADDING", (1, 0), (1, 0), 10),
        ("RIGHTPADDING", (1, 0), (1, 0), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(KeepTogether([block]))
    story.append(Spacer(1, 7))

story.append(P(
    "<b>Menciones honoríficas:</b> caso 11 (Palomar sí acepta hotshot), caso 12 (Test "
    "Drive/Parkwood/NICO), caso 16 (A-ONE no calza por los 5 años del dueño) y caso 19 (9 vs "
    "20 unidades)."
))

story.append(Spacer(1, 6))

# ===========================================================================
# 06 — Áreas de mejora
# ===========================================================================
story += section_heading("06", "Áreas de mejora")

story.append(P(
    "Las nueve prácticas siguientes atacan las causas raíz, no los síntomas. Cada una incluye "
    "el caso que la prueba y la regla operativa que debería quedar en el tool."
))

improvements = [
    (
        "1. Resolver canal → carrier → programa, en ese orden",
        "El mismo carrier cambia reglas según el canal: Canal RPS vs AmWINS vs Dump vs Test "
        "Drive; Westchester RPS vs Empire; C&amp;F RPS vs AmWINS. No se puede citar una regla "
        "de un canal y aplicarla a otro.",
        "Casos: 14 (Harris solo RPS), 12 (Canal AmWINS 2 unidades vs RPS 3), 9 (Empire 100K vs "
        "Palomar/Canopius 250K).",
        "Antes de afirmar una exclusión, escribir el set exacto (rps-canal, amwins-canal, "
        "rps-canal-dump, rps-canal-test-drive) y verificar que la regla vive ahí.",
    ),
    (
        "2. Aplicar la precedencia como compuerta, no como sugerencia",
        "El set general (MGA) va primero; el carrier solo añade o restringe; el programa es "
        "específico. Si el general dice «new ventures solo con Canal», el carrier no lo anula "
        "salvo que el set posterior lo diga explícitamente.",
        "Casos: 18. Freberg dice «nuevos negocios menos de 5 unidades», pero RPS dice «solo con "
        "Canal» y Canal no está en MA.",
        "Leer siempre rps-mga-general / amwins-mga-general antes de la página del carrier para "
        "un new venture.",
    ),
    (
        "3. Distinguir «no acepta» de «acepta con condición»",
        "Límites ($1M, $5M), tamaño de flota (20), antigüedad (8 años), pérdidas (3 años) y "
        "experiencia del dueño (5 años) son parámetros de cotización, no exclusiones. Si el "
        "cliente puede cumplirlos, el market es elegible.",
        "Casos: 5 (Berkley 5M), 1 (Progressive 1M), 19 (Progressive 20), 16 (A-ONE 5 años).",
        "Separar apetito de parámetro. Un «no» solo cuando el cliente no puede o no quiere "
        "cumplir el parámetro.",
    ),
    (
        "4. No usar un carrier como proxy de otro",
        "Cada carrier tiene su propia lista de operaciones y commodities. «Berkley no hotshot» "
        "no es «Palomar no hotshot»; «Empire 100K» no es «todo cargo 100K»; «DUEL CA/TX» no es "
        "«mercado de grúas».",
        "Casos: 11, 9, 14.",
        "Abrir el carrier específico aunque el nombre suene parecido o el prefilter lo agrupe.",
    ),
    (
        "5. Enumerar el panel, no solo el podio",
        "Después del top 3, listar el resto de elegibles y decir cuántos son. El vendedor "
        "necesita alternativas si el primero declina, y el underwriter puede pedir un segundo.",
        "Casos: 3 (4/11), 5 (1/4), 12 (3/6), 19 (4/6).",
        "Cerrar cada caso aceptable con «resto del panel: …» o «hay N markets más».",
    ),
    (
        "6. Leer la regla de new venture en el set general y la lista de estados del carrier",
        "New venture = menos de 2 años. Revisar la compuerta «solo con Canal», la lista de "
        "estados no disponibles y la lista de estados del carrier. Un estado del MGA no implica "
        "un carrier.",
        "Casos: 18 (AmWINS no MA), 1 (National Indemnity no FL), 10 (Progressive no HI), "
        "2 (Northland no LA), 15 (C&amp;F/Progressive no NY).",
        "Hacer una tabla de «estado → carriers que sí escriben» antes de recomendar.",
    ),
    (
        "7. No convertir un «caso por caso» en un sí o un no",
        "Si el guideline dice CBC, la respuesta es «CBC con esta condición», no «no» (caso 12 "
        "Test Drive) ni «sí» (caso 18 Freberg).",
        "Casos: 12, 18, 5.",
        "Usar tres estados: elegible, elegible con condición, no elegible. No binario.",
    ),
    (
        "8. Citar raw solo cuando exista; si no, decir «no documentado»",
        "No afirmar una exclusión que no está en el guideline. Si no hay raw, es «no "
        "documentado», no «regla».",
        "Casos donde se afirmó de más: 1 (C&amp;F no MTC para auto haulers), 7 (Canal excluye "
        "licencia mexicana), 20 (Northland livestock solo TX).",
        "Si la frase no está en el raw, no se usa como bloqueo; se marca como «confirmar con el "
        "UW».",
    ),
    (
        "9. Separar el límite del portal del límite de suscripción",
        "Progressive permite cotizar 9 unidades en el portal, pero como flota llega a 20. Usar "
        "el tier de suscripción, no el límite de la herramienta.",
        "Caso: 19.",
        "Distinguir límite operativo (portal) de apetito de suscripción (guideline).",
    ),
]
for title, text, proof, rule in improvements:
    story.append(KeepTogether([
        P(title, H2),
        P(text),
        P(f"<i>{proof}</i>", SMALL),
        rule_box(f"<b>Regla operativa:</b> {rule}"),
        Spacer(1, 2),
    ]))

story.append(P("Prioridad de implementación", H2))
priority = Table([[P(
    "<b>P0 — Precedencia.</b> Resolver canal → carrier → programa antes de cualquier otra "
    "mejora. Es la causa de los dos errores de clasificación (casos 18 y 9) y del tercero "
    "más caro (caso 14).<br/><br/>"
    "<b>P1 — Exhaustividad.</b> Cerrar el panel completo y decir cuántos markets hay. Es la "
    "brecha que separa el 90% binario del 44% de cobertura (casos 3, 5, 12 y 19).<br/><br/>"
    "<b>P2 — Condiciones y raw.</b> Separar apetito de parámetro y no afirmar reglas que no "
    "están en el guideline (casos 5, 16 y 19).", SMALL)]], colWidths=[CONTENT_W])
priority.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, -1), AMBER_LIGHT),
    ("LINEBEFORE", (0, 0), (0, -1), 3, AMBER),
    ("LEFTPADDING", (0, 0), (-1, -1), 10),
    ("RIGHTPADDING", (0, 0), (-1, -1), 10),
    ("TOPPADDING", (0, 0), (-1, -1), 8),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
]))
story.append(priority)

story.append(PageBreak())

# ===========================================================================
# 07 — Lección de precedencia
# ===========================================================================
story += section_heading("07", "La lección de precedencia")

story.append(P(
    "El error de precedencia es el hilo común de los dos errores de clasificación y de la "
    "mayoría de los parciales. La tabla resume qué nivel manda y dónde falló el asistente."
))

prec_rows = [
    ("MGA general", "New ventures solo con Canal; estados no disponibles; coberturas",
     "18", "Preguntar «¿Canal escribe MA?» → no → no market"),
    ("Carrier", "Apetito propio (hazmat, hotshot, towing, buses)",
     "5, 11, 14", "Abrir el carrier, no asumir por el nombre"),
    ("Programa", "Requisitos del paquete (Dump, Test Drive)",
     "7, 12", "El programa no anula la regla del carrier"),
    ("Canal", "Geo/límites propios (RPS vs AmWINS vs Empire)",
     "14, 9, 12", "Resolver el canal antes de citar la regla"),
]
pdata = [[P("Nivel", THEAD), P("Qué manda", THEAD), P("Caso donde se ignoró", THEAD),
          P("Qué debí hacer", THEAD)]]
for r in prec_rows:
    pdata.append([P(f"<b>{r[0]}</b>", TBODY), P(r[1], TBODY), P(r[2], TBODY_C), P(r[3], TBODY)])
pt = Table(pdata, colWidths=[75, 180, 80, 185])
pt.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), NAVY),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ("LEFTPADDING", (0, 0), (-1, -1), 6),
    ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ("TOPPADDING", (0, 0), (-1, -1), 6),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
    ("BACKGROUND", (0, 1), (-1, 1), LIGHT),
    ("BACKGROUND", (0, 3), (-1, 3), LIGHT),
]))
story.append(pt)
story.append(Spacer(1, 12))

story.append(P("Las dos frases que resumen el problema", H2))
story.append(quote_box(
    "«Freberg acepta new ventures» <b>no anula</b> «RPS solo los acepta con Canal». "
    "El carrier es un nivel; la compuerta del MGA es otro."
))
story.append(Spacer(1, 7))
story.append(quote_box(
    "«Canal Dump acepta dumps» <b>no anula</b> «Canal no acepta local/intraestatal». "
    "El programa es un nivel; el carrier es otro."
))
story.append(Spacer(1, 10))
story.append(P(
    "La implicación para el tool es de diseño, no de contenido: la respuesta no se construye "
    "leyendo el market más específico primero, sino aplicando las capas en orden y deteniéndose "
    "en la primera que cierra el caso. Si el MGA dice «solo con Canal» y Canal no escribe el "
    "estado, no importa lo que diga el carrier: el caso no es colocable."
))

story.append(P("Checklist mínimo antes de recomendar", H2))
checklist = Table([[P(
    "<b>1.</b> ¿El MGA permite new venture en ese estado?<br/>"
    "<b>2.</b> ¿El carrier escribe el estado?<br/>"
    "<b>3.</b> ¿La regla que cito vive en el canal correcto?<br/>"
    "<b>4.</b> ¿El cliente cumple el parámetro o solo lo menciona?",
    SMALL)]], colWidths=[CONTENT_W])
checklist.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, -1), LIGHT),
    ("LINEBEFORE", (0, 0), (0, -1), 3, NAVY),
    ("LEFTPADDING", (0, 0), (-1, -1), 10),
    ("RIGHTPADDING", (0, 0), (-1, -1), 10),
    ("TOPPADDING", (0, 0), (-1, -1), 8),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
]))
story.append(checklist)

story.append(PageBreak())

# ===========================================================================
# 08 — Conclusión
# ===========================================================================
story += section_heading("08", "Conclusión")

story.append(P("Lo que el asistente ya hace bien", H2))
story.append(P(
    "La clasificación binaria es la parte más madura: 18 de 20, con los 9 casos «no market» "
    "correctos y el líder bien identificado en 9 de los 10 aceptables. También funcionan las "
    "advertencias que evitan una mala submission: el requisito de $1M de Progressive (caso 1), "
    "el CSL de Berkley (caso 5), la licencia mexicana en TX (caso 7) y el porcentaje de repo "
    "(caso 14). En los casos realmente colocables "
    "—3, 5, 14, 19— y en los condicionados —1, 7, 11, 12, 16— el market correcto aparece como "
    "primera opción."
))

story.append(P("Lo que todavía no", H2))
story.append(P(
    "La debilidad es la exhaustividad y la precedencia: 44% de cobertura del panel, cinco "
    "recomendaciones prohibidas y dos errores de clasificación. El patrón es claro: donde el "
    "prefilter mostraba un market «parecido», se tomó sin abrir el guideline del "
    "carrier/programa; donde el carrier decía «sí» pero el MGA decía «solo con Canal», se quedó "
    "con el carrier. El resultado es un asistente que acierta el «sí» pero no siempre el «cómo»."
))

story.append(P("Si volviera a correr los 20", H2))
story.append(B(
    "<b>Abrir el guideline de cada market que entra al podio</b>, aunque el prefilter lo dé por "
    "elegible."
))
story.append(B(
    "<b>Resolver canal → carrier → programa</b> antes de citar cualquier regla."
))
story.append(B(
    "<b>Cerrar con el panel completo y las condiciones</b>, no solo con tres nombres."
))

story.append(Spacer(1, 8))
story.append(quote_box(
    "La meta no es subir el 90% binario: es mover el 44% de cobertura y el 45% exacto. Un tool "
    "de colocación no se juzga por decir «hay market», sino por decir cuál, por dónde y con "
    "qué condiciones. Ese es el siguiente salto."
))

story.append(P("Objetivos de la próxima corrida", H2))
obj = [
    ("Clasificación binaria", "20/20 (100%)"),
    ("Cobertura del panel", "44/55 (80%)"),
    ("Recomendaciones prohibidas", "0"),
    ("Coincidencia exacta", "14/20 (70%)"),
]
odata = [[P("Métrica", THEAD), P("Meta", THEAD)]]
for a, b in obj:
    odata.append([P(a, TBODY), P(f"<b>{b}</b>", TBODY_C)])
ot = Table(odata, colWidths=[330, 190])
ot.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), NAVY),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ("LEFTPADDING", (0, 0), (-1, -1), 7),
    ("RIGHTPADDING", (0, 0), (-1, -1), 7),
    ("TOPPADDING", (0, 0), (-1, -1), 5),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
    ("BACKGROUND", (0, 2), (-1, 2), LIGHT),
    ("BACKGROUND", (0, 4), (-1, 4), LIGHT),
]))
story.append(ot)
story.append(Spacer(1, 5))
story.append(P(
    "<i>La meta de cobertura asume que el panel completo se enumera en los 10 casos "
    "aceptables; la de exactitud, que además se citan bien las condiciones.</i>",
    ParagraphStyle("objnote", parent=SMALL, textColor=MID),
))

story.append(PageBreak())

# ===========================================================================
# Anexo — Metodología y glosario
# ===========================================================================
story += section_heading("A", "Anexo — Metodología y glosario")

story.append(P("Metodología y verificación", H2))
story.append(P(
    "Se trabajó sobre los 20 casos de <font face='Courier'>pruebas/casos_de_cotizacion.md</font> "
    "y la clave de <font face='Courier'>pruebas/respuestas_casos_de_cotizacion.md</font>. Para "
    "cada caso se ejecutó <font face='Courier'>buscar_mercados</font> y se abrieron los "
    "guidelines de los markets candidatos. Cuando hubo discrepancia entre el prefilter y el "
    "guideline, se usó el texto original (raw) como fuente de verdad."
))
story.append(P(
    "Se verificaron, entre otros: Progressive, IAT, Canal (RPS, AmWINS, Dump y Test Drive), "
    "NICO (RPS y AmWINS), Palomar, Canopius, National Indemnity, Northland (AmWINS, Small "
    "Fleet y Fleet), Freberg, Navigators, A-ONE, Parkwood, Berkley Prime SB, Berkley Prime "
    "Transportation, Westchester, AIG y DUEL. La clave del ejercicio se tomó como referencia "
    "oficial; cuando la clave y el raw discrepan —por ejemplo, NICO y los buses en el caso "
    "17— se marcó la discrepancia en lugar de resolverla silenciosamente."
))

story.append(P("Glosario", H2))
gloss = [
    ("MGA", "Managing General Agent; intermediario con autoridad de suscripción."),
    ("Carrier", "Aseguradora que emite la póliza."),
    ("Canal", "Ruta de colocación: RPS, AmWINS o directo."),
    ("Programa", "Paquete de suscripción dentro de un carrier o canal (Dump, Test Drive)."),
    ("New venture", "Negocio con menos de 2 años bajo su autoridad."),
    ("AL", "Auto Liability."),
    ("APD", "Auto Physical Damage."),
    ("MTC", "Motor Truck Cargo."),
    ("NTL", "Non-Trucking Liability."),
    ("GL", "General Liability."),
    ("CSL", "Combined Single Limit."),
    ("CBC", "Case by case; el underwriter decide."),
    ("CDL", "Commercial Driver's License."),
    ("GVW", "Gross Vehicle Weight."),
    ("IFTA", "International Fuel Tax Agreement."),
    ("Owner-driver", "Dueño que conduce."),
    ("Monoline", "Cobertura contratada por separado."),
    ("Loss ratio", "Siniestralidad sobre prima."),
]
gdata = [[P("Término", THEAD), P("Significado", THEAD)]]
for term, meaning in gloss:
    gdata.append([P(f"<b>{term}</b>", TBODY), P(meaning, TBODY)])
gt = Table(gdata, colWidths=[105, 415], repeatRows=1)
gstyle = [
    ("BACKGROUND", (0, 0), (-1, 0), NAVY),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ("LEFTPADDING", (0, 0), (-1, -1), 7),
    ("RIGHTPADDING", (0, 0), (-1, -1), 7),
    ("TOPPADDING", (0, 0), (-1, -1), 4),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ("GRID", (0, 0), (-1, -1), 0.35, BORDER),
]
for i in range(1, len(gdata)):
    if i % 2 == 0:
        gstyle.append(("BACKGROUND", (0, i), (-1, i), LIGHT))
gt.setStyle(TableStyle(gstyle))
story.append(gt)
story.append(Spacer(1, 12))
story.append(P(
    "<i>Fin del documento. Elaborado a partir de los 20 casos de cotización y de la clave de "
    "respuestas del ejercicio.</i>",
    ParagraphStyle("fin", parent=SMALL, textColor=MID, alignment=TA_CENTER),
))

# ---------------------------------------------------------------------------
doc.build(story)
print(f"PDF generado: {OUT}")
