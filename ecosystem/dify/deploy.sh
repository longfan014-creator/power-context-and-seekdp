#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
command -v docker >/dev/null
docker compose version
if [[ ! -f .env ]]; then
  python3 - <<'PY'
import secrets
from pathlib import Path
p=Path('.env')
p.write_text('POWERCONTEXT_TOKEN='+secrets.token_urlsafe(32)+'\nBRIDGE_TOKEN='+secrets.token_urlsafe(32)+'\n')
p.chmod(0o600)
PY
fi
docker compose config --quiet
docker compose up --build -d
docker compose ps
printf '%s\n' 'Services launched. Verify http://127.0.0.1:18003/health and import the DSL; model testing is still required.'
