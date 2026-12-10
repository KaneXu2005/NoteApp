# The Wall

An anonymous confession wall (表白墙), built in class with your AI, **secure from the first line**.
EPITA Software Security, classes 15 to 17. It is not graded and there is no homework.

## Start it

```bash
docker compose up -d --build
```

Open http://localhost:8082

## The files

| File | What it is |
|---|---|
| `web/app.py`, `web/templates/wall.html` | The wall. Your AI changes these two files. |
| `db/init.sql` | The table, and five invented confessions. |
| `docker-compose.yml`, `web/Dockerfile`, `.env`, `.gitignore` | The building site. Nobody touches them today. |

## Day 0: what is already decided

| Decision | Where | Why |
|---|---|---|
| The page is read only. No form yet. | `web/app.py` | Every input is a door. We add doors one at a time, each one with its lock. |
| The database has no port to the outside. | `docker-compose.yml` | Only the web container needs it. |
| The app listens on `127.0.0.1` only. | `docker-compose.yml` | Only your laptop can open it, not the whole Wi-Fi. |
| The password is in `.env`, and `.env` is in `.gitignore`. | `.env`, `.gitignore` | A secret in git stays in the history forever (class 12). |
| The page is a template file. | `web/templates/wall.html` | Flask escapes every `{{ ... }}` in a `.html` template (class 10, XSS). |
| The two libraries have exact versions. | `web/requirements.txt` | You know what you run. |

## Two rules of the wall

1. **Invented confessions only.** No real name, no real person, no real secret.
2. **The wall stays on your laptop.** Do not put it on the internet.
