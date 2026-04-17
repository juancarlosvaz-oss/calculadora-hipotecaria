"""
Calculadora Hipotecaria España – API FastAPI
"""

import sqlite3
import json
import os
from datetime import datetime
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, Field

from core.calculos import calcular_estudio
from core.fiscal_data import get_ccaa_list

# ---------------------------------------------------------------------------
# Inicialización
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).parent

# En Vercel solo /tmp es escribible; en local usamos db/ dentro del proyecto
import os
_IS_VERCEL = os.environ.get("VERCEL") == "1"
DB_PATH = Path("/tmp/historial.db") if _IS_VERCEL else BASE_DIR / "db" / "historial.db"
ESTUDIOS_DIR = BASE_DIR / "estudios"

app = FastAPI(title="Calculadora Hipotecaria España", version="1.0.0")


# ---------------------------------------------------------------------------
# Base de datos SQLite
# ---------------------------------------------------------------------------

def init_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS calculos (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha     TEXT NOT NULL,
            params    TEXT NOT NULL,
            resultado TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def guardar_calculo(params: dict, resultado: dict):
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "INSERT INTO calculos (fecha, params, resultado) VALUES (?, ?, ?)",
        (
            datetime.now().isoformat(timespec="seconds"),
            json.dumps(params, ensure_ascii=False),
            json.dumps(resultado, ensure_ascii=False),
        ),
    )
    conn.commit()
    conn.close()


def listar_historial(limit: int = 20):
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute(
        "SELECT id, fecha, params FROM calculos ORDER BY id DESC LIMIT ?", (limit,)
    ).fetchall()
    conn.close()
    resultado = []
    for row in rows:
        p = json.loads(row[2])
        resultado.append({
            "id": row[0],
            "fecha": row[1],
            "ccaa": p.get("ccaa", ""),
            "precio": p.get("precio", 0),
            "tipo_vivienda": p.get("tipo_vivienda", ""),
        })
    return resultado


def recuperar_calculo(id_: int):
    conn = sqlite3.connect(DB_PATH)
    row = conn.execute(
        "SELECT params, resultado FROM calculos WHERE id = ?", (id_,)
    ).fetchone()
    conn.close()
    if not row:
        return None
    return {"params": json.loads(row[0]), "resultado": json.loads(row[1])}


# ---------------------------------------------------------------------------
# Modelos Pydantic
# ---------------------------------------------------------------------------

class EstudioParams(BaseModel):
    ccaa: str
    tipo_vivienda: str        # "segunda_mano" | "obra_nueva"
    destino: str              # "primera_vh" | "segunda_residencia" | "vpo"
    precio: float = Field(gt=0)
    edad: int = Field(ge=18, le=80)
    aportacion: float = Field(ge=0)
    residente: bool = True
    notaria: float = 900
    registro: float = 500
    tasacion: float = 400
    int_anual: float = 0.043
    com_apertura_pct: float = 0.01
    seguros_pct: float = 0.03
    discapacidad: bool = False
    familia_numerosa: bool = False
    municipio_rural: bool = False


# ---------------------------------------------------------------------------
# Rutas API
# ---------------------------------------------------------------------------

@app.get("/api/ccaa")
def get_ccaa():
    return get_ccaa_list()


@app.post("/api/calcular")
def calcular(params: EstudioParams):
    try:
        p = params.model_dump()
        resultado = calcular_estudio(p)
        guardar_calculo(p, resultado)
        return resultado
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error interno: {e}")


@app.get("/api/historial")
def historial(limit: int = 20):
    return listar_historial(limit)


@app.get("/api/historial/{id_}")
def detalle_historial(id_: int):
    data = recuperar_calculo(id_)
    if not data:
        raise HTTPException(status_code=404, detail="Cálculo no encontrado")
    return data


@app.post("/api/pdf")
async def generar_pdf(params: EstudioParams):
    """Genera el PDF del estudio en español y lo devuelve como descarga."""
    try:
        from core.pdf_generator import generar_estudio_pdf
        from fastapi.responses import Response
        p = params.model_dump()
        resultado = calcular_estudio(p)
        pdf_bytes = generar_estudio_pdf(p, resultado)
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": 'attachment; filename="estudio_hipotecario.pdf"'
            },
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generando PDF: {e}")


@app.post("/api/pdf/en")
async def generar_pdf_en(params: EstudioParams):
    """Genera el PDF del estudio en inglés (no residentes) y lo devuelve como descarga."""
    try:
        from core.pdf_generator_en import generar_estudio_pdf_en
        from fastapi.responses import Response
        p = params.model_dump()
        resultado = calcular_estudio(p)
        pdf_bytes = generar_estudio_pdf_en(p, resultado)
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": 'attachment; filename="mortgage_study_non_resident.pdf"'
            },
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating English PDF: {e}")


# ---------------------------------------------------------------------------
# Archivos estáticos y raíz
# ---------------------------------------------------------------------------
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")


@app.get("/")
def root():
    return FileResponse(str(BASE_DIR / "static" / "index.html"))


# ---------------------------------------------------------------------------
# Arranque
# ---------------------------------------------------------------------------
init_db()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
