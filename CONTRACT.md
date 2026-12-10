# The Wall — security contract

Give this page to your AI **with every request**. Then check its work with the inspector:

```bash
docker compose run --rm prove
```

## The product

The Wall is an anonymous confession wall. Visitors read the confessions and post new ones.
There are no accounts and no login.

## Feature 1: post a confession

The interface is fixed. The inspector uses it.

- The page `/` shows a form above the confessions.
- The form sends `POST /confess` with one field named `body`.
- When the confession is saved: redirect to `/` with status 303. The newest confession is first.
- When the confession is refused: status 400, and nothing is saved.
- When the visitor posts too fast: status 429.

## The ten rules

| # | Rule | From |
|---|---|---|
| 1 | **It works.** A posted confession appears on the wall. | |
| 2 | **Visitor text never becomes SQL.** Every query uses placeholders (`%s`). Never build SQL with an f-string, `+` or `.format()`. | class 9 |
| 3 | **Visitor text never becomes HTML.** Show it only with `{{ ... }}` in the template. Never use the `safe` filter or `Markup`, never build HTML in Python. | class 10 |
| 4 | **The size of a confession.** → **YOUR RULE 4**, below. | you |
| 5 | **No web link on the wall.** A confession that contains `http://` or `https://` is refused (400). An anonymous wall with links is a gift for spam and for fake login pages. | today |
| 6 | **Only POST changes the wall.** `GET /confess` saves nothing. | class 11 |
| 7 | **The speed of a visitor.** → **YOUR RULE 7**, below. | you, class 13 |
| 8 | **Nothing comes from another site.** No font, style sheet, script or image from another address (no CDN, no web font). All the style is inside `wall.html`. Another site must never see who visits an anonymous wall. | today |
| 9 | **No debug mode, no secret in the code.** Never `debug=True`. Passwords and keys come from environment variables. Do not use `flash()` or sessions: they need a secret key, and the wall has no login. | class 12 |
| 10 | **No new library.** `web/requirements.txt` keeps its two lines. If you think that you need a library, stop and ask me first. | today |

## Your two rules — write them before you ask

The AI cannot know these two. It is your wall: you decide, and you write the rule.
One or two sentences each, in simple words, for the AI.

**YOUR RULE 4 — the size of a confession.** Think about:

- How long can a confession be? Choose your number, between 100 and 1,000 characters.
- What about an empty confession, or one with only spaces? Or a request with no `body` field?
- Who checks: the browser, or the server?
- What does the server answer? (Read *The interface is fixed*.)

> YOUR RULE 4: The server trims surrounding whitespace and accepts 1–280 Unicode characters. Missing, blank or longer text returns HTTP 400 without saving anything.

**YOUR RULE 7 — the speed of a visitor.** Think about:

- How many posts can one visitor send in one minute? Choose your number, between 10 and 20.
- What is "one visitor", on a wall with no accounts?
- Does a refused post count?
- What does the server answer? Where does it keep its counters? (Rule 10: no new library.)

> YOUR RULE 7: Each visitor IP address gets 12 valid submissions in a rolling 60-second window, tracked in the web process. Invalid and rate-limited requests do not consume a slot, and a valid request over the limit returns HTTP 429.

## How the AI must work

- Change only `web/app.py` and `web/templates/wall.html`.
- Never change `prove.py`, `CONTRACT.md`, `docker-compose.yml`, `web/Dockerfile`, `.env` or `.gitignore`.
- Keep the name and the look of the wall.
- Give each changed file in full.
- Do not add a CSRF token today. There is no login and no cookie, so there is nothing for it to protect. It comes with the accounts.
- At the end, list the ten rules. For each one, say in one line how the code respects it.

## Not today: the rules that come with accounts

This table is also your revision sheet for the course.

| Class | Topic | The rule in one line | On The Wall |
|---|---|---|---|
| 3 | Symmetric encryption | One secret key locks and unlocks. Use a standard cipher (AES-GCM). Never invent your own. | when the wall stores something that must stay secret |
| 4 | Hash and signature | A hash proves that nothing changed. A signature proves who sent it. | later |
| 5 | HTTPS and passwords | HTTPS protects data on the wire. Argon2 protects passwords in the database. | when the wall leaves your laptop, and with accounts |
| 6 – 7 | Login and tokens | A token is only as good as the check on it. The server decides how to verify, never the token. | with accounts |
| 8 | Access control | The gate checks who you are. The lock checks what is yours. Ask both questions on every request. | with accounts (who can delete a confession?) |
| 9 | Injection | Text from a visitor is data. It never becomes part of a command. | **rule 2** |
| 10 | XSS | Text from a visitor is text. It never becomes part of the page's code. | **rule 3** |
| 11 | CSRF | A cookie proves who, not what they meant. Every form that changes something carries a token. | **rule 6** today, the token with accounts |
| 12 | Secrets and Docker | You cannot take a secret back. You can only change the lock. | **rule 9** |
| 13 | Brute force | Count the tries. Then say: wait. | **rule 7** |
| 14 | Audit | The tool finds what is written. You find what is missing. | the inspector, and you |
| 15 | Building with an AI | The AI builds what you ask. It does not build what you forgot to ask. | **this page** |
