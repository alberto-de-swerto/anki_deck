FROM node:22-alpine AS web
WORKDIR /build/frontend
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ .
COPY docs/preview/at-first-light.apkg /build/docs/preview/at-first-light.apkg
RUN npm run build

FROM python:3.11-slim
WORKDIR /app
ARG INSTALL_AI=0
COPY api/requirements*.txt api/
RUN if [ "$INSTALL_AI" = "1" ]; then pip install --no-cache-dir -r api/requirements-ai.txt; else pip install --no-cache-dir -r api/requirements.txt; fi
COPY api/ api/
COPY --from=web /build/frontend/dist frontend/dist
USER 65534:65534
EXPOSE 8000
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
