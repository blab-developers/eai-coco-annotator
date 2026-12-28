# Upgrade deploy: one-time password reset

The upgraded image runs Werkzeug 3, which cannot verify the salted `sha256$...` password hashes the previous release
stored. After the deploy **nobody can sign in, administrators included**, until this reset has run. Signing in with an
old hash answers HTTP 500.

`python -m reset_passwords` gives each affected user a random temporary password. It changes no other user, so running
it again changes nothing. The application has **no forced password change at sign-in**: tell users to change the
temporary password themselves, on their account page.

The commands below use the production container names of `eai-infra` (testing adds `-testing`). Run them on the deploy
host.

## Before the deploy

- The webserver must run **one** Gunicorn worker. Socket.IO keeps each session in one process, and with `--workers 2`
  a share of its requests answers HTTP 400 (7 of 20 in a test of this image). `eai-infra`'s `eai-catalog-coco` role
  passes `--workers 2`; change it to 1, or remove the option, before deploying.
- Let queued tasks finish: the queue is not carried over (next section). Stop the webserver so that no new task or
  edit arrives, wait until every queue shows 0 messages, then stop the workers.

```sh
docker stop eai-catalog-coco-webclient
docker exec eai-catalog-coco-rabbitmq rabbitmqctl list_queues name messages
docker stop eai-catalog-coco-workers
```

## 1. Back up the database

```sh
(umask 077 && docker exec eai-catalog-coco-mongodb mongodump --archive --gzip --db flask > coco-before-upgrade.archive.gz)
```

This file holds the password hashes: keep it private.

## 2. RabbitMQ 3.13 to 4: recreate the broker, do not upgrade it in place

RabbitMQ has no direct upgrade from 3.13 to the release `rabbitmq:4-alpine` now is (4.4): 3.13 has to be upgraded to
4.2 first, with all its stable feature flags enabled
(<https://www.rabbitmq.com/docs/upgrade>). COCO needs none of that. Neither deployment gives the broker a named volume,
it holds only queued tasks, and its user comes from the mounted configuration file. Remove the old container together
with its anonymous volume, so that RabbitMQ 4 starts empty and needs no feature-flag step:

```sh
docker rm -f -v eai-catalog-coco-rabbitmq
```

For the Compose stack of `eai-catalog`: `docker compose --profile coco rm -sfv coco-messageq`.

## 3. Deploy

```sh
make deploy-coco   # in eai-infra; deploy-coco-testing for the testing instance
```

## 4. Dry run

Lists the affected usernames and changes nothing.

```sh
docker exec eai-catalog-coco-webclient python -m reset_passwords --dry-run
```

## 5. Reset

The temporary passwords are written once, to a new file only its owner can read. They are not printed or logged. The
command refuses to overwrite a file.

```sh
docker exec eai-catalog-coco-webclient python -m reset_passwords --output /tmp/temporary-passwords.json
docker cp eai-catalog-coco-webclient:/tmp/temporary-passwords.json ./temporary-passwords.json
chmod 600 temporary-passwords.json
docker exec eai-catalog-coco-webclient rm /tmp/temporary-passwords.json
```

Copy the file out before anything recreates the container: `/tmp` goes with it. Do not write it under `/datasets`, which
other containers and people read.

The file is written before the database is changed. If the command stops partway, the passwords it did set are all in
the file; run it again with a new file name for the users who are left, and use the newer file for them.

## 6. Restore the service account

The COCO administrator that `eai-infra` creates (vault `coco_admin_username`) is also the account the catalog backend
signs in with, using the password in the vault. It now has a temporary password, so the catalog's COCO calls fail
until this is done: sign in as that user with the temporary password, open the account page, and set the password back
to the vault's value. (The catalog backend's COCO password is `coco__admin_password`.)

## 7. Hand out, then delete the file

Give each user their own temporary password over a private channel and ask them to change it. Then delete the file:

```sh
rm temporary-passwords.json
```

## Rolling back

The previous image cannot read the new hashes, so going back means restoring the backup as well as the old image tag:

```sh
docker exec -i eai-catalog-coco-mongodb mongorestore --archive --gzip --drop < coco-before-upgrade.archive.gz
```

Recreate the broker the same way as in step 2.
