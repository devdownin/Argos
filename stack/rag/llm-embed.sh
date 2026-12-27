#!/bin/sh
# Entrypoint for the `llm-embed` service of compose.rag.yml.
set -u
MODEL="/app/data/models/${LLM_EMBED_MODEL_FILE}"
while [ ! -f "${MODEL}" ]; do
  echo "[llm-embed] waiting for ${MODEL} — spectra-models is fetching it (~81 MB)"
  sleep 5
done
SERVER=""
for c in /app/llama-server /llama-server /usr/local/bin/llama-server; do
  if [ -x "${c}" ]; then SERVER="${c}"; break; fi
done
if [ -z "${SERVER}" ]; then echo "[llm-embed] no llama-server binary in this image"; exit 1; fi
echo "[llm-embed] serving ${MODEL}"
exec "${SERVER}" --host 0.0.0.0 --port 8082 --model "${MODEL}" --embedding \
  -c 8192 -b 2048 -ub 2048 --parallel "${LLM_EMBED_PARALLEL}" ${LLM_EMBED_EXTRA_ARGS}
