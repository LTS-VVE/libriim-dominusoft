#!/usr/bin/env bash
# Run daily as root. Keeps 14 days of database and cover backups.
set -e
umask 077
DEST=/var/backups/libriim
DAY=$(date +%F)
mkdir -p "$DEST"
sqlite3 /srv/libriim/db.sqlite3 ".backup '$DEST/db-$DAY.sqlite3'"
tar czf "$DEST/media-$DAY.tar.gz" -C /srv/libriim media
find "$DEST" -type f -mtime +14 -delete
