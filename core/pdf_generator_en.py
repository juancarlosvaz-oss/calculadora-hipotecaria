"""
English PDF generator for the mortgage study (non-resident buyers).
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
    return f"€ {v:,.0f}"


def _pct(v: float) -> str:
    return f"{v * 100:.2f} %"


# Map Spanish CCAA keys → English region names
CCAA_EN = {
    "andalucia":           "Andalusia",
    "aragon":              "Aragon",
    "asturias":            "Asturias",
    "baleares":            "Balearic Islands",
    "canarias":            "Canary Islands",
    "cantabria":           "Cantabria",
    "castilla_la_mancha":  "Castilla-La Mancha",
    "castilla_leon":       "Castilla y León",
    "cataluna":            "Catalonia",
    "comunidad_valenciana":"Valencian Community",
    "extremadura":         "Extremadura",
    "galicia":             "Galicia",
    "la_rioja":            "La Rioja",
    "madrid":              "Community of Madrid",
    "murcia":              "Region of Murcia",
    "navarra":             "Navarre",
    "pais_vasco":          "Basque Country",
    "ceuta":               "Ceuta",
    "melilla":             "Melilla",
}

TIPO_VIV_EN = {
    "segunda_mano": "Resale / Second-hand",
    "obra_nueva":   "New Build",
}

DESTINO_EN = {
    "primera_vh":        "Primary Residence",
    "segunda_residencia":"Second Home / Investment",
    "vpo":               "Social Housing (VPO)",
}


def generar_estudio_pdf_en(params: dict, resultado: dict) -> bytes:
    if not REPORTLAB_OK:
        raise ImportError(
            "reportlab is not installed. Run: pip install reportlab"
        )

    buf = BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        rightMargin=2 * cm,
        leftMargin=2 * cm,
        topMargin=2.5 * cm,
        bottomMargin=2.5 * cm,
        title="Mortgage Study – Non-Resident Buyer",
    )

    W = A4[0] - 4 * cm
    estilos = getSampleStyleSheet()

    AZUL     = colors.HexColor("#1a56db")
    AZUL_CLR = colors.HexColor("#eff6ff")
    VERDE    = colors.HexColor("#057a55")
    GRIS_F   = colors.HexColor("#f3f4f6")
    GRIS_D   = colors.HexColor("#374151")
    NARANJA  = colors.HexColor("#d97706")
    BLANCO   = colors.white

    h1 = ParagraphStyle("h1", parent=estilos["Heading1"],
                         textColor=BLANCO, fontSize=16, spaceAfter=2,
                         fontName="Helvetica-Bold")
    h2 = ParagraphStyle("h2", parent=estilos["Heading2"],
                         textColor=AZUL, fontSize=11, spaceBefore=14, spaceAfter=6,
                         fontName="Helvetica-Bold")
    body = ParagraphStyle("body", parent=estilos["Normal"],
                           fontSize=9, leading=13, textColor=GRIS_D)
    small = ParagraphStyle("small", parent=estilos["Normal"],
                            fontSize=7.5, textColor=colors.grey, leading=11)
    warn = ParagraphStyle("warn", parent=estilos["Normal"],
                           fontSize=9, textColor=NARANJA,
                           fontName="Helvetica-Bold", leading=13)

    story = []

    # ═══════════════════════════════════════════════════════
    # HEADER
    # ═══════════════════════════════════════════════════════
    cab_data = [[
        Paragraph("<b>MORTGAGE STUDY — NON-RESIDENT BUYER</b>", h1),
        Paragraph(
            f"<font color='#93c5fd'>Spanish Property Purchase Calculator 2025</font><br/>"
            f"<font size='8' color='#bfdbfe'>{datetime.now().strftime('%d %B %Y  %H:%M')}</font>",
            ParagraphStyle("sub", parent=estilos["Normal"],
                           textColor=BLANCO, fontSize=9,
                           alignment=TA_RIGHT)
        ),
    ]]
    cab = Table(cab_data, colWidths=[W * 0.62, W * 0.38])
    cab.setStyle(TableStyle([
        ("BACKGROUND",   (0, 0), (-1, -1), AZUL),
        ("ROWPADDING",   (0, 0), (-1, -1), 12),
        ("VALIGN",       (0, 0), (-1, -1), "MIDDLE"),
    ]))
    story.append(cab)
    story.append(Spacer(1, 10))

    # Non-resident notice
    notice_data = [[
        Paragraph(
            "⚠️  <b>NON-RESIDENT BUYER</b> — General tax rates apply. "
            "Regional tax reductions (young buyers, large families, disability) "
            "are NOT available to non-residents. Additionally, non-residents are "
            "subject to <b>Non-Resident Income Tax (IRNR)</b> on any rental income "
            "or capital gains from the property.",
            warn
        )
    ]]
    t_notice = Table(notice_data, colWidths=[W])
    t_notice.setStyle(TableStyle([
        ("BACKGROUND",  (0, 0), (-1, -1), colors.HexColor("#fffbeb")),
        ("ROWPADDING",  (0, 0), (-1, -1), 10),
        ("BOX",         (0, 0), (-1, -1), 1.5, colors.HexColor("#f59e0b")),
        ("ROUNDEDCORNERS", [6]),
    ]))
    story.append(t_notice)
    story.append(Spacer(1, 12))

    # ═══════════════════════════════════════════════════════
    # TRANSACTION DETAILS
    # ═══════════════════════════════════════════════════════
    story.append(Paragraph("Transaction Details", h2))
    story.append(HRFlowable(width=W, thickness=1, color=AZUL, spaceAfter=8))

    region = CCAA_EN.get(params["ccaa"], params["ccaa"])
    prop_type = TIPO_VIV_EN.get(params["tipo_vivienda"], params["tipo_vivienda"])
    dest = DESTINO_EN.get(params["destino"], params["destino"])

    op_data = [
        ["Region / Autonomous Community", region,
         "Property type",                 prop_type],
        ["Purpose",                        dest,
         "Purchase price",                 _eur(params["precio"])],
        ["Buyer's age",                    f'{params["edad"]} years',
         "Personal contribution",          _eur(params["aportacion"])],
        ["Resident in Spain",              "No (Non-Resident)",
         "Disability ≥33%",               "Yes" if params.get("discapacidad") else "N/A"],
    ]

    col_w = [W * 0.28, W * 0.22, W * 0.28, W * 0.22]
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
        # Highlight non-resident cell in orange
        ("TEXTCOLOR",   (1, 2), (1, 2), NARANJA),
        ("FONTNAME",    (1, 2), (1, 2), "Helvetica-Bold"),
    ]))
    story.append(t_op)
    story.append(Spacer(1, 10))

    # ═══════════════════════════════════════════════════════
    # FINANCIAL SUMMARY
    # ═══════════════════════════════════════════════════════
    story.append(Paragraph("Financial Summary", h2))
    story.append(HRFlowable(width=W, thickness=1, color=AZUL, spaceAfter=8))

    res = resultado["resumen"]
    hip = resultado["hipoteca"]
    imp = resultado["impuestos"]

    kpi_data = [
        ["Purchase price",    _eur(res["precio"]),
         "Total expenses",    _eur(res["total_gastos"])],
        ["Mortgage amount",   _eur(res["hipoteca"]),
         "Total cash needed", _eur(res["total_necesario"])],
        ["Monthly payment",   _eur(res["cuota_mensual"]),
         "% financed",        f'{hip["pct_financiado"]:.1f} %'.replace(".", ".")],
        [imp["impuesto_nombre"] + " (transfer tax)",
         _eur(imp["impuesto_principal"]) + f'  ({_pct(imp["impuesto_tipo_pct"])})',
         "Personal contribution", _eur(res["aportacion"])],
    ]

    t_kpi = Table(
        [[Paragraph(str(c), body if i % 2 == 0 else
                    ParagraphStyle("v", parent=estilos["Normal"],
                                   fontSize=10, fontName="Helvetica-Bold",
                                   textColor=AZUL))
          for i, c in enumerate(row)] for row in kpi_data],
        colWidths=[W * 0.28, W * 0.22, W * 0.28, W * 0.22],
    )
    t_kpi.setStyle(TableStyle([
        ("BACKGROUND",  (0, 0), (0, -1), GRIS_F),
        ("BACKGROUND",  (2, 0), (2, -1), GRIS_F),
        ("FONTNAME",    (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME",    (2, 0), (2, -1), "Helvetica-Bold"),
        ("FONTSIZE",    (0, 0), (-1, -1), 8.5),
        ("ROWPADDING",  (0, 0), (-1, -1), 6),
        ("GRID",        (0, 0), (-1, -1), 0.5, colors.HexColor("#e5e7eb")),
        ("VALIGN",      (0, 0), (-1, -1), "MIDDLE"),
    ]))
    story.append(t_kpi)
    story.append(Spacer(1, 10))

    # ═══════════════════════════════════════════════════════
    # EXPENSE BREAKDOWN
    # ═══════════════════════════════════════════════════════
    story.append(Paragraph("Expense Breakdown", h2))
    story.append(HRFlowable(width=W, thickness=1, color=AZUL, spaceAfter=8))

    conceptos = [
        (imp["impuesto_nombre"] + f" — Transfer Tax ({_pct(imp['impuesto_tipo_pct'])})",
         imp["impuesto_principal"]),
    ]
    if imp["ajd"] > 0:
        conceptos.append((f'Stamp Duty / AJD ({_pct(imp["ajd_tipo_pct"])})', imp["ajd"]))
    conceptos += [
        ("Notary fees",             params["notaria"]),
        ("Land Registry fees",      params["registro"]),
        ("Property valuation",      params["tasacion"]),
        ("Mortgage opening fee",    hip["com_apertura"]),
        ("Linked insurance",        hip["seguros"]),
    ]

    g_data = [["Concept", "Amount"]]
    for c, v in conceptos:
        g_data.append([c, _eur(v)])
    total_g = sum(v for _, v in conceptos)
    g_data.append(["TOTAL EXPENSES", _eur(total_g)])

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
    for i in range(1, len(g_data) - 1):
        if i % 2 == 0:
            style_g.append(("BACKGROUND", (0, i), (-1, i), GRIS_F))
    t_g.setStyle(TableStyle(style_g))
    story.append(t_g)
    story.append(Spacer(1, 10))

    # ═══════════════════════════════════════════════════════
    # MORTGAGE DETAILS
    # ═══════════════════════════════════════════════════════
    story.append(Paragraph("Mortgage Details", h2))
    story.append(HRFlowable(width=W, thickness=1, color=AZUL, spaceAfter=8))

    hip_data = [
        ["Mortgage amount",      _eur(res["hipoteca"]),
         "Monthly payment",      _eur(res["cuota_mensual"])],
        ["Term",                  f'{hip["plazo"]} years',
         "Annual interest rate",  _pct(hip["int_anual"])],
        ["Opening fee",           _eur(hip["com_apertura"]) + f' ({_pct(hip["com_apertura_pct"])})',
         "Insurance",             _eur(hip["seguros"]) + f' ({_pct(hip["seguros_pct"])})'],
        ["% financed",            f'{hip["pct_financiado"]:.1f} %',
         "Personal contribution", _eur(res["aportacion"])],
    ]

    t_hip = Table(
        [[Paragraph(str(c), body if i % 2 == 0 else
                    ParagraphStyle("v2", parent=estilos["Normal"],
                                   fontSize=9.5, fontName="Helvetica-Bold"))
          for i, c in enumerate(row)] for row in hip_data],
        colWidths=[W * 0.28, W * 0.22, W * 0.28, W * 0.22],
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
    # AMORTISATION TABLE
    # ═══════════════════════════════════════════════════════
    story.append(KeepTogether([
        Paragraph("Annual Amortisation Schedule (French system)", h2),
        HRFlowable(width=W, thickness=1, color=AZUL, spaceAfter=8),
    ]))

    am_head = [["Year", "Annual payment", "Principal repaid", "Interest", "Outstanding balance"]]
    am_rows = [
        [str(r["anio"]), _eur(r["cuota_anual"]),
         _eur(r["capital_amortizado"]), _eur(r["intereses"]),
         _eur(r["capital_pendiente"])]
        for r in resultado["tabla_amortizacion"]
    ]
    tot_cuota = sum(r["cuota_anual"]        for r in resultado["tabla_amortizacion"])
    tot_cap   = sum(r["capital_amortizado"] for r in resultado["tabla_amortizacion"])
    tot_int   = sum(r["intereses"]          for r in resultado["tabla_amortizacion"])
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
        ("FONTNAME",    (0, 1), (0, -2), "Helvetica-Bold"),
        ("TEXTCOLOR",   (0, 1), (0, -2), AZUL),
    ]
    for i in range(1, len(am_data) - 1):
        if i % 2 == 0:
            am_style.append(("BACKGROUND", (0, i), (-1, i), GRIS_F))
    t_am.setStyle(TableStyle(am_style))
    story.append(t_am)

    # ═══════════════════════════════════════════════════════
    # NON-RESIDENT TAX OBLIGATIONS NOTE
    # ═══════════════════════════════════════════════════════
    story.append(Spacer(1, 14))
    story.append(Paragraph("Key Tax Obligations for Non-Residents", h2))
    story.append(HRFlowable(width=W, thickness=1, color=AZUL, spaceAfter=8))

    obligations = [
        ["Tax", "Rate", "Notes"],
        ["ITP (Transfer Tax)",         _pct(imp["impuesto_tipo_pct"]),
         "Paid at purchase. General rate applies — no reductions."],
        ["IRNR on rental income",      "19% (EU) / 24% (non-EU)",
         "Applied to gross rent. EU residents may deduct expenses."],
        ["IRNR on imputed income",     "1.1% – 2% of cadastral value × 19/24%",
         "Annual tax even if property is not rented."],
        ["Capital Gains Tax (IRNR)",   "19% (EU) / 19% (non-EU)",
         "On profit at sale. 3% withholding retained by buyer."],
        ["Annual Wealth Tax",          "0.2% – 3.5%",
         "If net assets in Spain exceed €700,000."],
        ["NIE Number",                  "Required",
         "Número de Identificación de Extranjero — mandatory for purchase."],
    ]

    t_ob = Table(obligations, colWidths=[W * 0.28, W * 0.18, W * 0.54])
    ob_style = [
        ("BACKGROUND",  (0, 0), (-1, 0), AZUL),
        ("TEXTCOLOR",   (0, 0), (-1, 0), BLANCO),
        ("FONTNAME",    (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE",    (0, 0), (-1, -1), 8),
        ("ROWPADDING",  (0, 0), (-1, -1), 5),
        ("GRID",        (0, 0), (-1, -1), 0.4, colors.HexColor("#e5e7eb")),
        ("VALIGN",      (0, 0), (-1, -1), "TOP"),
        ("FONTNAME",    (0, 1), (0, -1), "Helvetica-Bold"),
        ("ALIGN",       (1, 1), (1, -1), "CENTER"),
    ]
    for i in range(1, len(obligations)):
        if i % 2 == 0:
            ob_style.append(("BACKGROUND", (0, i), (-1, i), GRIS_F))
    t_ob.setStyle(TableStyle(ob_style))
    story.append(t_ob)

    # ═══════════════════════════════════════════════════════
    # FOOTER
    # ═══════════════════════════════════════════════════════
    story.append(Spacer(1, 16))
    story.append(HRFlowable(width=W, thickness=0.5, color=colors.grey))
    story.append(Spacer(1, 4))
    story.append(Paragraph(
        "Document generated by Spanish Property Purchase Calculator 2025. "
        "All figures are indicative and do not constitute tax, legal or financial advice. "
        "Non-resident buyers should always consult a qualified Spanish tax adviser (gestor/asesor fiscal) "
        "and a solicitor (abogado) before proceeding.",
        small,
    ))

    doc.build(story)
    return buf.getvalue()
