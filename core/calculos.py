"""
Motor de cálculo fiscal e hipotecario para compraventa de vivienda en España.
"""

from .fiscal_data import FISCAL_DATA


# ---------------------------------------------------------------------------
# Helpers de escala progresiva
# ---------------------------------------------------------------------------

def _calcular_itp_escala(precio: float, escala: list) -> tuple[float, float]:
    """
    Calcula ITP por tramos progresivos.
    Retorna (importe_total, tipo_efectivo).
    """
    total = 0.0
    limite_anterior = 0.0
    for limite, tipo in escala:
        if precio <= limite_anterior:
            break
        base_tramo = min(precio, limite) - limite_anterior
        total += base_tramo * tipo
        limite_anterior = limite
        if precio <= limite:
            break
    tipo_efectivo = total / precio if precio > 0 else 0.0
    return total, tipo_efectivo


# ---------------------------------------------------------------------------
# Cálculo de impuestos
# ---------------------------------------------------------------------------

def calcular_impuestos(
    ccaa: str,
    tipo_vivienda: str,          # "segunda_mano" | "obra_nueva"
    destino: str,                # "primera_vh" | "segunda_residencia" | "vpo"
    precio: float,
    edad: int,
    residente: bool = True,
    discapacidad: bool = False,
    familia_numerosa: bool = False,
    municipio_rural: bool = False,
) -> dict:
    """
    Calcula los impuestos de compraventa según la CCAA y circunstancias.

    Retorna dict con:
    - impuesto_principal: importe (float)
    - impuesto_nombre: "ITP" / "IVA" / "IGIC"
    - impuesto_tipo_pct: tipo aplicado (float, ej 0.035)
    - ajd: importe AJD (float, 0 si segunda mano)
    - ajd_tipo_pct: tipo AJD aplicado
    - bonificacion_aplicada: descripción (str)
    - ahorro_vs_general: importe ahorrado respecto al tipo general
    """
    if ccaa not in FISCAL_DATA:
        raise ValueError(f"CCAA desconocida: {ccaa}")

    data = FISCAL_DATA[ccaa]
    es_primera_vh = destino == "primera_vh"
    es_vpo = destino == "vpo"

    bonificacion = "Tipo general"
    ahorro = 0.0
    ajd = 0.0
    ajd_tipo = data.get("ajd_general", 0.0)

    # ------------------------------------------------------------------
    # OBRA NUEVA → IVA / IGIC + AJD
    # ------------------------------------------------------------------
    if tipo_vivienda == "obra_nueva":
        ajd = precio * ajd_tipo

        # Canarias → IGIC
        if ccaa == "canarias":
            if es_vpo:
                igic_tipo = data["igic_vpo"]
                bonificacion = "IGIC VPO 0%"
            elif es_primera_vh and precio <= 150000:
                igic_tipo = data["igic_vh_reducido"]
                bonificacion = "IGIC 1ª VH ≤150.000€ (5%)"
            else:
                igic_tipo = data["igic_general"]
                bonificacion = "IGIC general 3%"

            impuesto = precio * igic_tipo
            tipo_general_imp = data["igic_general"]
            ahorro = precio * (tipo_general_imp - igic_tipo)

            return {
                "impuesto_principal": round(impuesto, 2),
                "impuesto_nombre": "IGIC",
                "impuesto_tipo_pct": igic_tipo,
                "ajd": round(ajd, 2),
                "ajd_tipo_pct": ajd_tipo,
                "bonificacion_aplicada": bonificacion,
                "ahorro_vs_general": round(max(0.0, ahorro), 2),
            }

        # Resto España → IVA
        if es_vpo:
            iva_tipo = 0.04
            bonificacion = "IVA reducido VPO (4%)"
        else:
            iva_tipo = 0.10
            bonificacion = "IVA general (10%)"

        impuesto = precio * iva_tipo
        ahorro = precio * (0.10 - iva_tipo)

        return {
            "impuesto_principal": round(impuesto, 2),
            "impuesto_nombre": "IVA",
            "impuesto_tipo_pct": iva_tipo,
            "ajd": round(ajd, 2),
            "ajd_tipo_pct": ajd_tipo,
            "bonificacion_aplicada": bonificacion,
            "ahorro_vs_general": round(max(0.0, ahorro), 2),
        }

    # ------------------------------------------------------------------
    # SEGUNDA MANO → ITP (sin AJD para el comprador desde 2019)
    # ------------------------------------------------------------------
    ajd = 0.0
    ajd_tipo = 0.0

    # No residentes: siempre tipo general, sin bonificaciones
    if not residente:
        if data.get("escala_progresiva"):
            itp_importe, itp_tipo = _calcular_itp_escala(precio, data["itp_escala"])
        else:
            itp_tipo = data.get("itp_general", 0.06)
            itp_importe = precio * itp_tipo
        return {
            "impuesto_principal": round(itp_importe, 2),
            "impuesto_nombre": "ITP",
            "impuesto_tipo_pct": itp_tipo,
            "ajd": 0.0,
            "ajd_tipo_pct": 0.0,
            "bonificacion_aplicada": "Tipo general (no residente)",
            "ahorro_vs_general": 0.0,
        }

    # Calcular tipo general primero (para comparar ahorro)
    if data.get("escala_progresiva"):
        itp_general_importe, itp_general_tipo = _calcular_itp_escala(precio, data["itp_escala"])
    else:
        itp_general_tipo = data.get("itp_general", 0.06)
        itp_general_importe = precio * itp_general_tipo

    # ---- Determinar si aplica bonificación ----
    itp_importe = itp_general_importe
    itp_tipo = itp_general_tipo
    bonificacion = "Tipo general"

    # VPO
    if es_vpo and data.get("itp_reducido_vpo") is not None:
        tipo_red = data["itp_reducido_vpo"]
        if tipo_red < itp_tipo:
            itp_tipo = tipo_red
            itp_importe = precio * itp_tipo
            bonificacion = f"ITP VPO ({tipo_red*100:.1f}%)"

    # Familia numerosa
    if familia_numerosa and data.get("itp_familia_numerosa") is not None:
        tipo_fn = data["itp_familia_numerosa"]
        precio_lim = data.get("itp_limite_fn", float('inf'))
        exencion = data.get("ajd_exencion_familia_numerosa", False)
        if tipo_fn < itp_tipo and precio <= precio_lim:
            itp_tipo = tipo_fn
            itp_importe = precio * itp_tipo
            bonificacion = f"Familia numerosa ({tipo_fn*100:.1f}%)"

    # Discapacidad
    if discapacidad:
        if data.get("itp_discapacidad_exencion"):
            itp_tipo = 0.0
            itp_importe = 0.0
            bonificacion = "Exención discapacidad ≥33%"
        elif data.get("itp_discapacidad") is not None:
            tipo_disc = data["itp_discapacidad"]
            if tipo_disc < itp_tipo:
                itp_tipo = tipo_disc
                itp_importe = precio * itp_tipo
                bonificacion = f"Discapacidad ({tipo_disc*100:.1f}%)"

    # Joven (primera VH)
    if es_primera_vh and data.get("itp_reducido_joven") is not None:
        edad_lim = data.get("itp_edad_joven", 36)
        precio_lim = data.get("itp_limite_joven", float('inf'))
        if edad < edad_lim and precio <= precio_lim:
            tipo_joven = data["itp_reducido_joven"]
            if tipo_joven < itp_tipo:
                itp_tipo = tipo_joven
                itp_importe = precio * itp_tipo
                bonificacion = f"Joven <{edad_lim} años, 1ª VH ({tipo_joven*100:.1f}%)"

    # Aragón: bonificación joven es % sobre tipo de escala
    if ccaa == "aragon" and es_primera_vh and data.get("itp_bonif_joven_pct"):
        edad_lim = data.get("itp_edad_joven", 35)
        precio_lim = data.get("itp_limite_joven", float('inf'))
        if edad < edad_lim and precio <= precio_lim:
            bonif_pct = data["itp_bonif_joven_pct"]
            itp_importe = itp_general_importe * (1 - bonif_pct)
            itp_tipo = itp_importe / precio if precio > 0 else 0
            bonificacion = f"Joven <{edad_lim} años, bonif. {bonif_pct*100:.0f}% sobre escala"

    # Madrid: municipio rural
    if ccaa == "madrid" and municipio_rural and es_primera_vh:
        edad_lim = data.get("itp_edad_joven", 35)
        precio_lim = data.get("itp_limite_joven_rural", 250000)
        if edad < edad_lim and precio <= precio_lim:
            tipo_rural = data["itp_reducido_joven_rural"]
            itp_tipo = tipo_rural
            itp_importe = precio * itp_tipo
            bonificacion = f"Municipio rural <2500 hab, <{edad_lim} años (0%)"

    ahorro = max(0.0, itp_general_importe - itp_importe)

    return {
        "impuesto_principal": round(itp_importe, 2),
        "impuesto_nombre": "ITP",
        "impuesto_tipo_pct": round(itp_tipo, 6),
        "ajd": 0.0,
        "ajd_tipo_pct": 0.0,
        "bonificacion_aplicada": bonificacion,
        "ahorro_vs_general": round(ahorro, 2),
    }


# ---------------------------------------------------------------------------
# Cálculo hipoteca
# ---------------------------------------------------------------------------

def calcular_hipoteca(
    precio: float,
    aportacion: float,
    impuesto_principal: float,
    ajd: float,
    notaria: float,
    registro: float,
    tasacion: float,
    int_anual: float,
    edad: int,
    com_apertura_pct: float = 0.01,
    seguros_pct: float = 0.03,
) -> dict:
    """
    Cálculo iterativo de hipoteca (sistema francés).

    Retorna dict con:
    - hipoteca: importe (float)
    - com_apertura: importe (float)
    - seguros: importe (float)
    - gastos_fijos: notaria+registro+tasacion+impuestos
    - total_gastos: todos los gastos incluyendo impuestos
    - total_necesario: precio + total_gastos
    - aportacion: aportación personal
    - plazo: años (int)
    - cuota_mensual: (float)
    - pct_financiado: % del precio financiado (float)
    - tabla_amortizacion: lista de dicts anuales
    """
    max_plazo = min(30, 75 - edad)
    if max_plazo < 1:
        max_plazo = 1
    int_mensual = int_anual / 12

    gastos_fijos = impuesto_principal + ajd + notaria + registro + tasacion

    # Cálculo iterativo: hipoteca depende de com_apertura y seguros
    hipoteca = max(0.0, precio + gastos_fijos - aportacion)
    for _ in range(20):
        com = hipoteca * com_apertura_pct
        seg = hipoteca * seguros_pct
        nueva_hip = max(0.0, precio + gastos_fijos + com + seg - aportacion)
        if abs(nueva_hip - hipoteca) < 0.01:
            break
        hipoteca = nueva_hip

    com_apertura = round(hipoteca * com_apertura_pct, 2)
    seguros = round(hipoteca * seguros_pct, 2)
    total_gastos = round(gastos_fijos + com_apertura + seguros, 2)
    total_necesario = round(precio + total_gastos, 2)

    # Cuota mensual (amortización francesa)
    n = max_plazo * 12
    if int_mensual > 0:
        cuota = hipoteca * (int_mensual * (1 + int_mensual) ** n) / ((1 + int_mensual) ** n - 1)
    else:
        cuota = hipoteca / n if n > 0 else 0.0

    # Tabla amortización anual
    tabla = []
    saldo = hipoteca
    for y in range(1, max_plazo + 1):
        cap_y = 0.0
        int_y = 0.0
        for _ in range(12):
            im = saldo * int_mensual
            cm = cuota - im
            int_y += im
            cap_y += cm
            saldo -= cm
        tabla.append({
            "anio": y,
            "cuota_anual": round(cuota * 12, 2),
            "capital_amortizado": round(cap_y, 2),
            "intereses": round(int_y, 2),
            "capital_pendiente": round(max(0.0, saldo), 2),
        })

    pct_financiado = round(hipoteca / precio * 100, 2) if precio > 0 else 0.0

    return {
        "hipoteca": round(hipoteca, 2),
        "com_apertura": com_apertura,
        "seguros": seguros,
        "gastos_fijos": round(gastos_fijos, 2),
        "total_gastos": total_gastos,
        "total_necesario": total_necesario,
        "aportacion": round(aportacion, 2),
        "plazo": max_plazo,
        "cuota_mensual": round(cuota, 2),
        "pct_financiado": pct_financiado,
        "tabla_amortizacion": tabla,
    }


# ---------------------------------------------------------------------------
# Función principal combinada
# ---------------------------------------------------------------------------

def calcular_estudio(params: dict) -> dict:
    """
    Función principal que orquesta el cálculo completo.
    params: dict con todos los campos del formulario.
    """
    ccaa = params["ccaa"]
    tipo_vivienda = params["tipo_vivienda"]
    destino = params["destino"]
    precio = float(params["precio"])
    edad = int(params["edad"])
    aportacion = float(params["aportacion"])
    residente = bool(params.get("residente", True))
    notaria = float(params.get("notaria", 900))
    registro = float(params.get("registro", 500))
    tasacion = float(params.get("tasacion", 400))
    int_anual = float(params.get("int_anual", 0.043))
    com_apertura_pct = float(params.get("com_apertura_pct", 0.01))
    seguros_pct = float(params.get("seguros_pct", 0.03))
    discapacidad = bool(params.get("discapacidad", False))
    familia_numerosa = bool(params.get("familia_numerosa", False))
    municipio_rural = bool(params.get("municipio_rural", False))

    # Validaciones básicas
    alertas = []
    plazo_max = min(30, 75 - edad)
    if plazo_max < 1:
        alertas.append("La edad no permite obtener hipoteca (plazo máximo <1 año).")
    if edad > 70:
        alertas.append(f"Plazo máximo limitado a {plazo_max} años por edad.")

    impuestos = calcular_impuestos(
        ccaa=ccaa,
        tipo_vivienda=tipo_vivienda,
        destino=destino,
        precio=precio,
        edad=edad,
        residente=residente,
        discapacidad=discapacidad,
        familia_numerosa=familia_numerosa,
        municipio_rural=municipio_rural,
    )

    hipoteca_data = calcular_hipoteca(
        precio=precio,
        aportacion=aportacion,
        impuesto_principal=impuestos["impuesto_principal"],
        ajd=impuestos["ajd"],
        notaria=notaria,
        registro=registro,
        tasacion=tasacion,
        int_anual=int_anual,
        edad=edad,
        com_apertura_pct=com_apertura_pct,
        seguros_pct=seguros_pct,
    )

    if aportacion > hipoteca_data["total_necesario"]:
        alertas.append("La aportación supera el coste total de la operación.")

    # Desglose de gastos
    gastos_desglose = {
        "impuesto_principal": impuestos["impuesto_principal"],
        "impuesto_nombre": impuestos["impuesto_nombre"],
        "impuesto_tipo_pct": impuestos["impuesto_tipo_pct"],
        "ajd": impuestos["ajd"],
        "ajd_tipo_pct": impuestos["ajd_tipo_pct"],
        "notaria": notaria,
        "registro": registro,
        "tasacion": tasacion,
        "com_apertura": hipoteca_data["com_apertura"],
        "seguros": hipoteca_data["seguros"],
        "bonificacion_aplicada": impuestos["bonificacion_aplicada"],
        "ahorro_vs_general": impuestos["ahorro_vs_general"],
    }

    return {
        "impuestos": gastos_desglose,
        "gastos": {
            "total_gastos": hipoteca_data["total_gastos"],
            "gastos_fijos": hipoteca_data["gastos_fijos"],
        },
        "hipoteca": {
            "importe": hipoteca_data["hipoteca"],
            "cuota_mensual": hipoteca_data["cuota_mensual"],
            "plazo": hipoteca_data["plazo"],
            "int_anual": int_anual,
            "com_apertura": hipoteca_data["com_apertura"],
            "com_apertura_pct": com_apertura_pct,
            "seguros": hipoteca_data["seguros"],
            "seguros_pct": seguros_pct,
            "pct_financiado": hipoteca_data["pct_financiado"],
        },
        "resumen": {
            "precio": precio,
            "total_gastos": hipoteca_data["total_gastos"],
            "total_necesario": hipoteca_data["total_necesario"],
            "aportacion": aportacion,
            "hipoteca": hipoteca_data["hipoteca"],
            "cuota_mensual": hipoteca_data["cuota_mensual"],
        },
        "tabla_amortizacion": hipoteca_data["tabla_amortizacion"],
        "alertas": alertas,
    }
