# Démo en ligne de l'assistant (D29) : une seule image avec Ollama, le modèle, l'index
# et la page web. Ollama tourne dans le même conteneur, sur localhost : le mode local
# (ENF11) reste vérifié. Image construite par GitHub Actions (.github/workflows/image.yml).
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
RUN apt-get update \
 && apt-get install -y --no-install-recommends git curl ca-certificates zstd \
 && rm -rf /var/lib/apt/lists/* \
 && curl -fsSL https://ollama.com/install.sh | sh

WORKDIR /app
# torch en version processeur d'abord (sinon pip tire CUDA, plusieurs Go), puis les
# versions exactes du projet (ENF07).
COPY requirements.txt ./
RUN pip install "torch==2.15.0" --index-url https://download.pytorch.org/whl/cpu \
 && pip install -r requirements.txt

COPY pyproject.toml README.md LICENSE ./
COPY src ./src
COPY configs ./configs
COPY prompts ./prompts
COPY scripts ./scripts
COPY data/README.md ./data/README.md
RUN pip install --no-deps .

# Corpus, passages, index et modèles d'embeddings : préparés à la construction.
RUN python scripts/download_corpus.py \
 && rag ingest data/corpus/kubernetes --config configs/serveur.yaml

# Le LLM (environ 3,4 Go) n'est PAS dans l'image : il est téléchargé au premier
# démarrage dans le volume /root/.ollama, puis réutilisé. L'image reste assez petite
# pour être construite par GitHub Actions. Son empreinte est vérifiée à chaque réponse
# (generation.empreinte_attendue) : un modèle différent est refusé, pas utilisé.

# Plus aucun accès à Hugging Face à l'exécution : tout est en cache.
ENV HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=900s \
  CMD curl -sf http://localhost:8000/api/sante || exit 1
CMD ["sh", "scripts/demarrer_serveur.sh"]
