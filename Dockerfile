# Stage 1: Build React
FROM node:18-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
# Jalankan build Vite/React
RUN npm run build

# Stage 2: Serve dengan Nginx (Server Web Cepat)
FROM nginx:alpine
# Hapus default nginx html
RUN rm -rf /usr/share/nginx/html/*
# Copy hasil build dari stage 1
COPY --from=builder /app/dist /usr/share/nginx/html
# Ganti port nginx dari 80 ke 8080 agar cocok dengan Google Cloud Run
RUN sed -i 's/listen  *80;/listen 8080;/g' /etc/nginx/conf.d/default.conf
EXPOSE 8080
CMD ["nginx", "-g", "daemon off;"]