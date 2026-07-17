# Stage 1: Build React Application
FROM node:18-alpine AS build

WORKDIR /app

COPY package*.json ./

RUN npm install

COPY . .

RUN npm run build

# Stage 2: Serve using Nginx
FROM nginx:alpine

COPY --from=build /app/dist /usr/share/nginx/html

# Copy custom nginx configuration if available, otherwise Nginx default is fine
# We'll expose port 80
EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
