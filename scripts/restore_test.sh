#!/bin/sh
# Vérifie qu'une sauvegarde est réellement restaurable, sans toucher à la base principale
set -eu
docker compose exec -T db sh -eu -c '
  dropdb -U "$POSTGRES_USER" --if-exists restore_check
  pg_dump -U "$POSTGRES_USER" -Fc "$POSTGRES_DB" -f /tmp/check.dump
  createdb -U "$POSTGRES_USER" restore_check
  pg_restore -U "$POSTGRES_USER" -d restore_check --exit-on-error /tmp/check.dump
  count() { psql -U "$POSTGRES_USER" -d "$1" -tAc "SELECT count(*) FROM ambulances"; }
  a=$(count "$POSTGRES_DB"); b=$(count restore_check)
  dropdb -U "$POSTGRES_USER" restore_check; rm /tmp/check.dump
  echo "source=$a restauration=$b"
  [ "$a" = "$b" ]
'
