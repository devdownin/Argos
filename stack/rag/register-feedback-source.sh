#!/bin/sh
# Registers (idempotently) the Argos Supervisor operational feedback folder (/rag-feedback) as a
# synchronized LOCAL_FOLDER source in Argos RAG (collection: argos_architecture by default).
#
# Indexes CLOSED incident post-mortems (docType=POSTMORTEM) and human-APPROVED runbooks
# (docType=RUNBOOK) exported when KEX_ARGOS_RAG_FEEDBACK_ENABLED=true.
#
# Usage:
#   SPECTRA_API_KEY=... ./stack/rag/register-feedback-source.sh [--sync]
set -eu

API_URL="${SPECTRA_API_URL:-http://127.0.0.1:${SPECTRA_API_PORT:-8089}}"
COLLECTION="${SPECTRA_FEEDBACK_COLLECTION:-${SPECTRA_ARGOS_COLLECTION:-argos_architecture}}"
ROOT_PATH="${SPECTRA_FEEDBACK_ROOT:-/rag-feedback}"
SOURCE_NAME="${SPECTRA_FEEDBACK_SOURCE_NAME:-Argos Supervisor — Post-mortems & Runbooks}"
INTERVAL="${SPECTRA_FEEDBACK_INTERVAL_MINUTES:-5}"
TRIGGER_SYNC="false"

for arg in "$@"; do
  if [ "$arg" = "--sync" ]; then
    TRIGGER_SYNC="true"
  fi
done

if [ -z "${SPECTRA_API_KEY:-}" ]; then
  echo "error: SPECTRA_API_KEY must be set in the environment" >&2
  exit 1
fi

EXISTING=$(curl -fsS -H "X-API-Key: ${SPECTRA_API_KEY}" "${API_URL}/api/sources")
if printf '%s' "$EXISTING" | grep -q "\"rootPath\":\"${ROOT_PATH}\""; then
  echo "[argos-rag] synchronized feedback source for root '${ROOT_PATH}' already exists"
  # One source per line: ROOT_PATH contains '/', so it is matched by grep -F, never inside a sed pattern.
  SOURCE_ID=$(printf '%s' "$EXISTING" | awk '{gsub(/\{"id":"/, "\n&")} 1' \
    | grep -F "\"rootPath\":\"${ROOT_PATH}\"" | sed -n 's/^{"id":"\([^"]*\)".*/\1/p' | head -n 1)
else
  PAYLOAD=$(cat <<JSON
{
  "name": "${SOURCE_NAME}",
  "type": "LOCAL_FOLDER",
  "collection": "${COLLECTION}",
  "enabled": true,
  "intervalMinutes": ${INTERVAL},
  "config": {
    "rootPath": "${ROOT_PATH}",
    "extensions": ["md"],
    "excludePatterns": ["**/.*"],
    "maxDocuments": 2000,
    "maxDepth": 4,
    "maxFileSizeMb": 10
  }
}
JSON
)
  CREATED=$(curl -fsS -X POST \
    -H "Content-Type: application/json" \
    -H "X-API-Key: ${SPECTRA_API_KEY}" \
    -d "${PAYLOAD}" \
    "${API_URL}/api/sources")
  SOURCE_ID=$(printf '%s' "$CREATED" | sed -n 's/.*"id":"\([^"]*\)".*/\1/p' | head -n 1)
  echo "[argos-rag] created feedback source '${SOURCE_NAME}' (id=${SOURCE_ID}, collection=${COLLECTION}, root=${ROOT_PATH})"
fi

if [ "$TRIGGER_SYNC" = "true" ] && [ -n "${SOURCE_ID:-}" ]; then
  curl -fsS -X POST -H "X-API-Key: ${SPECTRA_API_KEY}" "${API_URL}/api/sources/${SOURCE_ID}/sync" >/dev/null
  echo "[argos-rag] synchronization triggered for feedback source id=${SOURCE_ID}"
fi
