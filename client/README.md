# Annotator Web Client

Vue 3 single page application, built with Vite. Needs a current Node.js LTS and
Yarn (through `packageManager` in `package.json`). Yarn never runs package
install scripts (`enableScripts: false` in `.yarnrc.yml`).

```
yarn install --immutable
yarn dev      # http://localhost:8080, proxies /api and /socket.io to webserver:5000
yarn lint
yarn test
yarn build    # writes dist/
```

The development stack is `docker compose -f docker-compose.dev.yml up --build`
from the repository root.
