# Stage 1: bundle the playground frontend (CodeMirror, fonts) with esbuild.
FROM node:24-slim AS web
WORKDIR /src
COPY web/package.json web/package-lock.json web/
RUN cd web && npm ci
COPY web/ web/
RUN cd web && npm run build

# Stage 2: install vellum with the built bundle and serve the playground.
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY . .
COPY --from=web /src/vellum/adapters/web/static/dist/ vellum/adapters/web/static/dist/
RUN pip install --no-cache-dir . && rm -rf build
EXPOSE 5050
CMD ["vellum", "serve", "--host", "0.0.0.0", "--port", "5050"]
