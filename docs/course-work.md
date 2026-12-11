# Course Work and Reproduction Guide

**Author:** Xu Jiexiang.

NotesApp coursework is on the `main` branch. [The Wall for Classes 15 and 16](https://github.com/KaneXu2005/NoteApp/tree/the-wall) has its own branch and Git history.
Lecture files were not uploaded. The repository contains the implementation, analysis, teaching images, measured summaries and reproduction scripts.

| Stage | Course reference | Deliverable |
|---|---|---|
| 1 | Session 03 p30, Parts 1-2 | [Caesar and ECB/GCM](../labs/session03/README.md), comparison images and execution output |
| 2 | Session 03 p30, Part 3 | [AES-GCM comments](comment-encryption.md), migration and read/write paths |
| 3 | Class 4 content pages 13, 20-21 | [CSV HMAC](export-integrity.md), SHA-256, HMAC and RSA demonstration |
| 4 | Class 5 content pages 5, 8-9 and online Lab 1 | [HTTPS audit](https-audit.md), certificates, ports and actual packet capture verification |
| 5 | Class 5 content pages 15-18 and online Lab 2 | [Password audit](password-audit.md), Argon2id migration, wordlist and timing |
| 6 | Session 02 pp33-34, Session 03 p31 | [Project 1](threat-model.md), numbered diagram, six STRIDE categories, L x I, top three fixes and a three minute outline |
| 7 | Classes 7–8 | [JWT login](jwt-login.md) and [grade API authorization](idor-report.md) |
| 8 | Class 12 | [Secrets, permissions, and Docker](class12-secrets-permissions-docker.md) |

The Class 5 PDF includes repeated pages for progressive animations. Content page numbers refer to the numbers printed on the slides.
The online Lab 2 wordlist and six example accounts differ from the slide examples. Measurements use the online lab version, as stated in the report.

## Starting a new clone

Docker Compose must support `!reset` and `!override` (2.24.4 or later).

```sh
python3 scripts/setup_secrets.py
scripts/generate_cert.sh
docker compose -p notesapp-course \
  -f docker-compose.yml -f docker-compose.lab.yml -f docker-compose.https.yml \
  up -d --build
curl --cacert nginx/certs/notesapp.crt https://localhost/login
```

Open `https://localhost`. The self-signed certificate is not issued by a public CA and is not trusted by browsers by default.
The command uses `--cacert` to verify the explicit local certificate without changing global trust or disabling verification.
Use the course README accounts alice, prof.turing and admin with their teaching passwords only.

Preserve the relationship between `.env` and the database, and back up keys separately. Back up an existing database before migration.
Do not delete `.env` and generate a new random key to resolve an error; existing comments would become unreadable.
Comments migrate at startup. Passwords upgrade individually after successful login; dormant legacy accounts remain in their old format.

Class 12 makes the base Compose service local-only, keeps PostgreSQL on the internal network, and removes host directory and Docker socket mounts. The HTTPS override publishes the TLS entry point and closes the direct application port.

## Tests

```sh
# Regression tests that do not require a database:
python3 -m venv .venv
.venv/bin/pip install -r web/requirements.txt
.venv/bin/python -m unittest discover -s tests -v

# Actual role access through HTTPS:
python3 scripts/smoke_https.py

# Integration tests for the dedicated teaching database only:
docker cp tests notesapp-course-web-1:/tmp/tests
docker exec -e NOTESAPP_TEST_DATABASE=1 notesapp-course-web-1 python /tmp/tests/integration_comments.py
docker exec -e NOTESAPP_TEST_DATABASE=1 notesapp-course-web-1 python /tmp/tests/integration_migration.py
docker exec -e NOTESAPP_TEST_DATABASE=1 notesapp-course-web-1 python /tmp/tests/integration_passwords.py
```

Comment tests create and remove dedicated records. Rollback tests temporarily change two seed comments and restore them in finally blocks.
Password tests retain migrated alice/admin state and remove temporary test accounts. On repeated runs, alice_was_legacy may be false; evidence from the first run is in `docs/evidence/password-migration.json`.
The image experiment also requires `labs/session03/requirements.txt`; see its README for complete instructions.
These checks were executed locally; no GitHub CI execution is claimed.

## Recorded verification

- Seven unit tests passed: nonce behavior, Unicode/NULL, authentication failure, ciphertext relocation, HMAC modification, and password migration, salting and rehashing.
- All 60 initial comments were encrypted; repeated migration changed zero rows. Wrong keys and later corruption both verified transaction rollback.
- Student dashboard and own-record API, teacher page and export, and administrator page returned HTTP 200 through actual HTTPS access.
- Original port 8080 closed; port 80 redirected; port 443 worked; nginx configuration passed validation.
- Dictionary recovery and speed measurements for synthetic teaching accounts were actually measured; see the two audit reports.

## Submission scope and remaining classroom activities

Implementation and reproducible analysis are complete. No group discussion, prediction answers, signed ethics charter or classroom presentation is claimed.
Raw packet captures are kept locally. The [Class 5 report](class5-lab-report.md) documents the measured results and includes selected TLS and certificate evidence.
The Project 1 outline can be used for the course presentation. Risk scores are analytical judgments and may be adjusted after group discussion.

The Class 7 JWT fix and Class 8 grade API ownership check address two issues from the original baseline. The threat model records the baseline and the remaining broader access-control and application risks.
Course encryption measures do not establish production security; see Project 1 for residual risks.
