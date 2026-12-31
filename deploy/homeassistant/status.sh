#!/bin/sh
set -eu
cd "$(dirname "$0")"
echo "Home Assistant-container:"
docker compose ps
if command -v curl >/dev/null 2>&1; then
    code=$(curl -sS -o /dev/null -w '%{http_code}' --max-time 4 http://127.0.0.1:8123/ || true)
    case "$code" in
        2??|3??|401|403) echo "Webtjenesten svarer (HTTP $code); sjekk integrasjonene i Home Assistant." ;;
        *) echo "Webtjenesten svarer ikke normalt ennå (HTTP ${code:-ukjent}). Se docker compose logs." ;;
    esac
else
    echo "curl er ikke installert; kontroller http://127.0.0.1:8123 i nettleseren."
fi
