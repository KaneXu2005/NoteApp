# NotesApp Security Audit Report

**Lab 1: Traffic in Transit | Lab 2: Finding 1**

EPITA Computer Security | Class 5: HTTPS & Passwords

Author: Xu Jiexiang | Student ID: 2023901702 | Date: 22 October 2026

Chang’an University, School of Information Engineering

Program: Artificial Intelligence (Sino-foreign Joint Program)

## Audit conclusions

The HTTP login capture exposes the test username and password in plaintext, a High-severity finding. After HTTPS was introduced through nginx, the displayed stream contained encrypted bytes rather than readable login fields. The localhost certificate has the same subject and issuer, and the browser still displays a security warning.

## Objectives and scope

Audit the local NotesApp transport: identify credential exposure, explain the HTTPS deployment, compare network evidence, and assess certificate trust. Lab 2 Finding 1 adds an offline dictionary audit of unsalted MD5 hashes for six synthetic accounts. Argon2 migration and performance benchmarking are outside this report’s scope.

| Item | Experiment record |
| --- | --- |
| Application stack | NotesApp, Flask, PostgreSQL, Docker Compose and nginx |
| Capture and browser | Wireshark; Windows loopback capture adapter; Microsoft Edge |
| HTTP target and account | http://localhost:8080/login using the teaching administrator account |
| HTTPS page evidence | https://localhost/dashboard; signed in as student alice |
| Evidence | HTTP stream, encrypted TLS stream, localhost and GitHub certificates |

## Key findings

| Reference | Assessment |
| --- | --- |
| Finding 1 | HTTP exposes credentials. Severity: High. A traffic observer could use captured credentials to impersonate a user; administrator access increases the impact. |
| HTTPS verification | No readable login credentials appear in the displayed HTTPS stream, consistent with TLS encryption. |
| Finding 2 | A self-signed certificate can support encryption but does not, by default, provide browser-trusted server authentication. |

## 1. Plaintext credentials over HTTP

### Method and observations

A local teaching login over HTTP exposed the submitted username and password in readable form. The POST /login response was HTTP 302, showing that the application processed the request. The transport finding is based on the visible form fields.

### Risk and remediation

An attacker with access to the traffic path, a controlled proxy or network device, or local packet-capture privileges could observe this data. Merely sharing a Wi-Fi network does not automatically grant access to every other user’s traffic.

Severity: High. Exposed administrator credentials create an impersonation risk, and the same transport may expose session material. Enable correctly validated TLS between the browser and service entry point, and close any directly published application port that bypasses TLS.

## 2. HTTPS deployment and verification

### Deployment and acceptance checks

Configure nginx with a self-signed localhost certificate and its private key. nginx terminates TLS on port 443 and proxies requests to web:5000 inside Docker. Port 80 redirects to HTTPS with status 301. The Compose override uses ports: !reset [] to remove the original web port 8080 publication.

Acceptance checks should verify HTTPS access, the HTTP-to-HTTPS redirect, and failure to connect to port 8080. An HTTPS page alone does not prove that all plaintext entry points have been closed.

### Capture results

Capture an HTTPS login and inspect Follow TCP Stream. Figure 1a contains encrypted bytes; the packet details identify Transport Layer Security in Figure 1b. Without TLS session keys, the login form cannot be read directly from this stream.

![Encrypted HTTPS TCP stream](evidence/class5-lab-report/figure-2.png)

*Figure 1a. HTTPS TCP stream excerpt with no readable login fields.*

![TLS packet details](evidence/class5-lab-report/figure-3.png)

*Figure 1b. Packet details identify Transport Layer Security.*

| Comparison | HTTP evidence | HTTPS evidence |
| --- | --- | --- |
| Readable content | Request path, headers and password | Encrypted bytes; no readable login form |
| Inspection | Follow HTTP Stream | Follow TCP Stream; TLS in packet details |
| Conclusion | Credentials exposed in this stream | Consistent with transport encryption |

Account distinction: the HTTP capture uses admin; the HTTPS certificate screenshot shows alice. These illustrate transport differences and are not a controlled same-account comparison.

## 3. Certificates and server identity

Inspect the subject and issuer fields in the browser certificate viewer for localhost and github.com. The following English transcriptions reproduce the identity fields from the original certificate screenshots. The source screenshots are available for [localhost](evidence/class5-lab-report/localhost-certificate.png) and [GitHub](evidence/class5-lab-report/github-certificate.png).

### Localhost certificate identity fields

| Field | Subject | Issuer |
| --- | --- | --- |
| Common name CN | localhost | localhost |
| Organization O | Not part of the certificate | Not part of the certificate |
| Organizational unit OU | Not part of the certificate | Not part of the certificate |

### GitHub certificate identity fields

| Field | Subject | Issuer |
| --- | --- | --- |
| Common name CN | github.com | Sectigo Public Server Authentication CA DV E36 |
| Organization O | Not part of the certificate | Sectigo Limited |
| Organizational unit OU | Not part of the certificate | Not part of the certificate |

| Field | localhost | github.com |
| --- | --- | --- |
| Subject CN | localhost | github.com |
| Issuer CN | localhost | Sectigo Public Server Authentication CA DV E36 |
| Issuer organization | Not listed | Sectigo Limited |
| Trust meaning | Self-signed; no default trusted chain | Public CA issuance; full browser validation still required |

Although localhost uses HTTPS, the browser marks it as unsafe. The matching subject and issuer are consistent with a self-signed certificate lacking a trusted chain; these fields alone cannot rule out other validation errors. For GitHub, the browser must still validate the hostname, validity period and chain, not just the issuer’s name.

Verdict: encryption protects content in transit; certificate validation authenticates the intended server. An encrypted connection alone does not establish that the peer is trustworthy.

## 4. Transit audit summary

NOTESAPP TRANSIT AUDIT

Author: Xu Jiexiang | Date: 22 October 2026

### Finding 1: Login over plain HTTP

The local HTTP login request showed readable administrator test credentials.

Who can read it: an observer with access to the traffic path or local packet capture. Severity: High, because captured credentials can enable impersonation. Fix: terminate TLS at nginx, remove the direct HTTP port and redirect port 80 to HTTPS.

### Verification: HTTPS

Password readable in the displayed HTTPS capture: No. Figure 1 shows encrypted TCP stream contents and TLS in the packet details. This supports protection of the captured exchange. HTTPS does not hide passwords from the legitimate browser or application and does not fix unrelated application flaws.

### Finding 2: Certificate trust

GitHub issuer: Sectigo Public Server Authentication CA DV E36, Sectigo Limited. NotesApp issuer: localhost, matching its subject CN. The local certificate lacks a chain to a CA trusted by the browser by default.

Observed state: NotesApp is accessible over HTTPS using a self-signed localhost certificate, while the browser still displays a warning. Encryption and trusted server authentication are distinct properties.

### Conclusions and environment restoration

The evidence demonstrates readable HTTP credentials, an encrypted HTTPS stream and contrasting certificate identities. Port closure and redirection require separate connection checks. To resume later HTTP teaching exercises, the following commands stop the HTTPS stack and start the base stack without deleting the pgdata volume:

```bash
docker compose -f docker-compose.yml \
  -f docker-compose.https.yml down
docker compose up -d
```

*Task reference: EPITA Computer Security, Class 5, Lab 1: Traffic in transit audit https://kristenpire.github.io/epita-security-labs/class5/https-lab/*

## 5. Lab 2 Finding 1: Unsalted MD5

Objective: assess resistance to offline dictionary guessing for six synthetic accounts stored with unsalted MD5.

### Method and execution

The historical audit recovered four of six synthetic passwords. The program displayed 0.0 ms at its reporting precision, which cannot support a reliable guesses-per-second estimate.

### Risk analysis and remediation

The four recovered passwords were covered by the teaching wordlist. The two remaining accounts illustrate why the result depends on the candidate set.

Severity: High. MD5 is fast, and without salts one candidate hash can be compared against multiple accounts. Use unique random salts with Argon2id and long, unpredictable passwords. This attack exploits fast offline guessing, not hash collisions.

### Finding 1 summary

Recovered: 4/6 synthetic accounts. Displayed time: 0.0 ms. Unrecovered: marie and raj. Recommended fix: unique salts and Argon2id. No Argon2 migration or speed measurement is claimed here.

Course reference: [Class 5 password storage audit](https://kristenpire.github.io/epita-security-labs/class5/password-audit/).
