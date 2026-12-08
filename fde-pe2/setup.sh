#!/usr/bin/env bash
# Crea el entorno, instala las dependencias y prepara el .env.
set -euo pipefail
cd "$(dirname "$0")"

if ! python3 -c 'import sys; sys.exit(sys.version_info < (3, 11))'; then
  echo "Se necesita Python 3.11 o superior." >&2
  exit 1
fi

python3 -m venv .venv
.venv/bin/pip install --quiet -r requirements.txt
[ -e .env ] || cp .env.example .env

echo "Listo. Completá OPENAI_API_KEY en .env y corré:"
echo "  .venv/bin/python src/motor.py"
