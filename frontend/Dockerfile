# ---- Base ----
FROM node:20-alpine

WORKDIR /app

# Copiamos solo package.json primero (mejor caching)
COPY package.json package-lock.json* ./

RUN npm install

# Copiamos el resto
COPY . .

# Exponer puerto Next
EXPOSE 3000

# Modo desarrollo
CMD ["npm", "run", "dev"]
