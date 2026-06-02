# LeveledLife Chronicle — Frontend Dockerfile
# Version: v0.2.0

FROM node:20-alpine

WORKDIR /app

# Copy package files and install dependencies
COPY package.json package-lock.json* ./
RUN npm install --legacy-peer-deps

# Copy the rest of the frontend code
COPY . .

# Expose the React dev server port
EXPOSE 3000

# Start the React development server
CMD ["npm", "start"]
