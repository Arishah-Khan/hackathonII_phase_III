FROM node:20-alpine

WORKDIR /app

# Build arguments for Next.js build time
ARG DATABASE_URL
ARG NEXT_PUBLIC_API_URL=http://localhost:8001
ARG BETTER_AUTH_SECRET
ARG NEXTAUTH_URL=http://localhost:3000

# Set environment variables for build
ENV DATABASE_URL=$DATABASE_URL
ENV NEXT_PUBLIC_API_URL=$NEXT_PUBLIC_API_URL
ENV BETTER_AUTH_SECRET=$BETTER_AUTH_SECRET
ENV NEXTAUTH_URL=$NEXTAUTH_URL

# Install dependencies first (layer caching)
COPY package*.json ./
RUN npm ci

# Copy application code
COPY . .

# Expose Next.js port
EXPOSE 3000

# Run development server (skipping build due to dynamic routes in app)
# Note: Production build requires code changes to handle useSearchParams in Suspense
CMD ["npm", "run", "dev"]
