#!/usr/bin/env bash
# Installs and starts OmniCrops on your own computer.   Use:  bash start.sh
set -e
cd "$(dirname "$0")"
PY=$(command -v python3 || true)
[ -n "$PY" ] || { echo "Python 3 is missing. Install it with: sudo apt install python3 python3-venv"; exit 1; }
"$PY" -c 'import sys; sys.exit(sys.version_info < (3, 10))' || { echo "Python 3.10 or newer is needed. You have $("$PY" -V)."; exit 1; }
if [ ! -x .venv/bin/python ]; then
  echo "1/4 Making the Python environment ..."
  "$PY" -m venv .venv || { echo "Run this first and try again: sudo apt install python3-venv"; rm -rf .venv; exit 1; }
fi
echo "2/4 Installing the packages (only slow the first time) ..."
.venv/bin/python -m pip install -q --upgrade pip
.venv/bin/python -m pip install -q -r requirements.txt
if [ ! -s .env ]; then
  KEY=$(.venv/bin/python -c 'import secrets; print(secrets.token_urlsafe(50))')
  if [ -f .env.example ]; then sed "s|^SECRET_KEY=.*|SECRET_KEY=$KEY|" .env.example > .env
  else printf 'SECRET_KEY=%s\nDEBUG=1\nALLOWED_HOSTS=localhost,127.0.0.1\n' "$KEY" > .env; fi
fi
echo "3/4 Preparing the database ..."
.venv/bin/python manage.py migrate -v 0
echo "4/4 Checking the model ..."
if [ ! -f model/omninet_lg.onnx ] || [ ! -f model/model_info.json ]; then .venv/bin/python manage.py get_model || true; fi
.venv/bin/python manage.py check_model || echo ">> The site starts, but it cannot check leaves until the model files are in the folder 'model'. See README.md, step 2."
echo
echo "Open http://127.0.0.1:${PORT:-8000} in your browser. Stop the site with Ctrl + C."
exec .venv/bin/python manage.py runserver "127.0.0.1:${PORT:-8000}"
