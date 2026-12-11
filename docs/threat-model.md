# Project 1 NotesApp Threat Model and Risk Analysis

**Author:** Xu Jiexiang. **Analysis date:** 2026-10-22.
This is an individual completion record; no group participation or classroom presentation is claimed.
Based on Session 02 pages 33-34 and Session 03 page 31.
The baseline is the original application at fork commit `1c83e42`; changes made during the course are listed separately.
This report draws on source inspection, normal account access and isolated experiments. It **does not establish that every listed vulnerability was successfully exploited**.

## 1. Assets and roles

| Asset | Properties to protect |
|---|---|
| Grades, teacher comments, student and course relationships | Confidentiality and integrity |
| Passwords, session cookies, JWTs and roles | Authenticity and authorization boundaries |
| Database, application and Docker host | Availability and least privilege |
| Export files and operation logs | Integrity and traceability |
| AES and HMAC keys, TLS private keys | Confidentiality and recoverability |

Students should read only their own grades; teachers should manage only their own courses; administrators manage users and courses.
In the actual code, the administrator page only lists courses and has no routes for creating, updating or deleting them. The role description in the slides must not be mistaken for implemented functionality.
External input is untrusted, and a valid account does not authorize access to every record.

## 2. Numbered data flow diagram of the original baseline

```mermaid
flowchart LR
  subgraph clients[User devices]
    S[Student browser]
    T[Teacher browser]
    A[Admin browser]
    B[Shared browser requests and responses]
  end
  subgraph server[Docker application zone]
    W[Flask app]
    X[System shell and ping]
    L[(Local logs)]
  end
  D[(PostgreSQL)]
  H[Docker host and socket and project directory]
  E[Client with access to published host ports]
  S -->|F01 TB1 Login| W
  T -->|F02 TB1 Login| W
  A -->|F03 TB1 Login| W
  W -->|F04 TB2 Authentication query| D
  D -->|F05 TB2 Authentication result| W
  W -->|F06 TB1 Login response| B
  S -->|F07 TB1 Read grades| W
  T -->|F08 TB1 Manage grades and export| W
  A -->|F09 TB1 Administration and diagnostics| W
  B -->|F10 TB1 Public requests| W
  W -->|F11 TB2 Business SQL| D
  D -->|F12 TB2 Rows and write results| W
  W -->|F13 TB1 Pages and JSON and CSV| B
  W -->|F14 TB3 Command| X
  X -->|F15 TB3 Output| W
  W -->|F16 Log writes| L
  E <-->|F17 TB4 Direct database access| D
  W <-.->|F18 TB5 Mounted access capability| H
```

**TB1:** Identity and network boundary between user devices and the application service.
**TB2:** Credentials, SQL and privilege boundary between the application process and database service.
**TB3:** Interpretation boundary where application data becomes shell instructions; this does not imply that the shell runs under a separate OS account.
**TB4:** Boundary where Docker services are exposed to external clients through published host ports.
**TB5:** Privilege boundary between the container and Docker host.
F16 is persistent data flow within the same container. File permissions form an access control boundary; it is not drawn as a separate network boundary.
F17 represents a bidirectional database protocol exchange. F18 is a potential channel enabled by configuration; **the Docker socket was not invoked during the experiments**.

## 3. Data flow inventory and source evidence

| ID | Sender to receiver and data crossing the boundary | Source location by function to avoid line number drift |
|---|---|---|
| F01 | Student to Flask: POST /login, username and password | `web/app.py:login` |
| F02 | Teacher to Flask: the same login form | `login` |
| F03 | Admin to Flask: the same login form | `login` |
| F04 | Flask to DB: SELECT with concatenated username and original baseline password | `login` |
| F05 | DB to Flask: user ID, username and role; the updated version also retrieves the password hash | `login` |
| F06 | Flask to browser: login HTML, errors or 302 with a signed session cookie; JWT stored in the session | `login`, `make_jwt` |
| F07 | Student to Flask: GET /dashboard and GET /api/notes/id, cookie or Bearer JWT | `dashboard`, `api_notes` |
| F08 | Teacher to Flask: GET /teacher, GET /export.csv?class_id=..., POST /grades with ID, grade and comment | `teacher`, `export_csv`, `grades` |
| F09 | Admin to Flask: GET /admin, POST /admin/users with user fields, POST /admin/ping with host | `admin`, `admin_users`, `admin_ping` |
| F10 | Browser to Flask: GET /, /login, /logout, /healthz and /static/style.css | `index`, `logout`, `healthz`, Flask static |
| F11 | Flask to DB: grade, course and user queries; grade and user changes; health connection checks | `get_db` and business functions |
| F12 | DB to Flask: grades, comments, course and user lists, execution results or exceptions | Same as F11 |
| F13 | Flask to browser: pages, role badges, plaintext business JSON and CSV, errors and redirects; JWT in dashboard JavaScript | Templates, `api_notes`, `export_csv` |
| F14 | Flask to shell/ping: a command concatenated from host; ping may send ICMP to the specified host | `admin_ping` |
| F15 | Shell/ping to Flask: standard output, errors or timeouts, then returned through F13 | `admin_ping` |
| F16 | Flask to log file: login, grade operation and diagnostic records | `log`, `web/Dockerfile` |
| F17 | Network client to and from DB: port 5432 published by original Compose, database authentication and SQL | `docker-compose.yml:db.ports` |
| F18 | Flask container to and from host: Docker socket API and project file access capability | `docker-compose.yml:web.volumes` |

## 4. First STRIDE table covering all six categories for each flow

S = Spoofing, T = Tampering, R = Repudiation, I = Information disclosure, D = Denial of service, E = Elevation of privilege.
The table lists possible threats. An entry stating no direct action means that the flow itself does not perform that sensitive operation; it does not establish system security.

| Flow | S | T | R | I | D | E |
|---|---|---|---|---|---|---|
| F01 | Guess or steal a student password | Modify login fields | Insufficient login attribution | HTTP exposes passwords | No rate limit allows resource exhaustion | Weak tokens permit subsequent unauthorized access |
| F02 | Impersonate a teacher | Modify login fields | Teacher denies a login | Password or session disclosure in transit | Repeated authentication consumes resources | Obtain teacher write privileges |
| F03 | Impersonate an administrator | Modify login fields | Insufficient attribution of admin operations | Admin credential disclosure | Repeated authentication | Obtain administrative privileges |
| F04 | Shared DB credentials have excessive scope | SQL concatenation changes query semantics | No independent DB audit | Exceptions disclose SQL details | Expensive or malformed queries | Query exceeds the authentication purpose |
| F05 | Replaced or compromised DB returns a false identity | Modify returned roles | No independent result provenance | Identity field disclosure | Missing DB response causes waiting | Accept a malicious role |
| F06 | Weak session key supports false identities | Modify HTTP responses in transit | Login logs can be altered | Cookie or JWT disclosure in transit | Block responses | Forge a role session |
| F07 | API accepts unsigned JWTs | Change a record ID | No audit of individual record reads | API does not verify grade ownership | Requests lack pagination or rate limits | Ordinary user bypasses record permissions |
| F08 | Stolen teacher session | Write arbitrary record IDs; missing CSRF protection | Logs lack previous and new values | Read and export all classes | Large exports or comments exhaust resources | Teacher course ownership is not checked |
| F09 | Stolen administrator session | Admin forms lack CSRF protection | User changes lack business audit logs | User and course data disclosure | Repeated diagnostic or admin requests | host enters a shell command |
| F10 | A fake site induces login | Modify CSS or pages in transit | No separate logout or health audit | health returns DB errors directly | Repeated health requests establish connections | Public flow has no direct authorized write |
| F11 | Shared DB identity lacks user distinction | DB role can write excessive data | No business level DB audit | Overly broad queries | Exhaust DB connections or locks | No record or course scope restrictions |
| F12 | Compromised DB returns false results | Modify grades or comments | No signed result history | Read plaintext grades or comments | Large result sets exhaust memory | Malicious comments become scripts in pages |
| F13 | Fake response or export impersonates server | Original CSV lacks authentication; comments are unescaped | Original export cannot prove its origin | Display other users' grades; expose JWT to JavaScript | Large results exhaust browser resources | Stored XSS uses the signed in user's privileges |
| F14 | Execute through a stolen admin identity | host concatenation enters the shell | Diagnostics do not prove complete command effects | Commands read files or secrets | Exhaust subprocess or network resources | Execute arbitrary commands in a root container |
| F15 | Controlled subprocess returns false output | Forge output | No trusted result signature | Command output discloses sensitive information | Large output consumes memory | Escaped text output has no direct execution action |
| F16 | Forge the event actor in logs | File permissions allow modification | Logs can be deleted or changed and lack complete change values | Disclose usernames or diagnostic information | No rotation allows disk exhaustion | Logs do not directly grant privileges |
| F17 | Known DB credentials impersonate a database user | Modify DB while bypassing the app | No application operation record | Read passwords and comments directly | Exhaust SQL or connection resources | Initialization DB account has excessive privileges |
| F18 | Container impersonates a trusted host client | Modify mounted project or control containers | Host operations are not attributed to business users | Disclose host files or other container data | Control or stop other containers | Docker socket crosses container isolation |

## 5. Risk scoring

This is a qualitative ranking for the **original application exposed through default Compose**, not attack frequency statistics.
Likelihood L: 1 = strong prerequisites, 2 = an account or reachable network is required, 3 = low barrier.
Impact I: 1 = minor local effect, 2 = one account or part of the business, 3 = bulk sensitive data, critical writes or host access.
R = L x I. Scores 1-2 are low, 3-4 medium and 6-9 high. Ties prioritize attack chain entry points and scope of impact.

| ID | STRIDE and flows | Specific threat | L | I | R | Recommended remediation |
|---|---|---|---:|---:|---:|---|
| R01 | T/E, F04 | Concatenated login SQL changes the query | 3 | 3 | 9 | Parameterized SQL and least privilege DB access |
| R02 | S/E, F06-07 | Unsigned JWT or weak signing secret enables impersonation | 3 | 3 | 9 | Fix allowed algorithms; verify signature and time; use strong random secrets |
| R03 | I/E, F07-08, F11-13 | API and teacher reads or writes omit resource ownership checks | 3 | 3 | 9 | Check student or teacher relationships to the course and record on every access |
| R04 | I/S, F01-06 | HTTP exposes passwords and sessions | 2 | 3 | 6 | HTTPS, certificate validation and closure of bypass ports |
| R05 | I, F12, F17 | Stolen DB directly exposes passwords and comments | 2 | 3 | 6 | Argon2id passwords, AES-GCM comments, separate keys from backups |
| R06 | T/E, F12-13 | Stored XSS in comments | 2 | 3 | 6 | Preserve template escaping and define a rich text allowlist |
| R07 | T/E, F14, F18 | Admin command injection combined with the host socket | 2 | 3 | 6 | Avoid shell execution, validate arguments, remove socket, run as non-root |
| R08 | T, F08-09 | CSRF changes grades or users | 2 | 3 | 6 | CSRF tokens, Origin checks and appropriate cookie policies |
| R09 | R, F16 | Missing or modified logs prevent tracing changes | 2 | 2 | 4 | Protected audit logs with actor, target, previous and new values |
| R10 | D, F01, F10-11, F16 | Authentication, DB, exports or logs exhaust resources | 2 | 2 | 4 | Rate limits, size limits, timeouts, pagination and rotation |
| R11 | T/R, F13 | Recipient cannot verify whether CSV was changed | 2 | 2 | 4 | HMAC and a trusted verifier; signatures for public verification |
| R12 | I/T/E, F17 | Published DB port and known teaching credentials are abused | 2 | 3 | 6 | Do not publish DB; restrict network and account privileges; change credentials |

### Top three remediations and acceptance criteria

1. **R01 SQL injection:** parameterize the username query. Special characters must be treated literally and valid logins must still work. Class 5 explicitly leaves this for a later lesson, so it is recorded here and was not fixed early.
2. **R02 Impersonation:** reject `alg:none` and strictly verify algorithm, signature and validity. Reject unsigned, expired and incorrectly signed tokens. Class 7 subsequently added JWT verification.
3. **R03 Unauthorized resource access:** apply record and course ownership checks to the API, teacher lists, updates and exports. Roles and courses must be isolated while legitimate access continues to work. Class 8 subsequently added the student ownership check to the individual grade endpoint. Wider teacher and course scoping remain separate concerns.

## 6. Boundaries after course changes and remaining risks

```mermaid
flowchart LR
  B[Browser] -->|TB1: HTTPS 443 / HTTP 80 redirect| N[nginx TLS termination]
  N -->|Internal HTTP 5000| W[Flask]
  W -->|TB2: SQL and encrypted comments and password hashes| D[(PostgreSQL)]
  W -->|Decrypted business responses and HMAC CSV| N
  N -->|HTTPS| B
  K[Local .env keys] -.->|Injected at deployment| W
  C[Local TLS private key] -.->|Read only mount| N
```

| Control | Result | Limitation |
|---|---|---|
| AES-GCM comments | All 60 seed comments encrypted; AAD binds record ID; tampering rejected | Grades and names remain plaintext; running app can still decrypt |
| Export HMAC | Original file validates; modified file fails | Content remains plaintext; valid old files can be replayed |
| HTTPS | TLS capture contains no plaintext test password; port 8080 no longer published | Self-signed certificate requires explicit local trust; internal HTTP depends on isolation |
| Argon2id | alice migrates on login; wrong passwords do not migrate; new users are hashed immediately | Dormant legacy users remain plaintext; weak passwords can still be guessed |
| Lab Compose override | DB not published; no host or socket mount; nginx bound to loopback | Class 12 later made the isolated configuration the default |

Key files must remain outside Git. Application environment, host access and key backups become additional protected assets.
Later Class 7 and Class 8 work addresses R02 and the student grade API part of R03. The original login query and the other risks listed above remain in scope for the threat model.

## 7. Three minute presentation outline

- 0:00-0:40: Introduce system roles and the grade, comment and credential assets. Explain the limits of implemented administrator course functions.
- 0:40-1:20: Show numbered flows and TB1/TB2, then the shell, direct DB access and host mount boundaries.
- 1:20-2:15: Explain STRIDE and L x I. Highlight SQL injection, token forgery and record access violations as priorities.
- 2:15-3:00: Present measured encryption, HMAC, HTTPS and Argon2 results, remaining risks and self-signed certificate limits.

This is an available presentation outline; no completed classroom presentation is claimed.
