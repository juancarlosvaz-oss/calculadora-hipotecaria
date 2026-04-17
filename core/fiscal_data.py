"""
Datos fiscales por Comunidad Autónoma para 2025-2026.
"""

FISCAL_DATA = {
    "andalucia": {
        "nombre": "Andalucía",
        "itp_general": 0.07,
        "itp_reducido_joven": 0.035,       # <35 años, 1ª VH, precio ≤150.000€
        "itp_limite_joven": 150000,
        "itp_edad_joven": 35,
        "itp_reducido_vpo": 0.035,
        "itp_familia_numerosa": 0.035,     # precio ≤250.000€
        "itp_discapacidad": 0.035,         # discap ≥33%, precio ≤250.000€
        "ajd_general": 0.012,
        "ajd_reducido": 0.003,             # jóvenes VH ≤150k
        "escala_progresiva": False,
    },
    "aragon": {
        "nombre": "Aragón",
        "itp_general": None,               # escala
        "itp_escala": [(400000, 0.08), (750000, 0.09), (float('inf'), 0.10)],
        "itp_reducido_joven": None,        # bonif 12.5% sobre tipo resultante
        "itp_bonif_joven_pct": 0.125,
        "itp_limite_joven": 300000,
        "itp_edad_joven": 35,
        "itp_familia_numerosa": 0.05,
        "itp_discapacidad": 0.05,
        "ajd_general": 0.015,
        "escala_progresiva": True,
    },
    "asturias": {
        "nombre": "Asturias",
        "itp_general": None,               # escala
        "itp_escala": [(300000, 0.08), (500000, 0.09), (float('inf'), 0.10)],
        "itp_reducido_joven": 0.03,        # <36 años
        "itp_edad_joven": 36,
        "itp_familia_numerosa": 0.03,
        "itp_discapacidad": 0.03,
        "ajd_general": 0.012,
        "escala_progresiva": True,
    },
    "baleares": {
        "nombre": "Islas Baleares",
        "itp_general": None,               # escala
        "itp_escala": [(400000, 0.08), (600000, 0.09), (1000000, 0.10),
                       (2000000, 0.12), (float('inf'), 0.13)],
        "itp_reducido_joven": 0.02,        # <36 años, límite por isla
        "itp_edad_joven": 36,
        "itp_limite_joven_mallorca": 307000,
        "itp_limite_joven_ibiza": 378000,
        "itp_limite_joven_menorca": 270000,
        "itp_discapacidad_exencion": True, # 100% exención discap ≥33%
        "ajd_general": 0.015,
        "escala_progresiva": True,
    },
    "canarias": {
        "nombre": "Canarias",
        "itp_general": 0.065,
        "itp_reducido_1vh": 0.05,          # 1ª VH precio ≤150.000€
        "itp_reducido_joven": 0.01,        # <40 años, 1ª VH, precio ≤200.000€ (Ley 9/2025)
        "itp_limite_joven": 200000,
        "itp_edad_joven": 40,
        "ajd_general": 0.01,
        "igic_general": 0.03,
        "igic_vpo": 0.00,
        "igic_vh_reducido": 0.05,          # 1ª VH precio ≤150.000€
        "igic_bonif_colectivos": 0.20,     # 20% bonificación jóvenes/fam.num/discap/violencia
        "escala_progresiva": False,
    },
    "cantabria": {
        "nombre": "Cantabria",
        "itp_general": 0.09,
        "itp_reducido_joven": 0.04,        # <36 años, precio ≤300.000€
        "itp_edad_joven": 36,
        "itp_limite_joven": 300000,
        "itp_familia_numerosa": 0.04,
        "itp_discapacidad": 0.04,
        "ajd_general": 0.015,
        "escala_progresiva": False,
    },
    "castilla_la_mancha": {
        "nombre": "Castilla-La Mancha",
        "itp_general": 0.09,
        "itp_reducido_joven": 0.05,        # <36 años, precio ≤180.000€
        "itp_edad_joven": 36,
        "itp_limite_joven": 180000,
        "itp_familia_numerosa": 0.05,
        "itp_discapacidad": 0.05,          # discap ≥65%
        "ajd_general": 0.0125,
        "escala_progresiva": False,
    },
    "castilla_leon": {
        "nombre": "Castilla y León",
        "itp_general": 0.08,
        "itp_reducido_joven": 0.04,        # <36 años, 1ª VH
        "itp_edad_joven": 36,
        "itp_discapacidad": 0.04,
        "ajd_general": 0.015,
        "escala_progresiva": False,
    },
    "cataluna": {
        "nombre": "Cataluña",
        "itp_general": None,               # escala desde jun 2025
        "itp_escala": [(600000, 0.10), (900000, 0.12), (float('inf'), 0.13)],
        "itp_reducido_joven": 0.05,        # <35 años, 1ª VH
        "itp_edad_joven": 35,
        "itp_familia_numerosa": 0.05,
        "itp_discapacidad": 0.05,          # discap ≥65%
        "ajd_general": 0.015,
        "escala_progresiva": True,
    },
    "comunidad_valenciana": {
        "nombre": "Comunitat Valenciana",
        "itp_general": 0.10,               # 9% desde jun 2026
        "itp_reducido_joven": 0.06,        # <35 años, 1ª VH
        "itp_edad_joven": 35,
        "itp_familia_numerosa": 0.04,
        "itp_discapacidad": 0.04,
        "ajd_general": 0.02,               # 1,4% desde jun 2026
        "ajd_reducido": 0.001,             # jóvenes/fam.num/discap
        "escala_progresiva": False,
    },
    "extremadura": {
        "nombre": "Extremadura",
        "itp_general": None,               # escala
        "itp_escala": [(360000, 0.08), (600000, 0.10), (float('inf'), 0.11)],
        "ajd_general": 0.015,
        "escala_progresiva": True,
    },
    "galicia": {
        "nombre": "Galicia",
        "itp_general": 0.09,
        "ajd_general": 0.015,
        "escala_progresiva": False,
    },
    "la_rioja": {
        "nombre": "La Rioja",
        "itp_general": 0.07,
        "itp_reducido_joven": 0.05,        # <36 años, renta ≤18.030€/año
        "itp_edad_joven": 36,
        "itp_discapacidad": 0.03,          # discap ≥65%
        "itp_reducido_joven_rural": 0.04,  # <40 años, 1ª VH (Ley 1/2025)
        "itp_edad_joven_2": 40,
        "ajd_general": 0.015,
        "escala_progresiva": False,
    },
    "madrid": {
        "nombre": "Comunidad de Madrid",
        "itp_general": 0.06,
        "itp_reducido_joven_rural": 0.00,  # <35 años, municipios <2500 hab, precio ≤250.000€
        "itp_edad_joven": 35,
        "itp_limite_joven_rural": 250000,
        "itp_familia_numerosa": 0.04,
        "ajd_general": 0.0075,
        "ajd_exencion_familia_numerosa": True,
        "escala_progresiva": False,
    },
    "murcia": {
        "nombre": "Región de Murcia",
        "itp_general": 0.08,
        "itp_reducido_joven": 0.03,        # <36 años, 1ª VH
        "itp_edad_joven": 36,
        "itp_familia_numerosa": 0.03,
        "itp_discapacidad": 0.03,
        "ajd_general": 0.015,
        "escala_progresiva": False,
    },
    "navarra": {
        "nombre": "Navarra",
        "itp_general": 0.06,
        "itp_familia_numerosa": 0.05,
        "ajd_general": 0.005,
        "escala_progresiva": False,
    },
    "pais_vasco": {
        "nombre": "País Vasco",
        "itp_general": 0.04,
        "ajd_general": 0.00,               # exento
        "escala_progresiva": False,
    },
    "ceuta": {
        "nombre": "Ceuta",
        "itp_general": 0.06,
        "ajd_general": 0.0075,
        "escala_progresiva": False,
    },
    "melilla": {
        "nombre": "Melilla",
        "itp_general": 0.06,
        "ajd_general": 0.0075,
        "escala_progresiva": False,
    },
}


def get_ccaa_list():
    """Retorna lista de CCAA con id y nombre."""
    return [{"id": k, "nombre": v["nombre"]} for k, v in FISCAL_DATA.items()]
