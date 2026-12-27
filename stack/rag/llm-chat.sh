#!/bin/sh
# Entrypoint for the `llm-chat` service of compose.rag.yml.
set -u
MODELS=/app/data/models
FILE="${LLM_CHAT_MODEL_FILE}"
ALIAS="${LLM_CHAT_MODEL_NAME}"
POINTER="${MODELS}/active-chat-model"
if [ -f "${POINTER}" ]; then
  a=$(head -n 1 "${POINTER}" | tr -d '\r')
  f=$(sed -n '2p' "${POINTER}" | tr -d '\r')
  if [ -n "${a}" ]; then ALIAS="${a}"; fi
  if [ -n "${f}" ]; then FILE="${f}"; fi
fi
while [ ! -f "${MODELS}/${FILE}" ]; do
  echo "[llm-chat] waiting for ${MODELS}/${FILE} — spectra-api is installing it (~4.7 GB on first boot)"
  sleep 10
done
SERVER=""
for c in /app/llama-server /llama-server /usr/local/bin/llama-server; do
  if [ -x "${c}" ]; then SERVER="${c}"; break; fi
done
if [ -z "${SERVER}" ]; then echo "[llm-chat] no llama-server binary in this image"; exit 1; fi
CTX_ARG=""
if [ -n "${LLM_CONTEXT}" ]; then CTX_ARG="-c ${LLM_CONTEXT}"; fi
KV_ARG=""
if [ -n "${LLM_KV_PER_SLOT:-}" ]; then KV_ARG="--kv-unified --kv-unified-per-slot ${LLM_KV_PER_SLOT}"; fi
echo "[llm-chat] serving ${FILE} as ${ALIAS}"
exec "${SERVER}" --host 0.0.0.0 --port 8081 --model "${MODELS}/${FILE}" \
  --alias "${ALIAS}" ${CTX_ARG} --parallel "${LLM_PARALLEL}" ${KV_ARG} ${LLM_CHAT_EXTRA_ARGS}
