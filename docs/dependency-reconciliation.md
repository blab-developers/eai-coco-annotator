# Dependency proposal reconciliation

The archived Dependabot proposals below were reviewed while consolidating branches. Their commits are retained as merge parents. Their dependency changes are intentionally unapplied.

The backend has since moved to Python 3.12 and current packages (`backend/requirements.txt`), which supersedes the `pip` proposals below. The client is still on its legacy Vue toolchain. The proposals were generated for the older tree, and the full Docker, MongoDB and legacy runtime integration suite is unavailable in this environment. Applying unverified dependency changes would change the deployed runtime during an import-boundary refactor. The client's existing pins remain in force and the security implications of those versions remain unresolved. These proposals do not establish that the installed dependencies are secure.

| Branch | Commit | Proposed change |
| --- | --- | --- |
| `dependabot/npm_and_yarn/client/axios-0.21.1` | `27c0aa668c2e0fe7c401051aa5805c05665ac476` | Bump axios from 0.18.0 to 0.21.1 in /client |
| `dependabot/npm_and_yarn/client/bootstrap-4.3.1` | `69fb3fb87d66a4f84089ecc8c159f2d978fe7f04` | Bump bootstrap from 4.1.3 to 4.3.1 in /client |
| `dependabot/npm_and_yarn/client/color-string-1.6.0` | `79cc7bae1ef70b5f99fa39ee1182290249c7960f` | Bump color-string from 1.5.3 to 1.6.0 in /client |
| `dependabot/npm_and_yarn/client/css-what-2.1.3` | `d083bb59893b4c0c3dcb56b30214885aa6962dcb` | Bump css-what from 2.1.2 to 2.1.3 in /client |
| `dependabot/npm_and_yarn/client/decode-uri-component-0.2.2` | `8ce71fc29bf8ee23f45969537dbe1b1c085fe351` | Bump decode-uri-component from 0.2.0 to 0.2.2 in /client |
| `dependabot/npm_and_yarn/client/dns-packet-1.3.4` | `619b9169d9bc221c02d236cbac0bfe7adb4b6e16` | Bump dns-packet from 1.3.1 to 1.3.4 in /client |
| `dependabot/npm_and_yarn/client/elliptic-6.5.4` | `6d614ec0e602368f7b5fb29b11b54cbd7856b8e9` | Bump elliptic from 6.4.1 to 6.5.4 in /client |
| `dependabot/npm_and_yarn/client/eventsource-1.1.1` | `9652227f74a5ba99eb8e8375f4153a1b0a40402b` | Bump eventsource from 1.0.7 to 1.1.1 in /client |
| `dependabot/npm_and_yarn/client/express-4.18.2` | `b1427ebf3a74e8e5c25c689a48d76b8163524c8c` | Bump express from 4.16.4 to 4.18.2 in /client |
| `dependabot/npm_and_yarn/client/follow-redirects-1.14.8` | `63ce77b27c3cf0c7245f510ebc42a5efdaefc049` | Bump follow-redirects from 1.5.9 to 1.14.8 in /client |
| `dependabot/npm_and_yarn/client/handlebars-4.7.7` | `2289df744e900ec51d9d97d0c5a2f4913f6eeba3` | Bump handlebars from 4.1.0 to 4.7.7 in /client |
| `dependabot/npm_and_yarn/client/hosted-git-info-2.8.9` | `07ebc1bce96ded70d2a65be3cecd9b2fca17c362` | Bump hosted-git-info from 2.7.1 to 2.8.9 in /client |
| `dependabot/npm_and_yarn/client/http-proxy-1.18.1` | `fdfbecc1f607238ac13190f545bb34a3d06f73ab` | Bump http-proxy from 1.17.0 to 1.18.1 in /client |
| `dependabot/npm_and_yarn/client/ini-1.3.7` | `cc85ca74268520e0bc85cada71e0fceca6699e12` | Bump ini from 1.3.5 to 1.3.7 in /client |
| `dependabot/npm_and_yarn/client/json5-and-vue/cli-plugin-unit-jest-and-vue/cli-service-2.2.3` | `c79ff28b3d43f6f9912e4c7ee2cff8bbdffc53a2` | Bump json5, @vue/cli-plugin-unit-jest and @vue/cli-service in /client |
| `dependabot/npm_and_yarn/client/lodash-4.17.21` | `f0a209c810efcab613a1c86d6a742f7d4f1a5ccb` | Bump lodash from 4.17.11 to 4.17.21 in /client |
| `dependabot/npm_and_yarn/client/lodash.merge-4.6.2` | `a636e139db8d02b8486cda58b33b6d433040fda9` | Bump lodash.merge from 4.6.1 to 4.6.2 in /client |
| `dependabot/npm_and_yarn/client/minimist-and-mkdirp-and-loader-fs-cache-and-handlebars-1.2.8` | `6b9686d3dce0832e45e1acb5213de5ad8426db1e` | Bump minimist, mkdirp, loader-fs-cache and handlebars in /client |
| `dependabot/npm_and_yarn/client/path-parse-1.0.7` | `381e149308912e2078d0f9b9f21fa9dad2078422` | Bump path-parse from 1.0.6 to 1.0.7 in /client |
| `dependabot/npm_and_yarn/client/shell-quote-1.7.3` | `5bd722d601fcfc3b6fa96d7793f2b6d09d01a5f3` | Bump shell-quote from 1.6.1 to 1.7.3 in /client |
| `dependabot/npm_and_yarn/client/socket.io-parser-3.3.2` | `6b95bd567e605269e95868ac1be7a578ba71805e` | Bump socket.io-parser from 3.3.0 to 3.3.2 in /client |
| `dependabot/npm_and_yarn/client/tmpl-1.0.5` | `37882145f5437a7a74086a88f5378ea58abffc8c` | Bump tmpl from 1.0.4 to 1.0.5 in /client |
| `dependabot/npm_and_yarn/client/url-parse-1.5.10` | `9666798e9c94334529171d3838e4dd12c38caf92` | Bump url-parse from 1.4.4 to 1.5.10 in /client |
| `dependabot/npm_and_yarn/client/ws-5.2.3` | `9fc274bd0e7fd22e50ed601c135994d84d2be20f` | Bump ws from 5.2.2 to 5.2.3 in /client |
| `dependabot/npm_and_yarn/client/y18n-3.2.2` | `77653ffe9561b199b4b54102d86356b56d649517` | Bump y18n from 3.2.1 to 3.2.2 in /client |
| `dependabot/pip/backend/celery-5.2.2` | `e658e0b6b2d1fc0a446c205d8cf9cf557d65eccc` | Bump celery from 4.2.2 to 5.2.2 in /backend |
| `dependabot/pip/backend/eventlet-0.31.0` | `56505b89c46d020bb90210d86bcc54d24c8e70d2` | Bump eventlet from 0.24.1 to 0.31.0 in /backend |
| `dependabot/pip/backend/flask-cors-3.0.9` | `6c8e31e8bfab000252e580bd5cb62429e306ce74` | Bump flask-cors from 3.0.7 to 3.0.9 in /backend |
| `dependabot/pip/backend/opencv-python-4.2.0.32` | `5776f1f4aa855c64038885a255ea26abae9700b2` | Bump opencv-python from 4.0.0.21 to 4.2.0.32 in /backend |
