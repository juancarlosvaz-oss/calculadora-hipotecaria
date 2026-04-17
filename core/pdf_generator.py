"""
Generador de PDF para el estudio hipotecario.
Usa reportlab (instalado con pip install reportlab).
"""

from io import BytesIO
from datetime import datetime

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.units import cm
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
        HRFlowable, KeepTogether,
    )
    from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT
    REPORTLAB_OK = True
except ImportError:
    REPORTLAB_OK = False


def _eur(v: float) -> str:
    return f"{v:,.0f} €".replace(",", "X").replace(".", ",").replace("X", ".")


def _pct(v: float) -> str:
    return f"{v * 100:.2f} %".replace(".", ",")


def generar_estudio_pdf(params: dict, resultado: dict) -> bytes:
    if not REPORTLAB_OK:
        raise ImportError(
            "reportlab no está instalado. Ejecuta: pip install reportlab"
        )

    buf = BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        rightMargin=2 * cm,
        leftMargin=2 * cm,
        topMargin=2.5 * cm,
        bottomMargin=2.5 * cm,
        title="Estudio Hipotecario",
    )

    W = A4[0] - 4 * cm   # ancho útil
    estilos = getSampleStyleSheet()

    AZUL     = colors.HexColor("#1a56db")
    AZUL_CLR = colors.HexColor("#eff6ff")
    VERDE    = colors.HexColor("#057a55")
    GRIS_F   = colors.HexColor("#f3f4f6")
    GRIS_D   = colors.HexColor("#374151")
    ROJO     = colors.HexColor("#dc2626")
    BLANCO   = colors.white

    # ── Estilos de texto ────────────────────────────────────
    h1 = ParagraphStyle("h1", parent=estilos["Heading1"],
                         textColor=BLANCO, fontSize=16, spaceAfter=2,
                         fontName="Helvetica-Bold")
    h2 = ParagraphStyle("h2", parent=estilos["Heading2"],
                         textColor=AZUL, fontSize=11, spaceBefore=14, spaceAfter=6,
                         fontName="Helvetica-Bold", borderPadding=(0, 0, 2, 0))
    body = ParagraphStyle("body", parent=estilos["Normal"],
                           fontSize=9, leading=13, textColor=GRIS_D)
    small = ParagraphStyle("small", parent=estilos["Normal"],
                            fontSize=7.5, textColor=colors.grey, leading=11)
    bonif = ParagraphStyle("bonif", parent=estilos["Normal"],
                            fontSize=9, textColor=VERDE,
                            fontName="Helvetica-Bold", leading=13)

    story = []

    # ═══════════════════════════════════════════════════════
    # CABECERA
    # ═══════════════════════════════════════════════════════
    cab_data = [[
        Paragraph("<b>ESTUDIO HIPOTECARIO</b>", h1),
        Paragraph(
            f"<font color='#93c5fd'>Calculadora Hipotecaria España 2025</font><br/>"
            f"<font size='8' color='#bfdbfe'>{datetime.now().strftime('%d/%m/%Y %H:%M')}</font>",
            ParagraphStyle("sub", parent=estilos["Normal"],
                           textColor=colors.white, fontSize=9,
                           alignment=TA_RIGHT)
        ),
    ]]
    cab = Table(cab_data, colWidths=[W * 0.6, W * 0.4])
    cab.setStyle(TableStyle([
        ("BACKGROUND",   (0, 0), (-1, -1), AZUL),
        ("ROWPADDING",   (0, 0), (-1, -1), 12),
        ("VALIGN",       (0, 0), (-1, -1), "MIDDLE"),
        ("ROUNDEDCORNERS", [6]),
    ]))
    story.append(cab)
    story.append(Spacer(1, 14))

    # ═══════════════════════════════════════════════════════
    # DATOS DE LA OPERACIÓN
    # ═══════════════════════════════════════════════════════
    story.append(Paragraph("Datos de la operación", h2))
    story.append(HRFlowable(width=W, thickness=1, color=AZUL, spaceAfter=8))

    from core.fiscal_data import FISCAL_DATA
    ccaa_nombre = FISCAL_DATA.get(params["ccaa"], {}).get("nombre", params["ccaa"])

    op_data = [
        ["Comunidad Autónoma",  ccaa_nombre,
         "Tipo de vivienda",    params["tipo_vivienda"].replace("_", " ").title()],
        ["Destino",             params["destino"].replace("_", " ").title(),
         "Precio",              _eur(params["precio"])],
        ["Edad comprador",      f'{params["edad"]} años',
         "Aportación personal", _eur(params["aportacion"])],
        ["Residente",           "Sí" if params.get("residente") else "No",
         "Familia numerosa",    "Sí" if params.get("familia_numerosa") else "No"],
        ["Discapacidad ≥33 %",  "Sí" if params.get("discapacidad") else "No",
         "Municipio rural",     "Sí" if params.get("municipio_rural") else "No"],
    ]

    col_w = [W * 0.22, W * 0.28, W * 0.22, W * 0.28]
    t_op = Table(
        [[Paragraph(str(c), body) for c in row] for row in op_data],
        colWidths=col_w,
    )
    t_op.setStyle(TableStyle([
        ("BACKGROUND",  (0, 0), (0, -1), GRIS_F),
        ("BACKGROUND",  (2, 0), (2, -1), GRIS_F),
        ("FONTNAME",    (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME",    (2, 0), (2, -1), "Helvetica-Bold"),
        ("FONTSIZE",    (0, 0), (-1, -1), 8.5),
        ("ROWPADDING",  (0, 0), (-1, -1), 5),
        ("GRID",        (0, 0), (-1, -1), 0.5, colors.HexColor("#e5e7eb")),
        ("VALIGN",      (0, 0), (-1, -1), "MIDDLE"),
    ]))
    story.append(t_op)
    story.append(Spacer(1, 10))

    # ═══════════════════════════════════════════════════════
    # KPIs RESUMEN
    # ═══════════════════════════════════════════════════════
    story.append(Paragraph("Resumen económico", h2))
    story.append(HRFlowable(width=W, thickness=1, color=AZUL, spaceAfter=8))

    res = resultado["resumen"]
    hip = resultado["hipoteca"]
    imp = resultado["impuestos"]

    kpi_data = [
        ["Precio de compra",   _eur(res["precio"]),
         "Total gastos",       _eur(res["total_gastos"])],
        ["Hipoteca necesaria", _eur(res["hipoteca"]),
         "Total necesario",    _eur(res["total_necesario"])],
        ["Cuota mensual",      _eur(res["cuota_mensual"]),
         "Financiado",         f'{hip["pct_financiado"]:.1f} %'.replace(".", ",")],
        [imp["impuesto_nombre"],
         _eur(imp["impuesto_principal"]) + f'  ({_pct(imp["impuesto_tipo_pct"])})',
         "Ahorro bonificación", _eur(imp["ahorro_vs_general"])],
    ]

    t_kpi = Table(
        [[Paragraph(str(c), body if i % 2 == 0 else
                    ParagraphStyle("v", parent=estilos["Normal"],
                                   fontSize=10, fontName="Helvetica-Bold",
                                   textColor=AZUL))
          for i, c in enumerate(row)] for row in kpi_data],
        colWidths=[W * 0.22, W * 0.28, W * 0.22, W * 0.28],
    )
    t_kpi.setStyle(TableStyle([
        ("BACKGROUND",  (0, 0), (0, -1), GRIS_F),
        ("BACKGROUND",  (2, 0), (2, -1), GRIS_F),
        ("FONTNAME",    (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME",    (2, 0), (2, -1), "Helvetica-Bold"),
        ("FONTSIZE",    (0, 0), (-1, -1), 8.5),
        ("ROWPADDING",  (0, 0), (-1, -1), 6),
        ("GRID",        (0, 0), (-1, -1), 0.5, colors.HexColor("#e5e7eb")),
        ("BACKGROUND",  (1, 2), (1, 2), AZUL_CLR),
        ("VALIGN",      (0, 0), (-1, -1), "MIDDLE"),
    ]))
    story.append(t_kpi)
    story.append(Spacer(1, 8))

    # Bonificación badge
    bonif_txt = imp["bonificacion_aplicada"]
    ahorro_txt = f" — Ahorro: {_eur(imp['ahorro_vs_general'])}" if imp["ahorro_vs_general"] > 0 else ""
    story.append(Paragraph(f"✅  Bonificación aplicada: {bonif_txt}{ahorro_txt}", bonif))
    story.append(Spacer(1, 10))

    # ═══════════════════════════════════════════════════════
    # DESGLOSE DE GASTOS
    # ═══════════════════════════════════════════════════════
    story.append(Paragraph("Desglose de gastos", h2))
    story.append(HRFlowable(width=W, thickness=1, color=AZUL, spaceAfter=8))

    conceptos = [
        (imp["impuesto_nombre"] + f" ({_pct(imp['impuesto_tipo_pct'])})",
         imp["impuesto_principal"]),
    ]
    if imp["ajd"] > 0:
        conceptos.append((f'AJD ({_pct(imp["ajd_tipo_pct"])})', imp["ajd"]))
    conceptos += [
        ("Notaría",                 params["notaria"]),
        ("Registro de la Propiedad", params["registro"]),
        ("Tasación",                params["tasacion"]),
        ("Comisión apertura",       hip["com_apertura"]),
        ("Seguros vinculados",       hip["seguros"]),
    ]

    g_data = [["Concepto", "Importe"]]
    for c, v in conceptos:
        g_data.append([c, _eur(v)])
    if imp["ahorro_vs_general"] > 0:
        g_data.append([f"Ahorro por bonificación", f'−{_eur(imp["ahorro_vs_general"])}'])
    total_g = sum(v for _, v in conceptos)
    g_data.append(["TOTAL GASTOS", _eur(total_g)])

    t_g = Table(g_data, colWidths=[W * 0.72, W * 0.28])
    style_g = [
        ("BACKGROUND",  (0, 0), (-1, 0), AZUL),
        ("TEXTCOLOR",   (0, 0), (-1, 0), BLANCO),
        ("FONTNAME",    (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE",    (0, 0), (-1, -1), 8.5),
        ("ROWPADDING",  (0, 0), (-1, -1), 5),
        ("GRID",        (0, 0), (-1, -1), 0.4, colors.HexColor("#e5e7eb")),
        ("ALIGN",       (1, 0), (1, -1), "RIGHT"),
        ("FONTNAME",    (0, -1), (-1, -1), "Helvetica-Bold"),
        ("BACKGROUND",  (0, -1), (-1, -1), AZUL_CLR),
        ("VALIGN",      (0, 0), (-1, -1), "MIDDLE"),
    ]
    # Fila ahorro en verde
    if imp["ahorro_vs_general"] > 0:
        row_ah = len(g_data) - 2
        style_g.append(("TEXTCOLOR", (0, row_ah), (-1, row_ah), VERDE))
        style_g.append(("FONTNAME",  (0, row_ah), (-1, row_ah), "Helvetica-BoldOblique"))
    # Alternar filas
    for i in range(1, len(g_data) - 1):
        if i % 2 == 0:
            style_g.append(("BACKGROUND", (0, i), (-1, i), GRIS_F))
    t_g.setStyle(TableStyle(style_g))
    story.append(t_g)
    story.append(Spacer(1, 10))

    # ═══════════════════════════════════════════════════════
    # HIPOTECA
    # ═══════════════════════════════════════════════════════
    story.append(Paragraph("Financiación hipotecaria", h2))
    story.append(HRFlowable(width=W, thickness=1, color=AZUL, spaceAfter=8))

    hip_data = [
        ["Importe hipoteca",   _eur(res["hipoteca"]),
         "Cuota mensual",      _eur(res["cuota_mensual"])],
        ["Plazo",              f'{hip["plazo"]} años',
         "TIN",                _pct(hip["int_anual"])],
        ["Comisión apertura",  _eur(hip["com_apertura"]) + f' ({_pct(hip["com_apertura_pct"])})',
         "Seguros",            _eur(hip["seguros"]) + f' ({_pct(hip["seguros_pct"])})'],
        ["% financiado",       f'{hip["pct_financiado"]:.1f} %'.replace(".", ","),
         "Aportación personal", _eur(res["aportacion"])],
    ]

    t_hip = Table(
        [[Paragraph(str(c), body if i % 2 == 0 else
                    ParagraphStyle("v2", parent=estilos["Normal"],
                                   fontSize=9.5, fontName="Helvetica-Bold"))
          for i, c in enumerate(row)] for row in hip_data],
        colWidths=[W * 0.22, W * 0.28, W * 0.22, W * 0.28],
    )
    t_hip.setStyle(TableStyle([
        ("BACKGROUND",  (0, 0), (0, -1), GRIS_F),
        ("BACKGROUND",  (2, 0), (2, -1), GRIS_F),
        ("FONTNAME",    (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME",    (2, 0), (2, -1), "Helvetica-Bold"),
        ("FONTSIZE",    (0, 0), (-1, -1), 8.5),
        ("ROWPADDING",  (0, 0), (-1, -1), 5),
        ("GRID",        (0, 0), (-1, -1), 0.5, colors.HexColor("#e5e7eb")),
        ("VALIGN",      (0, 0), (-1, -1), "MIDDLE"),
    ]))
    story.append(t_hip)
    story.append(Spacer(1, 12))

    # ═══════════════════════════════════════════════════════
    # TABLA AMORTIZACIÓN
    # ═══════════════════════════════════════════════════════
    story.append(KeepTogether([
        Paragraph("Tabla de amortización anual (sistema francés)", h2),
        HRFlowable(width=W, thickness=1, color=AZUL, spaceAfter=8),
    ]))

    am_head = [["Año", "Cuota anual", "Capital amort.", "Intereses", "Capital pdte."]]
    am_rows = [
        [str(r["anio"]), _eur(r["cuota_anual"]),
         _eur(r["capital_amortizado"]), _eur(r["intereses"]),
         _eur(r["capital_pendiente"])]
        for r in resultado["tabla_amortizacion"]
    ]
    tot_cuota = sum(r["cuota_anual"]         for r in resultado["tabla_amortizacion"])
    tot_cap   = sum(r["capital_amortizado"]  for r in resultado["tabla_amortizacion"])
    tot_int   = sum(r["intereses"]           for r in resultado["tabla_amortizacion"])
    am_foot   = [["Total", _eur(tot_cuota), _eur(tot_cap), _eur(tot_int), "—"]]

    am_data = am_head + am_rows + am_foot
    cw = [W * 0.08, W * 0.23, W * 0.23, W * 0.23, W * 0.23]
    t_am = Table(am_data, colWidths=cw, repeatRows=1)

    am_style = [
        ("BACKGROUND",  (0, 0), (-1, 0), AZUL),
        ("TEXTCOLOR",   (0, 0), (-1, 0), BLANCO),
        ("FONTNAME",    (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE",    (0, 0), (-1, -1), 7.5),
        ("ROWPADDING",  (0, 0), (-1, -1), 4),
        ("ALIGN",       (1, 0), (-1, -1), "RIGHT"),
        ("ALIGN",       (0, 0), (0, -1), "CENTER"),
        ("GRID",        (0, 0), (-1, -1), 0.3, colors.HexColor("#e5e7eb")),
        ("FONTNAME",    (0, -1), (-1, -1), "Helvetica-Bold"),
        ("BACKGROUND",  (0, -1), (-1, -1), AZUL_CLR),
        ("FONTNAME",    (0, 1),  (0, -2), "Helvetica-Bold"),
        ("TEXTCOLOR",   (0, 1),  (0, -2), AZUL),
    ]
    for i in range(1, len(am_data) - 1):
        if i % 2 == 0:
            am_style.append(("BACKGROUND", (0, i), (-1, i), GRIS_F))
    t_am.setStyle(TableStyle(am_style))
    story.append(t_am)

    # ═══════════════════════════════════════════════════════
    # PIE
    # ═══════════════════════════════════════════════════════
    story.append(Spacer(1, 16))
    story.append(HRFlowable(width=W, thickness=0.5, color=colors.grey))
    story.append(Spacer(1, 4))
    story.append(Paragraph(
        "Documento generado por Calculadora Hipotecaria España 2025. "
        "Los datos son orientativos y no constituyen asesoramiento fiscal ni financiero. "
        "Consulte siempre con un profesional.",
        small,
    ))

    doc.build(story)
    return buf.getvalue()
