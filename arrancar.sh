#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────
#  Arrancar la Calculadora Hipotecaria España 2025
# ─────────────────────────────────────────────────────────
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

VENV_DIR="$SCRIPT_DIR/.venv"

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  🏠  Calculadora Hipotecaria España 2025"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# 1. Crear entorno virtual si no existe
if [ ! -d "$VENV_DIR" ]; then
  echo "➤  Creando entorno virtual..."
  python3 -m venv "$VENV_DIR"
fi

# 2. Activar entorno
source "$VENV_DIR/bin/activate"

# 3. Instalar dependencias
echo "➤  Instalando dependencias..."
pip install -q --upgrade pip
pip install -q -r requirements.txt

# 4. Arrancar servidor
echo "➤  Iniciando servidor en http://localhost:8000"
echo "   Pulsa Ctrl+C para detener."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
open "http://localhost:8000" 2>/dev/null || true
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
