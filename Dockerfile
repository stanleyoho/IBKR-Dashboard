FROM node:22-bookworm-slim

WORKDIR /app

COPY package*.json ./
RUN npm install

ARG VITE_API_BASE_URL=http://localhost:3001
ENV VITE_API_BASE_URL=${VITE_API_BASE_URL}

COPY . .
RUN npm run build

EXPOSE 3000 3001

CMD ["sh", "-c", "node --input-type=module -e \"import { buildApp } from './dist/server/app.js'; import { loadConfig } from './dist/server/config.js'; const config = loadConfig(process.env); const app = await buildApp(config); await app.listen({ host: '0.0.0.0', port: config.port });\" & api_pid=$!; npx vite preview dist/client --host 0.0.0.0 --port 3000 --strictPort & ui_pid=$!; while kill -0 \"$api_pid\" 2>/dev/null && kill -0 \"$ui_pid\" 2>/dev/null; do sleep 1; done; status=1; if ! kill -0 \"$api_pid\" 2>/dev/null; then wait \"$api_pid\"; api_status=$?; if [ \"$api_status\" -ne 0 ]; then status=\"$api_status\"; fi; fi; if ! kill -0 \"$ui_pid\" 2>/dev/null; then wait \"$ui_pid\"; ui_status=$?; if [ \"$ui_status\" -ne 0 ]; then status=\"$ui_status\"; fi; fi; kill \"$api_pid\" \"$ui_pid\" 2>/dev/null || true; wait \"$api_pid\" \"$ui_pid\" 2>/dev/null || true; exit \"$status\""]
