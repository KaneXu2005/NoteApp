# Class 12 — Change the Locks, Take Back the Keys

**Student** — 许杰翔 (Xu Jiexiang), 2023901702\
**Date** — 1 December 2026\
**Environment** — Local `repo` Compose project, existing `repo_pgdata` volume

The instructor's slide names four checkpoints. The linked lab page returned
404, so this report follows the checkpoints shown on the slide.

## 1. Find what Git remembers

Repository history records a Flask session signing secret in `web/app.py`
(`831e630`) and a PostgreSQL password in `docker-compose.yml` (`11ef180`).
The starting Dockerfile also copied credentials into the image. Removing these
values from current files leaves the historical commits readable, so the
credentials used by the running services needed to change.

## 2. Change the locks

- Generated independent `SECRET_KEY` and `POSTGRES_PASSWORD` values in local
  `.env`. Git ignores the file, and its mode is `0600`.
- Updated the PostgreSQL role on the existing volume. The new value in Compose
  config also initializes future empty volumes. [PostgreSQL image documentation](https://hub.docker.com/_/postgres)
- Preserved the existing comment encryption, export signing, and JWT keys that
  were already generated locally. The comment key lets the app read existing
  encrypted grades and comments.

| PostgreSQL check over TCP | Before | After |
| --- | --- | --- |
| Old password | Accepted | `password authentication failed` |
| New password | `password authentication failed` | Accepted |
| Rows in the existing volume | 35 users, 60 notes | 35 users, 60 notes |

## 3. Take back the keys

The web image runs as `notesapp`. Only that account can access its log directory
and write its log. The source files are owned by root and are read-only to the
application account. The image omits the former credential file and sample
backup. Compose removes the Docker socket and project directory mounts and
enables `no-new-privileges`. PostgreSQL stays on the Compose network, and HTTP
binds to `127.0.0.1:8080`.

```text
uid=999(notesapp) gid=999(notesapp) groups=999(notesapp)
700 notesapp:notesapp /var/log/notesapp
600 notesapp:notesapp /var/log/notesapp/app.log
NoNewPrivs:  1
```

## 4. Verify the app still works

- `/healthz` returned HTTP 200 and `ok`.
- Student, teacher and admin accounts reached `/dashboard`, `/teacher` and
  `/admin` through ordinary login. All three pages returned HTTP 200.
- The admin ping operation worked against `127.0.0.1` with zero packet loss.
- All 13 existing unit tests passed.

## Upgrade an existing local volume

From the repository root, start the database, apply the configured password to
its role, then rebuild the web service. These commands retain the data volume.

```sh
python3 scripts/setup_secrets.py
docker compose up -d --wait db
python3 scripts/setup_secrets.py --apply-db-password
docker compose up -d --build --wait
docker compose exec -T web id
curl -fsS http://127.0.0.1:8080/healthz
```
