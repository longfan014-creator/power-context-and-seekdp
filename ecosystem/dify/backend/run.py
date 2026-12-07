"""Load the project's local .env without shell evaluation, then start the bridge."""
import os
from pathlib import Path

for line in (Path(__file__).resolve().parents[1]/'.env').read_text(encoding='utf-8').splitlines():
    line = line.strip()
    if line and not line.startswith('#'):
        key, value = line.split('=', 1)
        os.environ.setdefault(key.strip(), value.strip())

from app import serve

serve()
