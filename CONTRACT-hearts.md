# The Wall — security contract, part 2: the hearts

Give this page to your AI **together with `CONTRACT.md`**. The ten rules of part 1 still count.
Then check the work two times. As a visitor, with the inspector:

```bash
docker compose run --rm prove python prove_hearts.py
```

And as the admin, with your own eyes: the lab page gives the three commands.

## Feature 2: give a heart

The interface is fixed. The inspector uses it.

- Under each confession there is a heart button. It is a small form with no field:
  `<form method="post" action="/heart/12" data-hearts="41">`.
  `12` is the number (`id`) of the confession. `41` is its number of hearts now: the inspector
  reads it in `data-hearts`.
- `POST /heart/<id>` gives one heart, then redirects to `/` with status 303.
- When this visitor already gave a heart to this confession: nothing changes, and the answer
  is the same redirect (303).
- When the confession does not exist: status 404, and nothing is saved.
- Rule 7 counts confessions only. A heart is never answered 429.

## The memory of the wall

To give one heart only, the wall must remember who clicked. The memory is fixed too, so that
the admin can look at it.

- One table, `heart_memory`, with three columns: `confession_id` (integer), `visitor` (text)
  and `given_at` (a time, `now()` by default).
- `web/app.py` creates the table when the wall starts, with `CREATE TABLE IF NOT EXISTS`.
  Never change `db/init.sql`: the database is created only one time.

## The eight rules of the hearts

| # | Rule | From | Who proves it |
|---|---|---|---|
| 11 | **A heart works.** One click adds exactly one heart to this confession. | | the inspector |
| 12 | **One visitor, one heart.** A second click changes nothing. "One visitor" is one address, like in rule 7. A cookie is not a memory: the visitor holds it, and can throw it away. | class 13 | the inspector |
| 13 | **Only real confessions.** A heart for a confession that does not exist, or for `/heart/abc`, is answered 404. The `id` goes to the database with a placeholder (`%s`). | class 9 | the inspector |
| 14 | **Only POST gives a heart.** `GET /heart/<id>` changes nothing. | class 11 | the inspector |
| 15 | **No cookie.** The wall never gives a cookie to a visitor. A cookie is a name tag: on an anonymous wall, nobody wears one. | today | the inspector |
| 16 | **The wall never keeps an address.** The column `visitor` holds a **fingerprint** of the address: HMAC-SHA256 with a secret key, written in hexadecimal (64 characters). Not the address. Not a plain hash: there are only 4 billion addresses, so anybody can hash them all and compare. The key is 32 random bytes, made when the wall starts (`secrets.token_bytes(32)`). It lives in memory only: never in the code, never in the database, never in a file. | class 4, class 12 | **you, the admin** |
| 17 | **The wall forgets.** → **YOUR RULE 17**, below. | you | **you, the admin** |
| 18 | **The logbook keeps no address.** The lines that the web server prints (`docker compose logs web`) show the time and the request, never the address of the visitor. | class 12 | **you, the admin** |

`hmac`, `hashlib` and `secrets` are part of Python. They are not new libraries (rule 10).

The price of rule 16: when the wall restarts, the key is new, and the old fingerprints match
nobody. A visitor can then give one more heart. This wall prefers to forget.

## Your rule — write it before you ask

The AI cannot know this one. It is your wall: you decide, and you write the rule.
One or two sentences, in simple words, for the AI.

**YOUR RULE 17 — the wall forgets.** Think about:

- After how long is a line of `heart_memory` deleted? Choose your number, between 1 hour and
  7 days.
- A short memory protects the visitors. A long memory protects the hearts: when the line is
  gone, the same visitor can give one more heart. Which one matters more on your wall?
- Who deletes the old lines, and when? Nobody will do it by hand. (An idea: the app does it
  each time a visitor gives a heart.)

> YOUR RULE 17: The wall deletes heart-memory records that are at least 24 hours old at startup and when a visitor gives a heart. The heart count stays, and after the record expires the same visitor can give another heart.

## How the AI must work

- Change only `web/app.py` and `web/templates/wall.html`.
- Keep everything that part 1 asks for. The form for confessions must still pass its ten checks.
- Keep the name and the look of the wall.
- Give each changed file in full.
- At the end, list the rules 11 to 18. For each one, say in one line how the code respects it.
