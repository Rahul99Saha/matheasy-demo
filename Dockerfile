# MathEasy's hosted demo, for Render (render.yaml) or any container host.
# Built from the folder deploy/build_space.sh assembles, not from the repo root.
# The page listens on $PORT (Render sets it), else 7860.
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 HF_HOME=/app/.hf

# A non-root user (uid 1000, which Hugging Face Spaces also expect).
RUN useradd -m -u 1000 user
WORKDIR /app

COPY requirements.txt ./
RUN pip install -r requirements.txt

COPY . .
# The textbook search's embedding model, fetched while building so the page needn't fetch it on start.
RUN python -c "from model2vec import StaticModel; StaticModel.from_pretrained('minishlab/potion-base-8M')" \
 && chown -R user:user /app

USER user
EXPOSE 7860
CMD ["sh", "deploy/start.sh"]
