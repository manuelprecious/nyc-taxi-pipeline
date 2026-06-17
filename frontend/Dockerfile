# Stage 1: Build the React application
FROM node:18-slim AS builder

# Declare both build arguments to prevent any naming discrepancies
ARG VITE_MAPBOX_TOKEN
ARG VITE_MAPBOX_ACCESS_TOKEN

WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .

# Append both variants into the .env file so Vite discovers the token 
# regardless of which variable name your React components query.
RUN echo "VITE_MAPBOX_TOKEN=${VITE_MAPBOX_TOKEN}" > .env && \
    echo "VITE_MAPBOX_ACCESS_TOKEN=${VITE_MAPBOX_ACCESS_TOKEN}" >> .env

# Vite securely bakes these string literals directly into the static assets here
RUN npm run build

# Stage 2: Serve the static assets using Nginx
FROM nginx:alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=builder /app/dist /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]