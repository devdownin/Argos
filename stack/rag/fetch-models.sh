#!/bin/sh
# Entrypoint for the `spectra-models` service of compose.rag.yml.
set -u
fetch() {
  url="$1"; dest="$2"; want="$3"; label="$4"
  if [ -z "${url}" ]; then
    echo "[models] no URL given for the ${label} — skipped"
    return 0
  fi
  if [ -s "${dest}" ]; then
    echo "[models] ${label} already present: ${dest}"
    return 0
  fi
  echo "[models] downloading the ${label} from ${url}"
  rm -f "${dest}.part"
  if ! wget --tries=5 --timeout=30 -O "${dest}.part" "${url}"; then
    rm -f "${dest}.part"
    echo "[models] the ${label} download FAILED — nothing was written"
    return 1
  fi
  got=""
  if command -v sha256sum >/dev/null 2>&1; then
    got=$(sha256sum "${dest}.part" | cut -d" " -f1)
  elif [ -n "${want}" ]; then
    rm -f "${dest}.part"
    echo "[models] ${label} carries a pinned digest but this image has no sha256sum"
    return 1
  fi
  if [ -n "${want}" ] && [ "${got}" != "${want}" ]; then
    rm -f "${dest}.part"
    echo "[models] ${label} FAILED its checksum (expected ${want}, got ${got})"
    return 1
  fi
  mv "${dest}.part" "${dest}"
  echo "[models] ${label} ready: ${dest}"
}
rc=0
fetch "${SPECTRA_EMBED_MODEL_URL}" "/app/data/models/${LLM_EMBED_MODEL_FILE}" \
  "${SPECTRA_EMBED_MODEL_SHA256}" "embedding model" || rc=1
fetch "${SPECTRA_CHAT_MODEL_URL}" "/app/data/models/${LLM_CHAT_MODEL_FILE}" \
  "${SPECTRA_CHAT_MODEL_SHA256}" "chat model" || rc=1
exit ${rc}
