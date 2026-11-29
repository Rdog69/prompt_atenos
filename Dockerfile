# Judge-facing web app + signpost watcher, stdlib only. Deployed on Maritime as a public web agent.
FROM python:3.12-slim
WORKDIR /app
COPY rehearsal/ rehearsal/
COPY vireon_data/ vireon_data/
COPY media/ media/
COPY showcase/site/ showcase/site/
ENV PYTHONUNBUFFERED=1 PYTHONIOENCODING=utf-8
EXPOSE 8080
CMD ["python", "rehearsal/web.py"]
