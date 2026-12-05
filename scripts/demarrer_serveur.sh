#!/bin/sh
# Démarre Ollama dans le conteneur, télécharge le modèle au premier démarrage
# (volume /root/.ollama), puis lance la démo web (D29).
set -e
MODELE="${MODELE:-qwen3.5:4b}"
ollama serve > /tmp/ollama.log 2>&1 &
for i in $(seq 1 60); do
  curl -sf http://localhost:11434/api/version > /dev/null && break
  sleep 1
done
if ! ollama list | grep -q "^${MODELE} "; then
  echo "Premier démarrage : téléchargement de ${MODELE} (environ 3,4 Go)…"
  ollama pull "${MODELE}"
fi
exec rag serve --config configs/serveur.yaml --hote 0.0.0.0 --port "${PORT:-8000}"
