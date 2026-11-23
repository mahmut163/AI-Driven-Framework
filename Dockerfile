# Image so the tests run in the same environment on every machine (developer, Jenkins, other CI).
#
#   Locally:       docker compose run --rm qa                       (smoke)
#                  docker compose run --rm qa npm run test:regression
#   In Jenkins:    the Jenkinsfile builds its agent image from this file.
#
# Browsers are installed with the Playwright version in package-lock.json, so the image and the tests
# always use the same version. package-lock.json must be committed.
FROM node:20-bookworm

# Python: for the agent pipeline, evals and unit tests (standard library only).
RUN apt-get update \
 && apt-get install -y --no-install-recommends python3 \
 && ln -sf /usr/bin/python3 /usr/local/bin/python \
 && rm -rf /var/lib/apt/lists/*

# Browsers go to a fixed folder, so they are found when Jenkins mounts its workspace.
ENV PLAYWRIGHT_BROWSERS_PATH=/ms-playwright \
    CI=true

WORKDIR /app

# Dependencies first: this layer stays cached when only the code changes.
COPY package.json package-lock.json ./
RUN npm ci \
 && npx playwright install --with-deps chromium firefox webkit \
 && chmod -R a+rx /ms-playwright

COPY . .

CMD ["npm", "run", "test:smoke"]
