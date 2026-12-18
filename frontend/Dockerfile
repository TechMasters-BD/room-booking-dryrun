# Room Booker web image (U5): build the frontend, then serve it with unprivileged nginx on 8080.
# Used only by docker compose on the mob laptop and by CI; local development stays `make frontend`.

# Stage 1: build with the exact lockfile.
FROM node:24-slim AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npx vite build

# Stage 2: static files and the /api proxy; runs as user nginx and listens on 8080 (D4).
FROM nginxinc/nginx-unprivileged:1.29-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 8080
