# Development server for the web client; docker-compose.dev.yml mounts the source over /workspace/client.
FROM node:26-slim@sha256:a74d637856659a6f5bb7e8e815a0c9c0be1901711ae0d0279c1e8a53e8d0c27e

# Node 26 ships without Corepack, so fetch the Yarn release that package.json names, checked by digest.
ADD --checksum=sha256:070ffef2a2b6877cd871864c16e29e8dd64a1a69cb493aaf4836c9d53c143163 \
    https://repo.yarnpkg.com/4.19.0/packages/yarnpkg-cli/bin/yarn.js /usr/local/lib/yarn.cjs

# Dependencies go one level above the source, so the mounted source tree does not hide them.
WORKDIR /workspace/
COPY ./client/package.json ./client/yarn.lock ./client/.yarnrc.yml /workspace/
RUN node /usr/local/lib/yarn.cjs install --immutable

WORKDIR /workspace/client/

EXPOSE 8080
CMD ["node", "/workspace/node_modules/vite/bin/vite.js"]
