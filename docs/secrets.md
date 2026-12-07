# Secrets

COCO Annotator reads its secrets from files, never from environment variables. The webserver and the workers read the
same two files, and the app refuses to start when either is missing or empty.

## What COCO needs

| Secret | File | Read by | What it is |
| ------ | ---- | ------- | ---------- |
| Secret key | `/run/secrets/secret_key` | webserver, workers | Flask's `SECRET_KEY`: signs sessions and tokens. A long random string. |
| Broker URL | `/run/secrets/celery_broker_url` | webserver, workers | The full Celery broker URL, which carries the RabbitMQ password, for example `amqp://user:<password>@messageq:5672//`. |
| RabbitMQ default user | `/etc/rabbitmq/conf.d/20-default-user.conf` | RabbitMQ | The broker's own user and password, in RabbitMQ's configuration-file syntax (below). Its password is the one inside the broker URL. |
| MongoDB | none | | COCO's MongoDB runs without authentication on the private network; there is no database credential to deliver. Do not publish its port. |

The file name is the lower-case name of the setting, one file per secret, and the content is the value (surrounding
whitespace is stripped). The directory is `/run/secrets` and is fixed in `backend/settings_values.py`
(`SECRETS_DIRECTORY`); tests point that constant at a temporary directory.

RabbitMQ's official image refuses `RABBITMQ_DEFAULT_PASS_FILE` as deprecated, so its default user is a configuration
file:

```ini
default_user = user
default_pass = <the same password as in celery_broker_url>
```

## Start-up fails hard

`config.Config` reads `secret_key` and `celery_broker_url` when it is imported. A missing file raises
`FileNotFoundError` and an empty file raises `ValueError`, so a container that was started without its secrets exits
instead of running on a guessable key. There is no default value and the environment is never consulted: setting
`SECRET_KEY` or `CELERY_BROKER_URL` has no effect.

## Compose

Create the files once, with permissions that only you can read, and mount them as Compose secrets (a top-level
`secrets:` block, then `secrets:` on each service that needs one). Compose mounts them read-only under `/run/secrets`.

```sh
mkdir -m 700 .secrets
openssl rand -hex 32 > .secrets/secret_key
password=$(openssl rand -hex 24)
printf 'amqp://user:%s@messageq:5672//' "$password" > .secrets/celery_broker_url
printf 'default_user = user\ndefault_pass = %s\n' "$password" > .secrets/rabbitmq_default_user.conf
chmod 600 .secrets/*
```

```yaml
secrets:
  secret_key:
    file: ./.secrets/secret_key
  celery_broker_url:
    file: ./.secrets/celery_broker_url
  rabbitmq_default_user:
    file: ./.secrets/rabbitmq_default_user.conf

services:
  webserver:
    secrets: [secret_key, celery_broker_url]
  workers:
    command: celery -A workers worker -l info
    secrets: [secret_key, celery_broker_url]
  messageq:
    image: rabbitmq:3.13-alpine
    secrets:
      - source: rabbitmq_default_user
        target: /etc/rabbitmq/conf.d/20-default-user.conf
```

`docker-compose.yml`, `docker-compose.build.yml`, `docker-compose.dev.yml` and `docker-compose.gpu.yml` all follow this
pattern. `.secrets/` is ignored by git.

## Kubernetes

Mount the Secret as a volume with `readOnly: true` and `defaultMode: 0440`. Do not use `secretKeyRef` or `envFrom`: both
put the value in the container's environment.

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: coco-annotator
type: Opaque
stringData:
  secret_key: "<random>"
  celery_broker_url: "amqp://user:<password>@messageq:5672//"
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: coco-webserver
spec:
  selector:
    matchLabels: {app: coco-webserver}
  template:
    metadata:
      labels: {app: coco-webserver}
    spec:
      containers:
        - name: webserver
          image: <your image>
          volumeMounts:
            - name: secrets
              mountPath: /run/secrets
              readOnly: true
      volumes:
        - name: secrets
          secret:
            secretName: coco-annotator
            defaultMode: 0440
```

The image runs as root, which can read the files. If you run it as another user, set `securityContext.fsGroup` to that
group so a `0440` file stays readable. The workers use the same volume. RabbitMQ gets its own Secret holding
`20-default-user.conf`, mounted read-only at `/etc/rabbitmq/conf.d/20-default-user.conf` with `subPath`.

## Why there are no environment variables

An environment variable is ambient: it shows in `docker inspect` and `kubectl describe`, in `/proc/<pid>/environ`, in
crash reports and debug dumps, and in every child process the app starts. A file mounted read-only is visible only to
the processes that open it, has its own permissions, and cannot be changed by the app.

- OWASP, [Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html):
  "Avoid passing secrets through environment variables where feasible, as environment variables risk exposure through
  process listing, child-process inheritance, crash dumps, and application diagnostic logs", and prefer platform injection
  such as access-restricted volume mounts.
- Docker, [Secrets in Compose](https://docs.docker.com/compose/how-tos/use-secrets/): Compose "provides a way for you to
  use secrets without having to use environment variables"; if you inject passwords and API keys as environment variables
  you risk unintentional information exposure, and Docker mounts each secret as a file under `/run/secrets/<secret_name>`.
- Kubernetes, [Secrets](https://kubernetes.io/docs/concepts/configuration/secret/): "Using Secrets as files from a Pod"
  is the volume form used above (`readOnly` and `defaultMode` are volume settings); the environment-variable form is
  the one this document avoids.
