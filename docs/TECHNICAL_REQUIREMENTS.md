# ARCOps: Technical Requirements

**Status: the eight decisions in section 10 were taken by the faculty advisor on 2026-09-13,
three of them amending the draft (TR-13, TR-16, TR-33); formal adoption of the whole document
is pending his read.** Every requirement below states a decision with its reasoning, made
against the functional requirements in [`REQUIREMENTS.md`](REQUIREMENTS.md) (FR-1 to FR-118)
and the constraints of the club's server.

| | |
|---|---|
| **Document status** | Decisions taken 2026-09-13; first build deployed the same day on the advisor's instruction; adoption pending his read |
| **Last revised** | 2026-09-13 |
| **Owner** | Nathaniel A. Frissell, W2NAF (faculty advisor), pending a project lead |
| **Adopted by** | {{NAME, CALLSIGN}} on {{YYYY-MM-DD}} |

---

## 0. How to read this document

**IDs.** Technical requirements are `TR-n`, a separate permanent series from the functional
`FR-n`. Each states a decision, the reasoning, the alternatives considered in a clause, and the
functional requirements it serves. Retire by marking `[RETIRED YYYY-MM-DD]`; never reuse a number.

**The recommendation stance.** Where a choice exists, this document recommends one option and
names the runner-up briefly. It does not survey. The alternatives are listed so that a later
session can see they were weighed, and so that the advisor can pick one of them instead by
saying so.

**Verification.** Facts about software versions, licenses, and the server were checked on
2026-09-13 and are tabulated in section 11 with their sources. Memory and throughput figures are
estimates from experience with the named components on comparable hosts and are marked as such;
the build measures them (TR-30).

---

## 1. What the stack must satisfy

Collected from the functional requirements and the server, so that every decision below can be
checked against a list.

| Constraint | Source | Consequence |
|---|---|---|
| 1 vCPU, 956 MB RAM, 496 MB swap, 20 GB free disk, one machine, no budget | the Nanode; NAF, 2026-09-13 | No container orchestrator, no JVM, no separate database server, no paid services. Everything that runs, runs on this box beside nginx and Postfix |
| Maintainable by undergraduates with turnover every few years | REQUIREMENTS §5.8 | Mainstream language and framework with long support windows, few moving parts, one way to do things, a local setup that takes an afternoon |
| GPL-3.0-or-later compatible | REQUIREMENTS §7 | Dependencies under MIT, BSD, Apache-2.0, LGPL, GPL-2.0-or-later, or GPL-3 |
| Documented API alongside the web interface, so a native app is an addition | FR-97 | One service layer, two thin clients (see TR-8 and the proposed amendment in section 10) |
| Installable PWA with web push | FR-96, FR-112 | Service worker, manifest, VAPID keys, a push library |
| Tagged, accessible PDFs of signed agreements | FR-23, FR-116 | An HTML-to-PDF renderer that emits PDF/UA |
| WYSIWYG editor that is itself accessible and GPL-compatible | FR-115, FR-116 | TinyMCE 8 (GPL-2+) or CKEditor 5 (GPL-2+); server-side sanitiser |
| WCAG 2.1 AA, verified in the build | FR-116, FR-117 | Server-rendered semantic HTML; axe-core in CI; a screen-reader gate before release |
| A secret encrypted at rest with a key outside the database | FR-32 | Symmetric encryption with a key in a root-only file on the server |
| Daily and hourly scheduled jobs whose health is visible | FR-14, FR-28, FR-72, FR-73, FR-93 | systemd timers and a job-run table; no queue broker |
| Outbound mail to localhost:25, no credential | REQUIREMENTS §6, decided | SMTP backend pointed at the loopback |
| FCC ULS license data, no more than a day stale | FR-14 | The FCC's own bulk files, imported daily into a local table that answers every lookup instantly (TR-13) |
| Every action works without email | FR-103 to FR-108 | No flow may be gated on a delivery callback |
| All times UTC in storage, dual display | REQUIREMENTS §5.9 | Timezone-aware datetimes; `zoneinfo` |
| Club-specific facts are configuration | REQUIREMENTS §1.5 | A settings model in the database seeded from a file; agreement texts loaded at deploy from the private repository |
| Nightly backup off the box, restore rehearsed, at no cost | REQUIREMENTS §4.4 | Encrypted dump pulled by a campus machine (TR-22) |

---

## 2. Architecture in one picture

```
                 Cloudflare (DNS, TLS at the edge, proxy)
                                |
   ---------------------------- the Nanode ------------------------------
   |  nginx :443  (TLS to Cloudflare, static files, security headers,   |
   |               rate limits, /healthz)                                |
   |     |  unix socket                                                   |
   |  gunicorn (2 workers) -> Django application                         |
   |     |         |                 |                                    |
   |  SQLite (WAL) | media/ (signed-agreement PDFs)                       |
   |               |                                                      |
   |  systemd timers -> `manage.py <job>` (ULS sync, reminders, warnings, |
   |                    expiry notices, digest, retention, backup)        |
   |               |                                                      |
   |  Postfix :25 (loopback only) + OpenDKIM  -> the internet             |
   |  environment file, root-owned, outside the checkout                  |
   |    (SECRET_KEY, field key, VAPID keys)                               |
   -----------------------------------------------------------------------
                 |                                    ^
     web push to members' browsers          nightly encrypted backup,
     (VAPID, best effort)                   pulled by a campus machine
```

One process tree, one database file, one deploy script. The parts a student must understand to
fix the site at 2 a.m. are nginx, gunicorn, Django, SQLite, and systemd, and every one of them
has a decade of documentation.

---

## 3. Platform decisions

- **TR-1 Language and framework: Python 3.12+ and Django 5.2 LTS**, moving to 6.2 LTS when it
  ships (April 2027) and 5.2 nears its April 2028 end of support. *Why:* Django ships the
  parts this application is mostly made of (accounts, sessions, permissions, forms, admin, ORM,
  migrations, CSRF and security middleware, email, timezone handling), so students build the
  club's logic and not the plumbing; it is the most-taught Python web framework; the club's
  other software is Python; the server runs Python 3.14, which 5.2.8+ supports. *Considered:*
  Flask (fewer batteries; every one of those parts becomes a choice), FastAPI (excellent API,
  thin on the rest), Rails/Laravel (a second language for the club to know). Serves: §5.8, §7.
- **TR-2 Datastore: SQLite in WAL mode**, one file under the deployment's own writable
  directory, accessed only by the application. *Why:* the club has tens of members and a few hundred writes on a
  contest day; SQLite handles orders of magnitude more; it needs no server process, no memory
  of its own, no administration; a backup is one file; a rebuild is a copy. Django's ORM keeps
  the door to PostgreSQL open if the club ever outgrows it. *Considered:* PostgreSQL (the right
  answer at ten times the load, and 100–200 MB of the box's memory now). Serves: §5.2, §4.4.
- **TR-3 Application server: gunicorn**, two synchronous workers, a unix socket, behind the
  existing nginx, as a systemd service (`ops-web.service`). *Why:* the standard pairing; two
  workers fit the budget (TR-30) and are plenty for the club's concurrency. *Considered:*
  uvicorn/ASGI (no async need in v1; add if server-sent events are wanted later).
- **TR-4 Front end: server-rendered Django templates, progressively enhanced with htmx** and
  a small amount of plain JavaScript; **no single-page framework**. *Why:* server-rendered
  semantic HTML is the shortest path to WCAG AA and screen-reader correctness (FR-116); it
  needs no build toolchain, so a student edits a template and reloads; htmx gives the roster
  its in-place updates (a slot changing state, a sign-up landing) with a few attributes.
  *Considered:* React/Vue SPA (a second toolchain, a second language, and accessibility that
  must be re-earned component by component; the API still exists without it, see TR-8).
  Serves: FR-65, FR-116, §5.8.
- **TR-5 CSS: a small semantic base stylesheet plus project CSS**, with color tokens and a
  dark mode; the base is Pico CSS (MIT) or equivalent classless framework. *Why:* accessible
  defaults for forms and tables out of the box; no utility-class build step. Color-blind-safe
  palette and text-plus-icon status (FR-62) are project CSS.
- **TR-6 PWA: a web app manifest and a hand-written service worker** that caches the shell and
  the member's own schedule for offline reading (FR-96); no framework. Installable on Android,
  desktop, and iOS (home-screen install required on iOS for push).
- **TR-7 Web push: `pywebpush` with VAPID keys** generated once on the server and kept in the
  env file (TR-19); subscriptions stored per device (FR-112); delivery best effort, failures
  logged and never retried. Serves: FR-112, FR-114.
- **TR-8 API: Django Ninja**, generating OpenAPI, mounted at `/api/v1/`, using session
  authentication for the web and token authentication for a future native client. Both the
  templates and the API call **one service layer** (plain Python modules per domain: accounts,
  events, credentials, comms) so that the rules live once. *Why:* Ninja is small,
  type-annotated, and documents itself; the service layer is what makes "a native app is an
  addition" true without forcing the web UI to be an API client. *Considered:* Django REST
  Framework (heavier, more ceremony). Serves: FR-97, and see the amendment in section 10.
- **TR-9 Rich text: TinyMCE 8 under its GPL-2.0-or-later option** (`license_key: 'gpl'`),
  self-hosted from the repository's static files, configured to the FR-115 feature set (three
  heading levels, lists, links, emphasis, simple tables) with accessibility checking on; all
  saved HTML passed through **nh3** (an allow-list sanitiser) on save and again on render.
  *Why:* TinyMCE's accessibility work is mature and its GPL option is compatible with this
  repository's license; nh3 is the maintained successor to bleach. *Considered:* CKEditor 5
  (also GPL-2+, equally capable; the choice between the two is taste, and either satisfies
  FR-115 and FR-116). Serves: FR-115, FR-116.
  *As built (2026-09-15):* `django-tinymce` 4.1.0, which bundles **TinyMCE 6.8.4 under the MIT
  license** (no license key), self-hosted from the package's static files; the FR-115 feature
  set as above; the premium accessibility checker is not available, so `static/js/richtext-check.js`
  warns beneath the editor when a heading level is skipped. The saved HTML goes through nh3.
- **TR-10 PDF: WeasyPrint** rendering the signed agreement from an HTML template with
  `pdf_variant='pdf/ua-1'` and `pdf_tags=True`, so the document is tagged (FR-116). WeasyPrint
  states that conformance is the author's to verify, so the template is checked once with a
  PDF/UA validator by hand and re-checked when it changes.

  **Nothing decorative may be drawn as text.** WeasyPrint lays rotated text into the text layer
  glyph by glyph, so a watermark written as HTML text — or as SVG `<text>` — threads itself
  through the content a letter at a time for anyone extracting or narrating the document. The
  standing watermark is therefore glyph **outlines** (fontTools, already a dependency of the
  renderer) over an image, both of which carry no text at all. Checked by rendering a real
  agreement and reading it back with `pdftotext` (2026-09-20). *Why:* the agreement is already HTML
  (FR-21), so one template serves the screen and the PDF. *Considered:* ReportLab (a second
  layout language). Serves: FR-23, FR-116.
- **TR-11 Scheduled jobs: systemd timers running Django management commands**, one per job,
  each writing a row to a `job_runs` table (started, finished, outcome, counts) that the FR-93
  status page reads and that a `jobs:stale` check alerts on. Jobs: `uls:sync` (daily),
  `notify:reminders` and `notify:warnings` (every 15 minutes), `agreements:expiry` (daily),
  `digest:weekly`, `retention:apply` (daily), `backup:nightly`. *Why:* no broker, no worker
  process, no memory; visible in `systemctl list-timers` and in `deploy/run-remote.sh status`.
  *Considered:* Celery + Redis (a second and third process on a 1 GB box), django-q2/huey
  (workable, but a worker process for a handful of daily jobs). Serves: FR-14, FR-72, FR-73,
  FR-28, FR-79, FR-93, §4.3.
- **TR-12 Email: Django's SMTP backend to `localhost:25`**, no authentication, no TLS on the
  loopback; messages built as multipart (HTML plus a generated text alternative via
  `html2text`); `List-Unsubscribe` and `List-Unsubscribe-Post` headers on list mail (FR-81);
  `Reply-To` per FR-69. An outbox table records every message and its state (FR-105). Serves:
  §6 of REQUIREMENTS (decided), FR-69 to FR-82, FR-105.
- **TR-13 FCC license data: the FCC's ULS bulk files, imported into a local table.** The
  application keeps its own table of every US amateur license (callsign, licensee name, operator
  class, status, grant and expiry dates, FRN) built from the FCC's weekly complete Amateur file
  (`l_amat.zip`, 198 MB compressed, produced Sundays) and kept current by the daily transaction
  files (`l_am_<day>.zip`, tens of kilobytes), both streamed from the pipe-delimited `HD`, `AM`,
  and `EN` records without ever holding the file in memory. The staging table is then walked a
  slice at a time, each slice read in full before the winners in it are written: SQLite refuses
  a write on a connection whose own read cursor is still open, and this database opens its
  transactions in IMMEDIATE mode, so streaming the walk while writing failed the weekly import
  with *database is locked* thirty-three minutes in (2026-09-19). No other process was involved;
  the import was blocking itself, which is why the busy timeout never helped. `uls:sync` (TR-11) applies the daily
  file each night and the full file each week. Every lookup the application makes, at
  registration (FR-4), on a callsign change (FR-102), and in the nightly credential refresh
  (FR-14), is a local query and therefore instant and free of any third party; a callsign not
  yet in the table is *unverified* until the next import, which is what FR-4 and FR-102 already
  say. Disk: roughly 150–250 MB for the table and the current archive (estimate). CPU: a few
  minutes a week on one core. *Why (the advisor's decision, 2026-09-13):* no dependence on a
  donation-run hobby service for a credential that gates who may operate. *Considered:*
  callook.info (JSON, no key, maintained by W1JDD; the draft's proposal; kept in mind as an
  optional on-demand check if a grant hours old ever needs confirming before the nightly import),
  QRZ XML (subscription), HamQTH. The record layout is confirmed against the FCC's public access
  file definitions by the developer who implements it. Serves: FR-4, FR-14, FR-16, FR-102.

- **TR-14 Time: timezone-aware UTC everywhere in storage and logic** (`USE_TZ = True`),
  `zoneinfo` for display in the event's zone; slot boundaries are stored instants and never
  shift at a daylight-saving change. Serves: §5.9.

---

## 4. Security decisions

- **TR-15 Authentication: `django-allauth` (MIT) for accounts and sign-in, with Argon2 password
  hashing**; the account's identifier is `public_id`, a key nobody types, and a person signs in with any address they have confirmed; Django's password validators plus a
  breached-password check against the Have I Been Pwned range API (k-anonymity: five characters
  of the hash leave the server, the password never does); one-time temporary passwords (FR-7)
  and single-use signed tokens (FR-100) built on Django's signing with expiry. *Why allauth:* it
  carries the whole account surface (sign-in, reset, email management) and the MFA module TR-16
  needs, maintained and current (65.19, September 2026). Serves: §2.6, FR-7, FR-99, FR-100,
  FR-107.
- **TR-16 Second factor and passkeys: both built in v1, optional by default, requirable per
  access group.** allauth's MFA module provides TOTP (any authenticator app), WebAuthn
  **passkeys** as a second factor, **passwordless sign-in by passkey**, and recovery codes. A
  member enrolls either or both from the profile page. A sysadmin setting (FR-89) marks, per
  access group, whether a second factor is **required**; the
  shipped default requires none, and a level switched to required gives its holders a grace
  period with a banner before sign-in is blocked. A passkey-only account has no password to
  forget; FR-107's reset path still works for accounts that have one.

  **Built 2026-09-20, and one thing had to be taken off the library.** Its login stages ask for a
  second factor as soon as an account holds any enrolled authenticator, so a passkey counted as
  one. `apps/accounts/mfa.py` replaces that stage through the adapter's `get_login_stages`, and
  it fires when `user.two_factor_enabled` is set or the club requires it of the account's group
  (§2.6). Everything else stays the library's: enrollment, the recovery codes, the second-step
  form, and the reauthentication that raising a level uses (TR-17). The second-step page is the
  library's view with two facts added, so the template can lead with the method the account
  holds; the ordering is ours because the library has no per-user notion of a primary factor.

  > Implement totp and passkey now, but make optional. Add the ability to turn on required for
  > certain permission levels. Also allow for password less login using passkeys.
  > — NAF, 2026-09-13

  *Considered:* `django-otp` alone (TOTP only; the draft's proposal), hand-rolled WebAuthn on
  `py_webauthn` (more code for the club to own). Serves: §2.6, §5.7.

- **TR-17 Sessions and re-authentication**: server-side sessions in the database; 14-day
  "remember this device" and a 12-hour idle timeout otherwise. Cookies `Secure`, `HttpOnly`,
  `SameSite=Lax`.

  **One screen confirms it is you, and three things ask for it**: enrolling or removing a second
  factor (TR-16), **raising the level a session acts at** (§2.1), and **viewing the computer
  password** (FR-33), which until 2026-09-20 checked a password in a box of its own and so knew
  nothing of passkeys.

  **What it offers is a password or a passkey**, never an authenticator code: the adapter drops
  the authenticator entry, and it alone, from the library's list of reauthentication methods —
  that entry is what used to advertise "Use authenticator app or code" on a page that has
  already established who you are (§2.6).

  **The passkey stays in that list** and is taken out of what the page draws instead. The
  library's own reauthentication views refuse any path not among the advertised methods, so
  dropping the passkey from the list to keep a second link off the page also took the webauthn
  view out of that check: the browser raised its prompt and the credential came back to a view
  that redirected instead of verifying it (2026-09-20). The list says *which pages may confirm*;
  what a page shows is the template's business. It is laid out like the sign-in page: the password box with a solid Confirm,
  the passkey outlined beneath.

  **A confirmation is spent by the act it was given for** (`apps/accounts/reauth.py`). The
  library's `did_recently_authenticate` is true for five minutes after any authentication,
  signing in included, and stays true however many guarded acts happen in that window. Two
  conditions are added on top of it: the most recent authentication record must carry the
  library's own `reauthenticated` mark, so a sign-in never counts, and its timestamp is written
  to the session as spent, so the next act asks again. Enrolling a factor keeps the library's
  plain window; the level raise and the shared password do not (§2.6). That page is the
  library's view with the passkey form and its challenge added, so the button is on the page that
  asks rather than behind a link to a second page of the same name; the credential still posts to
  the library, which verifies it and resumes whatever was interrupted (2026-09-20). Checking it goes
  through the account's own key rather than through an identifier the sign-in library expects an
  account to have: accounts here are keyed on `public_id` (TR-15) and sign in from any address
  they have confirmed, so the library had nothing to look the account up by and refused every
  correct password, reported as *"Trying to add 2fa or a passkey doesn't accept my password."*
  (NAF, 2026-09-20).
- **TR-18 Rate limiting: nginx `limit_req` on the sign-in, reset, and invitation endpoints**,
  plus application-level lockout after repeated failures with a notice to the account owner
  (FR-99). *Why:* nginx stops the flood before Python sees it; the application handles the
  per-account rule.
- **TR-19 Secrets: one root-owned environment file on the server**, mode 0600, outside the
  checkout, its location a matter for whoever runs the installation. It holds `SECRET_KEY`, the
  field-encryption key (TR-20), and the VAPID key pair; the deployment generates it on first run,
  it is committed to no repository, it is recorded in that deployment's own credential inventory,
  and it is rotated on turnover per that inventory's rules. The application refuses to start without it. *Why:* the
  same pattern the DKIM key already uses; a secret generated in place has no history to leak.
- **TR-20 Encryption at rest for the computer password: Fernet (AES-128-CBC with HMAC) from
  the `cryptography` package**, key from TR-19, ciphertext in the database. Backups therefore
  carry the ciphertext and not the key. Every decryption (a view under FR-33) writes an audit
  row. Serves: FR-32, FR-33, §5.7.
- **TR-21 Audit log: an append-only table** enforced by SQLite triggers that raise on `UPDATE`
  and `DELETE`, written through one service function so no code path forgets it; entries carry
  actor, subject, action, timestamp, and before/after JSON (FR-92). Retained indefinitely
  (§4.3). *Why:* an audit log the application can edit is a diary.
- **TR-22 Backups: nightly, encrypted, pulled off the box at no cost** (adopted 2026-09-13; the
  campus machine is the one that already pulls the club's other site's backups, on a parallel
  path and the same retention ladder, per the advisor). `backup:nightly` runs
  `sqlite3 .backup` for a consistent copy, tars it with `media/` (the signed PDFs), encrypts
  with `age` to a public key whose private half the advisor holds offline, and leaves the file
  in the deployment's backup directory with seven days retained. A cron job on a campus machine the
  advisor controls (the Linode cannot reach campus hosts by name, but campus can reach the
  Linode) pulls the newest file nightly over SSH with a read-only key and keeps 90 days. A
  restore is rehearsed onto a scratch checkout before the first live event and each summer,
  and the date recorded in the private repository's notes. The pull is least-privilege: a
  dedicated backup user on the server whose only permitted command is a read-only `rrsync` of
  the backup directory, authorized for the campus machine's key. Archives carry a SHA-256
  sidecar so the puller can verify what arrived without holding the decryption key. Retention
  on the campus side follows the advisor's grandfather-father-son ladder: everything for 7
  days, four days a month for a month, two a month for a year, one a month for three years,
  1 January forever. *Considered:* a private GitHub
  repository as the destination (also free; encrypted files of a few megabytes; acceptable
  if no campus machine is available); Linode's backup service and object storage (paid).
  Serves: §4.4.
- **TR-23 Transport and headers**: TLS terminates at Cloudflare and again at nginx (already
  in place); HSTS, CSP, and the other headers already in the nginx snippet, with the CSP
  tightened to the application's actual script and style sources (TinyMCE self-hosted, no
  third-party scripts); the origin's ports 80 and 443 restricted to Cloudflare's published
  ranges once the application is live, since `mail.w3usr.org` now publishes the origin
  address (adopted 2026-09-13). The monthly job that already fetches Cloudflare's ranges for
  nginx's real-IP list feeds the firewall rules too, so the two never disagree. Serves: §5.7.
- **TR-24 Dependencies**: pinned in `requirements.txt` from a `requirements.in`; Dependabot
  enabled on the public repository; a published advisory in a dependency is a task, and the
  monthly `deploy` picks up patch releases. Serves: §5.7, `.claude/rules/web-development.md`.
- **TR-25 Uploads**: the only upload the application accepts is a branding image on the club
  settings page, restricted to PNG, JPEG, SVG, WebP or ICO at 2 MB at most and stored under
  `MEDIA_ROOT/branding/`. Agreement PDFs are generated rather than uploaded. If images in rich
  text are ever wanted (FR-115 leaves them out) they arrive with their own requirement.

---

## 5. Data decisions

- **TR-26 Schema**: one Django app per domain, each owning its tables. Sketch, with the FRs
  they serve:

  | App | Tables (principal columns) | FRs |
  |---|---|---|
  | `accounts` | `User` (`public_id` as the identity, ULS and preferred names, phone, category, position, under-18 flag, student level, graduation term, closure, archive and legal-hold fields), `Address` (one row per address, its kind, confirmation, delivery switch), `Guardianship` (guardian ↔ minor, history), `Invitation` (token, category, state, issuer), `EntryLink` (label, kind, domain, expiry, cap, landing page), `CallsignHistory`, `NotificationPreference`, `PushSubscription` | FR-1 to FR-13, FR-71, FR-102, FR-109, FR-112, FR-119 to FR-121, FR-125 |
  | `credentials` | `CredentialType` (config), `LicenseRecord` (class, status, dates, source, retrieved, override), `AgreementTemplate` (type, audience, version, HTML, hash), `SignedAgreement` (signer, version hash, signature block, PDF path, state, expiry, approver), `SharedSecret` (the computer password, Fernet ciphertext, effective date) | FR-14 to FR-35 |
  | `events` | `Event` (type, title, description, display zone, state, contest fields, calendar ref), `OperatingPeriod`, `OperatingLimit`, `Location`, `Position`, `Slot` (kind, times, closed/cancelled), `RoleCapacity`, `EligibilityRule`, `Opening`, `SignUp` (person, role, note, confirmed, checked-in, control-operator flag), `ResponsibleAdult` (per minor sign-up), `WaitlistEntry`, `Captaincy` | FR-36 to FR-68, FR-110, FR-111, FR-113 |
  | `comms` | `MessageTemplate`, `Outbox` (recipient, channel, category, body, state, sent/failed), `Announcement` (sender, audience definition, recipients) | FR-69 to FR-82, FR-105, FR-106 |
  | `ops` | `ClubSetting` (key/value config), `AuditLog`, `JobRun` | FR-89 to FR-94, §1.5 |

  Every table has `created`/`updated` timestamps. Retention no longer touches a member's own
  record (FR-125), and deletion (FR-118) clears the fields named in one place,
  `apps/accounts/services.py`, which is the list to update when a personal field is added.
- **TR-27 Migrations**: Django migrations, committed, run by `deploy.sh` before the service
  restarts; a migration that drops or rewrites personal data is reviewed by a second person.
- **TR-42 Permissions**: capabilities are Django permissions on a table-less model in the `ops`
  app, declared in one list (`apps/ops/capabilities.py`); a permission level is a Django group,
  which is the word the model and the configuration keep (§2.1); a sysadmin is a superuser. `club_import` writes any new capability and seeds the configured
  groups, and the deploy runs it. Nothing in the application tests a rank: every decision asks
  whether an account holds a named capability (§2.1). A permission matrix test
  (`apps/accounts/tests/test_permission_matrix.py`) asserts what every kind of account gets from
  every page, because the failure mode is silent.
- **TR-43 Acting view**: a session carries the level it acts at (`apps/accounts/acting.py`); a
  middleware puts it on the user object and `User.has_perm` answers from it, so a lowered view
  refuses requests rather than hiding controls. Raising asks for the password, both directions
  are audited, and no view is offered whose capabilities the account does not already hold. The
  permission matrix covers a sysadmin at the everyday level and the same account raised.
  **Only a sysadmin has levels at all** (2026-09-19): the page answers 404 to everybody else and
  no link to it appears, because an officer rehearsing as a member is a way to lose an afternoon
  wondering why the application has stopped working. The feature exists so that an account
  holding everything can put the dangerous half of it away.

  > Only people with sysadmin privileges should be able to change their access view, even to
  > something lower. — NAF, 2026-09-19
- **TR-28 Retention**: `retention:apply` (TR-11) implements §4.3 exactly: it deletes on schedule
  what is not a member's own record, logs what it did to the audit log by count, and never
  touches a row under a legal hold flag (added for the case where a record must be kept). A
  member's own record is never on that list: former members are archived and kept (FR-125).
- **TR-29 Sizing**: with 100 members, 30 events a year, and 2,000 sign-ups, the database is
  under 50 MB and the PDFs under 200 MB after five years (estimate). A daily backup is a few
  megabytes encrypted. Disk is not a constraint for a decade.

---

## 6. Operations decisions

- **TR-30 Memory budget** (estimates, to be measured in the first week and recorded):

  | Component | Resident memory, estimate |
  |---|---|
  | nginx | ~10 MB |
  | gunicorn, 2 Django workers | ~150–200 MB |
  | Postfix + OpenDKIM | ~30 MB |
  | SQLite | inside the workers |
  | A scheduled job while running | ~60–100 MB, transient |
  | WeasyPrint rendering one PDF | ~100–150 MB, transient |
  | OS, journald, sshd, unattended-upgrades | ~150 MB |

  Total steady state around 350–400 MB of 956 MB, with the 496 MB swap as headroom for a PDF
  render coinciding with a job. Two workers is the ceiling; the build does not add a third
  without measuring. If the budget is ever wrong, the fix is the next Linode size, not a
  redesign.
- **TR-31 Deployment**: the private repository's `deploy.sh` grows five steps after the
  fast-forward: create or update the virtual environment, `pip install -r requirements.txt`,
  `manage.py migrate`, `manage.py collectstatic`, `systemctl restart ops-web`, then `/healthz`
  is checked before the script reports success; a failed health check prints the last 50 log
  lines. Bootstrap gains the `ops-web.service` unit, the timers, the env file (TR-19), the
  `backup/` directory, and the `age` and `sqlite3` packages. Serves: the private repository's
  "server is configured only from this repository" rule.
- **TR-32 Configuration**: everything club-specific is a `ClubSetting` row (§1.5), seeded by
  `manage.py club_import` from a configuration directory (TR-40) and edited in the sysadmin
  interface afterwards (FR-89); interface edits win over the file unless the import is run with
  `--reset`, so officers work in the interface and the file stays the seed and the record.
- **TR-33 Logging and health**: application logs to journald through gunicorn (structured
  one-line JSON per request and per job); no personal data in log lines beyond the user id;
  `/healthz` returns the database's reachability, the last `uls:sync` time, and the outbox
  failure count, and is what `deploy/run-remote.sh status` reads. **External monitoring is
  healthchecks.io** (the advisor's decision; the club's advisor already uses it for hamsci.org):
  every scheduled job (TR-11) pings its own check on success, so a job that stops running raises
  an alert when its ping is late; a five-minute self-check timer fetches `/healthz` locally and
  pings only on a healthy answer, so a down site or a failing database also goes quiet and
  alerts. Alerts go to the club address. The free plan's 20 checks cover the seven jobs, the
  self-check, and the backup pull with room to spare. Ping URLs are treated as secrets and live
  in the env file (TR-19); the account is recorded in the private repository's credential
  inventory. *Considered:* a polling uptime monitor (the draft's proposal; healthchecks.io's
  ping model catches the silent job failure a poller cannot).

  > Use healthchecks.io. I already use it for hamsci.org — NAF, 2026-09-13

- **TR-40 Generic defaults: the public repository ships a fully working club.** `config/`
  holds `club.example.yaml` (every configuration key with neutral values), `assets/` (a
  text-free placeholder logo usable as favicon and icon), and `agreements/` (example station-
  access and computer-use templates, clearly marked as illustrations for the adopting club's
  advisor to replace; the application shows a banner while a template key ends in
  `.example`). A fresh checkout with `seed_demo` therefore runs, signs, approves, schedules,
  and reminds as "Example Amateur Radio Club" with nothing edited. **The code never names a
  club**: CI greps `apps/`, `templates/`, and `static/` for the string `w3usr` and fails on a
  hit (TR-38). Another club adopts the application by editing `club.yaml` and replacing the
  two directories, or by supplying an overlay (TR-41). *Why (the advisor's direction,
  2026-09-13):* the open-source release must work for another club at once, with the W3USR
  assets kept separate but deployable. Serves: §1.5, §7, FR-12, FR-18, FR-21, FR-89.
- **TR-41 Club overlay: W3USR's assets are tracked privately and laid over the defaults at
  deploy.** The application reads an **overlay directory** (`CLUB_OVERLAY_DIR`, wherever the deployment
  puts it) with the same layout as `config/` (`club.yaml`, `static/club/…`,
  `agreements/…`) before the shipped defaults, for every club-specific thing: configuration,
  logo and icons, QSL card, agreement texts, message-template overrides. `club_import` loads
  the overlay's `club.yaml` and agreement files, versioning each agreement by content hash
  (FR-21, FR-30); `collectstatic` places `static/club/` ahead of the defaults.

  **It is laid over them, key by key**: a club's own answer wins, and anything it does not
  mention comes from the shipped file, so a setting added to the application reaches an
  installation that has its own `club.yaml`. A list the club states is taken whole rather than
  added to ours, because a club that names its categories means those. Until 2026-09-20 the
  overlay *replaced* the defaults, and two settings added that day were invisible on the club's
  own server. Removing the
  overlay yields the generic club, which is how the public repository is tested. The W3USR
  overlay is held in the club's private orchestration repository with a **manifest** that
  traces every asset to its master (the club's image library, the paper agreements), records
  the derivation command, the approval for public use, and the date regenerated; the deploy
  copies the overlay to the server and runs the import on every `deploy`. An asset not in the
  manifest is not deployed. Serves: §1.5, §7, TR-32.
- **TR-34 Environments**: `prod` on the Nanode and `dev` on a student's laptop, the only
  difference being the env file and the email backend (console in dev). No staging server; the
  club has one box. A `manage.py seed_demo` command fills a dev database with fictitious
  members, a past and a future event, and every credential state, so a new developer sees the
  application working within the afternoon §5.8 asks for.

---

## 7. Quality decisions

- **TR-35 Tests: pytest with pytest-django**, factories for the models, coverage measured and
  reported; the service layer (TR-8) at or above 80 % line coverage, the viability rule
  (FR-61 to FR-64) and the date and expiry arithmetic (FR-25, FR-38, FR-39) covered by
  table-driven cases including the PA QSO Party split, School Club Roundup limits, the
  August-approval expiry rule, and the daylight-saving weekend.
- **TR-36 Accessibility in CI: Playwright (Python) driving a headless browser with axe-core
  injected**, run against the seeded dev database on every pull request over the pages FR-117
  names; any violation at the "serious" or "critical" level fails the build. The manual
  screen-reader walk (FR-117) is recorded in a checklist file per release. No Node toolchain is
  needed at runtime; Playwright's Python package brings its own browser.
- **TR-37 Static analysis: `ruff` (lint and format) and `djlint` for templates**, run by
  pre-commit locally and by CI. Type hints on the service layer, checked with `mypy` in
  non-strict mode.
- **TR-38 CI: GitHub Actions on the public repository** (free for public repositories): lint,
  tests, accessibility checks, a `pip-audit` dependency scan, the club-neutrality grep (TR-40)
  and the interface check (TR-44) on every push and pull request. CI never deploys; deployment stays a human action from the private repository.
- **TR-39 Definition of done for a change**: tests pass, accessibility checks pass, the
  requirement ID it implements is in the commit message, and if the change sends a message it
  has a row in the FR-103 table.
- **TR-44 One interface, written down: `docs/INTERFACE.md`**, with the greppable half enforced
  by `tools/check_interface.sh` in CI. It fixes the vocabulary (plain nouns for headings; no
  count, dotted key, enum value, state name or Python repr on a page; American English, except
  in an identifier, where renaming is a migration and not a proofread), the control hierarchy
  (one solid button per form, outline for a side action, link for a row action), the three tiers
  of destructive action and the friction each earns, the shape of a form and what happens to it
  when it is refused, the `data-label` every table cell carries so it survives a phone, and the
  four levels of feedback. *Why: the application was built requirement by requirement with
  nothing saying how a page should read, and the result showed the shape of the code rather than
  speaking to the person. The advisor, 2026-09-17, on a level offered as "Faculty Advisor · 16
  capabilities": "no self-respecting UI would do that." A convention no tool checks is a
  convention that lapses, so the parts a grep can see are checked on every push.*
- **TR-45 The club's own words for a dependency's strings: a message catalogue**,
  `locale/en/LC_MESSAGES/django.po`, compiled by `manage.py compile_locale`, which `tools/check.sh`
  and the deploy both run. It holds only the strings the club words differently, and today it
  holds one idea: a WebAuthn credential is a **passkey**, which is what the FIDO Alliance has
  called it since 2023 and what a member is offered when they enrol one; the sign-in library
  still says "security key", which now means the hardware.

  > And I do want our UI to always say Passkey instead of Security key. — NAF, 2026-09-20

  *Why a catalogue rather than forked templates:* the phrase is in six of the library's templates
  and two of its mails. Django's translation machinery is the supported way to change any of
  them without owning their markup, and when the library catches up the file is deleted and
  nothing else moves. *Why `compile_locale` rather than `compilemessages`:* the latter shells out
  to GNU gettext, which is on neither this project's machines nor its server, and a catalogue
  that silently fails to compile is worse than none; `polib` does the same job inside the Python
  environment the project already controls. This supersedes the decision of the same morning to
  leave a dependency's wording alone, which was taken when the alternative on the table was
  forking three hundred lines of its templates.

---

## 8. Repository layout (public application repository)

```
ARCOps/
|-- manage.py
|-- config/                 <- Django settings (base, dev, prod), urls, wsgi
|   |-- club.example.yaml   <- generic configuration seed (TR-40); club.yaml in a fork, or an overlay (TR-41)
|   |-- assets/             <- neutral placeholder logo and icons
|   `-- agreements/         <- example agreement templates, marked for replacement
|-- apps/
|   |-- accounts/  credentials/  events/  comms/  ops/      <- TR-26; each: models, services, api, views, templates, tests
|-- templates/              <- base layout, components (roster table, slot card, status badge)
|-- static/                 <- project CSS and JS, service worker, manifest, TinyMCE (vendored)
|-- prototypes/             <- proofs that predate the stack; deleted as their lessons land in apps/
|-- requirements.in / requirements.txt
|-- pyproject.toml          <- ruff, mypy, pytest configuration
|-- .github/workflows/ci.yml
|-- docs/                   <- REQUIREMENTS.md, TECHNICAL_REQUIREMENTS.md, ONBOARDING.md, ADRs
`-- web/                    <- retired once the application serves the root
```

Architecture decision records (`docs/adr/NNNN-title.md`) capture any later deviation from this
document, with the TR it supersedes.

---

## 9. Development environment

```bash
git clone https://github.com/w3usr/ARCOps.git && cd ARCOps
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
cp config/env.example .env            # dev secrets, gitignored
python manage.py migrate && python manage.py seed_demo
python manage.py runserver            # http://localhost:8000, sign in as the seeded sysadmin
```

Six commands, standard Python, no Node, no Docker. Email goes to the console; push is disabled
in dev unless a VAPID pair is generated with `manage.py vapid_keys`. This block becomes the
"run it locally" section of `ONBOARDING.md` when adopted.

---

## 10. Decisions taken by the advisor, 2026-09-13

Asked one at a time in session and answered as recorded here; three answers amended the draft.

| # | Question | Decision | Applied at |
|---|---|---|---|
| 1 | Django 5.2 LTS, SQLite (WAL), gunicorn behind nginx? | Agree | TR-1, TR-2, TR-3 |
| 2 | Server-rendered templates with htmx, no SPA; FR-97 amended to one service layer with two thin clients? | Agree | TR-4, TR-8; FR-97 |
| 3 | TinyMCE 8 or CKEditor 5? | TinyMCE 8 | TR-9 |
| 4 | callook.info with FCC bulk files as fallback, or bulk files primary? | **FCC bulk files as primary** | TR-13 (rewritten) |
| 5 | Backup destination? | The campus machine that already pulls the club's other site's backups, on a parallel path with the same retention ladder | TR-22 |
| 6 | Second factor required for officers as well as sysadmins? | **TOTP and passkeys both built now, optional by default; a per-level "required" setting; passwordless sign-in by passkey** | TR-15, TR-16 (rewritten); REQUIREMENTS §2.6 |
| 7 | External uptime monitor? | **healthchecks.io**, which the advisor already uses for hamsci.org | TR-33 (rewritten) |
| 8 | Restrict origin ports 80/443 to Cloudflare's ranges at go-live? | Agree | TR-23 |

**Added 2026-09-13, on the advisor's direction:** TR-40 (generic defaults so the release works
for any club) and TR-41 (the W3USR overlay, tracked privately and deployed).

**Open after these decisions:** the healthchecks.io
project and check names (private repository's credential inventory); formal adoption of this
document and of `REQUIREMENTS.md` once the advisor has read them through.

---

## 11. What was verified, and when

| Fact | Source | Date |
|---|---|---|
| Server: Python 3.14.4, 956 MB RAM, 496 MB swap, 20 GB free, 1 vCPU; `age` 1.2.1, `sqlite3` 3.46, `python3-cryptography` 46 packaged | the Linode, over SSH | 2026-09-13 |
| Django 5.2 is the LTS, extended support to April 2028; Python 3.14 supported from 5.2.8 | djangoproject.com download page and 5.2 install FAQ | 2026-09-13 |
| WeasyPrint 70.0: `pdf_variant` accepts `pdf/ua-1` and `pdf/ua-2`; `pdf_tags` tags for accessibility; conformance is the author's to verify | WeasyPrint API reference | 2026-09-13 |
| TinyMCE 8 is GPL-2.0-or-later with `license_key: 'gpl'` required in configuration | tiny.cloud license-key documentation | 2026-09-13 |
| CKEditor 5 is GPL-2.0-or-later with a commercial alternative | ckeditor5 `LICENSE.md` | 2026-09-13 |
| callook.info returns `status`, `type`, `current.callsign`, `current.operClass`, `previous`, `trustee`, `name`, `address`, `location`, `otherInfo.grantDate`, `otherInfo.expiryDate`, `otherInfo.lastActionDate`, `otherInfo.frn`, `otherInfo.ulsUrl` as JSON at `/{CALLSIGN}/json`; maintained by W1JDD; no published terms or rate limit | callook.info, API page and a live lookup | 2026-09-13 |
| `pywebpush` 2.5.0, `nh3` 0.3.7, `django-otp` 1.7.3, `weasyprint` 70.0, `gunicorn` 26.2.0, `django-ninja` 1.7.0 exist on PyPI | `pip index versions` | 2026-09-13 |
| `django-allauth` 65.19.3 (2026-09-11): MFA module supports TOTP, WebAuthn credentials, and login by passkey; WebAuthn is off by default and must be enabled; install as `django-allauth[mfa]` | docs.allauth.org, MFA introduction | 2026-09-13 |
| `webauthn` 3.0.0 and `fido2` 2.2.1 exist on PyPI (the primitives allauth builds on) | `pip index versions` | 2026-09-13 |
| healthchecks.io: ping-based (jobs ping, it alerts when a ping is late); free plan monitors 20 jobs with 100 log entries per job | healthchecks.io/pricing | 2026-09-13 |
| The Linode cannot resolve or reach campus hosts by name; campus can reach the Linode | connection test from the server; the 2026-09-12 infrastructure note | 2026-09-13 |
| FCC ULS bulk files exist at `data.fcc.gov/download/pub/uls/complete/l_amat.zip` (197,744,902 bytes, last modified Sun 6 Sep 2026) and `.../daily/l_am_<day>.zip` (57,889 bytes for Saturday) | HTTP HEAD requests | 2026-09-13 |

The FCC's documentation page refused the fetch, so the files themselves were checked; their
internal record format (pipe-delimited `HD`, `AM`, `EN`) is from experience with the ULS public
access files and is confirmed by the first developer who implements the fallback (TR-13).
Memory figures in TR-30 are estimates.

---

<sub>Drafted by Claude (Anthropic), `claude-fable-5-1`, under W2NAF's direction, against the
functional requirements and the server as found on 2026-09-13. Every decision is a proposal
until adopted; the decisions are the club's.<br>Co-Authored-By: Claude Fable 5.1
&lt;noreply@anthropic.com&gt;</sub>

---

## Addendum: decisions since adoption

**Read this first.** Everything above this addendum is the technical requirements text as
written; none of it is edited after the fact. This addendum is the living history of the
decisions taken since: where the system moved past what the text says, the decision is recorded
here, dated, beside the TR it touches. Each entry quotes the original, states the decision, and
says who took it, when, and why. Where an entry and the text above disagree, the entry is the
more recent word.

**How it grows.** Entries are appended and never deleted or renumbered; an entry found wrong in fact
is corrected where it stands. A decision
that changes an earlier one is a new entry naming the one it supersedes. When the advisor (W2NAF)
confirms, revises, or rejects an entry, that is a dated line added under it.

Decision records are in the private `w3usr.org-PRIVATE` repository's `notes/`, named under each
entry. Host names and addresses stay there: this repository is public.

### A1. TR-34 and the one-machine constraint: a development server

**Original (TR-34).** "`prod` on the Nanode and `dev` on a student's laptop, the only difference
being the env file and the email backend (console in dev). No staging server; the club has one
box." The constraints table in section 2 reads "one machine".

**Decision.** There are three environments:
- **Production**, on the Nanode, as before.
- **A development server**, a second Linode Nanode configured from the private repository by
  the same scripts as production. Branches and pull requests are tried there before they are
  merged and published; its database can be reset. It starts empty, holds no member data, and
  its accounts are test accounts. Its mail is real, under its own mail identity, so what it sends
  can be told apart from production's.
- **A developer's laptop**, as TR-34 and section 9 describe: console email, `seed_demo`.

`seed_demo` is not loaded on the development server while that server is open to the public,
because the demo password is in the public source. Each environment is still one machine, so
the section 2 constraint holds for each.

**Decided by** the advisor, N. A. Frissell (NAF), 2026-10-16, who provisioned the server and asked
for a place where all development and testing can happen freely, with merged pull requests then
deployed to production. From his handoff to SK: "It has a fresh database, no member data, and no
accounts yet." "Mail is real." "Don't load the demo data (seed_demo) yet. Its password is in the
public source code, and the dev site is open to the public for now." *Record:*
`notes/2026-10-16_development-server.md`.

### A2. TR-11 and TR-33: the status command names its server

**Original.** TR-11: "visible in `systemctl list-timers` and in `deploy/run-remote.sh status`".
TR-33: `/healthz` "is what `deploy/run-remote.sh status` reads".

**Decision.** Every deploy command names its server first: `deploy/run-remote.sh prod status`, or
`dev status`. There is no default, so a command meant for one server cannot land on the other by
omission. What TR-11 and TR-33 describe is otherwise unchanged.

**Decided by** NAF, 2026-10-16: "Every command now names the server first (prod or dev); there is
no default." *Record:* `notes/2026-10-16_development-server.md`.

### A3. TR-31: deployment differs by server

**Original (TR-31).** "the private repository's `deploy.sh` grows five steps after the
fast-forward".

**Decision.** Production is unchanged: it deploys `main`, by fast-forward only. The development
server deploys any branch, or a pull request as `pr/N`, checked out as it stands, and refuses if
its checkout carries hand edits; it alone can reset its database (`resetdb`). On either server,
a web root that holds a database but no checkout is refused rather than emptied. The order of
work is: a branch and a pull request, continuous integration on it, a trial on the development
server, review and merge, a last look at `main` there, then production.

**Decided by** NAF, 2026-10-16, with the development server (A1). The refusal to empty a web root
came from a fault on the server's first deploy. *Record:* `notes/2026-10-16_development-server.md`.

### A4. Section 9 ("no Docker"): Docker Compose deferred

**Original (section 9).** "Six commands, standard Python, no Node, no Docker."

**Decision.** Unchanged for now. SK proposed Docker Compose, so that the whole setup is captured
in one place and is easy to stand up again. The development server was built with the existing
scripts instead, and Compose is to be taken up later as its own piece of work.

**Decided by** NAF, 2026-10-16, on SK's proposal: "Docker Compose: not this round." *Record:*
`notes/2026-10-16_development-server.md`; the private repository's `deploy/README.md` keeps the
recommendation for when it comes.

### A5. TR-13: when the FCC import runs, and what a weekly import costs

**Original (TR-13).** "`uls:sync` (TR-11) applies the daily file each night and the full file
each week." and "CPU: a few minutes a week on one core."

**Decision.** The import runs once a day at 15:15 UTC, after the FCC has built the day's file,
rather than at night. The FCC builds each daily file at 08:00 to 09:00 Eastern, 12:00 to 14:00
UTC across the seasons; the import ran at 07:15 UTC and so took the week-old file of that name.
The full file is still applied on Mondays. Sunday's daily file was found empty, and the weekly
file of 2026-10-18 holds Saturday's records byte for byte, so the Monday run misses nothing.

A weekly import costs far more than a few minutes. On the club's one-core server it ran 25 to 39
minutes when started by hand in September, and as a scheduled job it was stopped at its
30-minute limit every Monday from 2026-09-21 to 2026-10-19, so no weekly refresh landed in that
time. The class and name records are now staged by upsert instead of `bulk_update`, which was
nine tenths of staging: on the real weekly file of 2026-10-18 staging went from 550 to 127
seconds and the whole import from 724 to 327 seconds, on a laptop, with an identical license
table. On the development server, whose table was empty, the first run with the change finished
in 16 minutes as a scheduled job (14.7 minutes of CPU, 571 MB of memory at its peak on a 1 GB
machine) and wrote all 1,604,966 licenses. A stopped import was also tried on purpose: the table is written in batches of 2,000, each
its own transaction, so a stop leaves whole batches written and the rest as they were, never a
row mixing two files, and the next complete run puts everything right.

**Decided by** SK, 2026-10-20, on the investigation of the failing import (the 15:15 UTC timer
in the private repository, and pull request #4 here). *Record:*
`notes/2026-10-20_wednesday-scenarios-reconciliation.md`.

### A6. TR-42: the import keeps the configured permission levels, except where a sysadmin changed one

**Original (TR-42).** "`club_import` writes any new capability and seeds the configured groups,
and the deploy runs it."

**Decision.** Every import gives each configured level the capabilities the configuration names,
unless a sysadmin has changed that level on the Permission levels page, which the audit log
records as `group.capabilities_changed`. Such a level keeps what it has until the import is run
with `--reset`. The import names each level it changes, with what was added and removed, and
each level it kept that differs from the configuration.

"Seeds" had meant the configuration never reached the shipped levels: the migrations make them
before the first import runs, and the import kept every level that already existed. The levels
were whatever the migrations had added up to, and a club's own `access_groups` were applied
only by `--reset`, which also overwrites every setting and message template edited in the
interface. A test now holds the migrations and the shipped example configuration to the same
levels, so a migration that changes a level changes the example with it.

*Considered:* reporting a difference at import without applying it. Not taken: a level changed
in the configuration would then reach a server only through the interface or a migration.

**Decided by** SK, 2026-10-26, choosing between those two options. *Record:*
`notes/2026-10-26_milestone-3-reconciliation.md`.

### A7. TR-4: htmx adopted, and how it is configured

**Original (TR-4).** "**Front end: server-rendered Django templates, progressively enhanced with
htmx** and a small amount of plain JavaScript; **no single-page framework**."

**Decision.** htmx 2.0.11, the latest stable release (0BSD), is served from
`static/js/vendor/htmx.min.js`, checked against the npm registry's integrity hash and not
modified. Release 4.0.0 is npm's `next` tag and is not taken. It is configured by a
`<meta name="htmx-config">` tag in the base template, so `script-src 'self'` holds with no inline
script:

- `allowEval: false`: no `hx-on` and no `js:` values, which the security policy would block anyway;
- `allowScriptTags: false`: a swapped-in response runs no script;
- `includeIndicatorStyles: false`: the indicator rules are in `app.css`, so htmx injects no `<style>`;
- `historyCacheSize: 0`: otherwise htmx keeps whole pages, member names and rosters among them,
  in the browser's `localStorage`;
- `selfRequestsOnly: true`: requests go to this site only.

A view answers an htmx request by reading the `HX-Request` header itself and sets
`Vary: HX-Request`; there is no `django-htmx` dependency. Every element with an `hx-` attribute
keeps its `href` or `action`, so the page works with JavaScript off (`docs/INTERFACE.md`). The
service worker caches htmx with the rest of the shell.

**Decided by** SK, 2026-10-23. *Record:* issue #137 in the private repository.

### A8. TR-5: no base framework; `app.css` is the "equivalent", designed after Material 3

**Original (TR-5).** "**CSS: a small semantic base stylesheet plus project CSS**, with color
tokens and a dark mode; the base is Pico CSS (MIT) or equivalent classless framework."

**Decision.** Pico CSS is not adopted. Its repository was archived on 2026-10-04, and its README
says "Pico CSS is no longer maintained" with v2.1.1 as the final release
(<https://github.com/picocss/pico>). `app.css` is the semantic base TR-5 asks for, with its own
color tokens and dark mode. Two others were tried on 2026-10-30 and set aside: Tailwind CSS,
adopted and reverted the same day, and Simple.css, whose own body grid and element styles
undid `app.css` (the sign-in page lost its layout, checkboxes drew as circles).

Material 3 is the design approach, not a dependency: its color roles, type roles, shape and
state layers are written into `app.css` by hand (`docs/INTERFACE.md`, "Material 3, in our
terms"). Google's `@material/web` components are not used: they are in maintenance mode, draw
nothing without JavaScript (TR-4), and need a bundler. Where Material 3 and this application's
own rules disagree, the application's win. The club's color generates the primary roles by
`color-mix(in oklab, …)`, and `apps/ops/config.py` computes the same mixes to refuse a club
color under which any of them would read below AA.

**Decided by** SK: Material 3 as the approach, 2026-10-23; a hand-written stylesheet with no
framework, 2026-10-30. *Record:* issues #143 and #160 in the private repository.

### A9. TR-4: a confirmation opens in a dialog by invoker commands

**Original (TR-4).** "**Front end: server-rendered Django templates, progressively enhanced with
htmx** and a small amount of plain JavaScript; **no single-page framework**."

**Decision.** The confirmation of a destructive act (closing, suspending, archiving or deleting an
account, canceling an event or a slot, revoking, declining, removing an address, replacing the
calendar address) is written into the page inside a `<dialog>`, and its button opens it with the
HTML invoker commands, `commandfor` and `command="show-modal"`. They need no script and are in
every current engine: Chrome and Edge 135, Firefox 144 and Safari 26.2, Baseline since December
2025 (<https://developer.mozilla.org/docs/Web/API/Invoker_Commands_API>). These replace the
click-to-expand `<details>` that held the same forms in place.

`static/js/app.js` opens the dialog itself in a browser older than that, and returns focus to the
button on closing, which Safari otherwise loses because it does not focus a button it clicks. The
known gap: a browser older than late 2025 with JavaScript off shows the button and opens nothing.
SK accepted it ("if we need to add js it's fine"). Every form inside a dialog posts as it did
before, so the server side is unchanged.

**Decided by** SK, 2026-11-03. *Record:* the session notes of 2026-11-03 in the private repository.

### A10. TR-4: a ⋮ menu is a popover, placed by CSS anchor positioning

**Original (TR-4).** "**Front end: server-rendered Django templates, progressively enhanced with
htmx** and a small amount of plain JavaScript; **no single-page framework**."

**Decision.** The rare actions of a row or a page go into a ⋮ menu (`docs/INTERFACE.md`, Menus):
a button with `popovertarget` and a list with `popover="auto"`. The Popover API opens and closes
it with no script, and closes it on Escape and on a click outside; it is Baseline 2025, in every
current engine since January 2025 (<https://developer.mozilla.org/docs/Web/API/Popover_API>). The
menu is placed under its button by CSS anchor positioning (`anchor-name`, `position-anchor`,
`position-area`), Baseline 2026, in every current engine since January 2026
(<https://developer.mozilla.org/docs/Web/CSS/position-area>). `static/js/app.js` places it in a
browser that has the popover but not the anchoring, a few lines measuring the button.

The known gap: a browser older than January 2025 shows the ⋮ button and opens nothing, the same
kind of gap A9 accepted for the dialogs. No menu library is added (A8).

**Decided by** SK, 2026-11-06 (D7 of the workspace redesign). *Record:* issue #221 in the private
repository and `notes/2026-11-05_workspace-redesign-plan.md` there.

### A11. TR-22: how `backup:nightly` makes its copy

**Original (TR-22).** "`backup:nightly` runs `sqlite3 .backup` for a consistent copy, tars it
with `media/` (the signed PDFs), encrypts with `age` to a public key whose private half the
advisor holds offline, and leaves the file in the deployment's backup directory with seven days
retained."

**Decision.** The job was never built; a compliance review on 2026-11-12 found nothing leaving
the server. As built, it copies the database with `VACUUM INTO`: one SQL statement on the
application's own connection, consistent against a running server in WAL mode like `.backup`,
and compacted, which matters because about 60% of the database's pages are free after each FCC
import (A5). The tar is gzipped and streams straight into `age`, so no unencrypted archive is
written; the archive and its `.sha256` sidecar take their final names only when complete. The
name after the date comes from `BACKUP_NAME`, so the file name a club's puller expects stays in
that club's deployment configuration. The job runs only where the deployment schedules it (a
development server holds test data). With no `BACKUP_AGE_RECIPIENT` it fails rather than skips,
so a missing backup shows as a failed job and a late health check, never as silence.

**Decided by** SK, 2026-11-12. *Record:* `notes/2026-11-12_data-loss-fixes.md` in the private
repository.

### A12. The data model: an event's start and end are two fields on `Event`

**Original (the data model table, `events`).** "`Event` (type, title, …), `OperatingPeriod`,
`OperatingLimit`, …": an event held its spans in a table of their own, one or more per event.

**Decision.** With one start and end per event (functional addendum A32), `Event` holds them as
two fields, `start` and `end`, empty until set, and `OperatingPeriod` is gone. A split contest's
break is time outside the event's on-air hours (`OnAirRange`, functional A15 and A16). Migration
`events/0010` merges each event's periods into one span, from the first start to the last end,
and keeps its breaks off the air: the club's own on-air hours, or the old periods where it had
chosen none, clipped to the old periods. Reversing it makes one period per event; the database
snapshot taken before a deploy is the way back for anything more.

**Decided by** SK, 2026-11-16, on the recommendation in the findings (two
fields on `Event` over keeping the table with one row per event). Dev and production each held 3
events, none with more than one period, when it was decided.

### A13. The data model: `Outbox` has no channel

**Original (the data model table, `comms`).** "`Outbox` (recipient, channel, category, body,
state, sent/failed)".

**Decision.** `Outbox` carries no channel. The field held `email` on every row and nothing read
it; a message's other routes are its own (the in-application copy is the row itself, FR-82, and a
browser notification is sent per device, FR-112), and SMS (FR-83) is Later. Its states are *not
sent (email off)*, *sent*, *failed* and *not emailed (preference off)*: *queued* and *sent outside
the system* were never written. An announcement copied to an officer's own mail client is still
recorded as sent outside the system (FR-106), on the announcement. Migration `comms/0004` drops the
column.

**Decided by** SK: filed at SK's request on 2026-11-04 from the over-engineering audit and worked
through on 2026-11-12; on production since 2026-11-16.

### A14. The data model: one cache in the database, for the sign-in limits

**Original (TR-18, TR-26).** TR-18 relies on allauth's rate limits (FR-99); TR-26's table of tables
names no cache, and no setting chose one, so Django kept its default: memory inside each web
process.

**Decision.** The application's cache is Django's database cache, one table named `cache` in the
same SQLite file (TR-2), made by migration `ops/0011` so every installation gets it from
`migrate`. With two web workers each counting on its own, an account could take twice the limit
before it locked, and a restart forgot every count; one table both workers share fixes both. The
database cache was chosen over the file cache because allauth's lock depends on adding a key
being atomic between processes, which SQLite's IMMEDIATE transactions give and files do not. Each
key is an HMAC under `SECRET_KEY`, because allauth's keys carry the visitor's address and an
address is kept only with a signature (REQUIREMENTS §4.2). The test suite keeps one cache per
test process.

**Decided by** SK on 2026-11-19 ("go ahead"), on the
choice of the database cache set out in the findings; on production the same day.

### A15. TR-15: the breached-password check when the service cannot be reached

**Original (TR-15).** "Django's password validators plus a breached-password check against the
Have I Been Pwned range API (k-anonymity: five characters of the hash leave the server, the
password never does)". It says nothing of what happens when the service cannot be reached, or of
when the check runs.

**Decision.**
- The check is a password validator after Django's own, so it runs wherever a password is set:
  joining, a reset, a change, a temporary password replaced. It is not run at sign-in.
- It asks with padding (`Add-Padding: true`), so the reply's size says nothing about the hash.
- **If the service cannot be reached, the password is accepted** and the miss logged as a
  warning: a member is never kept from setting a password by a third party.
- The test suite leaves it out of the validators, and its own tests fake the network.

**Decided by** SK on 2026-11-19 ("yes, build it and try it on dev"),
on the design set out for SK, including both choices above; on production the same day.

### A16. TR-5: the stylesheet as eleven files, one declaration per line

**Original (TR-5, with A8).** "CSS: a small semantic base stylesheet plus project CSS", which A8
made `app.css`: one hand-written file. By 2026-11-23 it was 1,133 lines, most rules written on one
line, and nearly a third of it comments recording who decided what and when.

**Decision.**
- **Eleven files in `static/css/`**, cut at the sections the file already had: `tokens`, `base`,
  `shell`, `signed-out`, `footer`, `components`, `forms`, `tables`, `manage`, `roster`, `pages`.
  `templates/base.html` links them in that order, which is the cascade's order, so no rule moved
  relative to another. Each file opens with a line saying what it holds; `tokens.css` keeps the
  overview.
- **Formatted by Prettier** (3.6.2, pinned), one declaration per line. `tools/check.sh` and CI
  check it through `npx`; nothing is added to the repository's dependencies and nothing is built.
- **Comments give the reason, not the history:** issue numbers, dates and who decided are left to
  git and to these addenda. Pointers to requirements and to `docs/INTERFACE.md` stay.
- **Named in `tokens.css`, where they were numbers:** the stacking levels (`--z-raised`,
  `--z-sticky`, `--z-overlay`, `--z-drawer`, `--z-skip`), the scrims behind a drawer or dialog
  (`--scrim`, `--scrim-light`), the Key's shadow (`--popover-shadow`) and one duration
  (`--motion`). One level moved: a `[data-tip]` hint now stacks with the other tooltips, over the
  sticky top bar rather than level with it. Spacing has no scale yet: about fifty distinct values,
  which a scale would snap to a few, moving things by a pixel or two, is separate work.
- **Not adopted:** SCSS or another preprocessor, since custom properties already carry the design
  tokens and a compiler would add a build step to every deploy; native CSS nesting, which phones
  older than Safari 17.2 ignore; and cascade layers, which would let a later file beat a more
  specific rule in an earlier one and so change what pages draw. Either can be a deliberate change
  of its own.
- **Verified unchanged:** the files joined in order are the old stylesheet token for token once
  comments are set aside, and every element's computed style on every page of the demo, for each
  role, at 390, 700, 860 and 1280 px in light and dark, and in print and forced colors at 1280 px,
  matched the old stylesheet's.

**Decided by** SK on 2026-11-23, choosing this over SCSS ("I like what you suggested").

### A17. TR-5: spacing on a nine-step scale

**Original (A16).** "Spacing has no scale yet": the stylesheets carried 352 literal margin, padding
and gap values, 44 of them distinct, beside four little-used tokens `--s1` to `--s4`.

**Decision.**
- **Nine steps on a 4 px grid**, `--space-1` to `--space-9` (4, 8, 12, 16, 20, 24, 32, 40, 48 px),
  in `static/css/tokens.css`, replacing `--s1` to `--s4`. Every margin, padding and gap takes a
  step, `0` or `auto`; a negative margin is `calc(-1 * var(--space-N))`. `tools/check_interface.sh`
  refuses anything else, allowing em, vw and % in a `clamp()`, `env()`, and the coverage strip's
  2 px hairline.
- **Each value went to its nearest step**, a tie to the larger, and the two smaller than 2 px went
  to `0`. Most moved by 1 or 2 px; the largest visible effect is denser tables (cell padding 0.6
  to 0.5rem). The contact sheet, before and after, every page at 1280 and 390 px, went to SK for review.
- **The roster's time column** in the grid layout is 11rem, as the list's is: at 9.5rem the
  widest labels ("12:00 AM–midnight") ran 21 px into the slot beside them, which the contact sheet
  showed. `tools/a11y/test_roster_rows.py` now measures each label's text against its column.
- **A row of buttons is `.actions`**, which spaces them both ways when they wrap. Eleven rows were
  bare `<div>` or `<p>` elements whose buttons met with no gap once they stacked on a phone (Announce's
  Send and "Give me the addresses instead", which the contact sheet showed); their only gap had been
  the line box, and buttons 1.6 px shorter closed it. `tools/a11y/test_buttons.py` now checks that
  no two buttons stacked on a 390 px page come closer than 4 px.

**Decided by** SK on 2026-11-23, choosing the 4 px grid from three measured scales, and the
time column from the contact sheet.

### A18. TR-5: the content column centered on a wide screen

**Original (TR-5, with A8).** The signed-in column beside the sidebar was capped at 72rem, "a
measure for reading prose", and stood against the sidebar, so on a wide screen everything sat at
the left with the rest of the window empty.

**Decision.** The column keeps its 72rem and is centered in the space beside the sidebar; a banner
over the page (acting for a minor, read-only, viewing as another member) takes the same width and
lines up with the content under it. A page marked wide (the directory, invitations, approvals)
still takes the whole width. Nothing changes until the space beside the sidebar is wider than
72rem, about 1,400 px of window. `tools/a11y/test_wide_layout.py` checks the space either side
at 1,920 and 2,560 px.

**Decided by** SK on 2026-11-23, from a screenshot on a 2,500 px screen ("the actual body of the
working UI needs to be centered rather than left-aligned").

### A19. TR-37: scripts formatted by Prettier; templates linted by djLint, not yet formatted

**Original (TR-37).** "`ruff` (lint and format) and `djlint` for templates", run locally and by
CI. Neither the scripts nor the templates had a formatter or a linter.

**Decision.**
- **The hand-written scripts** (`static/js/` and `static/sw.js`) are formatted by Prettier, as
  the stylesheets are (A16), and checked in `tools/check.sh` and CI; `.prettierignore` leaves the
  vendored htmx as published.
- **The templates are linted by djLint** (1.49.10, pinned in `requirements-dev.txt`, settings in
  `pyproject.toml`) in `tools/check.sh` and CI. Rules H015 (a line break after a heading) and H021
  (inline styles, which only mail uses) are off; the two places its parser misreads (template tags
  inside `base.html`'s `<style>`, a `<div>` closed under a condition) are marked where they stand.
- **djLint's formatter is not run.** On these templates it changed what 33 page views drew: the
  four wide pages lost their layout when a leading space inside a block was stripped, and a heading
  in a `<summary>` moved 5 px. Formatting waits until the templates are safe for it and a check
  covers dialogs, mail and the PDF as well as pages.

**Decided by** SK on 2026-11-23, asking for Prettier on the scripts and djLint on the templates,
and, shown what the formatter changed, choosing to lint now and format later.

### A20. TR-37: templates formatted by djLint, shown to draw the same

**Original (A19).** djLint lints the templates; its formatter is not run, since it changed what
pages drew.

**Decision.**
- **The templates are formatted by djLint** (`djlint templates --reformat`), and `djlint
  templates --check` runs beside the lint in `tools/check.sh` and CI.
- **A tag stays on one line**: `max_line_length` is 1000, since djLint splits any tag longer than
  that one attribute per line whatever `max_attribute_length` says.
- **Whitespace that draws is kept out of the formatter's reach.** `base.html` puts the space
  before a page's extra class on `<main>` itself, and a page's `main_class` block holds the bare
  word (`wide`); a `<summary>` holding a heading is fenced with `djlint:off`, since a line break
  inside it draws as a space before the heading. Two application tests that matched markup down
  to a newline match it whatever the whitespace.
- **The proof that nothing drew differently**, kept for the next change of this kind:
  `tools/a11y/test_page_snapshot.py` records every page each demo role reaches at 390 and 1280 px
  (the visible text, and every element's computed style and box), and
  `tools/a11y/compare_snapshots.py` compares two runs. Before and after formatting, 354 page
  views drew the same; the one page that differed (My schedule at 390 px, by a few elements'
  style and a 24 px height) differs as much between two runs of the same code. For what the
  snapshot cannot render (dialogs, confirmation and error states, mail, the agreement's PDF),
  each template's text was compared before and after: identical but for whitespace and for quote
  style inside template tags, with every one of the 908 places whitespace was added sorted by
  what stands either side and the 29 not at a block, table-cell or flex boundary read one by one.

**Decided by** SK on 2026-11-24.

### A21. TR-30: a scheduled job's memory, measured, and held to 400 MB

**Original (TR-30).** "A scheduled job while running: ~60–100 MB, transient", among estimates "to
be measured in the first week and recorded".

**Measured.**
- **The daily jobs** fit the estimate: the daily FCC file imports at about 100 MB.
- **The weekly complete FCC file does not** (TR-13): 558 MB when first imported, 623 to 627 MB at
  its peak on production on 2026-11-03, and 576 MB on the development server on 2026-11-23, in
  about fifteen minutes. With the web application near 300 MB, that is about 930 MB of the
  Nanode's 956 MB, and the import touched swap. No out-of-memory kill is recorded.

**Decision.** A scheduled job runs under a soft memory limit of **400 MB** (systemd `MemoryHigh`).
Above it the kernel reclaims the job's own memory into swap, so the job is slowed rather than the
web workers squeezed. A hard limit was not chosen: it would kill the import instead of slowing it.
Tried on the development server on 2026-11-25 with the weekly file: 14 minutes against 15
without the limit, 400 MB peak, 218 MB in swap. The swap it fills is free again when it ends.
**The nightly backup (TR-22) also reaches the limit:** on production, 2026-11-22 to 25, before it
was set, it peaked at 353 to 515 MB, 32 seconds a night, much of it the pages of the database it
reads and writes, which the limit drops first. Its first run under the limit, on 2026-11-26,
finished ok in 30 seconds, held at 400 MB with 19 MB in swap: no slower than before.

**Decided by** SK on 2026-11-25.

### A22. TR-35, TR-37: coverage, types, the commit hook and factories

**Original.** TR-35: "factories for the models, coverage measured and reported; the service layer
(TR-8) at or above 80 % line coverage". TR-37: "`ruff` (lint and format) and `djlint` for
templates, run by pre-commit locally and by CI. Type hints on the service layer, checked with
`mypy` in non-strict mode." Until now only ruff and djLint (A19, A20) were in place.

**Decision.**
- **Coverage is measured on every run** (`pytest-cov`), and `tools/check.sh` and CI fail when the
  service layer, TR-8's `services` modules of each domain, falls below 80 %. At adoption it stood
  at 96 %, and the application as a whole at 93 %. Tests, migrations and the factories are not
  counted.
- **mypy checks the service layer** in `tools/check.sh` and CI, with `django-stubs` for Django's own
  types. Non-strict, as TR-37 says, and one step further for a start: a value that may be `None`
  is not yet an error (`strict_optional = false`), since a nullable field would otherwise need a
  guard at each use. The eleven findings at adoption were missing annotations and one dictionary
  typed too narrowly; none was a defect.
- **pre-commit runs `tools/check.sh quick`** before each commit, once `pre-commit install` has been
  run in a clone. The full check, with the accessibility sweep, stays a deliberate run before a
  push, and CI runs everything.
- **Factories** (`factory_boy`) for the models a test most often builds: accounts, invitations and
  entry links, and an event down to its slots, sign-ups, waitlist and captains
  (`apps/factories.py`). A sign-up made by a factory makes everything it stands on. The tests
  written before keep their own helpers and fixtures; a new test may use either.

**Decided by** SK on 2026-11-25.

### A23. TR-26: timestamps where something reads them

**Original (TR-26).** "Every table has `created`/`updated` timestamps." One table, `Event`, has both.

**Decision.** Not every table. Every change a person makes is already in the append-only audit log
(TR-21) with who made it, when, and what it was before and after, which an `updated` column would
only half say; an import or log table has no meaningful `updated` at all. A table gains
`created` or `updated` when a page shows it or a rule needs it, with the migration that adds it.

**Decided by** SK on 2026-11-25.

### A24. TR-39: the requirement in the commit message

**Original (TR-39).** "The requirement ID it implements is in the commit message."

**Decision.** A commit that implements something new names what it implements: the FR, the TR, or
the addendum entry. A fix, a test or a chore needs no identifier. Commits here do not cite the
club's own issue tracker: this history is public and points only to public records, and a change is
traced back to the report behind it through the club's own tracker and AI usage log, which stay
with the club.

**Decided by** SK on 2026-11-25.

### A25. §8 and §9: this addendum, not ADRs; no `vapid_keys` command

**Original.** §8: "Architecture decision records (`docs/adr/NNNN-title.md`) capture any later
deviation from this document, with the TR it supersedes." §9: "push is disabled in dev unless a
VAPID pair is generated with `manage.py vapid_keys`."

**Decision.**
- **This addendum is where a deviation is recorded**, with the TR it touches, and there is no
  `docs/adr/`. One dated history beside the text it changes is read; a folder of records apart from
  it was not kept.
- **There is no `vapid_keys` command.** A server's deployment makes the key pair for browser
  notifications on its first deploy and keeps it in the server's settings. On a laptop, push stays
  off unless `VAPID_PUBLIC_KEY` and `VAPID_PRIVATE_KEY` are set by hand to an EC P-256 pair, which
  the application tests do not need.

**Decided by** SK on 2026-11-25.

### A26. TR-9: TinyMCE 7 under its GPL option

**Original (TR-9).** "TinyMCE 8 under its GPL-2.0-or-later option (`license_key: 'gpl'`)." *As
built (2026-09-15):* "`django-tinymce` 4.1.0, which bundles TinyMCE 6.8.4 under the MIT license
(no license key)."

**Decision.** `django-tinymce` 5.0.0, a Dependabot update merged on 2026-11-25, bundles **TinyMCE
7.8.0**, which is licensed GPL-2.0-or-later and asks for `license_key: 'gpl'` in its
configuration. The key is set, the editor's feature set is unchanged, and `NOTICE` names TinyMCE 7
and its license. GPL-2.0-or-later is compatible with this repository's GPL-3.0-or-later.

**Decided by** SK on 2026-11-25, merging the update.

### A27. TR-16, §2.6: Confirm Access after django-allauth 65.22

**Original (TR-16; §2.6 of the functional requirements).** Enrolling a passkey or an authenticator
app goes through the library's Confirm Access, which takes a password or a passkey. Until this
update a sign-in in the last few minutes counted as the confirmation.

**Decision.**
- **Adding a second factor always asks first.** From 65.22 the library counts only a
  confirmation, not a sign-in, as recent proof, so a member who has just signed in and goes to add
  a passkey or an authenticator app is asked for their password (or passkey) once more. The
  stricter rule is kept rather than worked around: it costs one step, and restoring the old one
  would mean code against the library's internals.
- **No code by mail.** 65.22 also offers confirming by a code sent to the member's address unless
  told otherwise. `ACCOUNT_REAUTHENTICATION_METHODS` is set to a password and a second factor:
  a mailed code proves the mailbox, not the person (§2.6).

**Decided by** SK on 2026-11-25.

### A28. TR-8: token authentication waits with the native client

**Original (TR-8).** "Django Ninja … using session authentication for the web and token
authentication for a future native client. Both the templates and the API call one service
layer."

**Decision.**
- **No token authentication until FR-97 is taken up.** The native client it is for is [Later]
  in the functional requirements and nobody has written one. A token is a credential: it would
  have to be issued, listed, revoked and rotated, and until a client uses it, it is a way into
  the API with no user. The API keeps session authentication alone; when FR-97 comes up, token
  authentication comes with it.
- **The API reads through the service layer now.** `/api/v1/events` asked the database itself,
  with a rule of its own for which events to list. It now calls the same function as the Events
  page, so the two cannot disagree: an officer sees every event, anybody else the published,
  locked and completed ones and the drafts of events they captain.

**Decided by** SK on 2026-11-27.

**Amended 2026-11-27: announced events only.** The API does not list what the page lists, and
the sentence above that says the two cannot disagree no longer holds. `/api/v1/events` lists the
published, locked and completed events, whoever asks, as it did before; a draft or a canceled
event stays on the Events page for those who may see it there. The list is still taken through
the page's service and narrowed to the announced states, so who may see an event is decided in
one place. **Decided by** SK, 2026-11-27, told that the API had begun to list drafts and canceled
events to officers and captains.

### A29. The data model: the tables TR-26's table does not name

**Original (TR-26).** The table of tables, by app. A12 (the event's own start and end in place of
`OperatingPeriod`; `OnAirRange`), A13 (`Outbox` has no channel) and A14 (the `cache` table) have
recorded three changes since. The rest are recorded here, so the table and this addendum together
name every table the application has.

**Record.**
- `credentials`: **`UlsLicense`**, the local table built from the FCC's bulk files (TR-13), one row
  per callsign, which the join forms, the sync and the License card read; **`UlsStaging`**,
  scratch rows for one import run, emptied at the start of every run and never read by the
  application; **`CredentialDecision`**, every act that changed whether somebody holds access, in
  the order they happened, which the Approvals page lists (FR-128).
- `events`: **`SlotWarning`**, one at-risk warning sent for a slot in a given state, so the same
  state is not warned about twice within the rate limit (FR-73); the table's `WaitlistEntry` is
  named **`Waitlist`** in the code (FR-57).
- `comms`: `Outbox` carries **`link`**, the page a browser notification opens (FR-112), since
  2026-11-27 (migration `comms/0005`).

No decision changes the model here; the entry records what is there.

**Recorded** at SK's request on 2026-11-27, from the models as they stand at ARCOps `7135f62`.

### A30. TR-28: no retention period shorter than 30 days

**Original (TR-28).** "`retention:apply` (TR-11) implements §4.3 exactly: it deletes on schedule
what is not a member's own record, logs what it did to the audit log by count, and never touches a
row under a legal hold flag." The periods are configuration (`defaults.retention_*_days`), which
the settings page takes as any whole number.

**Decision.** The job reads any period below 30 days as 30. What it deletes cannot be brought back,
and the settings page put no bound on the number: a 0 for messages would have blanked every
message body at the next 03:30 run, and a negative number for responsible adults would have
reached slots still ahead. The shipped periods (365, 365 and 90 days) are unchanged; a club may
still set any period of 30 days or more.

**Decided by** SK on 2026-11-30.

### A31. TR-18: the per-address sign-in limits fit a room on one address

**Original (TR-18).** "nginx `limit_req` on the sign-in, reset, and invitation endpoints, plus
application-level lockout after repeated failures with a notice to the account owner (FR-99).
*Why:* nginx stops the flood before Python sees it; the application handles the per-account rule."
The application also carried a per-address limit of its own: 5 failed sign-ins and 5 reset requests
in 5 minutes.

**Decision.** The application's per-address limits are 60 failed sign-ins and 30 reset requests in
5 minutes; the per-account lock is unchanged at 10 in 5 minutes, with its notice to the owner.
allauth spends the budget before it checks the password, so a meeting signing in from the
campus's one public address was refused after five typos between them, the right password
included, for five minutes. nginx's own limit (TR-18) was already sized for that room; the
application's per-address limit now sits above it, and the per-account rule does the locking, as
TR-18 says.

**Decided by** SK on 2026-11-30.

### A32. TR-28: job runs are kept 90 days

**Original (TR-28).** "`retention:apply` (TR-11) implements §4.3 exactly." §4.3 names what is
deleted about people; it says nothing of the job-run table (`JobRun`), which every scheduled run
adds a row to, about 630 a day, and which nothing pruned.

**Decision.** `retention:apply` also deletes job runs older than 90 days, keeping each job's last
good run and the last good weekly FCC import however old, so a job failing for months still shows
as stale rather than as never run. Job runs are the application's own operating record, not a
member's. The table gets an index for "the last run of each job" (migration `ops/0012`), which
`/healthz`, the self-check and the status page ask every few minutes.

**Decided by** SK on 2026-11-30.

### A33. TR-11: mail to many people is sent by a job, not by the page

**Original (TR-11).** "Scheduled jobs: systemd timers running Django management commands, one per
job." The jobs it names do not include sending mail a page asks for: every page sent its own,
inside the request.

**Decision.** An announcement (FR-75) and an event's publication with **Announce to members**
(FR-44) queue their messages (`Outbox` state *queued*), and a new job, `outbox:send`, sends them
every minute. Each message in the outbox, and in the member's Messages, is there at once; the mail
follows within a minute. Each message is claimed by one conditional update before it is sent, so
two runs never send one twice, and one a run was killed while sending stays *failed* with
"Interrupted while sending.", where an officer can see it, rather than going a second time. A page
writing to a few hundred members passed the web server's 60-second limit: the worker was killed
partway, half the members had mail, and the officer, seeing an error, sent it again. Mail to one
person or a handful is still sent by the page or job that writes it. No new process: the job is a
systemd timer like the others.

**Decided by** SK on 2026-11-30, asking for the audit's announcement finding to be fixed as filed.

### A34. TR-4, TR-5 and A8: a page's parts are server-side components (django-cotton)

**Original (TR-4).** "**Front end: server-rendered Django templates, progressively enhanced with
htmx** and a small amount of plain JavaScript; **no single-page framework**." A8 made the
stylesheet hand-written, with no framework, and named the kit page as where a part is defined.

**What went wrong.** The kit page drew each part once, but every page copied the markup rather
than calling it: 105 hand-written labels in 36 templates, the shared field partial included in 6
places, and about 335 selector lines in `pages.css` and `roster.css`. Pages drifted from each
other one at a time (the Approvals search box was built differently from the Members one;
Settings put its help above the box, against the Forms rule), and each fix went to the pages where
it showed: five of the nine changes before this one adjusted spacing or layout on one to three
pages each.

**Decision.** The parts are components in `templates/components/`, written into a page as
`<c-button>`, `<c-field>`, `<c-panel>`, `<c-page-head>`, `<c-search>` and `<c-confirm>`
(`docs/INTERFACE.md`, "Components"), using **django-cotton 2.9.0** (MIT). It compiles each
`<c-…>` tag into an include as the template is loaded, so TR-4 holds unchanged: nothing runs in
the browser, there is no build step and no Node, and every page still works with JavaScript off.
The stylesheets and Material 3 approach of A8 are untouched; a component draws the classes they
already style. The configuration is written out in `config/settings/base.py` (its
`SimpleAppConfig`, so the library does not rewrite `TEMPLATES` at start-up), and components are
isolated: one sees only what it is handed, plus the request, the user and their permissions. The
library does patch Django's template lexer, to allow a template tag inside a component's
attribute; it is pinned, and the application tests and the accessibility sweep run through it.

`tools/check_interface.sh` refuses a hand-written button, dialog, field, panel or page head in any
template outside `templates/components/`. The 74 templates written before the components, holding
398 such parts, are listed in `tools/interface_debt.txt` with a count each that may only fall, so
a new page is built from components from its first line and an old one cannot gain a part by
hand. Approvals, Members, Settings and the kit page were converted first: a snapshot of every page
for seven roles at two widths (`tools/a11y/test_page_snapshot.py`) showed Members and every event
form drawn exactly as before, and Approvals and Settings changed only as meant (Settings' help now
follows its box).

*Considered:* a visual library (Bootstrap and the like), which would mean rewriting every template
against A8's color roles and would not stop a page copying markup; web-component kits (Shoelace,
Web Awesome, `@material/web`), which draw nothing without JavaScript (TR-4); `django-components`,
which also brings per-component Python classes and media handling this application does not need.

**Requested by** the project lead on 2026-12-03 as a trial on a branch; adopting it is the project
lead's decision after review of the converted pages. **Merged** into `main` by the project lead on
2026-12-04, which adopts it (SK, 2026-12-04: "yes, the merge adopts A34 and A35").

### A35. TR-5, A16: the stylesheets in cascade layers

**Original (A16).** The eleven files are linked by `templates/base.html` "in that order, which is
the cascade's order", and cascade layers were not adopted, "which would let a later file beat a
more specific rule in an earlier one and so change what pages draw. Either can be a deliberate
change of its own." This is that change.

**Why.** Between files, a later file won only against a selector no more specific than its own,
so whether a page's rule or a component's applied depended on both the file order and the length
of two selectors in different files. A component could not say "this is my default" and mean it,
and a page could not override one without out-specifying it. With layers, which file a rule is
in says what it may override.

**Decision.**
- **`templates/base.html` links one file, `static/css/app.css`**, which imports the others into
  six layers in this order: `tokens`; `base`; `components` (`components.css`, `forms.css`,
  `tables.css`); `frame` (`shell.css`, `signed-out.css`, `footer.css`); `pages` (`manage.css`,
  `roster.css`, `pages.css`); `flow` (`flow.css`, new). A later layer beats an earlier one
  whatever the selectors; inside a layer, specificity and file order decide as before
  (`docs/INTERFACE.md`, "Stylesheets"). Nothing is built; apart from the moves below, every
  rule is where it was.
- **The frame comes after the components**, not before as the files were linked: the sidebar's
  and top bar's controls are `<button>`s drawn their own way, and below the components the
  generic button rule would have repainted them.
- **Moved to the layer that says what they are for:** to `base.css`, the `h3` default and, from
  `roster.css`, the print rule that sets a link as plain words (in the pages layer it beat links
  that color themselves, the skip link among them); the empty state to `tables.css`; and to
  `flow.css`, the last layer, the rules by which a card's, a section's, a panel body's and a
  definition's first and last child sit on its padding, so that a part's own margin (a stepper's,
  a fold's) cannot push against a box's edge. Two rules in `roster.css` now name the case they
  mean, where before a longer selector in another file quietly overrode them: the slot dialog's
  field width leaves a field of tick boxes alone, and a group of fields keeps the line above it
  when it follows another.
- **`[hidden]` is the one rule outside the layers**, at the end of `app.css`, without
  `!important`. Between layers `!important` runs backwards (an earlier layer's wins), which would
  have stopped the roster's print rule from showing the hours the screen folds.
- **Cost:** one more request before the first paint (`app.css`, then the eleven files together).
  A browser without cascade layers (Chrome before 99, Firefox before 97, Safari before 15.4, all
  2022) ignores every import and draws
  the pages unstyled; the application already needs features from 2025 and 2026 (A9, A10).

**Verified unchanged.** Each element's computed style, `::before`, `::after`, `::marker` and
`::placeholder` included, compared in the page with the eleven files as they were linked before,
on every page the role reaches: a sysadmin (54 pages), a member (12) and signed out (3), each at
390, 700, 860 and 1280 px, in dark, in forced colors and in print: no difference in any of the 21.
The comparison found one difference on the way, the skip link's printed color, which the print
rule's move above restored. Four of a sysadmin's pages, screenshotted at 1280 and 390 px, match
the old stylesheets pixel for pixel.

**Requested by** SK on 2026-12-03 ("yeah I like your suggestions"), following A34; adopting it is
the project lead's decision after review. **Merged** into `main` with A34 by the project lead on
2026-12-04, which adopts it (SK, 2026-12-04: "yes, the merge adopts A34 and A35").

### A36. TR-32, TR-40, TR-41: a club is created once; the overlay is retired

**Original.** TR-32 seeds the settings from a configuration directory and lets the file win again
when the import is run with `--reset`. TR-41 lays an overlay directory over the defaults, and
the deploy copies it to the server and runs the import on every deploy. So a club's settings had
two homes, the file and the database, and the deploy kept the file in play.

**Decision.**
- **`club_import` creates a club, once, in an empty database:** from the generic defaults in
  `config/`, or from a directory with the same layout laid over them. On a database that already
  holds a club it says so and changes nothing, so a deploy still calling it is harmless.
  `--reset` and `--resign-by` are gone.
- **After that the database is the only home** of the club's settings, levels, credentials,
  agreements and message text, each changed on its page (Settings, Permission levels, Agreement
  text, Message text; requirements addenda A52 to A55).
- **The overlay is retired:** `CLUB_OVERLAY_DIR`, and with it the overlay's templates and
  `static/club/`. A club's logo and icons are uploaded on Settings and kept under the media
  directory, which the nightly backup already holds. A branding value that pointed into an
  overlay shows no image until one is uploaded. A club created from its own directory brings
  the images that directory names: the import copies them to where an upload goes.
- **What a release adds still reaches every club, without a file:**
  - a **setting** a club has no row for takes the value in `config/club.example.yaml`;
  - a **capability's** permission row, and every shipped **message template** not yet in the
    database, are written after each `migrate`, which every deploy runs;
  - a **capability granted to the shipped levels** is granted by a data migration, adding it to
    those levels by name and never taking anything away, as accounts migration 0022 does.
- **TR-40 stands:** the public repository still ships a working generic club, and the code still
  never names one.

**Decided** by SK on 2026-12-08 (ARCOps #38's part 3; "go with the migration" for capabilities).
The private deployment stops installing the overlay and running the import in the same change.
*Record:* this addendum.

### A37. TR-33: a server error makes the self-check fail

**Original.** TR-33's self-check fails when `/healthz` does, which is when the database is
unreachable. A page that answered with a server error (5xx) was logged and nothing more, so a
broken page went unnoticed until someone mentioned it.

**Decision.**
- **Every server error is counted** in the database (when, the route, the status; the route only,
  as in the request log). `/healthz` reports the last day's count as `server_errors_24h`.
- **The self-check fails while any happened in the last ten minutes**, so the healthchecks.io
  check that already watches it alerts, and clears on its own once the page stops failing. Any
  error, not a number of them: a club's traffic is small, and each one is a bug.
- **The count is kept thirty days** by the retention pass.
- An error the application never sees (a worker killed for running too long, the web server's own
  502) is not counted.

**Decided** by SK on 2026-12-09, choosing "any error" over a threshold. *Record:* this addendum.

### A38. TR-17, §2.6: each guarded act keeps its own ask

**Original (TR-17, as built 2026-09-20).** "Two conditions are added on top of it: the most recent
authentication record must carry the library's own `reauthenticated` mark, so a sign-in never
counts, and its timestamp is written to the session as spent, so the next act asks again."

**Decision.** A third condition, for functional addendum A60. `apps/accounts/reauth.py` keeps in
the session when each guarded act (`raise`, `computer_password`) last sent the person to Confirm
Access; a view notes it (`ask(request, act)`) just before redirecting there. `is_confirmed(request,
act)` counts the latest reauthentication only if it was given between that act's ask and five
minutes after it, and `spend(request, act)` marks it spent and drops that act's ask. The library's
own reauthentication flow, and the enrolling of a second factor it guards (A27), are unchanged.

**Decided** by SK on 2026-12-10. *Record:* this addendum.

### A39. §4: a CSV export cannot carry a formula

**Original.** Every CSV export (FR-31, FR-84, FR-85, FR-86, FR-87, FR-124, FR-128) wrote each cell
as it was. Names and notes are typed by members, and a spreadsheet runs a cell that starts with
`=`, `+`, `-` or `@` as a formula: a member's note could put a working link, or a formula reading
the cells around it, into an officer's spreadsheet.

**Decision.** Every CSV export writes through one writer, `apps.ops.tables.csv_writer`. A text
cell that starts with `=`, `+`, `-`, `@`, a tab or a carriage return is written with a leading
apostrophe, which a spreadsheet reads as text. Numbers are left as numbers. A phone number written
with its country code (`+44 …`) therefore starts with the apostrophe in the file. Times stay ISO
8601.

**Decided** by SK on 2026-12-10. *Record:* this addendum.

### A40. TR-37: types checked on the whole application

**Original (A22).** mypy checked the service layer only, with `strict_optional = false`: a value
that may be `None` was not yet an error. Run over the whole application, it reported 136
findings. 88 of them came from that setting, because django-stubs reports a nullable field
under it. The rest were attributes set on a model or form field for a page, form fields read
through `self.fields`, and annotations too narrow or missing.

**Decision.**
- **mypy checks the whole application**, `apps/` and `config/`, tests and migrations included,
  in `tools/check.sh` and CI. Still non-strict.
- **A value that may be `None` is checked as one**: `strict_optional = false` is dropped. A
  nullable field is read behind a guard, or where a query already rules `None` out.
- **An attribute set for a page** (a row's `reversible`, a license's `days_left`) keeps its
  `# type: ignore[attr-defined]`, with what it is for, as the service layer already did.
- At adoption the findings were type annotations, with two exceptions found while fixing them.
  An agreement with no template, once approved, read the template's title for the approval
  message and failed; it now falls back to the credential's name, as the other messages do.
  The weekly digest wrote the time of an event with a start and no end and failed; such an
  event is now listed without its time. The list of mentors needed skips an event with no start,
  where it failed in the same way.

**Decided** by SK on 2026-12-11. *Record:* this addendum.

### A41. TR-35: only the factories tests use

**Original (A22).** Factories for "accounts, invitations and entry links, and an event down to its
slots, sign-ups, waitlist and captains"; a new test could use them or the older helpers and
fixtures. Three weeks on, tests used two of the twelve: the account and the guardian
link. The other ten were reached only by the test that checks each factory saves a row, so they
were kept and type-checked but protected nothing.

**Decision.**
- **`apps/factories.py` keeps the account and guardian-link factories**, the two tests use. The
  invitation, entry-link, event, location, position, slot, role-capacity, sign-up, waitlist and
  captain factories are removed, with their lines in the factories' own test.
- **A factory is added with the first test that uses it**, not ahead of one. `factory_boy` stays.

**Decided** by SK on 2026-12-14. *Record:* this addendum.

### A42. FR-118, §2.1: deleting an account is a sysadmin's alone

**Original.** FR-118 and the permissions table give the deletion of an account to a sysadmin
alone (NAF, 2026-09-19). As built, it was a capability like the others, `delete_accounts`, held
by a sysadmin by default, and the Permission levels page offered it to any level. A level holding
it could delete its peers and the accounts above it, because the deletion checked no rank; a
security scan on 2026-12-15 reported it.

**Decision.**
- **The capability is never granted to a level.** `apps/ops/capabilities.py` names it in
  `SYSADMIN_ONLY`; the Permission levels page offers only the rest, and ignores the box if it is
  posted anyway.
- **The deletion refuses anyone but a sysadmin** acting at the top level, and a sysadmin's own
  account (`apps.accounts.services.delete_account`), whatever capabilities the actor holds.
- **A club that had granted it loses the grant**: migration `ops/0016` takes it off every level
  and every account it was given to directly. It is not undone by reversing the migration.

**Decided** by SK on 2026-12-15. *Record:* this addendum.

### A43. TR-17, A38: a confirmation counts only for the page it was given for

**Original (A38).** Each guarded act noted when it sent the person to Confirm Access, and the
next reauthentication within five minutes of that ask counted for it. With two asks waiting, one
confirmation satisfied both: whoever held a session left open could ask for a raise to Sysadmin,
or for any other guarded act, while the person confirmed something else, and the person's
confirmation completed it. A security scan on 2026-12-15 reported it.

**Decision.**
- **An ask names the page Confirm Access returns to**: `ask(request, act, back)` keeps it, and
  answers Confirm Access's address with that page as its `next`. A raise's page names the level
  it raises to (`/me/level/?raise=<level>`).
- **A confirmation records the page it was given for**: a receiver of the sign-in library's
  `authentication_step_completed` signal keeps the `next` of every reauthentication, by password
  or passkey. `is_confirmed(request, act, back)` counts it only if that page is the act's own.
- The four guarded acts use it: raising the level, the station computer password, adding or
  taking off one's own address, and turning two-step verification off.
- **Not covered**: a link that sends the person to Confirm Access for a page they did not ask
  for. That needs both the session and the person's confirmation, and is accepted.

**Decided** by SK on 2026-12-15. *Record:* this addendum.

### A44. TR-27: a migration leaves the release before it working

**Original (TR-27).** "Django migrations, committed, run by `deploy.sh` before the service
[…]". Nothing said what a migration may do to the release still running while it is applied.

**Decision.** A deploy migrates the database first and restarts the application after, so for a
few seconds, longer with one database per club, the previous release answers requests against the
new schema. Run on PostgreSQL 17, that release failed after a column was removed (the log and the
leaderboard) and after a column was added that it could not insert without (creating an account).
Four migrations from the month before had that shape. From now on:
- **A column or table is dropped or renamed one release after the code stops using it**, never in
  the release that stops using it. The migration that drops it carries a line
  `# deploy-safe: <why the running code no longer needs it>`.
- **A new column the old code does not know about has a database default** (`db_default=`) or
  allows NULL, so a row the previous release inserts still succeeds.
- `tools/check_migrations_deploy_safe.sh`, run by `tools/check.sh` and CI, refuses either kind in
  any migration newer than those already written, unless it carries that line.

**Decided** by SK on 2026-12-18, choosing the rule and a guard over leaving it for review.
*Record:* this addendum.

### A45. TR-33: a visitor's `/healthz` says only whether the database answers

**Original (TR-33).** "`/healthz` returns the database's reachability, the last `uls:sync` time,
and the outbox failure count, and is what `deploy/run-remote.sh status` reads."

**Decision.** Anyone on the internet could read the full answer: the release, every job's last
success, whether mail is on, and the day's mail failures and server errors, at about 45 queries a
request. A visitor now gets `{"db": "ok"}` (or the error) with 200 or 503, from one query. The
full answer, as TR-33 describes it, goes to a request made on the server itself, which is how the
deploy, the self-check and the status read fetch it, and to a signed-in member who may see job
status. A request counts as made on the server when it carries neither `X-Real-IP` nor
`X-Forwarded-For` and comes from the local socket or loopback: the web server in front sets both
headers on everything it passes on, and a visitor cannot remove them. A front end that stops
setting them would show visitors the full answer again.

**Decided** by SK on 2026-12-18, approving the fix to the audit's finding.
*Record:* this addendum.

<sub>Addendum drafted by Claude (Anthropic), `claude-opus-5-5`, at SK's direction on 2026-10-19
(A1 to A4), 2026-10-20 (A5), 2026-10-26 (A6), 2026-10-28 (A7), 2026-10-30 (A8), 2026-11-03 (A9), 2026-11-06 (A10), 2026-11-12 (A11), 2026-11-16 (A12, A13), 2026-11-19 (A14, A15), 2026-11-23 (A16 to A19), 2026-11-24 (A20), 2026-11-25 (A21 to A27), 2026-11-27 (A28 and its amendment, A29), 2026-11-30 (A30 to A33), 2026-12-03 (A34, A35), 2026-12-04 (their merge and adoption) 2026-12-08 (A36), 2026-12-09 (A37) 2026-12-10 (A38, A39), 2026-12-11 (A40), 2026-12-14 (A41), 2026-12-15 (A42, A43) and 2026-12-18 (A44, A45), from the dated decision records named in each entry; the
technical requirements above are unchanged.<br>Co-Authored-By: Claude Opus 5.5
&lt;noreply@anthropic.com&gt;</sub>
