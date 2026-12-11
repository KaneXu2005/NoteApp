# NotesApp

**Student:** Xu Jiexiang
**Student ID:** 2023901702

A small grades application used throughout the Computer Security course. Teachers
record grades and comments for their classes, students read their own grades, and an
admin manages users and classes.

## Course work (Sessions 03–05)

See [course completion and evidence](docs/course-work.md) for the staged work,
local HTTPS startup, tests, and remaining teaching vulnerabilities. Before starting
this version, run `python3 scripts/setup_secrets.py` to create the ignored local keys.

## Run it

You need Docker with the Compose plugin.

```
git clone https://github.com/KaneXu2005/NoteApp.git notesapp
cd notesapp
python3 scripts/setup_secrets.py
docker compose up
```

The first start builds the image, launches PostgreSQL, and loads the seed data
automatically. When it is ready, open:

```
http://localhost:8080
```

For a database volume created before the Class 12 changes, apply the new
password to the existing PostgreSQL role before rebuilding the web service. See
the [Class 12 lab report](docs/class12-secrets-permissions-docker.md) for the
upgrade commands and verification results.

## Test accounts

| Role    | Username      | Password   |
|---------|---------------|------------|
| Student | `alice`       | `alicepw`  |
| Teacher | `prof.turing` | `teach123` |
| Admin   | `admin`       | `admin123` |

(There are ~30 students in total; each student's password is their username + `pw`,
e.g. `bob` / `bobpw`.)

## Stack

- Python 3.11 + Flask (server-rendered Jinja2 pages and a small JSON API)
- PostgreSQL 15
- Docker Compose (`web` and `db` services)

## Reset

```
docker compose down -v   # wipes the database volume
docker compose up        # reloads the seed data
```

## Updating your fork

The course repository is sometimes updated. Your fork does **not** update by itself.
To pull the latest changes into your fork:

**Easiest (GitHub website):** open your fork, and if it says *"This branch is behind
KristenPire/NoteApp"*, click **Sync fork → Update branch**. Then, in your local clone:

```
git pull
```

**Command line (keeps your own commits):**

```
git remote add upstream https://github.com/KristenPire/NoteApp.git   # once
git fetch upstream
git merge upstream/main
git push
```

Then **rebuild**, because the app code is baked into the Docker image:

```
docker compose up --build
```

A plain `docker compose up` would keep running the old image.
