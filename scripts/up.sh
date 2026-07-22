#!/bin/sh
set -eu

if [ ! -f .env ]; then
  echo "Create .env from .env.example and set BOT_TOKEN and ADMIN_IDS." >&2
  exit 1
fi

if ! docker image inspect telegram-funnel:local >/dev/null 2>&1; then
  echo "Local image is absent; building it once..."
  docker compose build
fi

docker compose up -d db redis web worker scheduler
started_at=$(date -u +%Y-%m-%dT%H:%M:%SZ)
docker compose up -d --force-recreate tunnel
attempt=0
tunnel_url=""
while [ "$attempt" -lt 30 ]; do
  tunnel_url=$(docker compose logs --since "$started_at" tunnel 2>&1 | grep -Eo 'https://[-a-z0-9]+\.trycloudflare\.com' | tail -n 1 || true)
  if [ -n "$tunnel_url" ]; then
    break
  fi
  attempt=$((attempt + 1))
  sleep 2
done

if [ -z "$tunnel_url" ]; then
  echo "Cloudflare Quick Tunnel did not return a URL; inspect with 'make logs'." >&2
  exit 1
fi

temp_env_file=$(mktemp .env.tmp.XXXXXX)
awk -v url="$tunnel_url" '
  /^WEBAPP_URL=/ { print "WEBAPP_URL=" url; updated = 1; next }
  { print }
  END { if (!updated) print "WEBAPP_URL=" url }
' .env > "$temp_env_file"
mv "$temp_env_file" .env
docker compose up -d --no-deps --force-recreate bot
echo "Mini App URL: $tunnel_url"
