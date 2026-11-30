FROM node:20-alpine

WORKDIR /app/frontend

# Copy dependencies first for Docker layer caching
COPY frontend/package.json frontend/package-lock.json* /app/frontend/
RUN npm install

# Copy frontend source
COPY frontend /app/frontend

# Expose Vite development server port
EXPOSE 5173

# Run Vite bound to 0.0.0.0 so host machine can access it
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0", "--port", "5173"]
