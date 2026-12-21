# AI Usage Log: ops.w3usr.org

A project of the University of Scranton Amateur Radio Club (W3USR).

This log records every substantive AI-assisted session for the W3USR operations and contest
support web application.

Required by the University of Scranton AI Policy, the HamSCI Generative AI Use Agreement,
NASA and NSF guidance on generative AI in funded research, and the expectations of any funder
named in `CLAUDE.md`. See `.claude/rules/ai-governance.md`.

**This repository is public, so this log is public.** Write entries that are accurate and
that you are content to have read by the University, by a funder, and by the wider amateur
radio community. Understating the scope of AI use is the failure to avoid.

---

## Entry format

```
## [YYYY-MM-DD HH:MM TZ]
- **Tool**: Claude (Anthropic), <exact-model-id>
- **Session Purpose**: What this session set out to do
- **Sections/Files Affected**: The specific files or documents touched
- **Nature of Contribution**: Draft / Edit / Analysis / Code generation / Research / Scaffolding
- **Human Review Status**: Reviewed and verified / Partially reviewed / Pending review
- **Git Hash**: Filled in after committing
```

Date and time come from the system clock via `date`, never from an estimate. The Tool field
carries the actual running model ID.

---

<!-- Append new entries below this line, newest at the bottom. -->

## [2026-09-12 15:24 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: Convert the fresh `ai_project_template` instantiation into the
  ops.w3usr.org project: relicense to GPL-3.0, write a requirements skeleton for a later
  requirements session, and stand up a holding page so the domain serves something while the
  application is designed.
- **Sections/Files Affected**: `LICENSE` (replaced with GNU GPL v3); `NOTICE` (rewritten:
  GPL notice, club-seal and University trademark statement, template attribution);
  `README.md` and `CLAUDE.md` (rewritten for this project; visibility recorded as public with
  the reason, and the never-commit list tightened because the repository is public);
  `docs/REQUIREMENTS.md` (new, a skeleton with no decided requirements);
  `web/index.html`, `web/favicon.ico`, `web/assets/` (new holding page and images derived
  from the club logo); `ai/ai_usage_log.md` (reset; template entries removed);
  `.claude/rules/ai-governance.md` (funder section resolved, project-specific section written
  for a public repository); `.claude/rules/latex-writing.md` (deleted; no LaTeX here).
- **Nature of Contribution**: Scaffolding, draft, and code generation. The GPL-3.0 text was
  retrieved from the GitHub licenses API rather than reproduced from memory. Holding-page
  colors were sampled from the club logo file. Text contrast was computed against the WCAG
  2.1 formula, which caught a focus-ring that failed SC 1.4.11; it was changed.
- **Human Review Status**: Partially reviewed. The scaffolding, license, and holding page were
  directed by W2NAF and are his to confirm. `docs/REQUIREMENTS.md` is explicitly **not**
  reviewed or adopted: it is a skeleton of headings and open questions, it contains no decided
  requirements, and it is to be revised in a dedicated session. Placeholders marked `{{TBD}}`
  in `CLAUDE.md` (project lead, trustee, meeting time, project period) await club input.
- **Git Hash**: 58c1332

## [2026-09-12 15:47 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: Make the club-page link on the holding page use the same URL form as
  the Cloudflare redirect target, so a visitor and a redirected visitor land in the same
  place.
- **Sections/Files Affected**: `web/index.html` (one href)
- **Nature of Contribution**: Edit
- **Human Review Status**: Pending review. The URL `https://scranton.edu/w3usr` is taken from
  the w3usr GitHub organisation profile and could NOT be verified: scranton.edu refuses
  connections from the machines available to this session. W2NAF is to confirm it in a
  browser, and if it redirects, the landing URL should replace it here and in the redirect
  rule.
- **Git Hash**: ab23403

## [2026-09-12 15:52 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: Correct the University club page URL. The previous value was a guess
  taken from the w3usr GitHub organisation profile and was wrong; W2NAF supplied the real one.
- **Sections/Files Affected**: `web/index.html` (the club page button),
  `docs/REQUIREMENTS.md` §3.4 and §8 (references to the club's public web presence)
- **Nature of Contribution**: Edit
- **Human Review Status**: Reviewed and verified. The URL
  `https://www.scranton.edu/academics/cas/physics-engineering/w3usr/index.shtml` was supplied
  by W2NAF from his browser on 2026-09-12. It remains unverifiable from this network, because
  scranton.edu refuses connections from the machines available to this session.
- **Git Hash**: f3e3e59

## [2026-09-12 15:58 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: Point the club page link at the University's vanity URL,
  `https://scranton.edu/w3usr`, rather than the department page it resolves to. The
  University maintains the vanity mapping, so it survives a site reorganisation that would
  break a deep path.
- **Sections/Files Affected**: `web/index.html` (the club page button),
  `docs/REQUIREMENTS.md` §3.4
- **Nature of Contribution**: Edit
- **Human Review Status**: Reviewed and verified. W2NAF confirmed on 2026-09-12 that
  `scranton.edu/w3usr` redirects to
  `https://www.scranton.edu/academics/cas/physics-engineering/w3usr/index.shtml`. Neither URL
  is reachable from this network, so his browser is the source.
- **Git Hash**: 644db55

## [2026-09-12 23:04 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Turn the faculty advisor's dictated first-pass description of the
  application into the functional requirements document: 101 numbered requirements (FR-1 to
  FR-101) with v1 priorities, a permission matrix, a guardian model for minors, a credential
  mechanism generalising license, station access, and IT access, slot viability rules including
  a named control operator and a chaperone check, and 15 open questions for the advisor.
- **Sections/Files Affected**: `docs/REQUIREMENTS.md` (rewritten from the shell; all sections),
  `CLAUDE.md` (project overview and tree entry now say requirements are drafted, awaiting
  adoption)
- **Nature of Contribution**: Draft and analysis. The requirements' content is the advisor's
  dictation, quoted verbatim where it decides something; additions are marked "(added)" in the
  text and tabulated with reasons in section 9. Contest rules (PA QSO Party, School Club
  Roundup) and the contest calendar's field list were verified against their sources on
  2026-09-12; the Part 97 section numbers cited in FR-63 were not and are flagged for
  verification.
- **Human Review Status**: Pending review; the document's own status is "Draft; not adopted".
- **Git Hash**: 3a7ca46

## [2026-09-12 23:25 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Apply NAF's correction that members must be able to change their own
  callsign (vanity grant, new sequential call on upgrade). The first draft had made the
  callsign sysadmin-only alongside the FCC-sourced license fields.
- **Sections/Files Affected**: `docs/REQUIREMENTS.md`: FR-8 callsign row; FR-14 (lookup also
  fires on callsign entry or change); new FR-102 (change flow: immediate FCC lookup, name-
  mismatch flag, unverified state until ULS knows the call, callsign history, audit, override
  re-confirmation); permission matrix row; section 9 "Decisions taken after the first draft"
  with NAF's words verbatim.
- **Nature of Contribution**: Edit. The decision is NAF's; the change-flow detail in FR-102 is
  the assistant's and is marked as such.
- **Human Review Status**: Partially reviewed. NAF stated the decision and saw the summary of
  the applied changes; FR-102's full text is pending his read.
- **Git Hash**: baafc34

## [2026-09-13 02:58 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Record the outbound-mail decision in the requirements without host
  details, and adjust FR-81 to what v1 can deliver under it.
- **Sections/Files Affected**: `docs/REQUIREMENTS.md` §6 (outbound mail: decided, Postfix on
  the origin, application submits to localhost; reason and consequences), FR-81 (list mail
  carries unsubscribe link and List-Unsubscribe header; in-application bounce record demoted
  to Should for v1, bounces readable in the club mailbox)
- **Nature of Contribution**: Edit. The decision is the faculty advisor's.
- **Human Review Status**: Pending review
- **Git Hash**: b1acfe6

## [2026-09-13 03:05 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Apply NAF's direction that the system stay useful if email breaks: no
  action may require an email to be delivered, invitations show the issuer a link and text to
  send by hand, and the sign-in page carries a "Forgot username or password?" link. Also
  restate FR-7 (sysadmin temporary password) as explicitly one-time use with unused-expiry,
  per his second instruction.
- **Sections/Files Affected**: `docs/REQUIREMENTS.md`: new §3.8.1 "Email independence" with
  NAF's words verbatim and FR-103 to FR-108 (flow-by-flow email-free paths table; invitation
  link and text shown to issuer; email delivery on/off mode with an outbox; recipient export
  for announcements; forgot-username-or-password link with non-enumerating response and
  email-off fallback; in-application notifications); FR-7 sharpened; FR-82 promoted to Must;
  FR-72, FR-93, FR-3, §1.4, §2.6, §2.7 amended; §9 decision record.
- **Nature of Contribution**: Edit and draft. The principle and the two examples are NAF's;
  the table of email-free paths, the delivery-mode design (drop, never queue, while off),
  and the anti-enumeration behaviour of FR-107 are the assistant's and are marked as such.
- **Human Review Status**: Partially reviewed. NAF saw the summary of the applied changes;
  the full text of FR-103 to FR-108 is pending his read, and the drop-versus-queue choice in
  FR-105 was flagged for his decision.
- **Git Hash**: 6d9f1e2

## [2026-09-13 03:17 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Apply NAF's correction that sign-up openings are per role: mentor and
  observer roles open to anyone available at once; operator roles to students first and to
  everyone later, if at all.
- **Sections/Files Affected**: `docs/REQUIREMENTS.md`: §1.4 definition of done (the "students
  first, then everyone" sentence now distinguishes roles), FR-54 (opening schedule stated as
  belonging to a role, with NAF's case as the example), §9 decision record (his words
  verbatim). FR-53 unchanged; it already modelled eligibility per role.
- **Nature of Contribution**: Edit. The decision is NAF's.
- **Human Review Status**: Partially reviewed. NAF stated the rule and saw the summary of the
  applied wording.
- **Git Hash**: 4b542b1

## [2026-09-13 03:36 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Apply three of NAF's decisions to the requirements: (1) an explicit,
  recorded publish action for events and a rule that a published event can return to draft
  only before the first sign-up; (2) the minors model: responsible adults are designated per
  slot by the guardian and take no place in the slot, the roster shows them and the guardians
  with contact details behind the minor's name, more than one guardian may be linked, no
  dates of birth are stored, and conversion at 18 is manual by a faculty advisor; (3)
  University SSO is not pursued in this version, option left open.
- **Sections/Files Affected**: `docs/REQUIREMENTS.md`: FR-44 (publish/unpublish); §2.4,
  permission matrix, FR-8 rows, FR-64 (rewritten), FR-67 (minor detail panel), new FR-109
  (manual conversion), §4.1, §4.2, §4.3, Q7 and Q14 wording; §2.6 and Q9 (SSO); §9 table row
  and decision record with NAF's words verbatim.
- **Nature of Contribution**: Edit and draft. The decisions are NAF's, quoted in place. The
  assistant's choices: responsible-adult records may belong to non-members and are retained
  one year after the event; the minor detail panel is visible to captains, officers, and
  sysadmins, matching FR-67's existing contact-detail rule (flagged to NAF as widenable).
- **Human Review Status**: Partially reviewed. NAF stated the rules and saw the summary of
  the applied text; the full wording of FR-64, FR-67, and FR-109 is pending his read.
- **Git Hash**: 1d9ab7e

## [2026-09-13 03:40 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Apply two of NAF's decisions: (1) on rosters, members see only a
  short name (first name and callsign, or first name and last initial), with full names and
  contact details reserved to captains, officers, and sysadmins; (2) Student profiles carry
  anticipated graduation (semester: Spring, Summer, or Fall, Spring default; plus year) and
  student level (undergraduate or graduate).
- **Sections/Files Affected**: `docs/REQUIREMENTS.md`: FR-67 (short name defined, applied by
  reference to FR-63, FR-72, FR-13), FR-65 and FR-72 wording; FR-8 (two Student-only fields),
  FR-87 (fields on the member roster plus a past-graduation filter); §9 decision record with
  NAF's words verbatim, including the semester refinement.
- **Nature of Contribution**: Edit. The decisions are NAF's. The assistant's additions: the
  short-name rule extended beyond the roster to every place a member sees another member; the
  graduation fields made member-editable since they grant no privilege; the past-graduation
  filter on FR-87 as the retention hook.
- **Human Review Status**: Partially reviewed. NAF stated the rules and saw the summaries of
  the applied text.
- **Git Hash**: 0b858f9

## [2026-09-13 03:55 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Apply NAF's direction that registration is callsign-first: an immediate
  FCC ULS lookup fills the name and license fields, the ULS name is read-only to the member
  while the preferred name is theirs, and an applicant with no callsign enters a name by hand.
  Then, on the name-mismatch check (FR-16): the member confirms the ULS name replacing their
  entered name themselves, with no sysadmin involved.
- **Sections/Files Affected**: `docs/REQUIREMENTS.md`: §2.7 step 3, FR-4 (rewritten), FR-8
  name rows, FR-15 (ULS name override added), FR-16 (repurposed to the add-or-change-callsign
  case; member self-confirmation; no sysadmin), FR-102 wording; §9 decision record with NAF's
  three statements verbatim.
- **Nature of Contribution**: Edit and draft. The decisions are NAF's. The assistant's
  additions: the unverified state when the lookup fails or the call is too new for ULS data;
  the reviewing officer catching a wrong-person callsign via the ULS name; the "beyond a middle
  name or initial" threshold in FR-16. The assistant proposed a sysadmin second look on FR-16
  and NAF removed it.
- **Human Review Status**: Partially reviewed. NAF read the FR-16 text closely enough to
  correct it twice; FR-4's full text is pending his read.
- **Git Hash**: a977acc

## [2026-09-13 04:01 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Apply NAF's correction that the background check behind the Community
  Member agreement is administered by University HR and its type is not known to the club, so
  the requirements must not name a specific check.
- **Sections/Files Affected**: `docs/REQUIREMENTS.md`: §3.3 (source-documents paragraph), FR-27
  (checklist now records HR's confirmation only, never the kind or result of the check), §9
  decision record with NAF's words verbatim.
- **Nature of Contribution**: Edit. The specific name had been quoted from clause 1 of the
  2024-08-19 agreement text; the assistant pointed this out (H4) and noted it as a candidate
  correction for the agreement's next revision. The agreement document itself was not changed.
- **Human Review Status**: Partially reviewed. NAF stated the correction and saw the applied
  wording summarised.
- **Git Hash**: 00867e5

## [2026-09-13 04:11 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Apply four of NAF's decisions on access agreements: (1) the system does
  not store R numbers (FR-24 confirmed; Q5 resolved); (2) approvals expire by default on the
  next 1 September, with August approvals carried to the September after, so the club renews
  together and no one gets a term of weeks; (3) 30-day notices ask members to sign in and
  re-sign every agreement in one visit; (4) station and IT agreements are signed in a single
  workflow, and minors do not sign them, nor guardians on their behalf.
- **Sections/Files Affected**: `docs/REQUIREMENTS.md`: FR-24 and Q5; FR-25 (default expiry
  rule with worked examples); FR-28 (single notice per member, summary to approvers, bulk
  re-sign queue); FR-22 (rewritten: one workflow, per-document records, minors excluded, with
  the consequences for FR-61 and FR-33 stated); FR-10, §2.4, and the permission matrix
  (guardians sign only for themselves); §9 decision record with NAF's five statements verbatim.
- **Nature of Contribution**: Edit. The decisions are NAF's. The assistant's additions: the
  worked examples in FR-25; the single summary to approvers and the bulk queue in FR-28, which
  follow from a shared expiry date; the stated consequence that a minor never holds station or
  IT access.
- **Human Review Status**: Partially reviewed. NAF read and corrected the expiry rule once;
  the rest was stated by him and summarised back.
- **Git Hash**: 29ee97c

## [2026-09-13 04:18 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Apply three of NAF's decisions on agreement states: (1) drop the
  *active* state; agreements are signed, approved, declined, expired, or revoked; (2) the
  slot-viability check uses *approved*; (3) a Community Member agreement can be approved only
  when a @scranton.edu address is on file, since the University issues one only after HR's
  process, and the approver may add the address at approval.
- **Sections/Files Affected**: `docs/REQUIREMENTS.md`: FR-26 (rewritten), FR-27 (checklist
  replaced by the scranton.edu precondition), FR-61 (approved agreements), and the removal of
  "active"/"activated" from FR-29, FR-31, FR-33, FR-34, FR-76, FR-84, FR-92, and the FR-103
  table; §9 table row for the withdrawn active state struck; §9 decision record with NAF's
  three statements verbatim.
- **Nature of Contribution**: Edit. The decisions are NAF's. The assistant's additions: the
  note that an expired approval is *expired* so "approved" already means current; the choice
  that an approver-entered scranton.edu address is vouched for and not mail-verified, flagged
  to NAF.
- **Human Review Status**: Partially reviewed. NAF read FR-26 and FR-27 closely enough to
  correct each; the propagated wording elsewhere is pending his read.
- **Git Hash**: 3e3f20a

## [2026-09-13 04:27 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Make the *locked* event state explicitly optional in FR-44, per NAF, and
  define how *completed* is reached.
- **Sections/Files Affected**: `docs/REQUIREMENTS.md`: FR-44 (locking optional; published may
  go straight to completed; completed set by a captain or officer, or automatically after the
  last slot ends); §9 decision record with NAF's words verbatim.
- **Nature of Contribution**: Edit. The decision is NAF's; the automatic completion after the
  last slot is the assistant's addition, marked as such.
- **Human Review Status**: Partially reviewed. NAF stated the rule and saw the applied wording
  summarised.
- **Git Hash**: 0d53c02

## [2026-09-13 04:30 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Generalise FR-47 from setup and breakdown slots to a configurable list
  of non-operating slot kinds (training, equipment pre-check, post-event analysis, and
  others), per NAF.
- **Sections/Files Affected**: `docs/REQUIREMENTS.md`: FR-47 (kinds configurable; placeable
  before, after, or between operating periods; generator still offers setup and breakdown by
  default; each kind has its own viability rule); §9 decision record with NAF's words verbatim.
- **Nature of Contribution**: Edit. The generalisation is NAF's; the per-kind viability rule
  and the placement in gaps between periods are the assistant's additions.
- **Human Review Status**: Partially reviewed. NAF stated the rule and saw the applied wording
  summarised.
- **Git Hash**: 83fec12

## [2026-09-13 04:37 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Apply two of NAF's decisions: (1) events support multiple positions and
  multiple locations (Q12 resolved), with a viability rule per location; (2) sign-ups carry a
  member's note to the captains.
- **Sections/Files Affected**: `docs/REQUIREMENTS.md`: FR-51 (Should to Must; location →
  position → slot model; per-location viability; residence-address visibility), FR-36, FR-61,
  FR-65, FR-72, FR-77 (propagation); new FR-110 (sign-up note to captains); Q12 struck as
  resolved; §9 table row and decision record with NAF's words verbatim.
- **Nature of Contribution**: Edit and draft. The decisions are NAF's. The assistant's
  additions: the per-location viability rule, without which a field site could never be
  viable; the private-residence address rule; the roster marker for notes and their inclusion
  in the captains' at-risk digest when added inside 48 hours.
- **Human Review Status**: Partially reviewed. NAF stated both rules and saw the applied text
  summarised; the full wording of FR-51 and FR-110 is pending his read.
- **Git Hash**: d20d6aa

## [2026-09-13 04:41 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Apply NAF's decision that a member may change role within a slot
  (operator, mentor, observer) when eligible, and his follow-up that a change which would
  break the slot's viability warns the member beforehand so they can decide to stay.
- **Sections/Files Affected**: `docs/REQUIREMENTS.md`: new FR-111 (role change; eligibility
  and capacity checks; cutoff behaviour; no-gap guarantee; pre-change viability warning with
  confirm-or-stay; captain notified if they proceed), the same warning extended to
  cancellation (FR-56); §9 decision record with NAF's two statements verbatim.
- **Nature of Contribution**: Edit and draft. The decisions are NAF's. The assistant's
  additions: the cutoff behaviour and the no-gap guarantee; the extension of the pre-change
  warning to cancellation, which follows from NAF's answer.
- **Human Review Status**: Partially reviewed. NAF stated the rule, answered the assistant's
  question on the viability case, and saw the applied text summarised.
- **Git Hash**: fbc9be9

## [2026-09-13 04:54 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Apply three of NAF's decisions on notifications and attendance:
  (1) browser notifications mirroring email, on by default per device, subject to the
  browser's own permission; (2) notification preferences on the profile page by category
  and channel, with a named set that always goes out, cancellations first among them;
  (3) one-tap check-in on arrival, available from 30 minutes before a slot.
- **Sections/Files Affected**: `docs/REQUIREMENTS.md`: FR-71 (rewritten as preferences with
  a mandatory set), new FR-112 (browser notifications), FR-83 (narrowed to SMS), new FR-113
  (check-in) and FR-114 (check-in nudge, Could), FR-86 (actual attendance), FR-8 row, §1.3,
  FR-103 table; §9 decision record with NAF's five statements verbatim.
- **Nature of Contribution**: Edit and draft. The decisions are NAF's. The assistant's
  additions: the mandatory categories beyond cancellations (moves by others, account security,
  agreement decisions and expiry); the *reminders off* roster state; the iOS home-screen
  constraint on push; the roster's checked-in state, late-arrival notice to captains, the
  minor's check-in recording the responsible adult present, and the feed into the
  participation report.
- **Human Review Status**: Partially reviewed. NAF corrected the push default and added the
  ease requirement for check-in; the remaining text is summarised to him and pending his read.
- **Git Hash**: d4274e9

## [2026-09-13 05:00 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Apply NAF's direction that the know-before-you-go text and other long
  texts are HTML edited in a WYSIWYG editor, with good heading structure encouraged.
- **Sections/Files Affected**: `docs/REQUIREMENTS.md`: new FR-115 (rich text: the fields it
  covers, the editor's feature set, structure encouragement, heading-level offset for one H1
  per page, sanitisation, HTML email with plain-text alternative); FR-77 (seeded heading
  outline); §9 decision record with NAF's words verbatim.
- **Nature of Contribution**: Edit and draft. The decision is NAF's. The assistant's additions:
  the sanitisation rule, the heading-level offset, the plain-text alternative for email, and
  the seeded outline.
- **Human Review Status**: Partially reviewed. NAF stated the rule and saw the applied text
  summarised.
- **Git Hash**: 26fb55f

## [2026-09-13 05:03 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Apply NAF's requirement that the system be accessible, especially to
  visually impaired people using screen readers, by promoting §5.3 from a one-line statement
  to numbered, testable requirements.
- **Sections/Files Affected**: `docs/REQUIREMENTS.md`: §5.3 (NAF's words verbatim), new FR-116
  (WCAG 2.1 AA with screen-reader-specific commitments: semantic structure, the roster as a
  real table with a live region, keyboard order, an accessible editor, tagged PDFs, plain HTML
  mail) and FR-117 (automated checks in the build pipeline and a screen-reader walk of the core
  flows as a release gate); §9 decision record.
- **Nature of Contribution**: Edit and draft. The requirement is NAF's; the itemised
  commitments and the release gate are the assistant's reading of what it demands of this
  application.
- **Human Review Status**: Partially reviewed. NAF stated the requirement and saw the applied
  text summarised.
- **Git Hash**: e3da986

## [2026-09-13 05:07 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Apply NAF's requirement that a sysadmin can delete a user account.
- **Sections/Files Affected**: `docs/REQUIREMENTS.md`: new FR-118 (deletion distinct from No
  access and from member-requested closure; future sign-ups cancelled with captains told;
  personal data removed; past rosters and participation anonymised; agreements kept for the
  retention period then purged; audit log intact; last-sysadmin guard; guardian ordering
  rule); permission matrix row; §9 decision record with NAF's words verbatim.
- **Nature of Contribution**: Edit and draft. The requirement is NAF's; the anonymise-and-
  retain behaviour and the two guards are the assistant's.
- **Human Review Status**: Partially reviewed. NAF stated the requirement and saw the applied
  text summarised.
- **Git Hash**: a9801df

## [2026-09-13 05:10 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Review section 8 (open questions) against the day's decisions: record
  the four resolved (Q5, Q7, Q9, Q12), reword Q2 and Q6 to the current state, and add Q16 to
  Q19 from choices the assistant made while applying decisions and flagged at the time.
- **Sections/Files Affected**: `docs/REQUIREMENTS.md` §8 (header, Q2, Q6, new Q16–Q19).
- **Nature of Contribution**: Edit. The new questions and their recommendations are the
  assistant's; the decisions they ask for are NAF's to make.
- **Human Review Status**: Pending review; NAF requested the review and has answered the
  questions on the answer sheet in the private repository, to be applied next.
- **Git Hash**: e459084

## [2026-09-13 05:28 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Apply NAF's answers to all nineteen section 8 questions, from the answer
  sheet in the private repository, and turn section 8 into a table of decisions.
- **Sections/Files Affected**: `docs/REQUIREMENTS.md`: status table; §1.3 (adopted); §2.4 and
  FR-10 (minors sign in read-only); §2.7, FR-4, FR-5, permission matrix, FR-76, FR-92, FR-103
  table (no application review; completing the form admits); FR-13 (Could to Must, directory);
  FR-21 (Faculty/Staff template); FR-40 (WA7BNM letter and retrieval prototype authorised);
  FR-67 (slot-mates see a minor's responsible adults); FR-72 (advisor named after captains);
  FR-98 (visitors: nothing); §2.4 (University minors policy met by the responsible-adult rule);
  §4.3 (3 years after expiry for agreements, pending the University's period); §8 rewritten as
  a decisions table with follow-ups; §9 record.
- **Nature of Contribution**: Edit. Every decision is NAF's, quoted where it changed the draft.
  The assistant's additions: the notice to inviter and officers that replaces the review step;
  the read-only scope for minors and the guardian setting the minor's password; the 3-year
  agreement retention default; the test set for the retrieval prototype drawn from the FRC
  proposal's Appendix B.
- **Human Review Status**: Partially reviewed. NAF wrote the answers; the applied wording is
  summarised to him and pending his read.
- **Git Hash**: af21c70

## [2026-09-13 12:00 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Draft the technical requirements (TR-1 to TR-39) against the functional
  requirements and the server as found; put the eight open technical choices to NAF one at a
  time and apply his answers; verify the Part 97 citations in FR-63.
- **Sections/Files Affected**: `docs/TECHNICAL_REQUIREMENTS.md` (new: constraints, architecture,
  platform, security, data, operations, quality, layout, dev environment, decisions table,
  verification table); `docs/REQUIREMENTS.md` (§6 decided stack, §4.4 storage and backup, §2.6
  second factor to Must, FR-14 mechanism, FR-97 amended, FR-63 citations verified, §8 follow-ups,
  §9 record); `README.md` and `CLAUDE.md` (status and tree).
- **Nature of Contribution**: Draft, analysis, and edit. The recommendations are the assistant's;
  the eight decisions are NAF's, three of which amended the draft (FCC bulk files as the primary
  license source; TOTP and passkeys both built, optional by default, requirable per level, with
  passwordless passkey sign-in; healthchecks.io). Versions, licences, PyPI availability, FCC file
  sizes, server facts, and the CFR text were verified on 2026-09-13 and are tabulated in §11 and
  at FR-63. Memory figures in TR-30 are estimates and marked so.
- **Human Review Status**: Partially reviewed. NAF answered each decision; the document's full
  text is pending his read, and both documents say adoption is pending.
- **Git Hash**: d4b5616

## [2026-09-13 12:24 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Make the open-source release work for any club out of the box, per NAF:
  generic, swappable club defaults in the public repository, and an overlay mechanism by which
  a club's own assets replace them at deploy.
- **Sections/Files Affected**: `config/` (new: `README.md`, `club.example.yaml` with every
  configuration key and neutral values, `assets/club-logo.svg` placeholder mark,
  `agreements/*.example.html` marked as illustrations to replace); `docs/TECHNICAL_REQUIREMENTS.md`
  (new TR-40 generic defaults and CI club-neutrality grep, TR-41 overlay; TR-32, TR-38, layout,
  §10 updated); `README.md` and `CLAUDE.md` trees.
- **Nature of Contribution**: Draft and code generation. The principle is NAF's, quoted in TR-40;
  the overlay mechanism, the example agreement texts (written as illustrations, not reviewed by
  any institution, and so labelled), the placeholder SVG, and the CI grep are the assistant's.
- **Human Review Status**: Pending review.
- **Git Hash**: 6ca9cd3

## [2026-09-13 12:47 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: First build of the application on the decided stack, done autonomously
  while NAF was away on his instruction ("make a plan to build and deploy the best you can
  with what we have without me there"). Scaffold Django per TR-1 to TR-8; models for accounts,
  credentials, events, comms, ops; services for viability (FR-61 to FR-64), slot generation
  (FR-46 to FR-48), expiry (FR-25), calendar date lines (FR-38); club_import, seed_demo,
  bootstrap_sysadmin; server-rendered templates with a roster, check-in, agreements signing and
  approval, invitations with copyable link and text (FR-104), computer-password view (FR-33);
  allauth with TOTP and passkeys optional; PWA manifest and service worker; tests; CI.
- **Sections/Files Affected**: `manage.py`, `config/` (settings base/dev/test/prod, urls, wsgi,
  env.example), `apps/ops`, `apps/accounts`, `apps/credentials`, `apps/events`, `apps/comms`
  (models, migrations, services, views, urls, admin, management commands, tests), `templates/`,
  `static/`, `requirements*.txt`, `pyproject.toml`, `.github/workflows/ci.yml`,
  `tools/check_club_neutral.sh`, `.gitignore`, `README.md`, `CLAUDE.md`.
- **Nature of Contribution**: Code generation and draft, unreviewed by a human at commit time.
  26 tests pass locally (Python 3.13, Django 5.2.17); ruff clean under the policy in
  pyproject.toml (E501, DJ008, DJ012 ignored for now); every page answers 200 to a signed-in
  demo sysadmin and the anonymous paths behave; the club-neutrality grep passes. Not yet built:
  the ULS bulk import job, notifications and reminders jobs, WeasyPrint PDFs, TinyMCE, the
  member directory, reports, waitlists, guardian sign-up flows, the API beyond two endpoints.
- **Human Review Status**: Pending review. NAF was not present; he reviews and tests after.
- **Git Hash**: bcd8f5c

## [2026-09-13 13:01 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Review and audit of the first build at NAF's request, with fixes: no
  sign-up option anywhere (his correction: "the front page should not even show an option to
  create an account"); allauth pages re-laid over the application's own layout with the
  passkey script blocks kept; admin sign-in routed through allauth so second-factor rules
  apply; API docs behind login; a gated email backend so nothing can send while delivery is
  off; the account gate middleware moved after the messages middleware (it posted messages
  before that middleware ran) and made to expire temporary passwords; admin forms bound to the
  custom user model (the stock ones point at Django's); eligibility and openings enforced on
  sign-up (FR-53, FR-54); minors' invitations held for the guardian flow; a rich-text filter
  that sanitises and shifts heading levels so pages keep one H1 (FR-115, FR-116); demo seed
  refuses to run beside real accounts.
- **Sections/Files Affected**: templates/account/{login,password_reset,signup_closed}.html,
  templates/allauth/layouts/base.html, templates/base.html, templates/accounts/invitation_minor.html,
  templates/credentials/agreements.html, templates/events/detail.html; apps/comms/backends.py,
  apps/events/services/eligibility.py, apps/ops/templatetags/richtext.py (new); config/settings/base.py,
  config/urls.py, apps/ops/{api,context_processors}.py, apps/accounts/{middleware,admin,views}.py,
  apps/events/views.py, apps/ops/management/commands/seed_demo.py; 18 new tests (44 total).
- **Nature of Contribution**: Code generation and analysis. Every fix is pinned by a test.
- **Human Review Status**: Pending review.
- **Git Hash**: 7569b81

## [2026-09-13 13:04 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Fix the first live sign-in failure found by an end-to-end probe through
  Cloudflare: allauth's rate limiter could not determine the client IP behind the unix socket
  and refused every login POST with 403. The adapter now reads nginx's X-Real-IP. Also silence
  Django's two deployment checks that nginx satisfies, with the reason recorded.
- **Sections/Files Affected**: apps/accounts/adapter.py, apps/accounts/tests/test_flows.py (a test
  that reproduces the empty REMOTE_ADDR), config/settings/prod.py.
- **Nature of Contribution**: Code generation; diagnosed from the server's journal.
- **Human Review Status**: Pending review.
- **Git Hash**: 7d92c0a

## [2026-09-13 14:19 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Name the product ARCOps at NAF's decision, after a namespace check he
  asked for (ClubOps rejected as a live commercial product in the same category; ARCOps has one
  sound-alike, arcOS, and no ham-radio product of its name). Rename the repository to
  w3usr/arcops; add the footer attribution "Powered by ARCOps, free software from W3USR" on
  every installation; name the schedule feature "Sked".
- **Sections/Files Affected**: docs/NAME.md (new: decision, verbatim reasoning, collision table,
  rules), apps/ops/branding.py (new: the one file allowed to name W3USR), apps/ops/context_processors.py,
  config/settings/base.py (product context processor; TOTP issuer), templates/base.html and
  templates/allauth/layouts/base.html (footer, titles, "My Sked"), static/manifest.webmanifest,
  tools/check_club_neutral.sh (branding.py exempted, with the reason), README.md, CLAUDE.md,
  docs/REQUIREMENTS.md and docs/TECHNICAL_REQUIREMENTS.md (titles, clone URL, tree root).
  GitHub repository renamed from ops.w3usr.org to arcops (redirect confirmed).
- **Nature of Contribution**: Research (the collision check), draft, and edit. The name and the
  Sked/hostname reasoning are NAF's, quoted in NAME.md; the attribution mechanism is the assistant's.
- **Human Review Status**: Partially reviewed. NAF chose the name and the rules in conversation;
  the text of NAME.md is pending his read.
- **Git Hash**: 1bae1e1

## [2026-09-13 15:34 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Design run after the advisor's first look at the deployed application:
  a sidebar shell (collapsible rail, drawer on small screens), a split sign-in page with the
  club's mark, a footer in the club's colour, the club colour taken from configuration with an
  AA contrast check; and four fixes he asked for while testing (password-change landing page,
  guardian field shown only for a minor, two email addresses of equal standing with delivery
  switches, page titles).
- **Sections/Files Affected**: templates/base.html, templates/allauth/layouts/base.html,
  templates/account/login.html, templates/accounts/{invitations,profile}.html, all page titles;
  static/css/app.css (rewritten), static/js/app.js, static/js/nav-state.js (new);
  apps/ops/templatetags/nav.py (new), apps/ops/config.py (accent_colour, contrast check,
  institution_email_domain), apps/ops/context_processors.py; apps/accounts/{models,admin,
  views,adapter,middleware}.py and migration 0002_email_delivery_switches;
  apps/comms/services.py (recipient_addresses); config/club.example.yaml; tests
  apps/ops/tests/test_shell.py and apps/accounts/tests/test_profile_and_invites.py (new).
- **Nature of Contribution**: Design (options put to the advisor, his choices recorded in the
  private repository's notes/2026-09-13_design.md), code generation, tests. The colour was
  sampled from the club's own artwork.
- **Human Review Status**: Pending review. The advisor chose the layout, colour, and sign-in
  design from mock-ups; he has not yet seen the rendered result.
- **Git Hash**: 337b960

## [2026-09-13 16:07 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Management audit and the pages it called for, so no officer or sysadmin
  needs the Django admin: a member directory and per-member management page (privilege fields,
  club position, one-time temporary password, access removal and restoration), invitation revoke
  and reissue, event creation and a manage page (details, operating periods, locations and
  positions, captains, slot generation with per-role seats, duplicate, cancel), captain controls
  on the roster (close, reopen, cancel a slot, remove a sign-up), and the sign-in address placed
  into a contact slot on acceptance with a backfill for existing accounts.
- **Sections/Files Affected**: apps/accounts/{views_members.py (new), views.py, services.py,
  urls.py}, migration 0003_place_sign_in_email, apps/events/{views_manage.py (new),
  services/manage.py (new), urls.py}, apps/ops/templatetags/{nav.py, dicts.py (new)},
  config/urls.py, templates/base.html, templates/accounts/{members,member_detail,invitations}.html,
  templates/events/{form,manage,list,detail}.html, static/css/app.css, tests
  apps/accounts/tests/test_members.py and apps/events/tests/test_manage.py (new).
- **Nature of Contribution**: Analysis (the audit, recorded in the private repository's
  notes/2026-09-13_management-audit.md), code generation, tests.
- **Human Review Status**: Pending review.
- **Git Hash**: 4b19387

## [2026-09-13 16:41 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Roster rebuilt to the advisor's direction and the recommendations he
  accepted: day-grouped rows with local and UTC times, a grid with one column per position,
  status phrased as what a slot needs, a slot page that also opens as a dialog with every edit
  a captain makes (seats, control operator, sign-up on behalf, close, cancel, remove), and bulk
  actions from checkboxes (multi-slot sign-up with per-slot answers; captain close, reopen,
  cancel). Event dates and a draft banner on the event page; member summary in place of the
  health card; print stylesheet.
- **Sections/Files Affected**: apps/events/services/roster.py (new), apps/events/views_slots.py
  (new), apps/events/views.py (event_detail), apps/events/urls.py, templates/events/detail.html
  (rewritten), templates/events/slot.html and _slot_body.html (new), static/css/app.css,
  static/js/app.js, tests apps/events/tests/test_roster.py (new) and test_manage.py.
- **Nature of Contribution**: Design (recommendations put to the advisor first, recorded in the
  private repository's notes/2026-09-13_design.md), code generation, tests.
- **Human Review Status**: Pending review; the advisor chose the direction, has not yet seen the
  rendered result.
- **Git Hash**: 682f094

## [2026-09-14 18:47 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: First finding of the acceptance walk-through: times
  on Events, Home, and My Sked were UTC-only with no zone, and the Events table lost its headings
  on a phone. One `{% when %}` tag now renders every span in the event's zone with UTC beneath,
  following the member's roster preference; the Events list is cards.
- **Sections/Files Affected**: apps/events/templatetags/times.py (new), templates/events/
  {list,my_schedule}.html, templates/ops/dashboard.html, static/css/app.css, test in
  apps/events/tests/test_roster.py.
- **Nature of Contribution**: Code generation, test. The finding is the advisor's.
- **Human Review Status**: Pending review; the advisor verifies on the live site.
- **Git Hash**: c052d39

## [2026-09-15 15:41 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Requirement text for entry links and the Provisional access level, from the
  advisor's two use cases and the decisions he made in discussion on 2026-09-15: FR-1 rewritten;
  FR-119 to FR-124 added; §2.1, §2.7, FR-5, FR-36, FR-53, FR-61, FR-62, FR-67 amended; change log.
  No code.
- **Sections/Files Affected**: docs/REQUIREMENTS.md.
- **Nature of Contribution**: Draft, with the advisor's words quoted at each decision.
- **Human Review Status**: Pending review; the advisor asked for the text before the code.
- **Git Hash**: 767da16

## [2026-09-15 15:56 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Build the entry-links plan the advisor approved: class and community
  links with expiry, cap, pause, revoke, and who-joined; the join flow with the seven-day
  verification and the officer's waiver; the Provisional access level with its review (Home card,
  member page, officer email) and its restricted roster view; role defaults from configuration
  (Mentor needs a license); the event's class as a preferred class with a warning below it;
  license letters after names; check-in hours per course with CSV; the public mentor-needs page.
- **Sections/Files Affected**: apps/accounts/{entry.py, views_entry.py (new), models.py,
  views_members.py, middleware.py, urls.py}, migration 0004_entry_links; apps/events/{models.py,
  urls.py, views_slots.py, services/{roster,viability,eligibility}.py, services/{mentors,hours}.py
  (new)}, migration 0002_entry_links; apps/credentials/views.py (guards); apps/ops/views.py;
  config/urls.py, config/club.example.yaml; templates/accounts/{entry_links, join, join_closed,
  join_sent, verify_result, mentors, hours}.html (new) and {members, member_detail, invitations,
  invitation_minor}.html, templates/events/{detail,_slot_body}.html, templates/ops/dashboard.html,
  templates/base.html; docs/REQUIREMENTS.md (FR-122 wording); tests: apps/accounts/tests/
  test_entry_links.py, apps/events/tests/test_preferred_and_hours.py (new), test_flows.py and
  test_viability.py amended for FR-61 and FR-122.
- **Nature of Contribution**: Code generation and tests against the requirement text the advisor
  read; the FR-122 wording change (Mentor: any license class) is the assistant's reconciliation
  of two of his decisions, recorded in the private plan note.
- **Human Review Status**: Pending review; scenarios T23 to T27 of the test plan are his check.
- **Git Hash**: a26a26e

## [2026-09-15 16:41 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: One label fix found by the requirements coverage audit run in the private
  repository: the event page still printed "minimum class" for a field that became the
  *preferred* class on 2026-09-15 (FR-36, FR-61), so a tester following the acceptance plan would
  have seen the stale word and passed it.
- **Sections/Files Affected**: templates/events/detail.html (one string).
- **Nature of Contribution**: Edit.
- **Human Review Status**: Pending review; T12 step 1 of the private test plan is the check.
- **Git Hash**: 9766b46

## [2026-09-15 18:00 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Make CI green before the build resumes: the last three commits failed the
  `ruff format --check` step on 23 files formatted before the check existed. `ruff format .`
  applied; one lambda whose `noqa` comment the formatter moved off its line rewritten as a def.
- **Sections/Files Affected**: 23 files under apps/ (formatting only; no logic change) and
  apps/accounts/tests/test_members.py (helper `mk` as a def).
- **Nature of Contribution**: Edit (mechanical formatting; one three-line rewrite).
- **Human Review Status**: Reviewed by the tools: ruff check and format clean, 83 tests pass.
- **Git Hash**: 7bd2c07

## [2026-09-15 18:31 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Phase 0 of the implementation plan kept in the private repository
  (foundations every notice depends on): the scheduled-job runner with healthchecks.io pings and
  the stale-job watchdog (TR-11, TR-33); message templates editable by a sysadmin and seeded by
  the import (FR-78); notification preferences honoured by the outbox, mandatory categories, the
  roster's "reminders off" marker (FR-71); the My messages page with unread badge and Home
  banner (FR-82, FR-108); the officer outbox, the delivery mode on Home, and audited setting
  changes (FR-105); the sysadmin status page (FR-93). Also found and fixed along the way: the
  invitation email was never composed (emailed_at was never set); it now goes through the
  template system to the invitee, or the guardian for a minor.
- **Sections/Files Affected**: apps/ops/jobs.py (new), apps/ops/management/commands/{selfcheck,
  jobs_stale}.py (new), apps/ops/{views,urls,admin,config}.py, apps/ops/templatetags/{nav,
  richtext}.py; apps/comms/{categories,defaults,context_processors,views}.py (new),
  apps/comms/{services,models}.py, migration 0002; apps/accounts/{views,urls,models,services,
  entry,views_entry}.py; apps/events/services/roster.py; templates/base.html, ops/{dashboard,
  outbox,status,templates,template_edit}.html, comms/my_messages.html, accounts/profile.html,
  events/detail.html; static/css/app.css; config/settings/{base,dev,prod}.py; docs/JOBS.md (new),
  README.md; tests apps/comms/tests/test_messages.py and apps/ops/tests/test_jobs.py (new).
- **Nature of Contribution**: Code generation and tests against the requirement text and the
  technical decisions; the template wording is the first draft for the sysadmin to edit.
- **Human Review Status**: Pending review; scenarios T29 and T30 of the private test plan are
  the check. 98 tests pass; ruff clean.
- **Git Hash**: f7825bf

## [2026-09-15 18:52 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Phase 1 of the implementation plan kept in the private repository (the
  notices): the 24-hour reminder with a one-click confirm link that works signed out and a
  cannot-make-it link into the cancellation flow (FR-72, FR-100); at-risk warnings to the people
  in a slot and a digest to the captains, one per state per 12 hours, carrying late sign-up notes
  (FR-73, FR-110); no-show notices and captain check-in on a member's behalf (FR-113);
  cancellation, removal, and assignment notices, late-cancellation flag, event and slot
  cancellation with a reason, access removal withdrawing future sign-ups (FR-56, FR-58, FR-74,
  FR-91); application-completed, welcome, and agreement submitted / approved / declined notices
  (FR-5, FR-76); browser push with per-device subscriptions and a member switch (FR-112); the
  weekly digest (FR-79). Sixteen new message templates; three new scheduled jobs registered.
- **Sections/Files Affected**: apps/events/services/notify.py (new), apps/events/management/
  commands/{notify_reminders,notify_warnings,digest_weekly}.py (new), apps/events/{models,views,
  urls,views_manage,views_slots}.py, migration events 0005; apps/comms/{defaults,push}.py,
  apps/comms/services.py; apps/accounts/{models,services,views,views_push,urls}.py, migration
  accounts 0005; apps/credentials/{services,views}.py; apps/ops/{jobs,context_processors}.py;
  templates/events/{token_confirmed,token_cannot,token_cancelled,token_invalid}.html (new),
  templates/events/{_slot_body,manage}.html, templates/accounts/profile.html, templates/base.html;
  static/js/push.js (new); config/settings/base.py; docs/JOBS.md; tests apps/events/tests/
  test_notify.py, apps/comms/tests/test_push.py, apps/credentials/tests/test_notices.py (new).
- **Nature of Contribution**: Code generation and tests against the requirement text; the
  template wording is a first draft the sysadmin edits on the Templates page.
- **Human Review Status**: Pending review; scenarios T31 to T34 of the private test plan are
  the check. 112 tests pass; ruff clean.
- **Git Hash**: e5c36d6

## [2026-09-15 20:25 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Phase 2 of the implementation plan kept in the private repository (events
  completeness): lock, unlock, and complete, with automatic completion once the last slot has
  ended and an optional announcement at publish (FR-44); role change within a held slot with the
  viability warning and a captains' notice inside the cutoff (FR-111); operating limits and
  per-day windows on the manage page, "over limit" on the roster and per-day hours on the health
  card (FR-39, FR-48, FR-62, FR-66); an eligibility editor per role with a per-slot override, and
  openings per role with an announcement when they fire (FR-53, FR-54, FR-80); roster CSV
  (FR-85); a problems-only filter and credential badges (FR-65); a waitlist with offers that
  lapse to the next in line (FR-57); a signed per-member calendar feed (FR-59); an officers'
  cross-event health view (FR-68); display-only recurring events (FR-45). Two new jobs.
- **Sections/Files Affected**: apps/events/{models,views,views_manage,views_slots,urls}.py,
  apps/events/views_rules.py (new), apps/events/views_member.py (new), apps/events/services/
  {slots,roster,manage}.py, apps/events/services/{lifecycle,waitlist}.py (new), apps/events/
  management/commands/{events_complete,openings_announce}.py (new), migration events 0004;
  apps/comms/defaults.py (four templates); apps/ops/jobs.py; templates/events/{manage,detail,
  _slot_body,list,my_schedule}.html, templates/events/{confirm_role,waitlist_accept,
  health_overview}.html (new); docs/JOBS.md; tests apps/events/tests/test_phase2.py (new).
- **Nature of Contribution**: Code generation and tests against the requirement text.
- **Human Review Status**: Pending review; scenarios T35 to T37 of the private test plan are
  the check. 120 tests pass; ruff and the neutrality check clean.
- **Git Hash**: 3e1d693

## [2026-09-15 20:48 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Phase 3 of the implementation plan kept in the private repository (the FCC
  ULS sync): the `uls_sync` job streaming the FCC's weekly complete Amateur file or the daily
  transaction file to disk, staging HD, AM, and EN records in a scratch table, keeping the active
  or latest record per callsign, and refreshing every member's license record and ULS-sourced
  name (FR-14, TR-13); name confirmation when a callsign is added or changed and the ULS name
  differs beyond a middle name, with the callsign rejected on refusal (FR-16, FR-102); license
  expiry notices at 90 and 30 days and on expiry, once each, reset on renewal (FR-17); a sysadmin
  license override on the member page with class, status, expiry, name, issuing country, and a
  required reason, shown as an override and untouched by the sync (FR-15, FR-20).
- **Sections/Files Affected**: apps/credentials/uls.py (new), apps/credentials/management/
  commands/{uls_sync,licenses_expiry}.py (new), apps/credentials/{models,services}.py, migration
  credentials 0002; apps/accounts/{models,services,views,views_entry,views_members,urls}.py,
  migration accounts 0006; apps/comms/defaults.py (two templates); apps/ops/jobs.py;
  templates/accounts/{profile,member_detail}.html; docs/JOBS.md; tests
  apps/credentials/tests/test_uls.py (new, with a synthetic ULS archive).
- **Nature of Contribution**: Code generation and tests against the requirement text and the
  FCC's public-access field definitions (HD, AM, EN record layouts).
- **Human Review Status**: Pending review; scenario T38 of the private test plan is the check,
  and the first full import on the server is the memory measurement NAF asked for (D6). 125 tests
  pass; ruff and the neutrality check clean.
- **Git Hash**: a227acb

## [2026-09-15 21:50 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Fix found by the advisor on first use of browser notifications: the
  permission prompt and notifications named the product ("ARCOps" in the static manifest, "Club
  Ops" as the service worker's fallback) instead of the installation. A member of two clubs
  running the software would not be able to tell them apart. The manifest is now rendered from
  the club's configuration with the host in its name, every push title is prefixed with the
  club's short name, and the worker falls back to the origin.
- **Sections/Files Affected**: apps/ops/views.py (manifest view), config/urls.py,
  templates/base.html, static/sw.js (cache v2, origin fallback, icon and tag), apps/comms/push.py,
  static/manifest.webmanifest (deleted); tests apps/ops/tests/test_health_and_import.py and
  apps/comms/tests/test_push.py.
- **Nature of Contribution**: Code generation and tests; the finding is the advisor's.
- **Human Review Status**: Pending review; T34 step 1 of the private test plan is the check.
- **Git Hash**: e4388a0

## [2026-09-15 22:03 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Phase 4 of the implementation plan kept in the private repository
  (credentials and reports): a sysadmin page to set or rotate the shared computer password, with
  the rotation notice to current holders and a summary naming former viewers without access
  (FR-32, FR-34, FR-90); the daily agreement-expiry job with one bundled notice per member at 30
  days and on the day, approver summaries, and expiry of approvals on a superseded version past
  its re-sign date, set by a `--resign-by` option on the import (FR-28, FR-30); approvers revoke
  an approval with a reason and the member is told (FR-29); every signed agreement is rendered by
  WeasyPrint to a tagged PDF (PDF/UA-1) at signing and again at approval, downloadable by the
  signer and the approvers (FR-23); the access rosters report with an expiring-within filter and
  CSV (FR-31, FR-84); the participation report per event and period with first-time participants
  (FR-86); the officers' member roster with the past-graduation filter and a separate, audited
  contact export (FR-87); the agreements page offers re-signing when an approval is about to
  expire and says when a newer version must be re-signed.
- **Sections/Files Affected**: apps/credentials/{models,services,views,urls}.py,
  apps/credentials/views_reports.py (new), apps/credentials/management/commands/
  agreements_expiry.py (new), migration credentials 0003; apps/events/services/participation.py
  (new), apps/events/{views_member,urls}.py; apps/accounts/views_members.py; apps/comms/
  defaults.py (six templates); apps/ops/jobs.py; apps/ops/management/commands/club_import.py;
  config/urls.py; templates/credentials/{agreement_pdf,password_manage,access_rosters}.html
  (new), templates/credentials/{agreements,approvals,password}.html, templates/events/
  participation.html (new), templates/events/detail.html, templates/accounts/roster.html (new),
  templates/accounts/{members,member_detail}.html; requirements.{in,txt} (WeasyPrint and its
  dependencies); docs/JOBS.md; tests apps/credentials/tests/test_phase4.py and
  apps/events/tests/test_participation.py (new).
- **Nature of Contribution**: Code generation and tests against the requirement text and TR-10.
- **Human Review Status**: Pending review; scenarios T39 to T41 of the private test plan are
  the check. 134 tests pass; ruff and the neutrality check clean.
- **Git Hash**: d6ba7f0

## [2026-09-15 22:19 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Phase 5 of the implementation plan kept in the private repository
  (announcements and contest fields): captains announce to an event's participants filtered by
  day, role, slot status, confirmation state, or category, officers to every member, with the
  recipient count before sending; every announcement recorded with its audience and resolved
  recipients and listed for officers (FR-75); each copy carries Reply-To to the sender, the
  captains, and the club address (FR-69), an unsubscribe footer, and the List-Unsubscribe and
  List-Unsubscribe-Post headers with a one-click endpoint that turns off the announcement
  category only (FR-81); "copy for my own mail client" records the announcement as sent outside
  and shows the BCC list and body (FR-106); the WA7BNM contest field set entered by hand on
  Manage, shown on the event page, with the exchange and logging lines added to every reminder
  (FR-37). The calendar import itself stays out (D1).
- **Sections/Files Affected**: apps/comms/announce.py (new), apps/comms/views_announce.py (new),
  apps/comms/{models,services}.py, migration comms 0003; apps/events/contest_fields.py (new),
  apps/events/{views,views_rules,views_manage,urls}.py, apps/events/services/notify.py;
  apps/ops/urls.py; templates/comms/{announce,announce_outside,announcements,unsubscribe}.html
  (new), templates/events/{manage,detail}.html, templates/base.html; tests
  apps/comms/tests/test_announce.py (new).
- **Nature of Contribution**: Code generation and tests against the requirement text.
- **Human Review Status**: Pending review; scenario T42 of the private test plan is the check.
  138 tests pass; ruff and the neutrality check clean.
- **Git Hash**: 5e6100d

## [2026-09-15 22:35 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Phase 6 of the implementation plan (administration, governance, rich
  text): a sysadmin can view the application as a member, read-only and audited (FR-94); club
  settings are edited on one grouped page with every change audited (FR-89); a member can close
  their own account and a sysadmin can delete one, with future sign-ups withdrawn, identifying
  fields removed, past rosters keeping their shape, and signed agreements kept for retention
  (FR-11, FR-118); a daily retention job applies §4.3 with a legal-hold flag (TR-28); a privacy
  notice page linked from every footer, editable in Settings, with a generic default in the
  shipped configuration (FR-101); the TinyMCE editor on event description and know-before-you-go,
  announcements, message templates, and the privacy notice, with a heading-order warning
  (FR-115); a seeded know-before-you-go outline on every new event (FR-77).
- **Sections/Files Affected**: apps/accounts/impersonate.py (new), apps/accounts/{models,
  services,views,views_members,urls}.py, migration accounts 0007; apps/ops/{retention,
  views_settings}.py (new), apps/ops/management/commands/retention_apply.py (new),
  apps/ops/{jobs,urls}.py; apps/comms/{defaults,views,views_announce}.py;
  apps/events/views_manage.py; config/{urls}.py, config/settings/base.py,
  config/club.example.yaml; templates/ops/{settings,privacy,_editor}.html (new),
  templates/{base,accounts/profile,accounts/member_detail,events/form,events/manage,
  comms/announce,ops/template_edit}.html; static/js/richtext-check.js (new);
  requirements.in/.txt (django-tinymce 4.1.0); docs/JOBS.md, docs/TECHNICAL_REQUIREMENTS.md
  (TR-9 as built); tests apps/accounts/tests/test_phase6.py and
  apps/ops/tests/test_settings_and_privacy.py (new).
- **Nature of Contribution**: Code generation and tests against the requirement text.
- **Human Review Status**: Pending review; scenarios T43 to T45 of the private test plan are the
  check, and the privacy notice text awaits the advisor's edit (D4). 147 tests pass; ruff, the
  formatter, and the neutrality check clean.
- **Git Hash**: a590ae8

## [2026-09-15 22:41 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Phase 6 follow-up: the legal-hold flag (TR-28) had no control in the
  interface; it now sits on the sysadmin's member form, audited with the other privilege fields.
- **Sections/Files Affected**: apps/accounts/views_members.py.
- **Nature of Contribution**: Code generation.
- **Human Review Status**: Pending review; T44 step 5 of the private test plan is the check.
  147 tests pass; ruff and the neutrality check clean.
- **Git Hash**: d6884fe

## [2026-09-15 23:04 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Phase 7 of the implementation plan (guardians and minors, REQUIREMENTS
  §2.4): a guardian completes a minor's invitation, creating or linking their own account and
  the minor's read-only one (FR-10); a guardian acts for a linked minor from their own account,
  with every action rendered as the minor and audited in the guardian's name; a minor's own
  sign-in refuses every state change except their password; responsible adults are named per
  slot from a fresh entry, the guardian's saved list, or a member by name, shown to slot-mates
  and in full to captains, and recorded as present at check-in (FR-64, FR-67, FR-113); every
  message to a minor reaches every active guardian (FR-70, verified by test); an approver
  converts the account at 18 with a one-time password and notices to the guardians (FR-109);
  sysadmins link and unlink guardians on the member page.
- **Sections/Files Affected**: apps/accounts/guardian.py (new: middleware, context, act-for
  views, ward password, link/unlink/convert services), apps/accounts/{views,views_members,
  models,urls}.py, apps/accounts/tests/{test_phase7 (new),test_flows}.py; apps/events/
  views_adults.py (new), apps/events/{views,views_slots,urls}.py, apps/events/services/
  eligibility.py; apps/ops/audit.py (guardian attribution); apps/comms/defaults.py (two
  templates); config/settings/base.py, config/club.example.yaml (guardian category);
  templates/accounts/{accept_invitation_guardian,invitation_guardian_signin,ward_password}.html
  (new), templates/accounts/{profile,member_detail}.html, templates/events/{adults (new),
  my_schedule,_slot_body}.html, templates/{base,ops/dashboard}.html.
- **Nature of Contribution**: Code generation and tests against the requirement text.
- **Human Review Status**: Pending review; scenarios T46 to T48 of the private test plan are the
  check. 156 tests pass; ruff, the formatter, and the neutrality check clean.
- **Git Hash**: dbd43e6

## [2026-09-15 23:18 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Phase 7 follow-up, on the advisor's decision ("I'll take the
  recommendation"): a minor need not have an email address (§2.4). The invitee's address is
  optional on the invite form when the invitee is under 18, optional again on the guardian's
  acceptance form, and with none the minor signs in with a plus-address made from the guardian's
  (`parent+kim@…`), flagged sign-in-only so it is never messaged; the guardian sets the minor's
  real address later from Profile; the guardian's own address is refused as the minor's.
- **Sections/Files Affected**: apps/accounts/{models,views,services,guardian,urls}.py, migration
  accounts 0008; apps/comms/services.py (recipient_addresses); templates/accounts/{profile,
  invitations,member_detail}.html; tests apps/accounts/tests/test_phase7.py.
- **Nature of Contribution**: Code generation and tests.
- **Human Review Status**: Pending review; T5 step 1 and T46 step 1 of the private test plan are
  the check. 157 tests pass; ruff, the formatter, and the neutrality check clean.
- **Git Hash**: 5f28b8a

## [2026-09-15 23:50 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Phase 8 of the implementation plan, the verification gate (FR-117,
  FR-116, FR-95, FR-96): an accessibility check in CI (Playwright driving headless Chromium with
  axe-core injected, over every page of the seeded demo as each kind of account, at desktop and
  phone width; a serious or critical violation or a page that scrolls sideways fails the build;
  a self-test proves the check can fail); the fixes it found (the roster's day-heading rows had
  no cell, the editor's status bar carried ARIA axe rejects, long tokens overflowed a phone);
  seed_demo extended with the states of phases 5 to 7; the service worker keeps My schedule and
  My messages for offline reading; the screen-reader walk checklist; onboarding names the jobs
  and the check; NOTICE lists axe-core and TinyMCE.
- **Sections/Files Affected**: tools/a11y/{test_axe.py,conftest.py,axe.min.js,AXE_LICENSE}
  (new; axe-core 4.10.3 vendored under MPL-2.0), .github/workflows/ci.yml (accessibility job),
  requirements-dev.txt (playwright), apps/ops/management/commands/seed_demo.py,
  templates/events/detail.html, config/settings/base.py (editor statusbar), static/css/app.css,
  static/sw.js (cache v3, offline pages), docs/ACCESSIBILITY_WALK.md (new), docs/ONBOARDING.md,
  NOTICE.
- **Nature of Contribution**: Code generation, test harness, documentation.
- **Human Review Status**: Pending review; T49 of the private test plan is the check, and the
  screen-reader walk (T49 step 2) is a person's to do. Locally: 7 accessibility tests pass in
  3 min 49 s; 157 unit tests pass; ruff and the neutrality check clean.
- **Git Hash**: bec7bf3

## [2026-09-15 23:57 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Phase 8 follow-up: the service worker is now served at the site root by
  a Django view with no-cache headers and registered there. Found while verifying the Phase 8
  deploy: the live copy under /static/ was two versions old, held by the 30-day immutable cache
  that is right for hashed static names and wrong for a file whose URL cannot change.
- **Sections/Files Affected**: apps/ops/views.py (service_worker), config/urls.py,
  static/js/app.js, apps/ops/tests/test_health_and_import.py.
- **Nature of Contribution**: Code generation and a test.
- **Human Review Status**: Pending review; T49 step 3 of the private test plan is the check.
  158 tests pass; ruff and the neutrality check clean.
- **Git Hash**: f5b8568

## [2026-09-16 13:33 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Two interface rules from the advisor's review of the Settings page
  (2026-09-16): time zone fields are always a drop-down (he had typed a zone name with a typo;
  a saved typo would put every roster on UTC), and resource paths need a file picker. Built:
  club.timezone and the event's display zone as selects over the IANA list with server-side
  validation; the accent colour as a colour picker; each branding image with a preview, a file
  chooser (PNG/JPEG/SVG/WebP/ICO, 2 MB), and a remove tick, stored under MEDIA_ROOT/branding/
  and served by a small view; branding settings now resolve to URLs for both the overlay's
  static files and uploads, used by the shell, the sign-in layout, and the web manifest.
- **Sections/Files Affected**: apps/ops/{config,views,views_settings}.py, config/urls.py,
  apps/events/views_manage.py (display_timezone field), templates/ops/settings.html,
  templates/base.html, templates/allauth/layouts/base.html, static/css/app.css, tests
  apps/ops/tests/test_settings_and_privacy.py.
- **Nature of Contribution**: Code generation and tests.
- **Human Review Status**: Pending review; T43 step 1 of the private test plan is the check.
  161 tests pass; the accessibility check passes for the sysadmin and officer pages; ruff and
  the neutrality check clean.
- **Git Hash**: 1ef7ce4

## [2026-09-16 13:34 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Two of the advisor's instructions of 2026-09-16. (1) "I want ARCOps to
  be clearly defined upfront as 'Amateur Radio Club Operations'": the README title and first
  sentence, CLAUDE.md, docs/NAME.md, the footer's "Powered by" line, and the repository
  description now spell the name out where it is first met. (2) The screen-reader walk is
  deferred to the club's second or third phase, in his words, recorded at the top of
  docs/ACCESSIBILITY_WALK.md; the automated check is unchanged.
- **Sections/Files Affected**: README.md, CLAUDE.md, docs/NAME.md, docs/ACCESSIBILITY_WALK.md,
  apps/ops/branding.py (PRODUCT_LONG_NAME), templates/base.html.
- **Nature of Contribution**: Edit.
- **Human Review Status**: Pending review (the wording is the advisor's to confirm).
- **Git Hash**: 1bc9dcf

## [2026-09-16 13:43 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: CI's accessibility job failed on f4a0f5e with two slot pages answering
  500: an IndexError deep in Django's session lookup, from SQLite's shared in-memory test
  database misreading rows under the live server's concurrent requests. The check's database
  now lives in a temporary file with a 60 s lock timeout. Locally the full check passes again
  (7 tests, 3 min 54 s); the application is unchanged.
- **Sections/Files Affected**: tools/a11y/conftest.py.
- **Nature of Contribution**: Test-harness fix.
- **Human Review Status**: Pending review; CI on this commit is the check.
- **Git Hash**: 9a17184

## [2026-09-16 14:29 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Defects found by the 2026-09-16 reconciliation of the private test plan
  against this code (four parallel read-only reviews of T1 to T49): the invite form dropped the
  invitee-address help text; the entry-link card hard-coded "7 days" instead of the configured
  verification window; no 429 page existed for allauth's rate limit; the slot generator ignored
  defaults.slot_length_minutes; the view-as button appeared on another sysadmin's page though the
  POST was refused; My Sked still offered "Cannot make it" on a locked roster; two settings the
  code reads (waitlist_offer_hours, health_overview_weeks) were absent from the shipped
  configuration.
- **Sections/Files Affected**: templates/accounts/{invitations,entry_links,member_detail}.html,
  templates/events/my_schedule.html, templates/429.html (new), apps/accounts/views_entry.py,
  apps/events/views_manage.py, config/club.example.yaml.
- **Nature of Contribution**: Code fixes from a review.
- **Human Review Status**: Pending review; the corrected test plan (private, T3, T5, T21, T23,
  T37, T43) is the check. 161 tests pass; ruff and the neutrality check clean.
- **Git Hash**: c3ab667

## [2026-09-16 20:07 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: The advisor received a live password-reset mail from
  "webmaster@localhost" headed "[ops.w3usr.org] Password Reset Email": allauth sends its own mail
  outside the club's composer, so it took Django's default sender and allauth's default
  wording. The adapter now gives every allauth mail the club's sending address and display name
  (FR-69) and an unprefixed subject, and the reset mail has the club's own text, signed off with
  the club's name and contact address.
- **Sections/Files Affected**: apps/accounts/adapter.py (get_from_email, format_email_subject,
  render_mail), templates/account/email/{base_message,password_reset_key_subject,
  password_reset_key_message}.txt (new), apps/accounts/tests/test_flows.py.
- **Nature of Contribution**: Code fix and a test.
- **Human Review Status**: Pending review; T21 step 5 of the private test plan is the check.
  162 tests pass; ruff and the neutrality check clean.
- **Git Hash**: 35550b6

## [2026-09-16 20:45 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: On the advisor's request, allauth's password-reset mail now has an HTML
  part with the link on readable text ("Reset my password"), so a mail scanner that rewrites URLs
  (Microsoft Safe Links) changes only the target and the words a person reads stay clean; the
  plain-text part remains as the alternative. Test extended.
- **Sections/Files Affected**: templates/account/email/{base_message,password_reset_key_message}.html
  (new), apps/accounts/tests/test_flows.py.
- **Nature of Contribution**: Templates and a test.
- **Human Review Status**: Pending review; T21 step 5 is the check. 162 tests pass.
- **Git Hash**: b33dde0

## [2026-09-16 20:56 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: The advisor asked whether other mail needed the same treatment as the
  reset mail. Every one of the club's own message templates carried its URL as the link's own
  text (or bare), so a mail scanner that rewrites URLs replaced the words a person reads. The 23
  templates with a URL now put it behind a short labelled link ("Accept the invitation", "Open
  the slot", "Take it", "View the password", …); the reminder's two links already had labels.
  The plain-text alternative still carries the URL. club_import refreshes unedited template
  rows on deploy.
- **Sections/Files Affected**: apps/comms/defaults.py (23 templates).
- **Nature of Contribution**: Edit.
- **Human Review Status**: Pending review; T3, T19, T31, T42 of the private test plan show the
  mails. 162 tests pass.
- **Git Hash**: e41fe2a

## [2026-09-16 21:14 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: The advisor found the HTML reset mail ugly in Outlook, whose renderer
  ignores the CSS that drew the button. One mail layout for everything the site sends
  (apps/comms/layout.py): a table frame with a band in the club's accent colour naming the
  club, the body at a readable measure, the club's name and contact beneath; a table-drawn
  button for a message's one call to action; plain links coloured inline. deliver() wraps the
  club's messages in it; the sign-in library's mail is wrapped by the adapter; the reset mail
  uses the button. Tests for both paths.
- **Sections/Files Affected**: apps/comms/layout.py (new), apps/comms/services.py (deliver),
  apps/accounts/adapter.py (render_mail), templates/account/email/{base_message,
  password_reset_key_message}.html, apps/comms/tests/test_messages.py,
  apps/accounts/tests/test_flows.py.
- **Nature of Contribution**: Code generation and tests.
- **Human Review Status**: Pending the advisor's look at the next mail in Outlook. 163 tests
  pass; ruff and the neutrality check clean.
- **Git Hash**: 828563a

## [2026-09-16 21:27 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Two things from the advisor's reset walk-through: the "password changed"
  page had no way back to sign-in (it now says so and offers a Sign in button), and Outlook
  recoloured the mail button's text with its own link colour (an inner span and font tag now
  hold the white). Tests for both.
- **Sections/Files Affected**: templates/account/password_reset_from_key_done.html (new),
  apps/comms/layout.py (button), static/css/app.css (.button.wide),
  apps/accounts/tests/test_flows.py.
- **Nature of Contribution**: Code fix and tests.
- **Human Review Status**: Pending the advisor's next look. 164 tests pass.
- **Git Hash**: ae28158

## [2026-09-16 21:40 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: Two of the advisor's findings on the reset flow (FR-107). An unknown
  address received the library's "Unknown Account" mail, pointing at a signup page this site
  does not have: strangers now get no mail at all, and the page after the form reads the same
  for everyone, in his words: "If we have an account with that address on file, a message with
  a reset link is on its way." A personal address on file did not work for a reset because the
  library matched only the sign-in address: a reset may now be asked for with the sign-in,
  institution, or personal address, and the mail goes to the address typed; a minor's generated
  sign-in-only address is excluded.
- **Sections/Files Affected**: apps/accounts/forms.py (new ResetPasswordForm), config/settings/
  base.py (ACCOUNT_FORMS), templates/account/password_reset_done.html (new),
  apps/accounts/tests/test_flows.py.
- **Nature of Contribution**: Code fix and a test.
- **Human Review Status**: Pending the advisor's retry with his personal address. 165 tests pass.
- **Git Hash**: 1ecf1fb

## [2026-09-16 22:06 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: The advisor's reset link from the new form read "Bad Token" on his phone.
  Cause, from the access log and the library's code: the form shipped an hour earlier fell back
  to Django's token generator when making the link, while the library checks links with its
  own email-aware one, so every fresh link failed. The form now uses the library's generator,
  and the test follows the link through to setting a password, which it had not.
- **Sections/Files Affected**: apps/accounts/forms.py, apps/accounts/tests/test_flows.py.
- **Nature of Contribution**: Bug fix and test.
- **Human Review Status**: Pending the advisor's retry. 165 tests pass.
- **Git Hash**: d4b32fe

## [2026-09-17 01:58 UTC]
- **Tool**: Claude (Anthropic), claude-fable-5-1
- **Session Purpose**: "Sysadmins should be able to edit all fields" (the advisor, 2026-09-17,
  on a member's page). The sysadmin's Manage form now carries the preferred name, the sign-in
  address (kept unique), the institution and personal addresses with their delivery switches,
  the mobile number, and the student fields, alongside the privilege fields; officers still
  edit the club position only; every change is audited as before. Test added.
- **Sections/Files Affected**: apps/accounts/views_members.py (MemberForm),
  apps/accounts/tests/test_members.py.
- **Nature of Contribution**: Code generation and a test.
- **Human Review Status**: Pending review; T7 step 4 of the private test plan is the check.
  166 tests pass.
- **Git Hash**: 372aacc

## [2026-09-17 02:10 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: "We should not have FR- and TR-references in the UI" (the advisor,
  2026-09-17, seeing "Delete this account (FR-118)" and two others on a member's page). Every
  requirement identifier was removed from the text a browser renders and from the labels, help
  text, and messages a form shows; they stay in code comments, docstrings, and template
  comments. A new check, tools/check_no_requirement_ids.sh, fails a build that puts one back;
  it strips template comments and Python comments before looking, skips migrations, and was
  proved able to fail by planting one. CI runs it beside the club-neutrality check, and
  docs/ONBOARDING.md explains both.
- **Sections/Files Affected**: 18 templates, apps/events/models.py (help text) with migration
  events 0005, apps/events/views_manage.py, apps/accounts/views.py, apps/accounts/views_members.py,
  tools/check_no_requirement_ids.sh (new), .github/workflows/ci.yml, docs/ONBOARDING.md.
- **Nature of Contribution**: Edit and a check.
- **Human Review Status**: Pending review; the member page and the settings page are where the
  advisor saw them. 166 tests pass; ruff, both checks clean.
- **Git Hash**: 98d90c9

## [2026-09-17 02:26 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The advisor asked for a clear dividing line in the sidebar between the
  officer's tools and the sysadmin's, and for "Admin" to read "Django Admin". The sidebar is
  now three lists: the member's pages, then **Officer tools** (Invite, Approvals,
  Announcements, Outbox), then **Sysadmin tools** (Status, Templates, Settings, Django Admin).
  Each later group sits under a rule with a small label, which also names the list for a screen
  reader; collapsed to the rail the rules stay and the words go, as the other labels do. Django
  Admin takes its own icon, so it no longer repeats Settings'.
- **Sections/Files Affected**: templates/base.html, static/css/app.css.
- **Nature of Contribution**: Edit.
- **Human Review Status**: Pending review. 166 tests pass; the accessibility check passes for
  the member, officer, and sysadmin views; both project checks clean.
- **Git Hash**: 515be43

## [2026-09-17 02:42 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: Four findings from the advisor on a member's page (2026-09-17). (1) His
  own licence read "none on file" though his callsign is in the FCC table: the nightly sync
  refreshed licence records but never created one, so an account whose callsign was set outside
  the profile form (the first sysadmin, an import) never got a licence; the sync is now driven
  by the member's callsign. (2) On his own page the licence override was hidden by the
  not-yourself check that guards deletion and access removal; it is now available to a sysadmin
  on any page, and, at his suggestion, a **Look this callsign up in the FCC table** button beside
  the licence lets any officer re-read the table for one member, audited. (3) Student level and
  graduation now appear only while the category is Student, and are cleared on save otherwise.
  (4) Guardian is no longer a membership category: guardianship is a relationship, any adult
  account can hold it, and a parent who joins only to manage a minor is a community member.
- **Sections/Files Affected**: apps/credentials/uls.py (refresh_members), apps/accounts/
  views_members.py, apps/accounts/views.py, apps/accounts/models.py, apps/events/services/
  eligibility.py, apps/events/views_adults.py, apps/ops/management/commands/seed_demo.py,
  templates/accounts/member_detail.html, static/js/app.js, config/club.example.yaml, tests in
  apps/credentials/tests/test_uls.py, apps/accounts/tests/{test_members,test_phase7}.py.
- **Nature of Contribution**: Bug fix, code generation, tests.
- **Human Review Status**: Pending the advisor's look; his own page is the check. 169 tests pass;
  ruff and both project checks clean.
- **Git Hash**: 749889e

## [2026-09-17 03:04 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: On the advisor's instruction after we talked it through: either address
  on an account signs a member in. REQUIREMENTS §2.6 already asked for this ("either on file")
  and only one address had ever worked, so this is a defect closed rather than a feature added;
  the condition we agreed, that an address must be confirmed before it carries the weight of a
  credential, is recorded as a clarification with its reasoning. Built: apps/accounts/
  addresses.py holds the rule (the sign-in address always works; another works once confirmed,
  by the member's link or an officer's word, the same waiver as a class link, so nothing waits
  on mail); confirmed addresses live in the sign-in library's own table, which is what it
  consults and which holds a confirmed address to one account; a confirmed address is never
  removed automatically, so a mistyped sign-in address cannot lock anyone out; password reset
  now accepts exactly the addresses that sign a member in; the profile and the member page show
  each address with its standing and the controls to confirm, resend, or withdraw it. Also
  stopped the plain-text part of every message wrapping a long URL mid-link.
- **Sections/Files Affected**: apps/accounts/addresses.py (new), apps/accounts/{views,
  views_members,forms,urls}.py, apps/comms/{services,defaults}.py, config/urls.py,
  templates/accounts/{verify_address (new),profile,member_detail}.html,
  docs/REQUIREMENTS.md (§2.6 and the decision record), tests
  apps/accounts/tests/{test_addresses (new),test_flows}.py.
- **Nature of Contribution**: Code generation, tests, requirement clarification.
- **Human Review Status**: Pending the advisor's check with his two addresses. 175 tests pass;
  ruff and both project checks clean.
- **Git Hash**: c0dcc34

## [2026-09-17 03:30 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: On the advisor's instruction after the evaluation: one account form for
  both pages, with the fields derived from one permission table rather than a form per page.
  apps/accounts/account.py holds editable_fields (the requirements' editability rules in one
  place), AccountForm, and save_account, the one save path; templates/accounts/_account_form.html
  and _addresses.html are shared by the profile and the member page. Three faults the split had
  hidden are closed: a callsign typed on the member page skipped the FCC lookup, the licence
  record, the name check, and the history; the same field carried two labels; and a member with
  no callsign could not edit their own name although FR-8 says they may. The member page is one
  column now, matching the profile, at the advisor's preference.
- **Sections/Files Affected**: apps/accounts/account.py (new), apps/accounts/{views,
  views_members}.py, templates/accounts/{_account_form,_addresses}.html (new),
  templates/accounts/{profile,member_detail}.html, tests
  apps/accounts/tests/test_account_form.py (new).
- **Nature of Contribution**: Refactor, bug fixes, tests.
- **Human Review Status**: Pending the advisor's look at both pages. 181 tests pass; the
  accessibility check passes for the member, officer, and sysadmin views; ruff and both project
  checks clean.
- **Git Hash**: 8f14c3c

## [2026-09-17 03:48 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: Three things the advisor found on the rebuilt member page. A multi-line
  {# #} renders as text in Django, so the two partials' opening comments were showing on the
  page; they are {% comment %} blocks now and a test reads both pages for a leak. The read-only
  card repeated what the form already offered as inputs: readonly_rows is now the complement of
  editable_fields, so a field is an input where the viewer may change it and a line of text
  where they may not, never both, with a skip for a field the page shows elsewhere (the name in
  the heading). The unconfirmed address badge is now the button that sends the link, and each
  address carries its delivery state, so the addresses appear in one place on both pages.
- **Sections/Files Affected**: apps/accounts/account.py (readonly_rows), apps/accounts/
  addresses.py (delivery in the list), apps/accounts/{views,views_members}.py,
  templates/accounts/{_account_readonly.html (new),_account_form,_addresses,profile,
  member_detail}.html, static/css/app.css, apps/accounts/tests/test_account_form.py.
- **Nature of Contribution**: Bug fix and interface work.
- **Human Review Status**: Pending the advisor's look. 183 tests pass; the accessibility check
  passes for the member, officer, and sysadmin views; ruff and both project checks clean.
- **Git Hash**: 505ec70

## [2026-09-17 05:05 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The advisor's decision that an account should not have a "sign-in" email
  at all, implemented. Identity is now `public_id`, a UUID that never changes and is never
  typed; every address a person holds is an `Address` row with its kind, whether it is
  confirmed, and its own delivery switch. Any confirmed address signs its owner in; an
  unconfirmed one still receives club mail; an account keeps at least one address, except a
  minor, who may hold none because their guardians are written to and act for them. The two
  fabricated addresses the old schema needed (a minor's `guardian+name@`, a deleted account's
  `deleted-<id>@invalid.example`) are gone. One address-control handler serves both the member's
  own profile and an officer's view of them. Migration 0009 was written by hand, rehearsed
  forward and in reverse against a database built on the old schema, and made reversible.
- **Sections/Files Affected**: apps/accounts/{models,addresses,account,entry,forms,services,
  admin,urls,views,views_entry,views_members}.py, apps/accounts/views_addresses.py (new),
  apps/accounts/migrations/0009_identity_is_a_key_addresses_are_rows.py (new), apps/comms/
  {services,defaults}.py, apps/credentials/{views,views_reports}.py, apps/ops/retention.py,
  apps/ops/management/commands/{seed_demo,bootstrap_sysadmin}.py, config/settings/base.py,
  templates/accounts/{_addresses,_account_form,profile,member_detail,members,verify_address}.html,
  templates/credentials/approvals.html, static/css/app.css, docs/REQUIREMENTS.md (§2.6, FR-107),
  tools/a11y/test_axe.py, and the account tests including a new apps/ops/tests/
  test_bootstrap_sysadmin.py.
- **Nature of Contribution**: Design, code generation, data migration, and test rewriting under
  the advisor's decision, quoted in docs/REQUIREMENTS.md §2.6 and the session note.
- **Human Review Status**: Pending the advisor's look. 188 tests pass; the accessibility check
  passes for every role at phone and desktop width; ruff, the club-neutrality guard and the
  requirement-id guard are clean; `makemigrations --check` reports no changes.
- **Git Hash**: 05c2b86

## [2026-09-17 10:35 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: A sweep for anything left assuming one address per account, after the
  identity refactor. The directory now lists every address an officer may write to, in one
  query; the member roster export prefetches them too. The three pages that named a single
  address hold for an account with none: a minor's temporary-password page says there is
  nothing to sign in with yet, the guardian's invitation page says the same, and the signed
  agreement's PDF names the account's address only when there is one.
- **Sections/Files Affected**: apps/accounts/views_members.py, apps/credentials/
  views_reports.py, templates/accounts/{members,ward_password,accept_invitation_guardian}.html,
  templates/credentials/agreement_pdf.html, apps/accounts/tests/test_members.py.
- **Nature of Contribution**: Code and template edits with a test.
- **Human Review Status**: Pending the advisor's look. 188 tests pass; ruff and both project
  checks clean.
- **Git Hash**: 64ac45c

## [2026-09-17 11:05 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The identity migration rehearsed against a copy of the server's database
  (the advisor's permission, 2026-09-17), which found two defects invented data could not. The
  delivery rule was lost when the sign-in address also filled one of the two contact slots: with
  both switches off, every row came out with delivery off, and the application then writes to
  every address, so an address that had been receiving nothing would have started receiving club
  mail. And the sign-in library's own table was left holding the pre-migration rows, because
  nothing calls the mirror during a migration. Both fixed; the migration now rebuilds that table
  to hold exactly the confirmed addresses.
- **Sections/Files Affected**: apps/accounts/migrations/0009_identity_is_a_key_addresses_are_rows.py.
- **Nature of Contribution**: Defect analysis and code.
- **Human Review Status**: Pending the advisor's look. Rehearsed forward, back, and forward again
  against the copy: both real accounts keep their addresses, the delivery rule is preserved, and
  the mirror matches. 188 tests pass; `makemigrations --check` reports no changes.
- **Git Hash**: a68ad02

## [2026-09-17 11:20 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The Faculty advisor access level the advisor asked for, between Club officer
  and Sysadmin. Approving a signed access agreement,
  and converting a minor's account at 18, move from a flag on the club position to this level:
  an elected officer cannot approve access to the station, whatever post they hold. The ladder
  now has a rank, so "this level and above" is one comparison rather than a list of levels that
  a new level silently escapes. Approvals moved out of the officer group in the sidebar into an
  advisor group of its own.
- **Sections/Files Affected**: apps/accounts/models.py (AccessLevel, ACCESS_RANK, at_least,
  levels_at_least, is_advisor), apps/accounts/migrations/0010_faculty_advisor_access_level.py,
  apps/credentials/{views,services}.py, apps/{comms/announce,events/services/lifecycle,
  events/services/notify,accounts/entry,accounts/services}.py, templates/base.html,
  config/club.example.yaml, docs/REQUIREMENTS.md (§2.1, §2.3, the capability table),
  apps/accounts/tests/test_access_levels.py (new), the credentials tests.
- **Nature of Contribution**: Design and code generation from the advisor's issue.
- **Human Review Status**: Pending the advisor's look. 192 tests pass; ruff and both project
  checks clean; `makemigrations --check` reports no changes.
- **Git Hash**: 3ba45ec

## [2026-09-17 11:35 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The archive of former members, replacing the automatic deletion the
  advisor said he did not want. A faculty advisor or a sysadmin archives someone who has left,
  with a reason; the record is kept whole and indefinitely, the account stops authenticating and
  leaves the directory and every audience, and the archive page is readable only at advisor level
  and above, with each opening written to the audit log. An advisor restores someone, and there
  is nothing to restore but the access, because nothing ages out while they are in it. The
  retention job no longer strips a former member's contact details or purges expired agreements;
  what still runs is what is not a member's own record. The privacy notice, which promised those
  deletions to members, says what happens now.
- **Sections/Files Affected**: apps/accounts/{models,services,views_members,admin}.py,
  apps/accounts/migrations/0011_archive_former_members.py, apps/ops/retention.py,
  apps/ops/views_settings.py, apps/ops/templatetags/nav.py, apps/ops/management/commands/
  seed_demo.py, config/{urls.py,club.example.yaml}, templates/accounts/{archive.html (new),
  member_detail.html}, templates/base.html, docs/{REQUIREMENTS.md (FR-125, §4.3),
  TECHNICAL_REQUIREMENTS.md (TR-28), JOBS.md}, tools/a11y/test_axe.py,
  apps/accounts/tests/{test_archive.py (new), test_phase6.py}.
- **Nature of Contribution**: Design and code generation from the advisor's decision, with the
  privacy consequences named rather than assumed.
- **Human Review Status**: Pending the advisor's look. 202 tests pass; ruff and both project
  checks clean.
- **Git Hash**: 5738c6a

## [2026-09-17 11:50 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The advisor asked whether capabilities should stop deriving from the club
  position entirely. Reading the tree for the answer found two rules still on the old flag: the
  "who to call" line on a slot reminder, which had gone empty when the flag left the
  configuration an hour earlier and would have sent every reminder without the advisor's contact
  details, and the access-rosters page, which offered a Revoke control to anyone holding any
  position while the action behind it required an approver. Both follow the access level now,
  and a test reads the tree for the shape of either mistake returning.
- **Sections/Files Affected**: apps/events/services/notify.py (advisors),
  templates/credentials/access_rosters.html, apps/accounts/tests/test_access_levels.py.
- **Nature of Contribution**: Defect analysis and code.
- **Human Review Status**: Pending the advisor's look. 204 tests pass; ruff clean.
- **Git Hash**: d94fe2a

## [2026-09-17 12:45 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The rest of the permission model the advisor asked for. A page where a
  sysadmin decides what each group may do, adds a group the application has never heard of, and
  removes an empty one, refusing the one edit that cannot be undone from inside: leaving nobody
  able to decide who may do what. The requirements' access section was rewritten around
  capabilities and groups rather than a ladder, with the advisor's words quoted, and a technical
  requirement records how it is built.
- **Sections/Files Affected**: apps/ops/views_groups.py (new), templates/ops/groups.html (new),
  apps/ops/urls.py, templates/base.html, static/css/app.css, apps/ops/tests/test_groups_page.py
  (new), tools/a11y/test_axe.py, docs/REQUIREMENTS.md (§2.1, §2.3, the capability table, the
  decision record), docs/TECHNICAL_REQUIREMENTS.md (TR-42).
- **Nature of Contribution**: Design and code generation from the advisor's decision.
- **Human Review Status**: Pending the advisor's look. 218 tests pass, including the permission
  matrix unchanged from before the refactor; ruff and both project checks clean.
- **Git Hash**: 3cf2b6c

## [2026-09-17 13:50 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: Two decisions of the advisor's. First, sysadmin and superuser are one
  thing, so the Sysadmin group is gone and the account flag is what a sysadmin is, set from the
  member's own page beside the groups. Second, a session acts at a level rather than always at
  the top: a sysadmin signs in acting as Faculty advisor, the name in the sidebar shows the level
  and leads to the page that changes it, raising asks for the password and lowering does not, and
  no level is offered that the account does not already hold. The lowered level is real, because
  `User.has_perm` answers from it: a request it does not allow is refused rather than hidden.
- **Sections/Files Affected**: apps/accounts/acting.py (new), apps/accounts/views_acting.py
  (new), templates/accounts/acting_view.html (new), apps/accounts/{models,account}.py,
  apps/accounts/urls.py, config/settings/base.py, templates/base.html, static/css/app.css,
  config/club.example.yaml, apps/accounts/migrations/0012 (no sysadmin group),
  apps/ops/management/commands/bootstrap_sysadmin.py, apps/accounts/tests/test_acting_view.py
  (new), the permission matrix (a sysadmin at the everyday level and the same account raised),
  many test factories, docs/REQUIREMENTS.md §2.1, docs/TECHNICAL_REQUIREMENTS.md (TR-43).
- **Nature of Contribution**: Design and code generation from the advisor's decisions, with the
  security claim stated honestly in the module and the requirements (a seatbelt, not a lock).
- **Human Review Status**: Pending the advisor's look. 226 tests pass; ruff and both project
  checks clean; `makemigrations --check` reports no changes.
- **Git Hash**: 7adef4d

## [2026-09-17 16:45 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The requirements reconciled against the code after the day's three
  changes. Four reviewers read the acceptance plan and both requirement documents against the
  tree and reported 41 discrepancies; the requirements' side is applied here. What changed:
  deletion and closure no longer speak of a retention clock, signed agreements are kept
  indefinitely, the field table carries one Addresses row instead of two email fields and a
  delivery preference, the audit log's list names the actions the code writes, approving an
  agreement and converting a minor follow capabilities rather than a club position, the sign-in
  identifier is the account's key, the data-model row names what the model holds, and the
  uploads requirement admits the branding image the settings page has accepted since Phase 6.
- **Sections/Files Affected**: docs/REQUIREMENTS.md (FR-8's field table, FR-11, FR-25, FR-70,
  FR-89, FR-92, FR-94, FR-107, FR-109, FR-118, the §2.5 matrix, Q8),
  docs/TECHNICAL_REQUIREMENTS.md (TR-15, TR-25, TR-26).
- **Nature of Contribution**: Review by four subagents, applied and checked by the assistant.
- **Human Review Status**: Pending the advisor's look. 228 tests pass.
- **Git Hash**: 08ad3f0

## [2026-09-17 21:07 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The interface, reviewed and rebuilt. The advisor read the live site and
  found three faults in as many minutes: a level offered as "Faculty Advisor · 16 capabilities",
  a heading reading "Where we write, and how you sign in" where "Email" would do, and a run of
  badges, buttons, and links after each address ending in a filled red pill. His instruction was
  to survey every page, find the best practice for this kind of application, propose one solution,
  and apply it everywhere. Four reviewers read all 73 templates, the stylesheet, and the
  JavaScript against the code behind them and returned 159 findings. Applied here: the dozen that
  were not cosmetic (pressing Recount discarded the announcement body; a bad value in Settings
  discarded everything typed; Enter in the decline-reason field approved an agreement and granted
  station access; a captain's remove bypassed the viability check and sent an empty reason; the
  slot role override was an inline handler the content security policy blocks; any banner pushed
  the page into the sidebar column; danger buttons were 2.0:1 in dark mode and the focus ring
  2.0:1 in light; flash messages were never announced; bulk cancel and regenerate were
  unconfirmed; two pages disagreed about "open" slots), then the house rules in docs/INTERFACE.md,
  the design system they need, and a vocabulary pass so no stored key, dotted setting, or Python
  repr reaches a page. Also, on the advisor's instruction mid-session, American English throughout.
- **Sections/Files Affected**: docs/INTERFACE.md (new); tools/check_interface.sh (new, wired into
  CI); tools/a11y/test_contact_sheet.py (new); apps/ops/templatetags/labels.py (new);
  apps/ops/tests/test_interface.py and test_labels.py (new); static/css/app.css; static/js/app.js;
  templates/base.html and 30 further templates, the member page and profile rebuilt as separate
  cards with a danger zone last; apps/comms/views_announce.py, apps/ops/views_settings.py,
  apps/events/views.py, views_slots.py, views_manage.py; apps/comms/defaults.py and categories.py;
  apps/credentials/models.py; apps/events/services/viability.py; config/club.example.yaml.
- **Nature of Contribution**: Review by four subagents; design, code, and tests by the assistant
  under the advisor's four instructions and four design decisions.
- **Human Review Status**: Pending the advisor's look at the contact sheet. 241 tests pass, ruff
  clean, the axe sweep passes for all eight roles at 1280px and 390px, and the three repository
  guards pass.
- **Git Hash**: 9d15363

## [2026-09-17 23:18 UTC]
- **Session Purpose**: The rest of the interface review applied: the polish findings left over
  from the first pass. The event manage page gains a strip at the top saying which of the four
  setup steps are done and which to do next, because the page is a dozen cards with nothing on it
  that says what order they go in. The announce page is rebuilt as "Who gets it" and "What it
  says", with the count of recipients and the control that counts again beside each other. Every
  empty state now names what belongs there and how it gets there, rather than saying "None yet."
  Row-level actions read as words ("Remove them", "Check in") instead of lowercase fragments. The
  two "before you cancel" pages put the safe option first, after the VA design system, and stop
  using "cancel" to mean two things on one page. The sign-in page stops offering to recover a
  username, since an account has none. One fault found by the new guard was already live: a
  {# #} comment on the approvals page ran over two lines, and Django's is a single line, so the
  comment was rendering onto the page as text. The guard now refuses that, and was checked
  against a file that should fail.
- **Tool**: Claude (Anthropic), claude-opus-5
- **Sections/Files Affected**: apps/events/views_manage.py (setup_steps); templates/events/
  manage.html, confirm_cancel.html, confirm_role.html, list.html, my_schedule.html, _slot_body.html,
  adults.html, participation.html, health_overview.html; templates/comms/announce.html,
  my_messages.html, announcements.html; templates/credentials/agreements.html, approvals.html,
  access_rosters.html, password_denied.html; templates/accounts/invitations.html, entry_links.html,
  members.html, roster.html, member_detail.html, profile.html, hours.html, join.html,
  ward_password.html; templates/account/login.html, password_reset.html; templates/ops/
  settings.html, outbox.html, groups.html; static/css/app.css; tools/check_interface.sh;
  apps/comms/defaults.py.
- **Nature of Contribution**: Design and code by the assistant, from the review the four subagents
  returned earlier in the day.
- **Human Review Status**: Pending the advisor's look. 241 tests pass, ruff clean, the axe sweep
  passes for all eight roles at 1280px and 390px, and the four repository guards pass.
- **Git Hash**: f79ccee

## [2026-09-18 00:49 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The requirements reconciled with the interface work of 2026-09-17. Six
  requirements said something the code no longer does: FR-107 quoted the sign-in link as "Forgot
  your username or password?", which is gone because an account has no username; FR-58 now
  records that removing somebody else's sign-up is confirmed on its own page and requires a
  reason; FR-89 that a settings submission with a bad value saves nothing and returns what was
  typed; FR-95 that a stacked table cell carries its column heading, and why a scrolling wide
  table was rejected; FR-62 that the rule against color carrying meaning alone reaches the four
  feedback levels and destructive links. TR-44 is new: the interface standard in docs/INTERFACE.md
  with tools/check_interface.sh enforcing the greppable half in CI. The interface guard itself
  gained a fix: it exempted a whole line that mentioned an identifier, so
  `{% if e.state == 'cancelled' %}<span class="tag">Cancelled</span>` hid visible British text
  behind a state key. It now blanks the identifier and checks what is left, which caught that tag.
- **Sections/Files Affected**: docs/REQUIREMENTS.md (FR-58, FR-62, FR-89, FR-95, FR-107);
  docs/TECHNICAL_REQUIREMENTS.md (TR-44 added, TR-38 amended); tools/check_interface.sh;
  templates/events/list.html.
- **Nature of Contribution**: Analysis and edit by the assistant.
- **Human Review Status**: Pending the advisor's look. 241 tests pass and the four guards pass.
- **Git Hash**: 7bb5e83

## [2026-09-19 13:47 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: Two things. First, the privacy notice is now linked from the box that
  consents to it, on all three ways into the club. The advisor, looking at the invitation page
  during T3: "We need to link to the privacy notice if we are going to ask people to agree to
  it." The invitation path linked it nowhere, the guardian path linked it only in a trailing
  sentence, and the entry-link path had gained a link the day before. The link now sits inside
  the consent label itself and opens in a new tab, so reading it does not cost a half-filled
  form. Second, the test cycle: it ran about thirteen minutes, which was discouraging changes.
  Measurement showed one accessibility role taking 96s wall for 31s of CPU, so two thirds of it
  was waiting on a browser, and the machine has 64 cores running one. With pytest-xdist the
  application tests go 82s to 15s and the accessibility sweep 11 minutes to 98s; tools/check.sh
  runs the whole gate, both suites at once, in 1m48s.
- **Sections/Files Affected**: apps/accounts/consent.py (new), apps/accounts/tests/test_consent.py
  (new), apps/accounts/views.py, apps/accounts/views_entry.py, templates/accounts/
  accept_invitation.html, accept_invitation_guardian.html, join.html; tools/check.sh (new),
  requirements-dev.txt, .github/workflows/ci.yml, CLAUDE.md, docs/INTERFACE.md.
- **Nature of Contribution**: Code, tests, and measurement by the assistant.
- **Human Review Status**: Pending the advisor's look. 244 tests pass, the accessibility sweep
  passes for all eight roles, and the four guards pass.
- **Git Hash**: a7ebb50 (consent), d93f2e3 (test speed)

## [2026-09-19 14:06 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The retention section cut from the generic privacy notice this repository
  ships. The advisor removed it from the club's own notice first, on the grounds that a retention
  policy should not be published before it is vetted; the same holds with more force for the
  default a different club would publish under its own name without reading it. The notice's other
  sections do not refer to it, so nothing was left dangling.
- **Sections/Files Affected**: config/club.example.yaml (privacy_notice_html).
- **Nature of Contribution**: Edit by the assistant, at the advisor's instruction.
- **Human Review Status**: Reviewed by the advisor, who asked for it.
- **Git Hash**: b475868

## [2026-09-19 14:25 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: One live invitation link per person. The advisor, testing T3, found six
  rows for one address and asked what was going on. The audit log separated two things: two of
  them were "Make a new link" working exactly as designed, revoking and replacing in the same
  instant, and three more were plain presses of Create invitation, eleven seconds apart, each
  making another independently valid link. Four links worked at once, revoking any one withdrew
  nothing, and six invitation emails reached the mailbox. Creating an invitation now withdraws
  any earlier one still open to the same address, matched by the guardian's address for a minor
  who has none of their own, and the page says how many it withdrew.
- **Sections/Files Affected**: apps/accounts/services.py (_supersede_open_invitations,
  create_invitation), apps/accounts/views.py, templates/accounts/invitations.html,
  apps/accounts/tests/test_members.py (four tests added), docs/REQUIREMENTS.md (FR-3).
- **Nature of Contribution**: Diagnosis from the live audit log, code, and tests by the assistant.
- **Human Review Status**: Pending the advisor's retest of T3. 248 tests pass, the accessibility
  sweep passes, and the four guards pass.
- **Git Hash**: 05cc0c3

## [2026-09-19 15:20 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: A Server Error (500) the advisor hit while testing T3, and the data damage
  behind it. He completed an invitation, made a second one to the same address, and tried it three
  times; each attempt answered 500 and left an account behind. The log named the cause:
  AddressInUse raised out of create_user, uncaught. Three faults, one root: create_user saved the
  account and then added the address, with nothing holding the two together, so a refused address
  left a member with no address, in a group, in the directory, unable to sign in. Fixed by making
  account creation atomic, which closes it for every path in, not only invitations; by catching
  the refusal in the invitation and guardian views and putting it on the form with a route
  forward; and by refusing at the Invite page to issue an invitation to an address that already
  has an account, so nobody is sent a link certain to fail. The three orphan rows on the live
  server were removed, each with an audit row saying what it was.
- **Sections/Files Affected**: apps/accounts/models.py (create_user), apps/accounts/views.py
  (InviteForm.clean, accept_invitation, _accept_as_guardian),
  apps/accounts/tests/test_address_clash.py (new, five tests), docs/TEST_PLAN.md (T3 step 8).
- **Nature of Contribution**: Diagnosis from the production traceback, code, and tests by the
  assistant; the orphan removal was checked against each row before it ran.
- **Human Review Status**: Pending the advisor's retest of T3. 253 tests pass, the accessibility
  sweep passes, and the four guards pass. The new tests were checked against the unfixed code:
  three of the five fail without it.
- **Git Hash**: 86bc92a

## [2026-09-19 15:29 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The sign-in confirmation removed. The advisor, on "Done: Successfully
  signed in as Kay Craigie (N3KN).": "We don't need a notification saying you successfully signed
  in." The page it sits above is headed "Hello, Kay" and names the account in the sidebar, so the
  message repeated what the reader could see. Suppressed by overriding allauth's logged_in
  template with an empty one, which allauth reads as "say nothing". Signing out keeps its
  message, because the page it lands on is also the page an expired session lands on and the two
  are worth telling apart. The principle is now in docs/INTERFACE.md, since this is the second
  time a message has been noise: confirm an action when its result is not visible, stay quiet
  when it is.
- **Sections/Files Affected**: templates/account/messages/logged_in.txt (new, deliberately
  empty), apps/accounts/tests/test_signin_messages.py (new), docs/INTERFACE.md.
- **Nature of Contribution**: Edit and tests by the assistant, at the advisor's instruction.
- **Human Review Status**: Pending the advisor's look. 255 tests pass, the sweep passes, the four
  guards pass.
- **Git Hash**: 1f9a447

## [2026-09-19 15:40 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: A deleted account was still listed among the members. The advisor deleted a
  test account and found "a remnant Deleted member" in the directory, with no address and no
  access. The row itself is right: FR-118 keeps it so a past roster still adds up. What was wrong
  is that the directory filtered out archived accounts and not deleted ones, and the same slip
  sat in the responsible-adult picker, which listed every adult row rather than the accounts that
  can be used. Both now exclude them; archiving and deleting both clear is_active, so
  with_access() was already right everywhere else it was used.
- **Sections/Files Affected**: apps/accounts/views_members.py, apps/events/views_adults.py,
  apps/accounts/tests/test_deleted_not_listed.py (new, four tests).
- **Nature of Contribution**: Diagnosis, code, and tests by the assistant.
- **Human Review Status**: Pending the advisor's look. 259 tests pass, the sweep passes, the four
  guards pass. The new test was checked against the unfixed code and fails without it.
- **Git Hash**: 423d1c3

## [2026-09-19 15:48 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: What a deleted account's retained row may hold. Reviewing the row left by
  FR-118, two fields were doing no work: push_enabled, a notification switch on an account that
  cannot sign in and whose subscriptions the deletion already removes, and last_login. The
  advisor kept the second: "last_login may still be good for audit or investigation purposes."
  So deletion now clears push_enabled, and a comment records why last_login stays, so that a
  later tidying pass does not remove the one fact kept on purpose. The single existing row on
  the live server was corrected the same way, with an audit entry.
- **Sections/Files Affected**: apps/accounts/services.py (delete_account),
  apps/accounts/tests/test_deleted_not_listed.py.
- **Nature of Contribution**: Code and test by the assistant, at the advisor's decision.
- **Human Review Status**: Reviewed by the advisor, who made the call on each field. 260 tests
  pass and the guards pass.
- **Git Hash**: cb553a8

## [2026-09-19 16:03 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The members directory rebuilt to the advisor's specification: first, last
  and preferred name in their own columns, every column sortable and defaulting to last name,
  phone in its own column beside email, filters on category, position and access, the access
  column for officers and above only, "joined via" dropped, and the same table for every access
  level rather than a table for officers and a list of cards for members. The redaction is
  unchanged: a member still sees a first name and a last initial and no addresses, and the
  columns they may not see are absent rather than empty, so nothing on the page hints at what is
  being withheld. Sorting reads the value shown rather than the key stored behind it, which is
  why it happens in Python: three of the columns show a label the database does not hold. Every
  sort ends in the same tiebreaker, so reversing a column reverses the page exactly.
- **Sections/Files Affected**: apps/accounts/views_members.py (DIRECTORY_COLUMNS, _sort_keys,
  members), templates/accounts/members.html, static/css/app.css,
  apps/accounts/tests/test_directory.py (new, nine tests), apps/accounts/tests/test_members.py.
- **Nature of Contribution**: Design and code by the assistant, to the advisor's specification.
- **Human Review Status**: Pending the advisor's look. 269 tests pass, the accessibility sweep
  passes for all eight roles at both widths, and the four guards pass.
- **Git Hash**: dde98a8

## [2026-09-19 16:38 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: Four more changes to the members directory, at the advisor's direction. The
  name column is back for officers, showing the same redacted name a member sees rather than the
  full one: "so the officers can quickly see what is on public view", without signing in as
  somebody else. The license class is its own column, on the page for everyone, and it sorts up
  the ladder rather than down the alphabet, because sorted as words Advanced would file above
  Technician. It can be filtered, including for members holding no license at all. And phone
  numbers are written the way their own country writes them, through Google's libphonenumber
  (the `phonenumbers` package) rather than a regular expression of our own: the club is at a US
  university but its community members are not all in it, and a home-made formatter would put
  brackets round a London number. What a member typed is stored untouched; a number the library
  cannot make sense of is shown exactly as typed, because somebody has to dial it. The region a
  bare number is read in is a club setting, so another club is not assumed to be in the US.
- **Sections/Files Affected**: requirements.txt (phonenumbers), apps/ops/templatetags/labels.py
  (phone), apps/accounts/models.py (license_class), apps/accounts/views_members.py,
  apps/ops/views_settings.py, config/club.example.yaml, templates/accounts/members.html and five
  other templates showing a number, apps/accounts/tests/test_directory.py.
- **Nature of Contribution**: Design and code by the assistant, to the advisor's specification.
- **Human Review Status**: Pending the advisor's look. 278 tests pass, the accessibility sweep
  passes, and the four guards pass.
- **Git Hash**: 68e6c7c

## [2026-09-19 16:52 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: Three layout corrections to the members directory, from the advisor
  reading it on a wide screen. The page was capped at 72rem, which is a measure for reading
  prose, so a table eleven columns wide scrolled sideways inside a half-empty window; a page
  whose point is a wide table now takes the window it is given, through a block in the base
  template rather than a rule aimed at one page. Phone numbers no longer wrap, because a number
  broken across two lines reads as two numbers and it is the column somebody copies by eye to
  dial; the same holds for a callsign. And the license class shows its letter rather than its
  word, which is what the club already reads on every roster and saves the column most of its
  width. The filter keeps the full words, where there is room for them.
- **Sections/Files Affected**: templates/base.html (a main_class block), static/css/app.css,
  templates/accounts/members.html, apps/accounts/tests/test_directory.py.
- **Nature of Contribution**: Code and tests by the assistant, at the advisor's direction.
- **Human Review Status**: Pending the advisor's look. 279 tests pass, the accessibility sweep
  passes at both widths, and the four guards pass.
- **Git Hash**: c7b019a

## [2026-09-19 17:07 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: Two things the advisor asked for while testing the members directory. A
  club callsign was reading **U** in the Class column, which is not true: the FCC issues no
  operator class to a club, because a club is not a person, so a club's record carries a
  callsign and a status and an empty class field. That empty field is also what "never checked"
  looks like, so the letter is now C only where the FCC has a matched record and no class, and
  U everywhere else. C sorts below the ladder and above the unlicensed, has its own entry in
  the class filter, and is counted on the rosters a Provisional member sees. RACES and
  military-recreation licenses carry no operator class either and will read C as well; all
  three are a station rather than a person, which is what the letter says.

  Second, a profile page now **reads**. Clicking a name opens the record with no control on it
  that changes anything, and an **Edit profile** button appears for a reader entitled to change
  something; every form that was on that page moved to an edit page of its own. The same split
  applies to a member's own profile, and a member under 18 has no edit page, because their
  guardian edits the account while acting for them. The advisor's reason, 2026-09-19: it "will
  allow for potential public views of profiles, as well as make it more difficult to
  accidentally change information". The name and callsign in the corner of the sidebar now open
  the profile, with the acting level beside it as its own link.
- **Sections/Files Affected**: apps/accounts/models.py (license_letter), apps/accounts/account.py
  (profile_rows, may_manage), apps/accounts/views.py (profile, profile_edit),
  apps/accounts/views_members.py (member_detail read-only, member_edit), apps/accounts/urls.py,
  config/urls.py, apps/events/services/roster.py, templates/accounts/{member_detail,member_edit,
  profile,profile_edit}.html, templates/base.html, static/css/app.css, docs/INTERFACE.md,
  docs/REQUIREMENTS.md (FR-6, FR-67), tools/a11y/test_axe.py, and the tests across
  apps/accounts and apps/credentials.
- **Nature of Contribution**: Code, tests, and documentation by the assistant, at the advisor's
  direction.
- **Human Review Status**: Pending the advisor's look. 289 tests pass, the accessibility sweep
  passes for all eight roles at both widths, and the four guards pass.
- **Git Hash**: 6ac4f41

## [2026-09-19 17:22 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: Give a RACES station R and a military recreation station M, keeping C for
  a club, at the advisor's instruction. The FCC issues an operator class to a person only, so
  all three hold a callsign with the class field empty and nothing else in the record tells them
  apart; the applicant type (EN24 in the FCC's entity file) does, and it was not being imported.
  The import now carries it into the local table and into each member's license record, the
  letter follows from it, and a matched record whose applicant type is still blank reads C,
  which is what nearly every one of them is and what every row holds until the next import.
  The three sort below the license ladder in that order and each has its own entry in the
  directory's class filter; the rosters a Provisional member sees count them separately. Where
  a page has room for words rather than a letter it now says "club station", "RACES station",
  or "military recreation station" in place of the empty class.
- **Sections/Files Affected**: apps/credentials/{models,uls,services}.py and migration 0004,
  apps/accounts/models.py (license_letter), apps/accounts/views_members.py (rank and filters),
  apps/events/services/roster.py, templates/accounts/{member_detail,member_edit,profile}.html,
  docs/REQUIREMENTS.md (FR-14, FR-67), and the tests in apps/accounts and apps/credentials.
- **Nature of Contribution**: Code, tests, and documentation by the assistant, at the advisor's
  direction. The applicant type codes were read from the FCC's own ULS code definitions.
- **Human Review Status**: Pending the advisor's look. 292 tests pass, the accessibility sweep
  passes for all eight roles at both widths, and the four guards pass.
- **Git Hash**: ca060f4

## [2026-09-19 17:45 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: Finish the read-only profile. The notification switches, the browser-
  notification controls, and the close-my-account form were still on the profile page, which the
  advisor caught on the live site: "I'm seeing editable options even on the read-only profile.
  Those should only show up when you press Edit profile." All three moved to the edit page, and
  the button says what it opens. The profile now shows what reaches you as plain text, read from
  the same place the switches are built from, so the two cannot drift. The password and
  two-step-verification links stay on the profile: they lead somewhere rather than change
  anything, and a member under 18, who has no edit page, reaches their password through them.
- **Sections/Files Affected**: apps/accounts/views.py (a shared `_preferences`, and the
  preference forms now return to the edit page), apps/accounts/views_push.py,
  templates/accounts/profile.html, templates/accounts/profile_edit.html, and the tests in
  apps/accounts and apps/comms.
- **Nature of Contribution**: Code and tests by the assistant, at the advisor's direction.
- **Human Review Status**: Pending the advisor's look. 292 tests pass, the accessibility sweep
  passes for all eight roles at both widths, and the four guards pass.
- **Git Hash**: 10c2edd

## [2026-09-19 18:13 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: One profile page instead of two, at the advisor's instruction: "These
  should be the same thing. i.e. [/me/] should redirect to [/members/1/] ... That way there is a
  more unified codebase and interface." `/me/` and `/me/edit/` are now redirects to your own
  member page and its edit page, which keeps every existing link, menu entry, and bookmark
  working. A member may always read and edit their own record whatever else they may see, and
  the sections that are yours alone (the FCC name question, the members you act for, what
  reaches you, your password, closing your account) appear on that page only when it is your
  own. Two templates were deleted rather than kept in step by hand. Saving the account form now
  returns to the page that reads, which is what the interface rules already said.
- **Sections/Files Affected**: apps/accounts/views.py (profile and profile_edit are redirects),
  apps/accounts/views_members.py (self-access, preferences, the minor guard),
  templates/accounts/member_detail.html and member_edit.html, templates/base.html (which menu
  entry is current), templates/accounts/profile.html and profile_edit.html deleted, and the
  tests across apps/accounts, apps/comms, apps/credentials, apps/ops and tools/a11y.
- **Nature of Contribution**: Code, tests, and documentation by the assistant, at the advisor's
  direction.
- **Human Review Status**: Pending the advisor's look. 293 tests pass, the accessibility sweep
  passes for all eight roles at both widths, and the four guards pass.
- **Git Hash**: 12f894f

## [2026-09-19 18:36 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The requirements side of the day's reconciliation. FR-6 now describes a
  page that reads with the editing behind a button, and a member's own profile being that same
  page; FR-13 describes the rebuilt directory; FR-14 adds the FCC applicant type; FR-67 gives a
  club, a RACES station and a military recreation station their letters; FR-71 says where the
  notification switches live; FR-118 records why a deleted account keeps an emptied row. The
  advisor's words are quoted with their date in each case.
- **Sections/Files Affected**: docs/REQUIREMENTS.md (FR-6, FR-13, FR-14, FR-67, FR-71, FR-118).
- **Nature of Contribution**: Documentation by the assistant, at the advisor's direction.
- **Human Review Status**: Pending the advisor's look.
- **Git Hash**: e6f8886

## [2026-09-19 18:53 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: Three faults the advisor found while testing a member's edit page. The
  page never said why the name fields are absent: the partial looked for a `subject` variable
  that neither including page passed, so the one sentence explaining that the name is the FCC's
  has never reached anybody; it now reads the form's own instance and names the callsign, the
  name on file, and what to set instead. The card over a member's own fields was headed "Club
  position", which is what an officer may set on somebody else; on your own account it is
  "Details". And the import dropped the middle initial (EN10 in the FCC's entity record),
  although FR-4 asks for the licensee's first, middle, and last name, so KC2NMC's MARY L WEST
  reached the account as "Mary West"; it is carried through the staging table, the local table,
  the callsign lookup, the member's confirmation, and the nightly refresh.
- **Sections/Files Affected**: templates/accounts/_account_form.html,
  apps/accounts/views_members.py, apps/accounts/services.py, apps/credentials/{models,uls,
  services}.py and migration 0005, and the tests in apps/accounts and apps/credentials.
- **Nature of Contribution**: Code and tests by the assistant, at the advisor's direction.
- **Human Review Status**: Pending the advisor's look. 295 tests pass, the accessibility sweep
  and the four guards pass.
- **Git Hash**: 7e779cb

## [2026-09-19 19:22 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: Four changes the advisor asked for while testing. The name is printed in
  the three fields it is stored in, read-only where a callsign makes it the FCC's, with the
  explanation and the sysadmin-override note beside it rather than at the foot of the form; the
  License card names the licensee as the FCC holds it; both pages head themselves with the name
  the person is called by, the preferred name where there is one; and the edit page has one
  Details card holding what cannot be changed as text and what can as fields, instead of two
  cards with the same heading. Then two rules narrowed: forcing a callsign lookup is a
  sysadmin's, because the nightly import refreshes every licensed member anyway and the page now
  says so; and only a sysadmin has acting levels at all, the page answering 404 to everybody
  else, because an officer rehearsing as a member is a way to lose an afternoon.
- **Sections/Files Affected**: apps/accounts/{account,acting,views_acting,views_members}.py,
  apps/credentials/models.py, templates/accounts/{_account_form,member_detail,member_edit}.html,
  docs/REQUIREMENTS.md (FR-8, FR-14), docs/TECHNICAL_REQUIREMENTS.md (TR-43), tools/a11y, and
  the tests across apps/accounts.
- **Nature of Contribution**: Code, tests, and documentation by the assistant, at the advisor's
  direction.
- **Human Review Status**: Pending the advisor's look. 298 tests pass, the accessibility sweep
  passes for all eight roles at both widths, and the four guards pass.
- **Git Hash**: 3bb9b67

## [2026-09-19 19:51 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: Who may appoint whom, to the advisor's rule of 2026-09-19: "Faculty
  advisors should be able to appoint officers, members, and below. Officers should be able to
  appoint members, and below." Written against capabilities rather than a ladder, so a club that
  invents a group gets the same rule: a group is yours to grant when everything it grants is
  something you already hold and it does not hold everything you do, and an account is yours to
  change when what it holds is a proper subset of what you hold. The second half is what stops
  an officer editing the advisor's account and dropping them to Member. The bounded capability
  reaches the existing groups through a data migration, because the configuration import leaves
  an existing group alone by design. An account with no access now says why: closed at its own
  request with the date, or removed by a named person with their reason, so whoever restores it
  knows which of the two they are undoing; restoring clears a closure request. The last account
  that can run the site is protected by the sysadmin flag rather than by the capability, which
  officers now hold.
- **Sections/Files Affected**: apps/ops/groups.py (assignable_groups, may_set_access),
  apps/accounts/{account,services,views_members}.py, migration 0014,
  templates/accounts/{member_detail,member_edit}.html, config/club.example.yaml,
  docs/REQUIREMENTS.md (FR-91), and the tests across apps/accounts.
- **Nature of Contribution**: Code, tests, and documentation by the assistant, at the advisor's
  direction.
- **Human Review Status**: Pending the advisor's look. 306 tests pass, the accessibility sweep
  and the four guards pass.
- **Git Hash**: 3ceea88

## [2026-09-19 20:25 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: Where an account stands with the club, as the advisor settled it on
  2026-09-19. Four statuses on one axis, Provisional, Active, Closed and Suspended, all of them
  on the members list, because an account somebody could still use should never be off it.
  Archiving is a flag beside the status rather than a value of it: the record keeps the status
  it went in with, and taking it out of the archive and letting the person back in are two acts.
  Closed and Suspended part company: a member who asked to leave is readmitted by an officer, a
  member somebody suspended by a faculty advisor, through a new capability. Suspension is a fact
  on the account now, with who did it and why, so the person deciding can read it. The archive
  page is folded into the members list as a filter, its URL forwarding, its audit row kept. The
  list gained a Status column for officers and above, sortable down the list rather than down
  the alphabet, with archived shown to whoever may read the archive and deleted to a sysadmin.
  The sidebar tells everybody the level they hold; only a sysadmin's is a link.
- **Sections/Files Affected**: apps/accounts/{models,services,acting,views_members}.py and
  migrations 0015 and 0016, apps/ops/{capabilities,groups}.py and migration 0005,
  templates/accounts/{members,member_detail,member_edit}.html, templates/base.html,
  templates/accounts/archive.html deleted, config/club.example.yaml, seed_demo, tools/a11y, and
  the tests across apps/accounts and apps/ops.
- **Nature of Contribution**: Code and tests by the assistant, at the advisor's direction.
- **Human Review Status**: Pending the advisor's look. 307 tests pass, the accessibility sweep
  and the four guards pass.
- **Git Hash**: 70a2cd5

## [2026-09-19 20:28 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The requirements and the technical requirements catch up with the status
  work: FR-13a describes the four statuses and the archive flag beside them, FR-11 says an
  officer may readmit somebody who asked to leave, FR-91 says an officer suspends and a faculty
  advisor lifts, FR-125 says an account is closed or suspended before it is archived and that
  taking a record out of the archive leaves its status alone, and TR-43 records that the sidebar
  names everybody's level while only a sysadmin's is a link.
- **Sections/Files Affected**: docs/REQUIREMENTS.md (FR-11, FR-13a, FR-91, FR-125),
  docs/TECHNICAL_REQUIREMENTS.md (TR-43).
- **Nature of Contribution**: Documentation by the assistant, at the advisor's direction.
- **Human Review Status**: Pending the advisor's look.
- **Git Hash**: f923885

## [2026-09-19 20:42 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: Filters that take more than one answer, and the archive as a flag of its
  own. Each drop-down is now a disclosure holding a checkbox per value: no script, no
  ctrl-clicking, it opens from the keyboard, the summary says what is ticked, and it submits the
  same name twice, so every link anybody already has still means what it meant. Officers and
  above start with every status ticked but Deleted, which is a sysadmin's and stays unticked so
  that ordinary work is not cluttered with it. The archive stopped being a status: it is a
  column and a filter beside the status, ticked to "not archived" to begin with, and shown only
  to a reader who may read an archived record at all. The guard that forbids a capability
  deriving from a club position learned that narrowing a list by position is not that.
- **Sections/Files Affected**: apps/accounts/views_members.py, apps/accounts/models.py
  (status_label), templates/accounts/_filter.html (new) and members.html, static/css/app.css,
  templates/base.html, templates/accounts/member_edit.html, tools/a11y, and the tests across
  apps/accounts.
- **Nature of Contribution**: Code and tests by the assistant, at the advisor's direction.
- **Human Review Status**: Pending the advisor's look. 314 tests pass, the accessibility sweep
  and the four guards pass.
- **Git Hash**: 0c55a5f

## [2026-09-19 20:54 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: Two narrowings from the advisor's testing. Access is one choice from a
  drop-down rather than a set of tick boxes, so an account holds one level or none, with "No
  access" among the answers; the field still offers only what this person may grant. And setting
  a club position became the faculty advisor's: an officer says who is a member, while who holds
  which office is the advisor's to record. The card over somebody else's fields is called
  Manage, since "Club position" no longer describes what is in it.
- **Sections/Files Affected**: apps/accounts/account.py, apps/accounts/views_members.py,
  migration 0017, config/club.example.yaml, docs/REQUIREMENTS.md (§2.3, FR-91), and the tests
  across apps/accounts.
- **Nature of Contribution**: Code, tests, and documentation by the assistant, at the advisor's
  direction.
- **Human Review Status**: Pending the advisor's look. 316 tests pass, the accessibility sweep
  and the four guards pass.
- **Git Hash**: e5e8d84

## [2026-09-19 21:14 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: Four more narrowings and two pieces of polish from the advisor's testing.
  An officer may promote but never demote: the Access list only goes up for somebody who cannot
  lift a suspension, and "No access" is not among their answers, because shutting an account out
  is the suspension, where the act carries a reason and somebody answerable for lifting it.
  Taking an address away, its confirmation, or its club mail is nobody else's business: a new
  capability covers those three, an officer keeps adding an address and confirming one, and a
  member sets their own club mail. The dashboard stopped saying that mail is being sent, which
  is the ordinary state and whose outbox is in the menu, and the events link moved under
  Upcoming events where it belongs. The filter panels became an exclusive set, so opening one
  closes the last rather than overlapping it, and their checkboxes sit beside their words.
- **Sections/Files Affected**: apps/ops/{capabilities,groups}.py, apps/accounts/account.py,
  apps/accounts/views_addresses.py, migrations accounts/0018 and ops/0006,
  templates/accounts/{_addresses,_filter}.html, templates/ops/dashboard.html,
  static/css/app.css, config/club.example.yaml, and the tests across apps/accounts.
- **Nature of Contribution**: Code and tests by the assistant, at the advisor's direction.
- **Human Review Status**: Pending the advisor's look. 317 tests pass, the accessibility sweep
  and the four guards pass.
- **Git Hash**: e5135df

## [2026-09-19 21:32 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: Two things from the advisor's testing. A member who left and comes back
  gets their own record instead of a second account: an address that belongs to a closed or
  archived account is recognised when an officer sends an invitation and when the person joins
  through an entry link, and completing either brings the record back with its callsign,
  agreements and history. A suspended account is not a returning member, and the refusal says
  that a faculty advisor lifts a suspension. And a page the session may not open is now the
  club's own page rather than the server's bare Not Found: it says the level you are acting at
  and offers Home and the level page, which is what happens when somebody drops a level while
  standing on a sysadmin page. The menu entry reads Archived members.
- **Sections/Files Affected**: apps/accounts/{services,entry,views,views_entry}.py,
  templates/{404,403}.html (new), templates/base.html, and the tests in apps/accounts and
  apps/ops.
- **Nature of Contribution**: Code and tests by the assistant, at the advisor's direction.
- **Human Review Status**: Pending the advisor's look. 324 tests pass, the accessibility sweep
  and the four guards pass.
- **Git Hash**: 1db41d4

## [2026-09-19 21:56 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The greeting now names the member as the club does, callsign and all. The
  filter panels' checkboxes were being stretched across their rows by the rule that makes the
  search box grow, which left every label ragged down the right edge; the rule is scoped to the
  search input, and a browser test measures the rows rather than trusting the markup. The
  Archived column is gone, since the archive is a menu entry and a filter. A faculty advisor can
  now close an account outright, and archiving one that is still open closes it in the same act,
  so filing a member who has left takes one action and no suspension; the card holding those is
  called Leaving the club and appears only when there is something in it. Deletion was already a
  sysadmin's alone.
- **Sections/Files Affected**: templates/ops/dashboard.html, static/css/app.css,
  apps/accounts/{models,services,views_members}.py and migration 0019,
  templates/accounts/{members,member_edit}.html, tools/a11y/test_filter_layout.py (new), and
  the tests in apps/accounts.
- **Nature of Contribution**: Code and tests by the assistant, at the advisor's direction.
- **Human Review Status**: Pending the advisor's look. 325 tests pass, the accessibility sweep
  and the four guards pass.
- **Git Hash**: b58fd2a

## [2026-09-19 22:11 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: Four from the advisor's testing. A join notice names the person as the
  club does, callsign in the subject line. A button on the profile's edit page sends a test
  notification to every device that has allowed one, and says what happened, because browser
  notifications depend on a permission, a service worker and a push service that may be asleep,
  and the only honest way to know they work is to send one. Announcements reach active members
  only. And the fault behind that last one: an account closed and then given a level again read
  Closed while being perfectly usable, because the status flags and the group list could
  disagree; granting access now clears them.
- **Sections/Files Affected**: apps/comms/defaults.py, apps/comms/announce.py,
  apps/accounts/{services,views_push,urls}.py, templates/accounts/member_edit.html,
  templates/comms/announce.html, and the tests in apps/accounts and apps/comms.
- **Nature of Contribution**: Code and tests by the assistant, at the advisor's direction.
- **Human Review Status**: Pending the advisor's look. 328 tests pass, the accessibility sweep
  and the four guards pass.
- **Git Hash**: 72d50d6

## [2026-09-19 22:17 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The requirements catch up with a long testing round: FR-126 (an officer
  adds and confirms an address, and correcting one is a sysadmin's) and FR-13a (four statuses,
  the archive as a flag, filters that take a set) are new; FR-3 gains the member who comes back
  to their own record, FR-11 and FR-125 the closing and archiving rules, FR-75 the active-members
  audience, FR-112 the test notification, FR-14 the middle initial, FR-91 the promote-only rule.
  INTERFACE.md gains what a refusal looks like and what a filter is. Three amendments made
  earlier today had been lost by a script that raised on its last anchor and wrote nothing, so
  they were rewritten.
- **Sections/Files Affected**: docs/REQUIREMENTS.md (FR-3, FR-11, FR-13a, FR-14, FR-75, FR-91,
  FR-112, FR-125, FR-126), docs/INTERFACE.md.
- **Nature of Contribution**: Documentation by the assistant, at the advisor's direction.
- **Human Review Status**: Pending the advisor's look.
- **Git Hash**: 228518c

## [2026-09-19 22:29 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The product is **ARCOps** everywhere it is read, including its own
  repository: `w3usr/arcops` is renamed `w3usr/ARCOps` (GitHub redirects the old name, so every
  clone and link keeps working), and the links, the clone line, the tree diagrams and the
  product URL follow it. Three lowercase uses stay and now say why: two signing salts and a
  calendar UID, which are identifiers rather than the product's name, and changing them would
  invalidate every outstanding verification link and every calendar entry already subscribed.
- **Sections/Files Affected**: apps/ops/branding.py, README.md, CLAUDE.md, docs/NAME.md,
  docs/TECHNICAL_REQUIREMENTS.md, and comments in apps/accounts/{addresses,entry}.py and
  apps/events/views_member.py.
- **Nature of Contribution**: Edit by the assistant, at the advisor's direction.
- **Human Review Status**: Pending the advisor's look. 328 tests pass, the accessibility sweep
  and the four guards pass.
- **Git Hash**: 49d2fe6

## [2026-09-19 22:54 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The weekly FCC import was failing with "database is locked" thirty-three
  minutes in, and the full traceback named the cause: the winners are written while the staging
  table is still being read, and SQLite refuses a write on a connection whose own read cursor is
  open, this database opening its transactions in IMMEDIATE mode. No other process was involved,
  which is why the busy timeout never helped. The walk now reads a slice at a time by key, so no
  cursor is open when a batch is written; a test walks more rows than one slice and more than
  one write batch. And the roster is one page, as the advisor decided: the Archived column
  returns for whoever may read an archived record, an officer gets neither it nor the filter,
  the second menu entry is gone, and the filter reads "Archived".
- **Sections/Files Affected**: apps/credentials/uls.py, apps/accounts/views_members.py,
  templates/accounts/members.html, templates/base.html, and the tests in apps/accounts and
  apps/credentials.
- **Nature of Contribution**: Code and tests by the assistant, at the advisor's direction.
- **Human Review Status**: Pending the advisor's look. 329 tests pass, the accessibility sweep
  and the four guards pass.
- **Git Hash**: 73133fa

## [2026-09-19 23:13 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The documents follow the last three changes: FR-13a and FR-125 describe
  one roster with the Archived column for whoever may read an archived record and no second menu
  entry; TR-13 records that the staging table is walked a slice at a time and why, which is the
  fault that had been failing the weekly import; and docs/NAME.md records the repository's
  rename to ARCOps together with the three identifiers that keep the lower-case spelling.
- **Sections/Files Affected**: docs/REQUIREMENTS.md (FR-13a), docs/TECHNICAL_REQUIREMENTS.md
  (TR-13), docs/NAME.md.
- **Nature of Contribution**: Documentation by the assistant, at the advisor's direction.
- **Human Review Status**: Pending the advisor's look.
- **Git Hash**: f8a9c13

## [2026-09-19 23:22 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The calendar feed's address changed on every page load, which the advisor
  noticed on his phone. It was a signed string, and Django's signatures carry a timestamp, so
  every view produced a different address and left another live credential behind; a member
  could not tell a new address from a leaked one, and there was nothing to revoke. The address
  is now a key on the account, generated once, the same every time it is read, and the
  signed addresses handed out before today keep working so nobody's subscription stops.
- **Sections/Files Affected**: apps/accounts/models.py and migration 0020,
  apps/events/views_member.py, apps/events/tests/test_roster.py.
- **Nature of Contribution**: Code and tests by the assistant, at the advisor's direction.
- **Human Review Status**: Pending the advisor's look. 330 tests pass, the accessibility sweep
  and the four guards pass.
- **Git Hash**: da4a8e3

## [2026-09-19 23:30 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The other half of a calendar address that is a key rather than a
  signature: a member can replace one that has been shared by accident, behind a disclosure that
  says what it costs, and the old address stops working at once. Audited.
- **Sections/Files Affected**: apps/events/{views_member,urls}.py,
  templates/events/my_schedule.html, apps/events/tests/test_roster.py.
- **Nature of Contribution**: Code and tests by the assistant, at the advisor's direction.
- **Human Review Status**: Pending the advisor's look. 331 tests pass, the accessibility sweep
  and the four guards pass.
- **Git Hash**: d84cefd

## [2026-09-19 23:36 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The manifest declares each icon at its real pixel size, read from the
  PNG's own header rather than trusted from a file name, and says it once where the shipped
  configuration points twice at the same file. A browser decides whether a site can be installed,
  and which icon to put on a home screen, from those declarations, and the club's 512px seal was
  being passed over because it was declared "any", which means scalable and is not true of a PNG.
  Also in this entry: the weekly FCC import completed for the first time since the applicant type
  was added, 1,602,418 callsigns written, with the self-lock fixed.
- **Sections/Files Affected**: apps/ops/views.py, apps/ops/tests/test_health_and_import.py.
- **Nature of Contribution**: Code and tests by the assistant, at the advisor's direction.
- **Human Review Status**: Pending the advisor's look. 332 tests pass, the accessibility sweep
  and the four guards pass.
- **Git Hash**: e179ba6

## [2026-09-19 23:45 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The footer's last line was under the phone's navigation bar in the
  installed app and fine in the browser. An installed app has no browser chrome, so the system's
  own bars sit over the page, and a page shorter than the screen puts its footer exactly where
  the navigation bar is. The page now says it is drawn edge to edge and pays for every edge that
  meets a system bar: the footer, the top bar, and the drawer's foot. In a browser those insets
  are zero and nothing moves.
- **Sections/Files Affected**: templates/base.html (viewport-fit), static/css/app.css.
- **Nature of Contribution**: Code by the assistant, at the advisor's direction.
- **Human Review Status**: Pending the advisor's look on a phone. 332 tests pass, the
  accessibility sweep at both widths and the four guards pass.
- **Git Hash**: 26bc37e

## [2026-09-19 23:50 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The documents follow the evening's last batch: FR-59 records that the
  calendar address is a key on the account, shown unchanged and replaceable, with the older
  signed addresses still accepted; FR-96 records the manifest's real icon sizes and the edge-to-
  edge layout that pays for the system's bars; INTERFACE.md says the same for any page.
- **Sections/Files Affected**: docs/REQUIREMENTS.md (FR-59, FR-96), docs/INTERFACE.md.
- **Nature of Contribution**: Documentation by the assistant, at the advisor's direction.
- **Human Review Status**: Pending the advisor's look.
- **Git Hash**: 9353502

## [2026-09-19 23:55 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The footer was still cut off in the installed app after the safe-area
  padding, because the phone reports no inset: its navigation bar is beside the window rather
  than over it, so `env(safe-area-inset-bottom)` is zero and the padding added nothing. What was
  wrong is the unit: `100dvh` in an installed app on Android can be the whole screen, including
  the strip the navigation bar occupies, so the page was pinned to a height that is not visible.
  The layout uses `100svh`, the small viewport, which can only ever be smaller than what is
  shown. The safe-area padding stays, because it is what an iPhone's home indicator needs, and
  the service worker's cache name is bumped so an installed copy takes the new stylesheet.
- **Sections/Files Affected**: static/css/app.css, static/sw.js.
- **Nature of Contribution**: Code by the assistant, at the advisor's direction.
- **Human Review Status**: Pending the advisor's look on the phone. 332 tests pass, the
  accessibility sweep and the four guards pass.
- **Git Hash**: 73bba40

## [2026-09-20 00:00 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The authoring club's name in the footer's credit line is a link to its own
  page. It is the software's attribution rather than the installation's, so the address lives
  beside the product's other constants and points at the club that wrote the software wherever
  a copy is run.
- **Sections/Files Affected**: apps/ops/branding.py, templates/base.html,
  apps/ops/tests/test_interface.py.
- **Nature of Contribution**: Code and a test by the assistant, at the advisor's direction.
- **Human Review Status**: Pending the advisor's look. 333 tests pass, the accessibility sweep
  and the four guards pass.
- **Git Hash**: 43911b3

## [2026-09-20 00:12 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: Two faults the advisor met in acceptance testing. First, confirming a
  password before adding two-factor or a passkey refused the correct password: the sign-in
  library rebuilds the credentials from its own username field and the primary row of its
  address table, and this installation has neither, so it had nothing to look the account up
  by. The adapter now hands it the account's own key. Second, the installed app's home-screen
  icon sat small on a white tile, because the manifest declared no icon a phone may crop to its
  own shape; it now offers one, and the club's configuration supplies it.
- **Sections/Files Affected**: apps/accounts/adapter.py, apps/accounts/tests/test_reauthenticate.py,
  apps/ops/views.py, apps/ops/config.py, apps/ops/views_settings.py, config/club.example.yaml,
  config/assets/club-logo-maskable.svg, apps/ops/tests/test_health_and_import.py.
- **Nature of Contribution**: Diagnosis, code, a placeholder icon, and tests by the assistant,
  from the advisor's two reports.
- **Human Review Status**: Pending the advisor's look on his own phone. 338 tests pass, with
  the accessibility sweep and the four guards.
- **Git Hash**: 3784623

## [2026-09-20 00:34 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: `/reconcile` after the evening's fixes, and three more faults the advisor
  found while it ran. The documents follow the re-authentication fix, the viewport unit, the
  maskable icon and the footer credit. Then: the sign-in library's own pages now use the site's
  buttons, because two of its controls in a row read as one underlined phrase; the class filter
  drops the three station types, since a member account belongs to a person; and the status
  panel starts with nothing ticked, like every other panel.
- **Sections/Files Affected**: docs/REQUIREMENTS.md (FR-13, FR-96), docs/TECHNICAL_REQUIREMENTS.md
  (TR-17), docs/INTERFACE.md, docs/NAME.md, templates/allauth/elements/button.html (new),
  static/css/app.css, apps/accounts/views_members.py, apps/accounts/tests/test_directory.py,
  apps/accounts/tests/test_reauthenticate.py.
- **Nature of Contribution**: Documentation, code and tests by the assistant, from the advisor's
  reports; decisions his.
- **Human Review Status**: Pending the advisor's look. 339 tests pass, with the accessibility
  sweep and the four guards.
- **Git Hash**: de77810

## [2026-09-20 00:41 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: Take this installation's server paths out of the public technical
  requirements, on the advisor's instruction. The environment file, the database directory, the
  backup directory and the club overlay were each named by their full path on the club's own
  server; each now describes what it is and leaves its location to whoever runs the
  installation.
- **Sections/Files Affected**: docs/TECHNICAL_REQUIREMENTS.md (the deployment diagram, TR-2,
  TR-19, the backup entry, TR-41).
- **Nature of Contribution**: Edit by the assistant.
- **Human Review Status**: Pending the advisor's look; the repository guards and 339 tests pass.
- **Git Hash**: 45763c8

## [2026-09-20 00:52 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The invite page told officers that a member under 18 with no address of
  their own "signs in with an address made from the guardian's". Nothing has done that since the
  account stopped being its own address; the advisor caught the sentence. The help text now says
  what happens: with an address of their own a minor signs in read-only, and with none they do
  not sign in and the guardian acts for them.
- **Sections/Files Affected**: apps/accounts/views.py (InviteForm help text),
  apps/accounts/tests/test_phase7.py.
- **Nature of Contribution**: Edit and a test by the assistant, from the advisor's reading.
- **Human Review Status**: Pending the advisor's look. 340 tests, the accessibility sweep and
  the four guards pass.
- **Git Hash**: ca4420a

## [2026-09-20 01:15 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: Give every message the call-to-action button the password reset already
  had. The mail layout now draws a paragraph holding nothing but one link as a filled block in
  the club's color, which reads the shape of the message rather than a marker the template
  editor's sanitiser would strip. The templates whose link sat mid-sentence were rewritten to
  put it on a line of its own; the two that offer a choice, and the two that list links inside
  list items, keep theirs as links.
- **Sections/Files Affected**: apps/comms/layout.py, apps/comms/defaults.py (ten templates),
  apps/comms/tests/test_messages.py, apps/accounts/tests/test_addresses.py,
  docs/REQUIREMENTS.md (FR-78).
- **Nature of Contribution**: Code, template wording and tests by the assistant, from the
  advisor's request.
- **Human Review Status**: Rendered and checked by eye against the advisor's own screenshots;
  340 tests, the accessibility sweep and the four guards pass.
- **Git Hash**: 450ae4f

## [2026-09-20 01:25 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: `/reconcile`. Two documents had over-generalised yesterday's filter rule:
  four of the five panels start empty, but the Archive panel opens with "Not archived" ticked
  and should, because the unnarrowed roster does leave the archive out. FR-13 and INTERFACE.md
  now name that exception and give the test behind it. FR-78 gained a line saying the mail's
  call-to-action block belongs to the mail, with a test that the copy read in the application
  keeps its link as a link.
- **Sections/Files Affected**: docs/REQUIREMENTS.md (FR-13, FR-78), docs/INTERFACE.md,
  apps/comms/tests/test_messages.py.
- **Nature of Contribution**: Reconciliation and writing by the assistant.
- **Human Review Status**: Pending the advisor's look. 341 tests, the accessibility sweep and
  the four guards pass.
- **Git Hash**: 329ed13

## [2026-09-20 01:33 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: Say in §2.3 that an account carries one club position, which is the fact
  behind the advisor holding two offices and the list being able to show only one. The
  installation's own list is configuration and lives in the private repository.
- **Sections/Files Affected**: docs/REQUIREMENTS.md (§2.3).
- **Nature of Contribution**: Edit by the assistant, from the advisor's report.
- **Human Review Status**: Pending the advisor's look; the guards and tests pass.
- **Git Hash**: 19d284b

## [2026-09-20 01:55 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: A member's club position becomes a set of positions. Neither side was
  meant to be exclusive: one person is both the faculty advisor and the club's license trustee,
  and a club with a board elects several members to the same seat. The field, the edit form, the
  directory column, its filter and its sort, the profile page, the roster, the CSV export and the
  audit of what an officer may set all follow, and the permission matrix in the requirements was
  corrected where it still showed officers setting a position.
- **Sections/Files Affected**: apps/accounts/models.py,
  apps/accounts/migrations/0021_positions_are_a_list.py, apps/ops/migrations/0007_…,
  apps/accounts/account.py, apps/accounts/views_members.py, apps/accounts/services.py,
  apps/accounts/admin.py, apps/ops/capabilities.py, apps/ops/templatetags/labels.py,
  apps/credentials/views_reports.py, templates/accounts/members.html,
  templates/accounts/roster.html, docs/REQUIREMENTS.md (§2.3, §2.5, the profile-field table),
  and the tests.
- **Nature of Contribution**: Design change, code, migration and tests by the assistant, from
  the advisor's instruction.
- **Human Review Status**: Pending the advisor's look. 345 tests, the accessibility sweep and
  the four guards pass.
- **Git Hash**: eff7079

## [2026-09-20 02:10 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: `/reconcile`. The pages say Coverage where they said "health", which the
  advisor found too medical; the word matches Covered, which is what a slot with enough people
  already reads. The sweep after the positions change also removed the singular position filter
  that had no callers, renamed the CSV column and the table heading to the plural, and told the
  Settings help that a member may hold several offices.
- **Sections/Files Affected**: templates/events/{detail,list,health_overview}.html,
  apps/ops/views_settings.py, apps/ops/templatetags/labels.py, apps/credentials/views_reports.py,
  apps/accounts/views_members.py, templates/accounts/{members,roster}.html,
  docs/REQUIREMENTS.md (FR-66, §3.7), apps/events/tests/test_roster.py.
- **Nature of Contribution**: Vocabulary change and tidying by the assistant, from the advisor's
  question.
- **Human Review Status**: Pending the advisor's look. 345 tests, the accessibility sweep and the
  four guards pass.
- **Git Hash**: 5d5c6ca

## [2026-09-20 02:35 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: What a faculty advisor may set on an account: the category, names and
  student fields; the club positions, including on their own account; and access up to their own
  level, which is a new capability ("appoint a peer") rather than a ladder written into the code.
  Sysadmin stays a sysadmin's to tick. The advisor chose where the ladder stops when asked.
- **Sections/Files Affected**: apps/ops/capabilities.py, apps/ops/groups.py,
  apps/accounts/account.py, config/club.example.yaml,
  apps/accounts/migrations/0022_advisors_set_category_and_appoint_peers.py,
  apps/ops/migrations/0008_advisors_appoint_peers.py, docs/REQUIREMENTS.md (§2.3, §2.5, FR-91),
  and the appointment, form and member tests.
- **Nature of Contribution**: Permission design, code, migration and tests by the assistant, from
  the advisor's instruction and his answer on where the ladder stops.
- **Human Review Status**: Pending the advisor's look. 347 tests, the accessibility sweep and the
  four guards pass.
- **Git Hash**: da7e8b9

## [2026-09-20 02:50 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The offices a member holds are listed one per line, in the table and on
  the profile page, the way the addresses beside them are. The filter hands the cell a list and
  the cell decides the layout.
- **Sections/Files Affected**: apps/ops/templatetags/labels.py, apps/accounts/account.py,
  templates/accounts/{members,roster,member_detail,_account_readonly}.html,
  apps/accounts/tests/test_directory.py.
- **Nature of Contribution**: Interface change by the assistant, from the advisor's request.
- **Human Review Status**: Pending the advisor's look. 347 tests, the accessibility sweep and the
  four guards pass.
- **Git Hash**: 7c7a4c9

## [2026-09-20 02:50 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: Three from the advisor's testing. Closing an account moves into the Danger
  zone beside suspending and deleting, and the card it used to live in is gone; archiving is
  offered only once an account is closed or suspended, since it is the second step; and raising
  the level a session acts at now goes through the sign-in library's Confirm Access, which takes
  a passkey as readily as a password, so the page carries no password field of its own.
- **Sections/Files Affected**: templates/accounts/member_edit.html,
  templates/accounts/acting_view.html, apps/accounts/views_members.py,
  apps/accounts/views_acting.py, docs/REQUIREMENTS.md (§2.1, FR-125),
  docs/TECHNICAL_REQUIREMENTS.md (TR-17), docs/INTERFACE.md, tools/a11y/test_axe.py, and the
  archive and acting-view tests.
- **Nature of Contribution**: Code, interface change and tests by the assistant, from three of
  the advisor's reports.
- **Human Review Status**: Pending the advisor's look. 349 tests, the accessibility sweep and the
  four guards pass.
- **Git Hash**: 3e64ff9

## [2026-09-20 03:05 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: Access is no longer something the drop-down can take away. "No access" is
  gone from the menu at every level, because closing and suspending both carry a reason and a
  name, and on an account that is already shut out the menu is not rendered at all: the way back
  is the control that says so.
- **Sections/Files Affected**: apps/accounts/account.py, docs/REQUIREMENTS.md (FR-91),
  apps/accounts/tests/test_appointments.py.
- **Nature of Contribution**: Code and tests by the assistant, from the advisor's two decisions.
- **Human Review Status**: Pending the advisor's look. 350 tests, the accessibility sweep and the
  four guards pass.
- **Git Hash**: dbe3779

## [2026-09-20 03:20 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: Three small corrections from the advisor's reading of the member page: the
  Under 18 box is gone, because the flag is set on the invitation and cleared by the conversion
  at 18 and that door only opens one way; the retention hold says what it does in fewer words;
  and a pending request to raise a level now expires, so confirming access for something else
  cannot raise one later.
- **Sections/Files Affected**: apps/accounts/account.py, apps/accounts/views_acting.py,
  docs/REQUIREMENTS.md (FR-109), docs/INTERFACE.md, and the form and acting-view tests.
- **Nature of Contribution**: Code, wording and tests by the assistant, from the advisor's
  requests.
- **Human Review Status**: Pending the advisor's look. 351 tests, the accessibility sweep and the
  four guards pass.
- **Git Hash**: 9a4df91

## [2026-09-20 03:55 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: Two-step verification becomes something a member asks for. The sign-in
  library treats any enrolled key as a second factor, so adding a passkey turned it on by
  accident; the login stage is replaced through the adapter so the second step happens when the
  member turned it on or the club requires it of their access group. With it: a switch on the
  member's own page, two settings (which groups, and how many days of grace), a gate that tells
  somebody required for a fortnight and then sends them to enroll, and a second-step page that
  leads with the method the account actually holds.
- **Sections/Files Affected**: apps/accounts/mfa.py (new), apps/accounts/views_mfa.py (new),
  templates/mfa/authenticate.html (new), apps/accounts/adapter.py, apps/accounts/models.py,
  apps/accounts/migrations/0023_two_step_verification_is_asked_for.py, apps/accounts/views.py,
  apps/accounts/urls.py, apps/accounts/views_members.py, apps/accounts/middleware.py,
  apps/ops/views_settings.py, config/club.example.yaml, config/urls.py,
  templates/accounts/{member_detail,member_edit}.html, docs/REQUIREMENTS.md (§2.6),
  docs/TECHNICAL_REQUIREMENTS.md (TR-16), apps/accounts/tests/test_two_factor.py (new).
- **Nature of Contribution**: Design, code, migration and tests by the assistant, from the
  advisor's report and his two decisions on where a passkey belongs and who can be required.
- **Human Review Status**: Pending the advisor's look. 361 tests, the accessibility sweep and the
  four guards pass.
- **Git Hash**: 6adca39

## [2026-09-20 04:05 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The club overlay is laid over the shipped defaults rather than replacing
  them. Found on deploying the two-step verification settings: the rows were never created,
  because an installation with its own club.yaml never sees a key the application has added.
- **Sections/Files Affected**: apps/ops/config.py, apps/ops/tests/test_health_and_import.py,
  docs/TECHNICAL_REQUIREMENTS.md (TR-41).
- **Nature of Contribution**: Defect found on the server and fixed by the assistant, with a test.
- **Human Review Status**: Pending the advisor's look. 362 tests, the accessibility sweep and the
  four guards pass.
- **Git Hash**: ba8ac19

## [2026-09-20 04:15 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: Every message now carries a Date header in the club's own time zone. The
  library's default writes `-0000`, which RFC 5322 defines as "no information about the local
  time zone", so a client may show the time in whatever zone it likes; the advisor saw the same
  message stamped four hours apart in two of his mailboxes.
- **Sections/Files Affected**: apps/comms/services.py, apps/comms/tests/test_messages.py,
  docs/REQUIREMENTS.md (FR-127, new).
- **Nature of Contribution**: Diagnosis against RFC 5322, code and a test by the assistant.
- **Human Review Status**: Pending the advisor's look. 364 tests, the accessibility sweep and the
  four guards pass.
- **Git Hash**: 6a2343a

## [2026-09-20 04:45 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: What the application grants an account is a **permission level** on every
  page that shows it, because "Access" already means the station and computer access a member
  signs for, and both words were on the members page at once. The code keeps `groups`.
- **Sections/Files Affected**: templates/accounts/{members,roster}.html, templates/ops/groups.html,
  templates/base.html, apps/accounts/{account,views_members,admin}.py, apps/ops/capabilities.py,
  apps/ops/views_settings.py, apps/ops/migrations/0009_permission_levels.py,
  docs/REQUIREMENTS.md (§2.1), docs/INTERFACE.md, and the member and form tests.
- **Nature of Contribution**: Vocabulary change by the assistant, from the advisor's question.
- **Human Review Status**: Pending the advisor's look. 364 tests, the accessibility sweep and the
  four guards pass.
- **Git Hash**: 503aa3e

## [2026-09-20 11:20 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: `/reconcile` after the rename: the requirements say permission level where
  a page does, the permission matrix row follows the capability's new label, TR-42 records that a
  level is a Django group, and the groups module says which word belongs where.
- **Sections/Files Affected**: docs/REQUIREMENTS.md (FR-13, §2.5), docs/TECHNICAL_REQUIREMENTS.md
  (TR-42), apps/ops/groups.py (docstring).
- **Nature of Contribution**: Reconciliation and writing by the assistant.
- **Human Review Status**: Pending the advisor's look. 364 tests, the accessibility sweep and the
  four guards pass.
- **Git Hash**: 010b70a

## [2026-09-20 11:30 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The members page's permission-level filter still summarised itself as
  "Any access": the panel's label and the word its summary uses are two separate strings, and
  yesterday's rename reached only the first.
- **Sections/Files Affected**: apps/accounts/views_members.py,
  apps/accounts/tests/test_directory.py.
- **Nature of Contribution**: Fix and test by the assistant, from the advisor spotting it.
- **Human Review Status**: Pending the advisor's look. 365 tests, the accessibility sweep and the
  four guards pass.
- **Git Hash**: 1fe70cf

## [2026-09-20 11:40 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The word for a WebAuthn credential is **passkey** on every page the club
  owns: the Confirm Access alternatives, the page that asks for one, our second-step page, and
  the profile's own sentences. The library's enrollment pages still say "security key" and are
  left for the advisor to decide about.
- **Sections/Files Affected**: apps/accounts/adapter.py (get_reauthentication_methods),
  templates/mfa/webauthn/reauthenticate.html (new override), templates/mfa/authenticate.html,
  templates/accounts/{member_detail,member_edit}.html, apps/accounts/{views,middleware,mfa}.py,
  apps/accounts/tests/test_two_factor.py.
- **Nature of Contribution**: Wording change by the assistant, from the advisor's request.
- **Human Review Status**: Pending the advisor's look. 365 tests, the accessibility sweep and the
  four guards pass.
- **Git Hash**: 0b41e60

## [2026-09-20 15:25 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The forked library template goes away. The club's word for a WebAuthn
  credential is passkey and every page written here says so; the sign-in library's own pages keep
  the library's words, because rewording them means forking markup or carrying a translation
  catalog, and both are a thing to maintain until the library catches up.
- **Sections/Files Affected**: templates/mfa/webauthn/reauthenticate.html (removed),
  apps/accounts/adapter.py, docs/INTERFACE.md.
- **Nature of Contribution**: Edit by the assistant, from the advisor's decision.
- **Human Review Status**: The advisor's call, recorded verbatim in INTERFACE.md.
- **Git Hash**: 8e4e104

## [2026-09-20 15:45 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: Two links under every message. One shared address leads any member to
  their own notification switches; bulk mail additionally carries a signed unsubscribe for that
  recipient and that category, the RFC 8058 headers, and the club's postal address. The weekly
  digest and the openings blast had no unsubscribe of any kind, and new-event notices borrowed
  the announcement switch.
- **Sections/Files Affected**: apps/comms/{categories,services,layout,announce,views_announce}.py,
  apps/events/services/lifecycle.py, apps/accounts/views.py, apps/ops/views_settings.py,
  config/club.example.yaml, templates/comms/unsubscribe.html, docs/REQUIREMENTS.md (FR-71, FR-81,
  FR-89), apps/comms/tests/{test_announce,test_messages}.py, apps/events/tests/test_phase2.py.
- **Nature of Contribution**: Design against the FTC's guide and RFC 8058, code and tests by the
  assistant, from the advisor's instruction and his collaborator's point.
- **Human Review Status**: Pending the advisor's look; the club's postal address is his to
  confirm before it goes out. 370 tests, the accessibility sweep and the four guards pass.
- **Git Hash**: 8c0ce87

## [2026-09-20 16:25 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The surname gets a column of its own at every level, in full for an
  officer and as the initial for a member, and the directory opens sorted on it. A member had
  nothing to sort a roster by but the first name.
- **Sections/Files Affected**: apps/accounts/views_members.py, templates/accounts/members.html,
  docs/REQUIREMENTS.md (FR-13), apps/accounts/tests/{test_directory,test_members}.py.
- **Nature of Contribution**: Code, tests and documentation by the assistant, from the advisor's
  observation while walking T7.
- **Human Review Status**: Pending the advisor's look; he is the assignee of the scenario.
  371 tests, the accessibility sweep and the four guards pass.
- **Git Hash**: f7587e9

## [2026-09-20 16:40 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The Name column drops the surname's initial, now that the surname has a
  column of its own; it holds the name the club calls the person and nothing else.
- **Sections/Files Affected**: templates/accounts/members.html, docs/REQUIREMENTS.md (FR-13),
  apps/accounts/tests/{test_directory,test_members}.py.
- **Nature of Contribution**: Edit by the assistant, from the advisor's observation.
- **Human Review Status**: Pending the advisor's look. 371 tests, the accessibility sweep and the
  four guards pass.
- **Git Hash**: 72780b1

## [2026-09-20 16:50 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: A sysadmin was missing from the member-level directory. The list asked
  which accounts hold "see the member directory" through a group, and a sysadmin holds every
  capability through the account flag instead, so the club's own sysadmins were absent from its
  roster.
- **Sections/Files Affected**: apps/accounts/views_members.py, docs/REQUIREMENTS.md (FR-13),
  apps/accounts/tests/test_directory.py.
- **Nature of Contribution**: Defect found by the advisor while walking T7, fixed with a test.
- **Human Review Status**: Pending the advisor's look. 372 tests, the accessibility sweep and the
  four guards pass.
- **Git Hash**: f191a89

## [2026-09-20 17:10 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: Confirm Access becomes one page: the library's password view with the
  passkey form and its challenge added, so the button is where the question is asked instead of
  behind a link to a second page of the same name. And a message catalogue gives the club's word
  for a WebAuthn credential to the library's own pages and mail, so the interface says passkey
  everywhere; it compiles with polib, because neither this machine nor the server has gettext.
- **Sections/Files Affected**: apps/accounts/views_mfa.py, templates/account/reauthenticate.html
  (new), config/urls.py, apps/accounts/adapter.py, locale/en/LC_MESSAGES/django.po (new),
  apps/ops/management/commands/compile_locale.py (new), config/settings/base.py, requirements.txt,
  tools/check.sh, .gitignore, docs/REQUIREMENTS.md (§2.1), docs/TECHNICAL_REQUIREMENTS.md (TR-17,
  TR-45 new), docs/INTERFACE.md, apps/accounts/tests/test_reauthenticate.py.
- **Nature of Contribution**: Design against the library's own extension points, code and tests
  by the assistant, from the advisor's two instructions.
- **Human Review Status**: Pending the advisor's look; the passkey prompt itself is his to try,
  since WebAuthn cannot be exercised from a test. 375 tests, the accessibility sweep and the four
  guards pass.
- **Git Hash**: b201e90

## [2026-09-20 17:47 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: A defect found while walking acceptance scenario T10: moving to a callsign
  the FCC has no record of left the previous callsign's class, licensee name and expiry on the
  license record, so the directory went on showing the old class letter.
- **Sections/Files Affected**: apps/credentials/services.py
  (`refresh_license_from_local_table`), apps/accounts/services.py (`apply_callsign`),
  apps/credentials/tests/test_uls.py (one new regression test, one existing test updated).
- **Nature of Contribution**: Diagnosis and fix by the assistant, from a club member's written
  report of what he saw.
- **Human Review Status**: Reviewed here; awaiting the reporter's re-test. Lint, the four
  guards, 376 tests and the accessibility sweep pass.
- **Git Hash**: b3969a2

## [2026-09-20 18:33 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The station computer password gains a way in. The page that sets it was a
  sysadmin's alone and reachable only by typing the address; the faculty advisor now holds the
  capability and Advisor tools carries the link.
- **Sections/Files Affected**: templates/base.html, apps/ops/templatetags/nav.py (a key icon),
  config/club.example.yaml, apps/accounts/migrations/0024_advisors_rotate_the_computer_password.py
  (new), apps/accounts/tests/test_permission_matrix.py, apps/credentials/tests/test_phase4.py.
- **Nature of Contribution**: Code generation and tests by the assistant, from the advisor's
  instruction.
- **Human Review Status**: Pending the advisor's look. Lint, the four guards, 378 tests and the
  accessibility sweep pass.
- **Git Hash**: f2f48fa

## [2026-09-20 18:52 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The approvals page as the advisor asked for it: a badge on the sidebar
  entry with the number waiting, Approve and Decline on one row, a link to the signed PDF, and a
  way back from a decline made by mistake.
- **Sections/Files Affected**: apps/credentials/context_processors.py (new),
  config/settings/base.py, templates/base.html, templates/credentials/approvals.html,
  apps/credentials/views.py, static/css/app.css, apps/credentials/tests/test_phase4.py.
- **Nature of Contribution**: Code generation and tests by the assistant, from four instructions.
- **Human Review Status**: Pending the advisor's look. Lint, the four guards, 380 tests and the
  accessibility sweep pass.
- **Git Hash**: a70b6aa

## [2026-09-20 19:08 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: Three faults found by acceptance testing: a password was silently trimmed
  before it was validated, so twelve characters were refused as eleven; the page that shows the
  station computer password had no way in but the rotation notice; and an invitation's link was
  shown once and nowhere else.
- **Sections/Files Affected**: apps/accounts/forms.py (`password_field`), apps/accounts/views.py,
  apps/accounts/views_entry.py, apps/credentials/context_processors.py, config/settings/base.py,
  templates/base.html, templates/credentials/agreements.html, templates/credentials/password.html,
  templates/accounts/invitations.html, static/css/app.css, and tests in
  apps/accounts/tests/test_flows.py and apps/credentials/tests/test_phase4.py.
- **Nature of Contribution**: Diagnosis, code generation and tests by the assistant, from three
  club members' written reports and the advisor's instructions.
- **Human Review Status**: Pending the testers' re-walk. Lint, the four guards, 383 tests and the
  accessibility sweep pass.
- **Git Hash**: 1b551a1

## [2026-09-20 19:39 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: One Confirm Access for every guarded act: the authenticator code taken off
  it, the page laid out like the sign-in screen, the station password moved behind it, and a
  confirmation spent by the act it was given for so a raise to Sysadmin and a view of the shared
  password each ask again. Separately, the invitation link copies from a glyph and its page takes
  the window.
- **Sections/Files Affected**: apps/accounts/reauth.py (new), apps/accounts/adapter.py,
  apps/accounts/views_acting.py, apps/credentials/views.py, templates/account/reauthenticate.html,
  templates/credentials/password.html, templates/accounts/invitations.html, static/css/app.css,
  static/js/app.js, and tests in apps/accounts/ and apps/credentials/.
- **Nature of Contribution**: Design against the library's own hooks, code and tests by the
  assistant, from the advisor's instructions.
- **Human Review Status**: Pending the advisor's look; the passkey prompt is his to try. Lint,
  the four guards, 386 tests and the accessibility sweep pass.
- **Git Hash**: d1e04da, 4273a05

## [2026-09-20 19:50 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: Reconciliation: the requirements catch up with the evening's work — the
  advisor rotating the computer password, the member's route to it, the approvals page and its
  undo, a password that keeps its spaces, an invitation link that stays reachable, and Confirm
  Access as one screen asked for every time.
- **Sections/Files Affected**: docs/REQUIREMENTS.md (§2.1 table, §2.6, FR-3, FR-25, FR-32,
  FR-33), docs/TECHNICAL_REQUIREMENTS.md (TR-17).
- **Nature of Contribution**: Document edits by the assistant, from the code as built and the
  advisor's instructions quoted in place.
- **Human Review Status**: Pending the advisor's look.
- **Git Hash**: 175052c

## [2026-09-20 20:00 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The access rosters sort and narrow the way the members directory does:
  every column sortable, four filter panels and a search box in the same words, the name split
  into First, Last and Callsign, the credential linked to the signed PDF, and a download that
  follows the filters.
- **Sections/Files Affected**: apps/ops/tables.py (new, the shared sort/filter helpers),
  apps/credentials/views_reports.py (`access_rosters`),
  templates/credentials/access_rosters.html, apps/credentials/tests/test_phase4.py.
- **Nature of Contribution**: Code generation and tests by the assistant, from the advisor's
  five points on an issue.
- **Human Review Status**: Pending the advisor's look. Lint, the four guards, 386 tests and the
  accessibility sweep pass.
- **Git Hash**: ea138d6

## [2026-09-20 20:12 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: A regression from this evening's Confirm Access work: taking the passkey
  out of the adapter's list of reauthentication methods also took it out of the library's own
  check, so the credential came back to a view that redirected instead of verifying it.
- **Sections/Files Affected**: apps/accounts/adapter.py (`get_reauthentication_methods`),
  apps/accounts/tests/test_reauthenticate.py (one new regression test).
- **Nature of Contribution**: Diagnosis and fix by the assistant, from the advisor's report on
  an issue; the test was checked against the broken version before being kept.
- **Human Review Status**: Pending the advisor's re-test; WebAuthn itself cannot be exercised
  from a test. Lint, the four guards, 387 tests and the accessibility sweep pass.
- **Git Hash**: 6fb9192

## [2026-09-20 20:23 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The record of what has been decided about access (FR-128), on the
  approvals page: a table of its own that keeps every decision rather than the latest, with
  search, two filters, sorting, pagination and CSV. Plus three more on the access rosters:
  contact columns, the Days column removed, and a Status panel that opens on Active.
- **Sections/Files Affected**: apps/credentials/models.py (`CredentialDecision`), migrations
  0006 and 0007 (the model and its backfill), apps/credentials/services.py (`log_decision`,
  approve, revoke, expire_due, the supersede path), apps/credentials/views.py (the log, its
  CSV), apps/credentials/views_reports.py and templates/credentials/access_rosters.html,
  templates/credentials/approvals.html, docs/REQUIREMENTS.md (FR-128), tests.
- **Nature of Contribution**: Code generation, a data migration and tests by the assistant, from
  the advisor's instructions on an issue and the approved plan.
- **Human Review Status**: Pending the advisor's look. Lint, the four guards, 389 tests and the
  accessibility sweep pass.
- **Git Hash**: 2f5dff2

## [2026-09-20 20:28 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The seeded decision rows named "User object (1)": a migration's historical
  model has no custom `__str__`. The seed is corrected and the rows it already wrote repaired.
- **Sections/Files Affected**: apps/credentials/migrations/0007_seed_the_record_from_what_stands.py,
  apps/credentials/migrations/0008_the_seeded_rows_name_a_person.py (new).
- **Nature of Contribution**: Fix by the assistant, found by reading the live database back after
  the deploy.
- **Human Review Status**: Reviewed here; the repair is verified on the server after deploying.
- **Git Hash**: 93fc712

## [2026-09-20 20:54 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: Four notes from the advisor walking the approvals page: the seeded note
  out of the By column, the queue as a list rather than a card each, the signed PDF carrying its
  own standing and the record of decisions on it, and an unread notice offering the page where
  the work is done.
- **Sections/Files Affected**: apps/credentials/models.py (`seeded`, `pdf_built_at`), migrations
  0009 and 0010, apps/credentials/services.py (the PDF context and its build stamp),
  apps/credentials/views_reports.py (rebuild a stale PDF), apps/ops/views.py and
  templates/ops/dashboard.html (the banner's action), templates/credentials/agreement_pdf.html,
  templates/credentials/approvals.html, static/css/app.css, tools/check_interface.sh, tests.
- **Nature of Contribution**: Design and code by the assistant, from the advisor's four points.
- **Human Review Status**: Pending the advisor's look; one question is his to answer. Lint, the
  four guards, 389 tests and the accessibility sweep pass.
- **Git Hash**: 2323185

## [2026-09-20 21:02 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The rotation page and its notice name the page a member reads the password
  on, and stop promising a password prompt that now takes a passkey too.
- **Sections/Files Affected**: templates/credentials/password_manage.html,
  apps/comms/defaults.py (`password.rotated`).
- **Nature of Contribution**: Wording fix by the assistant, from the advisor's note on an issue.
- **Human Review Status**: Pending the advisor's look.
- **Git Hash**: 9bdff55

## [2026-09-20 21:10 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The document's status marking became a page-margin band: a rotated
  watermark, and an SVG background carrying one, both laid the word into the text layer glyph by
  glyph and threaded it through the record of decisions.
- **Sections/Files Affected**: templates/credentials/agreement_pdf.html,
  apps/credentials/services.py (the band's colour).
- **Nature of Contribution**: Fix by the assistant, found by rendering a real document and
  reading its text back with pdftotext.
- **Human Review Status**: Reviewed here; verified by extraction, one page, no scattered glyphs.
- **Git Hash**: 56c0dc5

## [2026-09-20 21:36 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: Station and computer access now require an institution address from
  anyone; reversing a decline says why and is done from its own row in the log; the watermark is
  back as glyph outlines with the club's seal behind it; the roster's phone numbers are
  formatted; and the FCC name-mismatch warning says what happens and links where to answer it.
- **Sections/Files Affected**: apps/credentials/views.py (the institution rule, the reversal
  reason, the log's reversible flag), apps/credentials/services.py (approve's note, the
  watermark builder), templates/credentials/approvals.html and access_rosters.html and
  agreement_pdf.html, apps/accounts/views.py and views_members.py and
  templates/accounts/member_detail.html (the warning), static/css/app.css, config/club.example.yaml,
  club.yaml in the private repo, tests.
- **Nature of Contribution**: Code generation and tests by the assistant, from the advisor's
  points on three issues.
- **Human Review Status**: Pending the advisor's look. Lint, the four guards, 391 tests and the
  accessibility sweep pass; the PDF was rendered and its text extracted to check the watermark
  stays out of the text layer.
- **Git Hash**: ce3ac29

## [2026-09-20 21:47 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: Four on the signed document: every stored PDF rebuilds when the rendering
  changes rather than only when a decision does, an agreement awaiting approval carries no
  watermark, the watermark is larger, the download is named after who signed what and when, and
  "Approve after all" becomes "Reverse this decision".
- **Sections/Files Affected**: apps/credentials/models.py (`pdf_render_version`, the action's
  label), migrations 0011 and 0012, apps/credentials/services.py (`PDF_RENDER_VERSION`,
  `agreement_pdf_name`, the watermark's size), apps/credentials/views_reports.py,
  apps/credentials/views.py, templates/credentials/approvals.html and agreement_pdf.html, tests.
- **Nature of Contribution**: Code generation and tests by the assistant, from the advisor's
  three notes on an issue.
- **Human Review Status**: Pending the advisor's look. Lint, the four guards, 392 tests and the
  accessibility sweep pass; a document was rendered and its text extracted again.
- **Git Hash**: ddc3c67

## [2026-09-20 21:57 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The unanswered FCC-name question follows the member on every page until
  they answer it, rather than sitting on a profile they may never open.
- **Sections/Files Affected**: templates/base.html, templates/accounts/member_detail.html
  (its duplicate removed), apps/accounts/tests/test_flows.py.
- **Nature of Contribution**: Change by the assistant, from the advisor's point on an issue.
- **Human Review Status**: Pending the advisor's look. Lint, the four guards, 392 tests and the
  accessibility sweep pass.
- **Git Hash**: dcc9430

## [2026-09-20 22:05 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The callsign question made quiet and short, with the way to a preferred
  name in it; and an invariant that no password field in the project trims what is typed.
- **Sections/Files Affected**: templates/base.html, static/css/app.css,
  apps/accounts/tests/test_flows.py.
- **Nature of Contribution**: Wording, styling and a test by the assistant, from the advisor's
  points on an issue; the test was checked against a deliberately broken form first.
- **Human Review Status**: Pending the advisor's look. Lint, the four guards, 393 tests and the
  accessibility sweep pass.
- **Git Hash**: 132b4fb

## [2026-09-20 22:14 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The signed PDF is named in the advisor's own shape, and the seeded note
  stops being printed in the decision tables.
- **Sections/Files Affected**: apps/credentials/services.py (`agreement_pdf_name`),
  templates/credentials/approvals.html, templates/credentials/agreement_pdf.html, tests.
- **Nature of Contribution**: Change by the assistant, from the advisor's two notes on an issue.
- **Human Review Status**: Pending the advisor's look. Lint, the four guards, 393 tests and the
  accessibility sweep pass.
- **Git Hash**: 3046deb

## [2026-09-20 22:20 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The callsign question goes back to the warning colour and becomes a strip
  rather than a block: the first attempt fixed the wrong half of the advisor's note.
- **Sections/Files Affected**: templates/base.html, static/css/app.css.
- **Nature of Contribution**: Styling and wording by the assistant, from the advisor's note on
  an issue.
- **Human Review Status**: Pending the advisor's look. Lint, the four guards, 393 tests and the
  accessibility sweep pass.
- **Git Hash**: 25461c9

## [2026-09-20 22:26 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The callsign question moves out of the banner rail and into the content as
  a message strip, the shape and place the advisor pointed at.
- **Sections/Files Affected**: templates/base.html, static/css/app.css.
- **Nature of Contribution**: Styling by the assistant, from the advisor's note on an issue.
- **Human Review Status**: Pending the advisor's look. Lint, the four guards, 393 tests and the
  accessibility sweep pass.
- **Git Hash**: 8d504fc

## [2026-09-20 22:38 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: An access agreement is approved only against a **confirmed** institution
  address, and approving is no longer a place where an address gets confirmed. Reported by the
  advisor, who approved an agreement using an address already confirmed to another member.
- **Sections/Files Affected**: apps/credentials/views.py (`_institution_address`, the gate, the
  queue and reversal contexts), templates/credentials/approvals.html, tests.
- **Nature of Contribution**: Diagnosis and fix by the assistant, from the advisor's report and
  his decision on the rule.
- **Human Review Status**: Pending the advisor's look. Lint, the four guards, 395 tests and the
  accessibility sweep pass.
- **Git Hash**: 07e8310

## [2026-09-20 22:58 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: An address now records **how** it came to be trusted. The emailed
  invitation carries a second token the copied link does not, so arriving by it proves the
  mailbox; access agreements are approved only against an address proved that way or confirmed
  by hand.
- **Sections/Files Affected**: apps/accounts/models.py (`Address.Proof`, `Address.proof`,
  `Invitation.mail_token`), migrations 0025 and 0026, apps/accounts/addresses.py,
  apps/accounts/services.py, apps/accounts/views.py, apps/accounts/entry.py,
  apps/credentials/views.py, templates/accounts/_addresses.html,
  templates/credentials/approvals.html, tests.
- **Nature of Contribution**: Design and code by the assistant, from the advisor's instruction.
- **Human Review Status**: Pending the advisor's look. Lint, the four guards, 397 tests and the
  accessibility sweep pass.
- **Git Hash**: 9ff3d3d

## [2026-09-20 23:25 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: The requirements record how an address is proved, what an access approval
  now asks for, and the advisor's decision that addresses confirmed before tonight stay unproven.
- **Sections/Files Affected**: docs/REQUIREMENTS.md (§2.6, FR-27).
- **Nature of Contribution**: Document edits by the assistant, from the advisor's instruction and
  the code as built.
- **Human Review Status**: Pending the advisor's look.
- **Git Hash**: 8aea8ab

## [2026-09-20 23:55 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5
- **Session Purpose**: Reconciliation: the requirements catch up with an evening of acceptance
  testing — the rosters' sorting and columns, the document's standing and watermark, the
  reversal's required reason, the callsign question that follows a member, and why the passkey
  must stay in the library's own list.
- **Sections/Files Affected**: docs/REQUIREMENTS.md (FR-16, FR-23, FR-25, FR-84),
  docs/TECHNICAL_REQUIREMENTS.md (TR-10, TR-17).
- **Nature of Contribution**: Document edits by the assistant, from the code as built and the
  advisor's instructions quoted in place.
- **Human Review Status**: Pending the advisor's look.
- **Git Hash**: a476878

## [2026-09-22 18:34 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5[1m]
- **Session Purpose**: Fix the duplicate agreement signature the advisor found walking T8: one
  click on Sign it could be recorded twice, putting a second card in the approvals queue and
  sending the approver a second notification for the same agreement.
- **Sections/Files Affected**: apps/credentials/views.py (`sign`), apps/credentials/models.py
  (`SignedAgreement.Meta`), apps/credentials/migrations/0013_one_signature_awaiting_approval.py
  (new; collapses duplicates already stored, then adds the constraint),
  apps/credentials/tests/test_phase4.py (two tests).
- **Nature of Contribution**: Diagnosis from the advisor's screenshot and report, then code
  generation and tests by the assistant.
- **Human Review Status**: Pending the advisor's look. Verified by the assistant: the new test
  fails on the unfixed code and passes on the fix; the migration was run forward against a
  scratch database seeded with three duplicate pending rows and a decided one, keeping the
  earliest and leaving the decision untouched; `tools/check.sh quick` all clear, 395 tests.
- **Git Hash**: 8b93d1d

## [2026-09-23 02:23 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5[1m]
- **Session Purpose**: Four defects the advisor found walking T8, and one terminology decision
  taken with him: the Home banner counted a truncated slice and recited every subject; the
  institution address was asked for at approval rather than before signing; the approval
  refusal was reworded; the standing "Is this you?" question was duplicated by a flash message
  on the way in; and the account page had five names, now one.
- **Sections/Files Affected**: apps/ops/views.py and templates/ops/dashboard.html (the banner);
  apps/credentials/views.py, templates/credentials/agreements.html and approvals.html (the
  address before signing, and the refusal wording); apps/accounts/views.py and templates/base.html
  (the question said once, reworded); apps/comms/defaults.py, templates/accounts/member_edit.html
  (terminology and the addresses anchor); docs/REQUIREMENTS.md (FR-22, FR-27, FR-108);
  docs/INTERFACE.md (one name for the account page); tests in three apps.
- **Nature of Contribution**: Diagnosis from the advisor's screenshots, code generation, and
  document edits by the assistant. The banner wording was settled with him over two drafts and
  the terminology decision is his, taken against a survey of what the site already said.
- **Human Review Status**: Pending the advisor's look. Verified by the assistant: `tools/check.sh`
  passes in full — lint, format, the three repository guards, the migration check, 397 tests and
  the accessibility sweep across all eight roles.
- **Git Hash**: 399d1e4

## [2026-09-23 11:46 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5[1m]
- **Session Purpose**: Two agreements were found awaiting approval on the live site for an
  account that had been ended after signing: the approver could neither approve them (the FR-27
  address check refused) nor clear them. The queue and its badge now hold only signatures
  somebody could act on, and approving one from a held URL is refused.
- **Sections/Files Affected**: apps/credentials/views.py (the queue, and the refusal in
  `decide`), apps/credentials/context_processors.py (the badge, so it agrees with the queue),
  apps/credentials/tests/test_phase4.py (two tests), docs/REQUIREMENTS.md (FR-22).
- **Nature of Contribution**: Diagnosis from a live read-only query, then code generation, tests
  and document edits by the assistant. The advisor corrected the first attempt: it keyed on
  `is_active`, which catches archiving and deletion but not closing or suspending, and the
  correction is his ("there is closing, suspending, archiving, and deleting. Of those, deleting
  is not reversable"), quoted in FR-22.
- **Human Review Status**: Pending the advisor's look. Verified by the assistant: the first test
  was confirmed to fail on the unfixed code; the second walks all four endings; `tools/check.sh`
  passes in full — lint, format, the three guards, the migration check, 399 tests and the
  accessibility sweep across all eight roles.
- **Git Hash**: ebeb5e8

## [2026-10-09 16:35 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5 (diagnosis and the fix) and claude-sonnet-5-5
  (the comment and the commit; the model was switched mid-session)
- **Session Purpose**: Diagnose a test that has failed since 2026-09-26 because its event date
  is now in the past, and fix it.
- **Sections/Files Affected**: apps/events/tests/test_roster.py
  (`test_events_list_and_home_show_both_zones`). Test only; no application code changed.
- **Nature of Contribution**: Diagnosis and a code edit by the assistant. **A temporary fix:**
  the test pins the clock to 2026-09-19 and passes only on the assumption that it is run as of
  that date. It will be revised if a different approach is requested, for example event dates
  relative to today.
- **Human Review Status**: Reviewed by the user, who had the change explained line by line and
  accepted it. Pending review by the advisor and the project lead. The full suite passed (399
  tests) with the change.
- **Git Hash**: c187927

## [2026-10-15 11:04 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Fix the six defects found in acceptance testing of T11 to T15 on
  2026-10-14 (captain permissions, the server-side removal reason, the roster's zone label, the
  preferred-class label, bulk cancel naming the slots it keeps, role names in messages), and
  confirm the fixes by re-running the scenarios.
- **Sections/Files Affected**: apps/events/views_manage.py (captain_add, captain_remove,
  EventForm label, slot_toggle and event_cancel reasons, manage context), apps/events/views.py
  (cancel_signup reason), apps/events/services/roster.py (zone label from the event's start),
  role_label in apps/events/views_member.py, views_slots.py, views_rules.py,
  services/notify.py, services/eligibility.py; templates/events/manage.html,
  confirm_bulk_cancel.html, confirm_remove.html, token_cannot.html, waitlist_accept.html,
  adults.html, detail.html; tests in apps/events/tests/test_manage.py, test_notify.py,
  test_roster.py.
- **Nature of Contribution**: Code generation and edit by the assistant, with tests. Each new
  test was confirmed to fail on the previous code and pass on the new. Beyond the six listed
  defects: slot and event cancellation now also refuse an empty reason on the server, and role
  keys are labeled in about fifteen places rather than the two first noted. The role key in
  the email templates was found but left for a later change.
- **Human Review Status**: Partially reviewed. The user directed the work and had the
  removal-reason check explained; the full diff has not been read line by line. Pending review
  by the advisor. All application tests pass except one PDF test that also fails on the
  unchanged code (a missing system library on the developer's machine); lint, guards, and the
  accessibility sweep are clean. Who may cancel an event and whether a control operator must
  be licensed were decided by the user but are not implemented in this change.
- **Git Hash**: ca5d197

## [2026-10-15 12:32 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Build two decisions the user took on 2026-10-15: only an officer may
  cancel an event; an unlicensed member cannot be a control operator.
- **Sections/Files Affected**: apps/events/views_manage.py (event_cancel requires
  manage_events; the manage context's may_manage_events), templates/events/manage.html (no
  Danger zone for a member-captain), apps/events/services/viability.py (may_control; the
  captain's choice is named only while it qualifies, else the default rule),
  apps/events/views_slots.py (slot_control_operator refuses someone who does not qualify),
  apps/events/services/roster.py and templates/events/_slot_body.html (the list offers only
  people who qualify); tests in test_manage.py, test_viability.py, test_roster.py.
- **Nature of Contribution**: Code generation and edit by the assistant, with tests; each new or
  changed test was confirmed to fail on the previous code. Which roles count as on the air is the
  club's existing `slot_roles` setting. A draft amendment to docs/REQUIREMENTS.md was reverted on
  the user's instruction; the requirements are unchanged.
- **Human Review Status**: Partially reviewed. The user took both decisions and answered the
  design questions (on-air roles from the club's rules; fall back to the rule when a choice stops
  qualifying); the diff has not been read line by line. Pending review by the advisor. All
  application tests pass except the PDF test that also fails on unchanged code on the
  developer's machine.
- **Git Hash**: 841b10e

## [2026-10-15 13:13 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Stop CI failing the three passkey tests by building the club's own words
  before the tests, as tools/check.sh and the deploy already do.
- **Sections/Files Affected**: .github/workflows/ci.yml (one step before Tests).
- **Nature of Contribution**: Edit (CI configuration) after diagnosis: the failures, present since
  2026-10-12, came from the missing build step, not from the code.
- **Human Review Status**: Pending review; not yet confirmed by a CI run.
- **Git Hash**: 8d5cad4

## [2026-10-16 11:12 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Fix the two gaps acceptance test T16 found in a captain's slot controls:
  Save seats accepted fewer seats than people in the role, and Sign someone up took a request
  for a canceled slot and never checked the event's state.
- **Sections/Files Affected**: apps/events/views_slots.py (_captain_slot skips canceled slots;
  slot_capacities refuses seats below the people holding a role and saves nothing; slot_assign
  refuses unless the event is published or locked), templates/events/_slot_body.html (Sign
  someone up shown only on a published or locked event), apps/events/tests/test_roster.py (two
  tests).
- **Nature of Contribution**: Code generation and edit by the assistant, with tests; both new
  tests were confirmed to fail on the previous code. Both behaviors are the user's decisions
  (SK, 2026-10-16); docs/REQUIREMENTS.md is unchanged.
- **Human Review Status**: Partially reviewed. The user took both decisions from the findings;
  the diff has not been read line by line. Pending review by the advisor. All 406 application
  tests and the accessibility sweep pass, the PDF test only with the developer machine's
  library path set.
- **Git Hash**: ada2324

## [2026-10-16 11:52 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Fix the wording bug acceptance test T18 found: an upcoming canceled event
  was tagged "Cancelled" on the Events list, against the house spelling.
- **Sections/Files Affected**: apps/events/models.py (the state's label), apps/events/migrations/
  0006_canceled_label.py (choices only), tools/check_interface.sh (the British-spelling guard now
  reads choice labels in every models.py), apps/events/tests/test_manage.py (one test).
- **Nature of Contribution**: Code generation and edit by the assistant, with a test confirmed to
  fail on the previous code; the extended guard was confirmed to fail on the old label.
- **Human Review Status**: Partially reviewed. The user asked for the fix; the diff has not been
  read line by line. All 407 application tests, the guards and the accessibility sweep pass,
  the PDF test only with the developer machine's library path set.
- **Git Hash**: a546e40

## [2026-10-16 12:53 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Fix the defect acceptance test T26 found: an observer's station and IT
  access did not count toward a slot, against FR-122.
- **Sections/Files Affected**: apps/events/services/viability.py (_satisfied and evaluate: the
  license is carried only by someone on the air, station and IT access by anyone in the slot;
  the one-person check considers everyone in the slot), apps/events/tests/test_viability.py
  (two tests).
- **Nature of Contribution**: Code generation and edit by the assistant, with tests; both new
  tests were confirmed to fail on the previous code.
- **Human Review Status**: Partially reviewed. The user approved the diagnosis and the plan for
  the fix; the diff has not been read line by line. All 409 application tests and the
  accessibility sweep pass, the PDF test only with the developer machine's library path set.
- **Git Hash**: 533e6ec

## [2026-10-19 16:30 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Fix the defect acceptance test T45 found: the note beneath the rich-text
  editor that a heading level is skipped (FR-115) never appeared, on any page.
- **Sections/Files Affected**: static/js/richtext-check.js (the check now also attaches to the
  editors already on the page, which django-tinymce starts before this script runs, as well as
  to any added later), tools/a11y/test_heading_note.py (a browser test: the note appears for
  Heading 1 straight to Heading 3 and clears when the levels are in order).
- **Nature of Contribution**: Code generation and edit by the assistant, with a browser test
  confirmed to fail on the previous code.
- **Human Review Status**: Partially reviewed. The user approved the diagnosis and the fix; the
  diff has not been read line by line. All 409 application tests, the guards and the
  accessibility sweep pass, the PDF test only with the developer machine's library path set.
- **Git Hash**: ddb5868

## [2026-10-19 16:56 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Reconcile the requirements with what acceptance testing decided, without
  editing the requirements text: an addendum at the end of the document records each amendment
  pending the advisor's adoption.
- **Sections/Files Affected**: docs/REQUIREMENTS.md (a new closing section, "Addendum: amendments
  pending adoption", entries A1 to A4: §2.2 who cancels an event, FR-63 whom a captain may name as
  control operator, FR-49 seats below the people holding a role, FR-58 captain sign-ups only on a
  published or locked event). The 2,480 lines above it are byte-identical to before.
- **Nature of Contribution**: Draft by the assistant from the dated decision records; each
  statement checked against the code that implements it.
- **Human Review Status**: Pending review. The user chose the addendum form and the decisions it
  records are the user's (SK, 2026-10-15 and 2026-10-16); the addendum text itself has not yet
  been read by the user or adopted by the advisor.
- **Git Hash**: c12b621

## [2026-10-19 17:00 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Make both requirement documents' addenda a living history of decisions,
  as the user framed it, and add one to the technical requirements for the development server.
- **Sections/Files Affected**: docs/REQUIREMENTS.md (the addendum's introduction now says entries
  are appended, never rewritten, superseded by later entries, with the advisor's word added as a
  dated line; "Addendum: decisions since adoption"; entries A1 to A4 lose their fixed status and
  say "Decision"), docs/TECHNICAL_REQUIREMENTS.md (a new closing addendum: A1 TR-34 and the
  one-machine constraint, the development server; A2 TR-11 and TR-33, the status command names
  its server; A3 TR-31, deployment by server; A4 section 9, Docker Compose deferred). The text
  above each addendum is byte-identical to before.
- **Nature of Contribution**: Draft by the assistant from the advisor's 2026-10-16 decisions and
  handoff, quoted verbatim, and from the dated decision records.
- **Human Review Status**: Pending review. The user chose the addendum form and its framing; the
  text has not yet been read by the user, and the entries record the advisor's own decisions
  for him to confirm.
- **Git Hash**: 8151b2e

## [2026-10-20 16:37 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Make the FCC ULS weekly import fit its 30-minute job limit: stage the
  class and name records by upsert instead of bulk_update, and refresh members without one
  IN (...) per touched callsign.
- **Sections/Files Affected**: apps/credentials/uls.py (`_flush_update` upserts; `stage`
  removes AM and EN records with no HD record; `refresh_members` matches the touched callsigns
  in Python), apps/credentials/tests/test_uls.py (two tests: records without a header record;
  a full file's worth of touched callsigns, which fails without the fix).
- **Nature of Contribution**: Code generation, analysis. The phases were timed before the
  change (bulk_update was nine tenths of staging), and the real FCC weekly file of 2026-10-18
  was imported with main and with the fix: staging 550 s to 127 s, the whole import 724 s to
  327 s, and the resulting license table identical (1,604,966 rows, same digest).
- **Human Review Status**: Reviewed and verified.
- **Git Hash**: 0897425

## [2026-10-20 16:58 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Technical addendum A5 (TR-13): the FCC import runs at 15:15 UTC after the
  FCC builds the day's file, and what a weekly import costs, with the measurements.
- **Sections/Files Affected**: docs/TECHNICAL_REQUIREMENTS.md (A5 appended; the addendum's closing
  attribution names both dates; the text above the addendum is byte-identical to main).
- **Nature of Contribution**: Draft, from the day's measurements (the real FCC weekly file
  imported locally with main and with the fix; the first run on the development server) and SK's
  decision on the timer.
- **Human Review Status**: Pending review.
- **Git Hash**: a305dd2

## [2026-10-21 13:33 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Four same-day fixes found by Thursday's acceptance scenarios (safety and
  privacy, under the week's triage rule), each reproduced on a local database first: an open
  redirect on Your level, viewing as a member marking their messages read, the roster telling
  other members a minor is with an adult when none is named, and a callsign awaiting "Is this
  you?" counting as the member's license.
- **Sections/Files Affected**: apps/accounts/views_acting.py (`_safe_next`: `next` only leads
  back into the site, on every way out of the page); apps/comms/views.py (`my_messages` marks
  nothing read while a sysadmin views as the member); templates/events/_slot_body.html ("with an
  adult" only once one is named); apps/credentials/services.py
  (`refresh_license_from_local_table` takes nothing from the FCC record while the name question
  is pending); one test each in apps/accounts/tests/test_acting_view.py, test_phase6.py,
  test_phase7.py and apps/credentials/tests/test_uls.py, each failing without its fix.
- **Nature of Contribution**: Analysis (reproduction with Django's test client and shell),
  code generation, tests. Application tests 416 passed; accessibility sweep 10 passed, 1
  skipped; lint, format, guards and the migration check clean.
- **Human Review Status**: Pending review.
- **Git Hash**: 3071fe7

## [2026-10-21 13:46 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Make the audit log append-only in the database, as TR-21 and the model's
  docstring have always said: T22 found that no migration created the triggers, and an UPDATE
  and a DELETE on an entry both went through.
- **Sections/Files Affected**: apps/ops/migrations/0010_auditlog_append_only.py (new: three
  SQLite triggers refuse a DELETE, an UPDATE of any column but actor_id, and setting actor_id to
  anything but NULL, so deleting an account in the Django admin still clears its actor);
  apps/ops/tests/test_audit_log.py (new, 7 tests, 6 of which fail without the migration);
  apps/accounts/tests/test_phase6.py (the retention test writes its 800-day-old entry by moving
  the clock instead of updating it); tools/a11y/conftest.py (the live server empties every
  table after each test, so the triggers are dropped from that throwaway database first).
- **Nature of Contribution**: Analysis (reproduced on a local database: no triggers, update and
  delete both succeeded), code generation, tests. Application tests 419 passed; accessibility
  sweep 10 passed, 1 skipped; the migration applied to an existing database with entries, after
  which an update and a delete were refused and club_import and retention_apply still ran.
- **Human Review Status**: Pending review.
- **Git Hash**: cec7598

## [2026-10-22 11:57 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Fix the defects from the week's acceptance testing that affect how the
  application works, before the beta; each reproduced first, with a test that fails without its
  fix.
- **Sections/Files Affected**: apps/ops/views_settings.py and templates/ops/settings.html (a
  Settings save no longer rewrites an imported privacy notice nor stores black for an unset
  accent; "One field below needs"); static/sw.js (My Sked and Messages are cached for offline
  reading: the response is cloned before the page reads it; cache ops-shell-v5);
  apps/accounts/views_entry.py (a paused, withdrawn or full link's page is never cached; a
  member coming back through any link is signed in and told "Welcome back", not of an email
  that is never sent); apps/ops/jobs.py (a run that never finished is marked failed by the
  next and pinged; uls:sync is stale without a weekly import in eight days, FR-93);
  apps/events/services/notify.py (the reminder leaves out the outline's empty sections; notes
  count from 48 hours before the slot, FR-110); apps/accounts/services.py and views.py (the
  callsign is looked up before the "joined" notice, which now names the FCC's name, FR-76);
  apps/events/views.py (a captain checking someone in stays on the slot);
  apps/comms/push.py (the notification icon's address is no longer doubled);
  apps/credentials/services.py (agreements_expiry --now moves expiry too); tests beside each.
- **Nature of Contribution**: Analysis (each defect reproduced locally: the T43, T20 and T31
  scenario scripts in the browser, then a unit test failing on main), code generation, tests.
  Application tests 430 passed (one run of seven had one unidentified failure, not seen in the six after it);
  lint and format clean; the accessibility sweep passed; on the W3USR overlay the scenario
  scripts T20 step 7, T23, T30, T32, T33, T42, T43 and T53 pass, and T31 and T34 fail only on
  defects left for later (role keys, the signed-out "Cannot make it?" page, the device name).
- **Human Review Status**: Pending review.
- **Git Hash**: c0f1d21

## [2026-10-22 13:05 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: A member whose institution address was vouched for could not prove it,
  so could never sign the station or computer agreement (found by SK clicking through
  Agreements on the development server).
- **Sections/Files Affected**: apps/accounts/views_addresses.py (Prove it is yours sends the
  link unless the address is already proved; it answered "already confirmed" for any confirmed
  address); apps/accounts/addresses.py (`state` passes each address's proof, which the address
  card reads and never received, so it offered the button beside proved addresses too);
  templates/credentials/agreements.html and apps/credentials/views.py (the refusal says
  "proved", which is the rule, and names the button and the link); tests in
  test_addresses.py (new) and test_phase4.py (the wording).
- **Nature of Contribution**: Analysis (traced in the code; SK's own dev address read: kind
  institution, confirmed, proof vouched), code generation, tests. The new test fails without
  the fix; 431 application tests pass; lint and format clean.
- **Human Review Status**: Pending review.
- **Git Hash**: ebf0e9f

## [2026-10-22 13:29 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Skip to content left VoiceOver reading the sidebar again (found by SK
  with VoiceOver in Firefox), and the accessibility checks to run in Chromium, Firefox and
  WebKit rather than Chromium alone (SK: "everyone uses different browsers").
- **Sections/Files Affected**: templates/base.html (`<main>` takes focus from script,
  tabindex=-1, so following the skip link moves focus, which screen readers follow, and not
  only the scroll); static/css/app.css (no ring on `<main>`, a container); tools/a11y/
  conftest.py (an `engine` fixture: every browser check runs once per engine); test_axe.py,
  test_filter_layout.py, test_heading_note.py (launch the engine given);
  tools/a11y/test_skip_link.py (new: the skip link is first, puts focus on the content, and
  the next Tab stays there; Option-Tab in WebKit, as Safari needs);
  .github/workflows/ci.yml (installs all three engines).
- **Nature of Contribution**: Analysis, code generation, tests. The new test failed in Chromium
  and WebKit before the fix and passes after; the whole suite passes in both (22 checks, all
  seven roles' pages under axe and at phone width, WebKit for the first time); 431 application
  tests pass. Firefox not run locally: Playwright's Firefox 1543 does not start on macOS 27.0.1
  ("Could not find profile folder", outside the sandbox too); CI on Ubuntu is its first run.
- **Human Review Status**: Pending review.
- **Git Hash**: e4ffccc

## [2026-10-22 14:54 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: The sidebar's Settings icon drawn as a gear (SK: "the settings need a
  gear icon"); it was a circle with rays, which reads as a sun.
- **Sections/Files Affected**: apps/ops/templatetags/nav.py (`settings` icon: an eight-tooth
  outline around the existing hub, generated from geometry in the set's 24x24, 1.75-stroke
  style; drawn here, not taken from an icon set).
- **Nature of Contribution**: Code generation. Rendered through the template tag beside its
  neighbours at 20 px and checked by eye; lint and format clean; the contact sheet rebuilt
  with it and `tools/check_interface.sh` passes.
- **Human Review Status**: Pending review.
- **Git Hash**: 903cfa7

## [2026-10-22 16:24 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Five findings from SK's phone and invitation walk before the beta, each
  reproduced first: an invitation or entry link opened while signed in replaced the session;
  the join pages laid out unlike sign-in; wrapped link-buttons touching; a bullet beside each
  message; the roster key run together on a phone.
- **Sections/Files Affected**: apps/accounts/views.py and views_entry.py, and
  templates/accounts/signed_in_elsewhere.html (new): a signed-in visitor is asked to sign out
  first, on the adult and new-guardian invitations and the entry-link form, and comes straight
  back; templates/accounts/accept_invitation.html, accept_invitation_guardian.html, join.html
  (the sign-in layout, no grey box); static/css/app.css (link-buttons keep a gap when they wrap;
  no bullet on Messages; the key's layout; the sign-in panel stays in view beside a long form);
  templates/events/detail.html (the key is a labelled list, visible "Key", one entry a line on a
  phone); tests in test_flows.py, test_entry_links.py and tools/a11y/test_phone_layout.py (new).
- **Nature of Contribution**: Analysis (each reproduced: unit tests for the session, browser
  tests measuring the gaps, the marker, the key and the layout), code generation, tests. The new
  tests failed before and pass after in Chromium and WebKit; the whole accessibility suite
  passes in both (30); 433 application tests; interface check and lint clean; screenshots at
  1280 and 390 px checked by eye. Firefox runs in CI only (Playwright's Firefox does not start
  on macOS 27).
- **Human Review Status**: Pending review.
- **Git Hash**: e08f708

## [2026-10-22 16:43 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: The signed-agreement PDF failed PDF/UA-1 in veraPDF (T40 step 5): every
  list item in the agreement text held a paragraph, which the PDF tags as a third child of the
  item where only a label and a body are allowed (rule 7.2-20).
- **Sections/Files Affected**: apps/credentials/services.py (`pdf_list_items`: a list item whose
  whole content is one paragraph is unwrapped in the HTML handed to WeasyPrint; the stored text
  and its hash are untouched); apps/credentials/tests/test_phase4.py (a test of it).
- **Nature of Contribution**: Analysis (veraPDF 1.30.3 on the T40 PDF: one rule failed 37 times;
  a two-line experiment showed a plain list item compliant and one with a paragraph failing;
  every item in W3USR's four agreements holds exactly one), code generation, test. After the
  fix the PDF T40 builds from the real agreements is PDF/UA-1 compliant; credential tests pass.
- **Human Review Status**: Pending review.
- **Git Hash**: 84b4c00

## [2026-10-22 16:58 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: CI's club-neutral guard (TR-40) failed on `ba68476`: two comments in the
  PDF fix named the club.
- **Sections/Files Affected**: apps/credentials/services.py and
  apps/credentials/tests/test_phase4.py (comments only, reworded to name no club).
- **Nature of Contribution**: Edit. All three guards (club-neutral, no requirement identifiers,
  interface) pass locally; credential tests pass. Lesson: run the guards, not only the tests,
  before pushing.
- **Human Review Status**: Pending review.
- **Git Hash**: 5062e49

## [2026-10-22 17:09 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: CI's accessibility job failed once on `1c9d6ed` (a comment-only commit):
  in WebKit the shared test sign-in read the address before the redirect after signing in.
- **Sections/Files Affected**: tools/a11y/test_axe.py (`sign_in` waits up to 15 s for the address
  to leave the sign-in page, then for the network to settle, before asserting).
- **Nature of Contribution**: Analysis (1 of 45 checks, `webkit-officer`, sign-in; the same check
  passed in the other engines and on `7708563`), code edit. The accessibility suite passes in
  Chromium and WebKit locally (30); CI runs Firefox.
- **Human Review Status**: Pending review.
- **Git Hash**: d7a6e71

## [2026-10-22 17:24 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Reconciliation after the 2026-10-22 batch: record the day's decisions in the
  requirements' addendum, correct the agreement refusal that named one button for three cases, and
  steady the accessibility suite's step-up in WebKit.
- **Sections/Files Affected**: docs/REQUIREMENTS.md (addendum A5 to A8: guardian links, sign out
  first, no retention period in the privacy notice, three browser engines; trailer);
  templates/credentials/agreements.html and apps/credentials/views.py (the refusal tells a member
  to add the address if it is missing and have a link sent from beside it, since **Prove it is
  yours** appears only for a vouched address); tools/a11y/test_axe.py (the **Act at this level**
  and **Confirm** clicks wait for their navigation; CI on `648a200` failed `webkit-sysadmin` with
  `/ops/status/` answering 404 because the level had not risen yet).
- **Nature of Contribution**: Drafting (addendum, from the quoted records), code edit, analysis.
  Quotes checked against their sources. 434 application tests pass; the sysadmin sweep passes in
  Chromium and WebKit locally; club-neutral, requirement-id and interface guards pass.
- **Human Review Status**: Pending review.
- **Git Hash**: e70be77

## [2026-10-23 14:00 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Fix two defects the T8 script found and reproduced at `f31170a`: the
  approvers' **Decisions taken** opened oldest first, and opening **Decline** knocked it off
  Approve's row.
- **Sections/Files Affected**: apps/ops/tables.py (`sorted_columns` takes `default_desc`, applied
  to the default column when no `?dir=` is given); apps/credentials/views.py (the decision log
  defaults to newest first, FR-128); apps/credentials/tests/test_phase4.py (newest first and
  `aria-sort` descending, failing before the fix); static/css/app.css (above phone width the
  opened Decline keeps its place beside Approve and only its form drops below).
- **Nature of Contribution**: Code edit, each defect reproduced first (the unit assertion failed
  on `main`; the T8 script's geometry check failed on the old CSS). After: credentials tests
  24/24; T8 locally with no failures; `tools/check.sh` green except Firefox failing to launch in
  this session (the same on a clean `main`) and the PDF test, which needs Homebrew's libraries on
  the library path and passes with them.
- **Human Review Status**: Pending review.
- **Git Hash**: 2108b10

## [2026-10-26 12:57 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Fix a defect found on the 2026-10-23 contact sheet: roster rows were twice
  as tall as their content because the time wrapped in its column, and an event shown in UTC
  printed every time twice (each row, the page's span, the slot title) and offered "Lead with
  UTC" (SK, 2026-10-26).
- **Sections/Files Affected**: apps/events/services/roster.py (`build` leaves the second zone's
  range, span and label empty when both zones read the same); templates/events/detail.html and
  _slot_body.html (an empty second time is skipped; one zone reads "Times in UTC." with no
  toggle); static/css/app.css (time column 9.5rem to 11rem, both time lines kept on one line;
  the cell's 3.4rem floor kept, SK's decision); apps/events/tests/test_roster.py (a UTC event
  shows each time once); tools/a11y/test_roster_rows.py (new: the time is one line, measured
  in a browser, for a UTC and a local-zone event).
- **Nature of Contribution**: Code edit, each part reproduced first (the browser check failed
  on `main` in both zones; the unit test failed on the repeated range). After: 435 application
  tests pass; the new browser check and the phone-layout checks pass in Chromium and WebKit;
  Firefox does not launch in this shell (its profile folder is not found, the same on a clean
  `main`), so CI covers it. Lint, format and the three guards pass.
- **Human Review Status**: Pending review.
- **Git Hash**: 1a4eeb1

## [2026-10-26 13:05 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Fix a defect seen running T15 step 4 on 2026-10-19: a captain's red for a
  slot that still needs someone within 48 hours was not in the roster's key, which explains red
  only as "over limit", and only its color set it apart from the amber Needs (SK, 2026-10-26).
- **Sections/Files Affected**: apps/events/services/roster.py (`present`: a captain's red cell's
  detail begins "within 48 hours", so the cell, the slot dialog and the slot page say it in
  words); templates/events/detail.html (a captain-only key entry for the red Needs);
  apps/events/tests/test_roster.py (the words for a captain and not for a member, and the key
  entry on the captain's page only).
- **Nature of Contribution**: Code edit, reproduced first (the new test failed on the missing
  words). After: 436 application tests pass; the officer's accessibility sweep and the roster's
  browser checks pass in Chromium and WebKit (Firefox does not launch in this shell); lint,
  format and the three guards pass.
- **Human Review Status**: Pending review.
- **Git Hash**: 6f49ba4

## [2026-10-26 13:11 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Fix a defect seen running T35 on 2026-10-19: operating hours printed as
  Python floats ("7.0 h", "14.0") on Manage, the event page's Per day line and the health
  overview, where Coverage beside them reads whole numbers (SK, 2026-10-26).
- **Sections/Files Affected**: templates/events/manage.html (Scheduled: each day, the total and
  the limit); templates/events/detail.html (Per day); templates/events/health_overview.html
  (Hours); templates/events/participation.html (hours scheduled, covered and viable, per
  period and in total; found by a grep beyond the report): each takes `floatformat:"-1"`, as
  Coverage does. The services and the CSV exports keep their numbers.
  apps/events/tests/test_phase2.py and test_participation.py (no ".0" on the four pages).
- **Nature of Contribution**: Code edit, reproduced first (both test additions failed on the
  old templates). After: 436 application tests pass; lint, format and the three guards pass.
- **Human Review Status**: Pending review.
- **Git Hash**: 498b037

## [2026-10-26 13:18 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Fix a defect found running T31 step 3 on 2026-10-20: the signed-out
  "Cannot make it?" page split its warning across a banner row, worded it unlike T13's
  signed-in page, and offered Cancel my sign-up before Keep it (SK, 2026-10-26).
- **Sections/Files Affected**: templates/events/token_cannot.html (the signed-in page's
  `msg warning` and "Careful: without you the slot becomes …"; Keep it first, Cancel my sign-up
  as `.danger`; labels unchanged); apps/events/tests/test_notify.py (the warning's markup and
  words and the order, with a break stubbed in).
- **Nature of Contribution**: Code edit, reproduced first (the test failed on the old
  template). After: 436 application tests pass; lint, format and the three guards pass.
- **Human Review Status**: Pending review.
- **Git Hash**: 25a49b0

## [2026-10-26 13:23 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Fix a defect seen running T37 on 2026-10-19: a locked roster kept its
  tick-boxes for members, with no action behind them, and a forced bulk sign-up there answered
  "Sign-ups open when the event is published." (SK, 2026-10-26).
- **Sections/Files Affected**: apps/events/services/roster.py (`selectable`: a captain in any
  state, or a member while the event is published, the bulk bar's own condition);
  templates/events/detail.html (slot boxes, the day's select-all and the bulk bar only when
  selectable; the day heading stays as text); static/css/app.css (`.roster.noselect` drops the
  indent kept for a tick-box); apps/events/views_slots.py (the bulk refusal says why per state:
  draft, locked, finished, canceled); apps/events/tests/test_roster.py (a member on a locked
  roster sees nothing to tick, a captain still does, and the refusal names the lock).
- **Nature of Contribution**: Code edit, reproduced first (the test failed on the boxes). After:
  437 application tests pass; the member's accessibility sweep and the roster's browser checks
  pass in Chromium and WebKit; a locked roster as a member checked by eye; lint, format and the
  three guards pass.
- **Human Review Status**: Pending review.
- **Git Hash**: 8237132

## [2026-10-26 13:30 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Fix a defect found running T38 step 3 on 2026-10-21: a member saving their
  own callsign whose FCC name differs from theirs got the standing "Is this you?" question and
  also the flash written for whoever sets it for them, about the member in the third person
  (SK, 2026-10-26).
- **Sections/Files Affected**: apps/accounts/views_members.py (`member_edit`: the pending
  callsign's flash only when someone else saved it; one warning about one fact, NAF
  2026-09-22); apps/credentials/tests/test_uls.py (the member's own save shows the question and
  not the flash; the advisor saving it for them still gets the flash).
- **Nature of Contribution**: Code edit, reproduced first (the test failed on the member's own
  save without the fix). After: 437 application tests pass; lint, format and the three guards
  pass.
- **Human Review Status**: Pending review.
- **Git Hash**: 8eb146a

## [2026-10-26 13:34 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Fix a defect found running T43 step 1 on 2026-10-21: on Settings, a typed
  time zone that was refused was also described as "The saved value … is not a known zone",
  though nothing was saved (SK, 2026-10-26).
- **Sections/Files Affected**: templates/ops/settings.html (the saved-value warning only on a row
  with no refusal, so it describes the stored value and not what was just typed);
  apps/ops/tests/test_settings_and_privacy.py (a refused zone shows the refusal and not the
  saved-value line, and is not stored).
- **Nature of Contribution**: Code edit, reproduced first (the test failed on the old
  template). After: 438 application tests pass; lint, format and the three guards pass.
- **Human Review Status**: Pending review.
- **Git Hash**: ac7c2a7

## [2026-10-26 13:39 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Fix a defect found running T38 step 5 on 2026-10-21: a license set by hand
  read "Set by a sysadmin, Canada. Set by Ada N0CAL: …" on the member's Edit page and profile
  (SK, 2026-10-26).
- **Sections/Files Affected**: apps/credentials/models.py (`source_label`: an override reads
  "set by hand", with the country); templates/accounts/member_edit.html and member_detail.html
  (the second sentence names who and why: "By <name>: <reason>"); apps/credentials/tests/
  test_uls.py (both pages read "Set by hand, Canada. By …" and say "Set by" once).
- **Nature of Contribution**: Code edit, reproduced first (the test failed on the doubled
  wording). After: 438 application tests pass; lint, format and the three guards pass.
- **Human Review Status**: Pending review.
- **Git Hash**: 4781d64

## [2026-10-26 13:45 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Fix a defect found running T51 step 3 on 2026-10-21: with a passkey on the
  account, Confirm Access put Use a passkey beside Confirm, where the sign-in page stacks it
  full width beneath (SK, 2026-10-26).
- **Sections/Files Affected**: templates/allauth/elements/button.html (a `wide` tag gives the
  library's control the site's `wide` class); templates/account/reauthenticate.html (Confirm and
  the passkey button take it); static/css/app.css (`.libctl.wide`: a 1rem gap as on sign-in, and
  no wider than the field above it); tools/a11y/test_confirm_access_layout.py (new: the two
  buttons share an edge and a width, the passkey is beneath, and both are as wide as the
  password field; measured in a browser with a passkey on the account).
- **Nature of Contribution**: Code edit, reproduced first (measured side by side, and the new
  test failed). After: the new test and the full accessibility sweep pass in Chromium and
  WebKit; the result compared by eye; 438 application tests; lint, format and the three guards.
- **Human Review Status**: Pending review.
- **Git Hash**: 2b736d4

## [2026-10-26 13:55 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Fix a defect found on the 2026-10-23 contact sheet: a card's last element
  added its bottom margin to the card's padding, so cards ended unevenly; on the profile the
  Email card had visibly more space under its last line than License (SK, 2026-10-26).
- **Sections/Files Affected**: static/css/app.css (`.card > :last-child` has no bottom margin,
  beside the existing first-child rule; the address list and the levels list drop the last
  item's bottom padding, the mirror of their first-item rules); tools/a11y/test_card_spacing.py
  (new: on the profile and Edit profile no card has more space under its last text or control
  than its padding, measured in a browser).
- **Nature of Contribution**: Code edit, reproduced first (the test failed on six profile cards
  and four on Edit profile; then on Email alone with only the card rule). A scan of every page
  the sweep visits went from 38 uneven cards to 8, all a margin nested inside the card's child
  (rich text, table wrappers), left for a follow-up. Before and after compared by eye on the
  profile. After: the accessibility folder (40) passes in Chromium and WebKit; 438 application
  tests; lint, format and the three guards.
- **Human Review Status**: Pending review.
- **Git Hash**: 36c08f3

## [2026-10-26 14:16 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Reconcile the requirements with beta batch 1: record SK's decision that an
  event shown in UTC shows each time once (SK, 2026-10-26).
- **Sections/Files Affected**: docs/REQUIREMENTS.md (addendum A9, FR-38 and §5.9; trailer);
  the body of the requirements unchanged.
- **Nature of Contribution**: Drafting, from the decision quoted in the entry. The three guards
  pass.
- **Human Review Status**: Reviewed and verified (SK approved A9's wording, 2026-10-26).
- **Git Hash**: d799ae0

## [2026-10-26 14:31 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Find why the accessibility job failed on pull request #8, and fix it (SK,
  2026-10-26).
- **Sections/Files Affected**: .github/workflows/ci.yml (the accessibility job compiles the
  club's message catalogue before the sweep, as the test job, tools/check.sh and the deploy
  already do).
- **Nature of Contribution**: Analysis and edit. The new Confirm Access layout check timed out in
  all three engines waiting for "Use a passkey": the catalogue is gitignored and the job never
  built it, so the button kept the library's "Use a security key". Reproduced locally by moving
  the compiled catalogue aside; with it compiled, the check passes in Chromium and WebKit. The
  three guards pass.
- **Human Review Status**: Reviewed and verified (SK approved the diagnosis and the fix).
- **Git Hash**: f9728a8

## [2026-10-26 15:37 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Fix a defect found reconciling on 2026-10-15 and again running T31 on
  2026-10-20: messages named a role by its stored key ("A observer place opened", "signed up as
  operator"), where the pages use the club's label (SK, 2026-10-26: the label goes in `role`).
- **Sections/Files Affected**: apps/events/services/notify.py (the reminder, the captains'
  cancellation notice, the removal and assignment notices); apps/events/services/waitlist.py (the
  offer); apps/events/services/lifecycle.py (the opening announcement); apps/events/views_member.py
  (the captains' role-changed notice, `old_role` and `new_role`): each passes `role_label(…)`.
  apps/comms/defaults.py (the waitlist offer reads "A place opened as {{ role }}", not "A {{ role }}
  place"); apps/events/tests/test_notify.py and test_phase2.py (the label in each message; one
  older assertion that checked for the lowercase key corrected).
- **Nature of Contribution**: Code edit, reproduced first (five assertions failed on the keys).
  After: 438 application tests pass; lint, format and the three guards pass.
- **Human Review Status**: Pending review.
- **Git Hash**: f233cf9

## [2026-10-26 15:50 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Fix a defect seen running T36 on 2026-10-19: the roster's eligibility
  reasons named a role, a member category and a credential by their stored keys ("operator is
  limited to: student") beside reasons that already used labels (SK, 2026-10-26).
- **Sections/Files Affected**: apps/events/services/eligibility.py (the under-18, category,
  license-class and credential reasons: the role's label, the categories' labels, and the
  credential in the roster's own words, `_credential_word`); apps/events/tests/test_phase2.py
  (the category and license reasons exactly; a new test for a slot rule's under-18 and credential
  reasons).
- **Nature of Contribution**: Code edit, reproduced first (both tests failed on the keys). After:
  439 application tests pass; lint, format and the three guards pass.
- **Human Review Status**: Pending review.
- **Git Hash**: 51bda08

## [2026-10-26 16:01 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Fix a defect found running T32 on 2026-10-20: the at-risk message, and
  nine other places found with it, named a slot's state ("Not viable", "At risk") where the
  roster says what the slot needs (FR-62); SK, 2026-10-26: the roster's words for every reader,
  captains included.
- **Sections/Files Affected**: apps/events/services/viability.py (`SlotStatus.needs`, the phrase
  finishing "the slot …", and `.word`, the roster cell's word; `needs_from_reasons` moved here
  from roster.py, which imports it); templates/events/token_cannot.html, confirm_cancel.html,
  confirm_remove.html, confirm_role.html (the warning says what the slot would need);
  apps/events/views.py (the cancel flash that repeated the page's own warning removed: it showed
  twice); apps/events/services/notify.py (the at-risk message and the captains' digest rows; the
  captains' cancellation notice); apps/events/views_member.py (the role-changed notice; the
  roster export's status column); apps/comms/defaults.py (the four templates reworded to read
  the phrase); apps/events/tests/test_status_words.py (new, every surface) and test_phase2.py.
- **Nature of Contribution**: Code edit, reproduced first (six tests failed on the state names;
  the cancel page counted two warnings). After: 444 application tests pass; lint, format and the
  three guards pass.
- **Human Review Status**: Pending review.
- **Git Hash**: 8238259

## [2026-10-26 16:07 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Fix three audit-log defects found running T29, T50 and T51 (2026-10-20/21):
  an unsubscribe recorded `preference.email` where the settings page records
  `preferences.changed`; a refused level raise recorded only the level asked for; and a level
  changed on the member page recorded `member.edited`, not the `groups.changed` the plan and
  FR-92 expect (SK, 2026-10-26, approving the plan's reading, T50 step 6).
- **Sections/Files Affected**: apps/comms/announce.py (`set_email_preference` records
  `preferences.changed`); apps/accounts/views_acting.py (`view.raise_refused` records `from`);
  apps/accounts/account.py (`save_account` sets the level through `set_groups`, which writes
  `groups.changed` with both sides, and leaves it out of `member.edited`);
  apps/comms/tests/test_announce.py, apps/accounts/tests/test_acting_view.py and test_members.py
  (one test each).
- **Nature of Contribution**: Code edit, each reproduced first (the three tests failed on the
  old records). After: 446 application tests pass; lint, format and the three guards pass.
- **Human Review Status**: Pending review.
- **Git Hash**: b12e353

## [2026-10-26 16:16 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Fix a defect found running T40 on 2026-10-21: the approvers' 30-day
  summary gave the notice window's last day as the agreements' expiry, and its link read
  "Open Access rosters" though it opens Approvals (SK, 2026-10-26).
- **Sections/Files Affected**: apps/comms/defaults.py (`agreement.expiry_summary`: "expiring
  within {{ days }} days", each date beside the name, "Open Approvals"); apps/credentials/
  services.py (`days` passed; `expires` kept for a club's own wording);
  apps/credentials/tests/test_phase4.py (the subject, the body and the link).
- **Nature of Contribution**: Code edit, reproduced first (the subject read "expiring 25
  November"). After: 447 application tests pass; lint, format and the three guards pass.
- **Human Review Status**: Pending review.
- **Git Hash**: dfdf226

## [2026-10-26 16:16 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Fix two defects on the guardian's form, found scripting T5 and T46
  (2026-10-19, 2026-10-21): the member's email help text described behaviour removed on
  2026-09-20 and the page told every minor to sign in "with the address above"; and a guardian
  who cleared that pre-filled field still gave the member the invitation's address (T46,
  reproduced 2026-10-26) (SK, 2026-10-26: both together).
- **Sections/Files Affected**: apps/accounts/views.py (the help text: blank means no sign-in
  until an address is added, and every message reaches the guardian);
  templates/accounts/accept_invitation_guardian.html (the intro: "their own address, if they
  have one"); apps/accounts/services.py (`admit_from_invitation` falls back to the invitation's
  address only when the form gave none, not when it gave a blank one);
  apps/accounts/tests/test_phase7.py (the page's words, and a cleared field leaving the member
  no address).
- **Nature of Contribution**: Code edit, reproduced first (the test failed on the words, then
  on the address the account was given). After: 447 application tests pass; lint, format and
  the three guards pass.
- **Human Review Status**: Pending review.
- **Git Hash**: 9302767

## [2026-10-26 16:20 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Before batch 2 is pushed, cite scenarios rather than the private tracker's
  issue numbers, as this repository does (SK, 2026-10-26).
- **Sections/Files Affected**: ai/ai_usage_log.md (two of today's entries); apps/accounts/tests/
  test_phase7.py (one comment). The earlier commits' diffs on this branch still show the
  numbers; the files no longer do.
- **Nature of Contribution**: Edit.
- **Human Review Status**: Reviewed and verified (SK chose a correcting commit over a rewrite).
- **Git Hash**: 7166ab7

## [2026-10-26 16:49 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Reconcile the requirements with beta batch 2: record SK's decision that a
  slot's state reaches every reader, captains included, as what it needs (SK, 2026-10-26).
- **Sections/Files Affected**: docs/REQUIREMENTS.md (addendum A10, FR-73 and FR-62; trailer);
  the body of the requirements unchanged.
- **Nature of Contribution**: Drafting, from the decision recorded in the entry; both quotations
  checked word for word against the requirements. The three guards pass.
- **Human Review Status**: Reviewed and verified (SK approved A10's wording, 2026-10-26).
- **Git Hash**: 8529bd4

## [2026-10-26 17:16 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Fix a defect found running T40 step 4 on 2026-10-21: `club_import
  --resign-by` did nothing once the deploy had imported the new agreement version, so a
  re-sign date could only be set in the admin (SK, 2026-10-26: the date becomes configuration).
- **Sections/Files Affected**: apps/ops/management/commands/club_import.py (a re-sign date is
  applied after the version is settled, from the agreement's own `resign_by` in club.yaml, else
  --resign-by where a republished version has none; each date set is reported; a version 1 is
  reported and left alone; docstring); config/club.example.yaml (the key, commented);
  apps/ops/tests/test_health_and_import.py (the deploy order, the YAML date, the option on an
  unchanged file, and the configuration's date standing).
- **Nature of Contribution**: Code edit, reproduced first (the test failed without the fix).
  After: 448 application tests pass; lint, format, the three guards and the migration check pass.
- **Human Review Status**: Pending review.
- **Git Hash**: b0f109e

## [2026-10-26 17:38 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Fix a defect found running T44 step 1 on 2026-10-21 (generic club): the
  privacy notice ARCOps ships as its example did not say where the data is held (FR-101)
  (SK, 2026-10-26).
- **Sections/Files Affected**: config/club.example.yaml (a "Where it is" section, worded as a
  placeholder a club replaces); apps/ops/tests/test_settings_and_privacy.py (the shipped notice's
  sections, in order, and the placeholder).
- **Nature of Contribution**: Drafting and code edit, reproduced first (the test failed on the
  missing section). After: 449 application tests pass; lint, format and the three guards pass.
- **Human Review Status**: Pending review.
- **Git Hash**: 4342eca

## [2026-10-26 17:55 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Fix a defect found scripting T22 on 2026-10-21: an address's kind followed
  the student category's domain while the agreement rule read the trusted domains, so a club
  whose two settings differed could never prove an institution address (SK, 2026-10-26).
- **Sections/Files Affected**: apps/ops/config.py (`institution_domains`, moved here from
  credentials/views.py: the trusted domains, else a category's; `institution_email_domain`, the
  field's label, is its first); apps/accounts/addresses.py (`kind_for` checks every institution
  domain); apps/credentials/views.py (imports it); apps/credentials/tests/test_phase4.py (two
  trusted domains, a category domain that loses to them, and the fallback).
- **Nature of Contribution**: Code edit, reproduced first (the test failed on the address's
  kind). After: 450 application tests pass; lint, format and the three guards pass.
- **Human Review Status**: Pending review.
- **Git Hash**: 07bb7be

## [2026-10-26 17:58 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Fix a defect found running T34 step 1 on 2026-10-20: push devices were
  listed by the user agent cut to 60 characters, which on a Mac stops before the browser's
  name, so every device read the same (SK, 2026-10-26).
- **Sections/Files Affected**: apps/accounts/models.py (`PushSubscription.device_label`,
  "Chrome on macOS", from the stored user agent by ordered checks; no migration, the raw string
  kept); templates/accounts/member_edit.html (the label); apps/comms/tests/test_push.py (eleven
  real user agents, an unrecognised one, and the profile listing).
- **Nature of Contribution**: Code edit, reproduced first (the test failed on the missing
  label). After: 451 application tests pass; lint, format, the three guards and the migration
  check pass.
- **Human Review Status**: Pending review.
- **Git Hash**: 369e149

## [2026-10-26 18:04 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Fix a defect found fixing the signed-out "Cannot make it?" page on
  2026-10-26: its Keep it led to My schedule, which asks for a sign-in, so a member who only
  wanted their slot was never told nothing changed (SK, 2026-10-26).
- **Sections/Files Affected**: templates/events/token_cannot.html (Keep it to `?kept=1`);
  apps/events/views.py (`cannot_by_token` shows the reminder link's own confirmation page in a
  kept state; nothing recorded, attendance not confirmed); templates/events/token_confirmed.html
  (Nothing changed, "you are still down as"); apps/events/tests/test_notify.py.
- **Nature of Contribution**: Code edit, reproduced first (the test failed on the link). After:
  452 application tests pass; lint, format and the three guards pass.
- **Human Review Status**: Pending review.
- **Git Hash**: b2122c0

## [2026-10-26 18:11 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: A level's description built from its permissions starts with a capital
  letter; a level the club configured keeps its own sentence.
- **Sections/Files Affected**: apps/ops/groups.py (summary_of); apps/ops/tests/test_groups_page.py
  (new test).
- **Nature of Contribution**: Code generation (fix and test), reproduced first (the test failed on
  the lowercase sentence). After: 453 application tests pass; lint, format and the club-neutral
  guard pass.
- **Human Review Status**: Reviewed and verified
- **Git Hash**: 0db6aa4

## [2026-10-26 18:34 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: club_import applies the configured permission levels to levels the
  migrations made: a level takes the file's capabilities unless it was changed on the Permission
  levels page (its group.capabilities_changed audit row), and every change is named in the
  import's output (SK chose this over reporting only, 2026-10-26).
- **Sections/Files Affected**: apps/ops/groups.py (sync, _diff); apps/ops/management/commands/
  club_import.py (prints each level change); apps/ops/tests/test_health_and_import.py (three tests).
- **Nature of Contribution**: Code generation, reproduced first (two tests failed on main's
  behaviour). After: 456 application tests pass; lint, format and the club-neutral guard pass;
  the W3USR overlay on a fresh install changes no level.
- **Human Review Status**: Reviewed and verified
- **Git Hash**: 967ae87

## [2026-10-26 18:41 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: While "Is this you?" awaits the member's answer, the License card shows no
  license, as FR-16 says the callsign counts for nothing until then (SK, 2026-10-26). A callsign
  the FCC has no record of yet keeps its "not checked against the FCC yet" line (FR-4, FR-102).
- **Sections/Files Affected**: apps/accounts/views_members.py (_standing); apps/credentials/tests/
  test_uls.py (new test).
- **Nature of Contribution**: Code edit, reproduced first (the test failed on the card). After:
  457 application tests pass; lint and format pass; T38 locally on W3USR 17 pass, 0 fail.
- **Human Review Status**: Reviewed and verified
- **Git Hash**: 0ef9290

## [2026-10-26 18:46 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Reconcile after Milestone 3: record SK's decision on how the import treats
  permission levels as technical addendum entry A6 (TR-42), the requirements' bodies unchanged.
- **Sections/Files Affected**: docs/TECHNICAL_REQUIREMENTS.md (addendum A6, and the addendum's
  attribution line).
- **Nature of Contribution**: Draft (addendum entry); TR-42 quoted word for word; the club-neutral
  and requirement-identifier guards pass.
- **Human Review Status**: Reviewed and verified (SK approved A6's wording, 2026-10-26)
- **Git Hash**: 7f17a82

## [2026-10-26 19:13 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: FR-110: a member edits their note to the captains after signing up, on a
  published roster only (FR-44; SK, 2026-10-26); the captains' digest dates a note by when it was
  last changed, so one changed inside the 48 hours before the slot rides along.
- **Sections/Files Affected**: apps/events/models.py (SignUp.note_at) and migration 0007;
  apps/events/views_member.py (signup_note); apps/events/urls.py; apps/events/services/notify.py
  (the 48-hour rule); templates/events/_slot_body.html (the member's note form); static/css/app.css
  (form.my-note); apps/events/tests/test_notify.py (two tests).
- **Nature of Contribution**: Code generation, reproduced first (both tests failed). After: 459
  application tests pass; lint, format, migration check and the three guards pass; accessibility
  sweep in Chromium and WebKit passes; checked by eye at desk and phone width on demo data.
- **Human Review Status**: Reviewed and verified
- **Git Hash**: be39790

## [2026-10-27 18:50 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Django's Group admin changed a permission level without the audit row the
  import reads (TR-42, addendum A6), so the next import put the change back. Unregister it, so a
  level changes only on the Permission levels page.
- **Sections/Files Affected**: apps/accounts/admin.py (unregister Group);
  apps/ops/tests/test_groups_page.py (one test).
- **Nature of Contribution**: Code edit, reproduced first (the test failed without the change).
  Checked against the Django 5.2 docs (AdminSite.unregister; the custom-user admin example does
  the same) and against TR-42, A6, FR-92 and REQUIREMENTS §2.1. After: 460 application tests
  pass; lint and format pass.
- **Human Review Status**: Pending review
- **Git Hash**: 739c0a6

## [2026-10-27 19:10 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Beta users could not find how to confirm a member's institution address
  by hand (FR-126), which FR-27 needs before station or computer access is approved. Offer it on
  the Approvals row that FR-27 blocks, let whoever may confirm one list who is still waiting,
  and have the audit row say which proof the address holds.
- **Sections/Files Affected**: apps/credentials/views.py (decide takes the two address actions;
  the FR-27 message names the choice); templates/credentials/approvals.html (confirm or add on
  the blocked row); apps/accounts/views_members.py and templates/accounts/members.html (the
  Institution address filter); apps/accounts/addresses.py (address.confirmed records the proof);
  apps/credentials/tests/test_phase4.py and apps/accounts/tests/test_members.py (one test each).
- **Nature of Contribution**: Code generation, reproduced first (both tests failed on the old
  code). After: 462 application tests pass; lint and format pass; accessibility sweep in Chromium
  and WebKit passes; the new controls, which the demo data does not reach, checked with axe and
  by eye at desk and phone width in a throwaway check since deleted.
- **Human Review Status**: Pending review
- **Git Hash**: b2dd3f9

## [2026-10-27 19:30 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Beta users asked for a way to add slots after generating, and to set the
  number of operators as they do. Add a slot by hand on Manage › Slots, whether or not anyone has
  signed up, with its seats per role (FR-46, FR-47, FR-49). SK chose the scope (adding only;
  re-timing, splitting and merging a slot with people in it filed separately), seats starting
  from the club's defaults, and staying on Manage after adding.
- **Sections/Files Affected**: apps/events/views_manage.py (SeatFields shared with the generator;
  AddSlotForm; slot_add); apps/events/urls.py; templates/events/manage.html (the Slots card);
  apps/events/tests/test_manage.py (one test).
- **Nature of Contribution**: Code generation, reproduced first (the test failed on the old code).
  After: 463 application tests pass; lint, format, the three guards and the migration check pass;
  accessibility sweep in Chromium and WebKit passes; the form, clean and refused, checked with axe
  and by eye at desk and phone width in a throwaway check since deleted, which also found the
  form sharing field ids with the period and generator forms (fixed).
- **Human Review Status**: Pending review
- **Git Hash**: 5ee41f7

## [2026-10-27 19:32 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Found while checking the slot form with axe: the flash messages list carried
  role="status", which replaced its own role and left every message a list item in no list to a
  screen reader (axe, serious). Keep aria-live, drop the role.
- **Sections/Files Affected**: templates/base.html (the messages list);
  apps/ops/tests/test_interface.py (the flash message test reads the list's tag).
- **Nature of Contribution**: Code edit, reproduced first (the test failed before the change).
  After: 463 application tests pass; lint and the three guards pass; a page showing a message
  passes axe in Chromium and WebKit (a throwaway check since deleted; the sweep's pages show none).
- **Human Review Status**: Pending review
- **Git Hash**: ca1e9f1

## [2026-10-27 19:41 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Reconcile after the batch (Django's Group admin unregistered, an address
  confirmed from Approvals, a slot added by hand, the messages list's role): record as functional
  addendum entry A11 (FR-27, FR-126) that the address is also confirmed on the Approvals row, the
  requirements' bodies unchanged.
- **Sections/Files Affected**: docs/REQUIREMENTS.md (addendum A11, and the addendum's attribution
  line).
- **Nature of Contribution**: Draft (addendum entry); FR-27's superseded text and the beta user's
  report quoted word for word; the three guards pass.
- **Human Review Status**: Pending review
- **Git Hash**: b6bb5a9

## [2026-10-27 21:25 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: An address another account had confirmed was accepted, unconfirmed, when
  added to a second account, and a confirmation link was mailed to it (to the other account's
  owner); only confirming it was refused. Found by the new T7 scenario script; SK chose to fix the
  code rather than the plan (2026-10-27). Adding is now refused at once with the same message.
- **Sections/Files Affected**: apps/accounts/addresses.py (add refuses an address confirmed
  elsewhere, whether or not it confirms); apps/accounts/tests/test_addresses.py (one test).
- **Nature of Contribution**: Code edit, reproduced first (the test failed on the old code). Every
  caller of add checked: the join view finds an existing account first, and both invitation paths
  already catch the refusal. After: 464 application tests pass; lint, format and the three guards
  pass; T7 locally 61 pass, 0 fail on W3USR and generic.
- **Human Review Status**: Pending review
- **Git Hash**: 095e378

## [2026-10-28 10:29 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: A card's first and last lines sit at its padding,
  with no margin from a form's hidden fields above the heading, or from a table or paragraph one
  level down whose margin collapsed through its parent (a message, Decisions taken, Scheduled
  jobs, the template preview).
- **Sections/Files Affected**: static/css/app.css (a card's first visible child has no top
  margin, replacing the h2-only rule; a table in its wrapper, a message's last line and rich
  text's last paragraph drop their bottom margin as a card's last element);
  templates/accounts/member_edit.html and _account_form.html (the account form is the card itself
  rather than a stack inside a section, which kept its heading's margin; the unused form_class
  option removed); tools/a11y/test_card_spacing.py (extended to the pages both issues name,
  checks the space above the first line too, and measures text itself so a paragraph's last
  line is not mistaken for a margin).
- **Nature of Contribution**: Code edit, test first (the extended check failed on the old CSS in
  Chromium and WebKit, and found the Details and Notifications cards beyond the issues). After:
  the check passes in both; tools/check.sh passes apart from the PDF test (passes with the
  Homebrew library path on pytest) and three Firefox tests that fail on unchanged main too
  (Firefox does not launch on this Mac; CI covers it). Contact sheets before and after: only
  the intended pages changed (others differ by clock times, port and tokens).
- **Human Review Status**: Partially reviewed (SK compared the before and after screenshots)
- **Git Hash**: 9282b21

## [2026-10-28 10:52 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: On the slot page, labels above their fields, one
  field width, a gap between forms and the captain controls in one card headed Captain; on
  Manage event and elsewhere, a row's inputs kept level when a label wraps.
- **Sections/Files Affected**: static/css/app.css (a row of label-and-input fields aligns on the
  last baseline, so the text in its inputs is level whatever height an engine draws a select;
  rows with help, checkboxes or an error stay top-aligned; a row on a slot is one field wide;
  the my-note margin, a workaround for the missing gap, removed);
  templates/events/_slot_body.html (Change role to, Join the waitlist as, Control operator and
  Sign someone up as stacked fields, Sign someone up's role select given a visible label, each
  section's forms in a stack, the captain controls in a card); tools/a11y/test_form_layout.py
  (new: labels above their fields, and a row's inputs level, on Manage event and the slot page).
- **Nature of Contribution**: Code edit, test first (the new check failed on the old code in
  Chromium). The issue's align-items: end was tried first and dropped: WebKit draws a select
  shorter than a text box, which left selects 21 to 25 px low. After: the check and the card
  spacing check pass in Chromium and WebKit; tools/check.sh passes apart from the PDF test
  (passes with the Homebrew library path on pytest) and three Firefox tests that fail on
  unchanged main too. The scenario scripts that use these controls find them by unchanged
  label text; not run. Contact sheets before and after: only Manage event, the slot page and
  the password form's row changed (others by clock times, ports and tokens).
- **Human Review Status**: Partially reviewed (SK compared the before and after screenshots)
- **Git Hash**: 7fcbd75

## [2026-10-28 11:06 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Members scrolled sideways at desktop width. Long
  addresses wrap in the Email column, and the sweep's sideways check runs at desktop width too
  (SK, 2026-10-28).
- **Sections/Files Affected**: apps/ops/templatetags/labels.py (breakable_address: an address
  may wrap before its @ and dots, escaped first); apps/ops/tests/test_labels.py (its test);
  templates/accounts/members.html (the Email column uses it); tools/a11y/test_axe.py (a page
  that scrolls sideways fails at either width).
- **Nature of Contribution**: Code edit, test first (the widened sweep failed on /members/ for
  officer and advisor, and on no other page). overflow-wrap: anywhere was tried first and
  dropped: the table starved the column into "ada@ex / ample.or / g". After: the sweep passes
  for officer, advisor and sysadmin in Chromium and WebKit; with a long address added the page
  is 1280 px wide; tools/check.sh passes apart from the same PDF and Firefox tests as before.
- **Human Review Status**: Partially reviewed (SK saw the Members screenshot)
- **Git Hash**: 6495a27

## [2026-10-28 11:18 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: The Django admin's account page changed an account's
  level, gave it single capabilities, and made it a sysadmin, all without the club's audit row
  or Edit profile's guard. Those fields are dropped from the admin, so they change only on Edit
  profile and Permission levels (SK, 2026-10-28).
- **Sections/Files Affected**: apps/accounts/admin.py (Groups, User permissions and is_superuser
  off the change page, Groups off the add page, with the reason); apps/accounts/tests/
  test_flows.py (the admin test asserts none of them is offered).
- **Nature of Contribution**: Code edit, test first (the extended test failed on the old admin).
  Edit profile confirmed to keep the level (may_set_access, set_groups writing groups.changed)
  and the Sysadmin switch (audited in member.edited). A read-only count on dev found no account
  holding a capability directly. After: application tests pass apart from the PDF test; lint,
  format and the three guards pass.
- **Human Review Status**: Reviewed and verified (SK read the admin.py diff)
- **Git Hash**: 4f873db

## [2026-10-28 11:21 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Mail the sign-in library sends (password reset, address
  confirmation) had a -0000 Date and no link to the notification settings. It now gets the Date
  header and the small print every message from deliver() carries.
- **Sections/Files Affected**: apps/accounts/adapter.py (render_mail sets the Date header from
  _date_header and adds _small_print to the text and HTML parts); apps/comms/services.py
  (_small_print accepts no Outbox row, for mail that is never bulk); apps/accounts/tests/
  test_flows.py (the reset mail's Date offset and the settings link).
- **Nature of Contribution**: Code edit, test first (the extended test failed on -0000). After:
  application tests pass apart from the PDF test; lint, format and the three guards pass; the
  reset mail's text part read and ends with the settings link.
- **Human Review Status**: Pending review
- **Git Hash**: 808ebfe

## [2026-10-28 11:35 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: WebKit drew every single-line select as its own 23px button beside a 44px
  text box, ignoring the page's height, border and background (found 2026-10-28 while fixing
  the slot page's labels). Selects are now drawn by the page, with its own arrow.
- **Sections/Files Affected**: static/css/app.css (select:not([multiple]) with appearance none
  and a chevron in --muted, as a --chevron token per theme; forced colors give the system's
  select back); tools/a11y/test_form_layout.py (a select is as tall as a text box).
- **Nature of Contribution**: Code edit, measured first (WebKit's select stayed 23px under
  min-height and menulist-button; only appearance none drew it at 44px), test first (the check
  failed in WebKit on the old CSS). After: the check passes in Chromium and WebKit; screenshots
  in both engines, light and dark; tools/check.sh passes apart from the same PDF and Firefox
  tests as before. The CSP already allows data: images.
- **Human Review Status**: Pending review
- **Git Hash**: 5a3c331

## [2026-10-28 11:53 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Ship htmx 2.0.11 under the existing security policy,
  configured from a meta tag, ahead of its first use in an issue.
- **Sections/Files Affected**: static/js/vendor/htmx.min.js (new: the npm package's file,
  integrity hash checked, unmodified); templates/base.html (htmx-config meta, script tag);
  static/css/app.css (indicator rules); static/sw.js (in the shell, ops-shell-v6); NOTICE (htmx,
  0BSD); docs/TECHNICAL_REQUIREMENTS.md (addendum A7, TR-4 htmx adopted; body unchanged);
  docs/INTERFACE.md (In place, with htmx); tools/a11y/test_axe.py (every page loads htmx);
  tools/a11y/test_htmx.py (new: the five settings, and no injected style).
- **Nature of Contribution**: Code and documentation; the htmx file is third-party, fetched and
  verified, not written. After: the sweep and the settings test pass in Chromium and WebKit;
  contact sheets before and after match apart from run-to-run regions; tools/check.sh passes
  apart from the same PDF and Firefox tests as before. No CSP console check yet: the policy is
  set by the server, so that is checked on dev.
- **Human Review Status**: Reviewed and verified (SK read the addendum entry and the INTERFACE section)
- **Git Hash**: fed32ae

## [2026-10-28 12:24 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Acting in the roster's slot dialog took you to the slot's
  own page. Now the dialog is filled by htmx, each action comes back into it, and the roster
  cell behind it updates.
- **Sections/Files Affected**: apps/events/views_slots.py (slot_detail answers HX-Request with
  the slot and its roster cell out of band, Vary: HX-Request; roster_or_slot); apps/events/
  views.py and views_manage.py (sign_up and Close/Reopen slot return to the slot from the
  dialog); apps/events/services/roster.py (cell_for gives the day); apps/ops/middleware.py (new:
  an htmx redirect anywhere but a slot becomes a full page load) and config/settings/base.py;
  templates/_messages.html and events/_roster_cell.html (new, taken out of base.html and
  detail.html); templates/events/_slot_body.html (forms boosted in the dialog, except I cannot
  make it and Change role); templates/events/detail.html (slot link hx-get, dialog target);
  static/js/app.js (the hand-written fetch removed; open, focus, fall back, close);
  apps/events/tests/test_roster.py and tools/a11y/test_slot_dialog.py (new).
- **Nature of Contribution**: Code generation and edit, with tests; one fix found by T20 (focus
  back on the slot's link after Escape, since the answer replaces the cell). After: application
  tests pass apart from the PDF test; the dialog test passes in Chromium and WebKit; the sweep
  passes; scenarios T11 to T16, T20, T26 and T36 on the generic club match the code before an issue,
  with the one date check in T12 failing either way.
- **Human Review Status**: Pending review
- **Git Hash**: 8f86ee0

## [2026-10-28 12:49 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: CI failed on 43b1f91 and 5796eb5: at 1280px, on CI's fonts, Members, the
  archive and Access rosters scrolled sideways (the issue's new desktop check). A sort link's
  screen-reader words, positioned absolutely, were placed against the page rather than the
  table's scroll box, and widened the page.
- **Sections/Files Affected**: static/css/app.css (.table-wrap is the containing block).
- **Nature of Contribution**: Analysis (CI log, then reproduced locally by forcing wider fonts
  and listing what passed the window's edge) and a one-line edit. After: six wide-table pages fit
  at 1280px under Verdana, Courier New and Georgia in Chromium and WebKit; tools/check.sh as
  before.
- **Human Review Status**: Pending review
- **Git Hash**: 09f335c

## [2026-10-30 13:31 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Adopt Tailwind CSS 4.3.3 for utility classes, incrementally beside
  app.css (technical addendum A8): pinned standalone build, tw: prefix, theme from app.css's
  tokens, build.css committed and checked in CI.
- **Sections/Files Affected**: tools/tailwind.sh, static/css/tailwind.css, static/css/build.css
  (new); static/css/app.css (wrapped in the components layer, header); templates/base.html
  (links build.css); static/sw.js (caches it, cache v7); tools/check.sh, tools/check_interface.sh
  (freshness check, nothing after the layer); .github/workflows/ci.yml; .gitignore; NOTICE;
  docs/INTERFACE.md ("Utility classes"); docs/TECHNICAL_REQUIREMENTS.md (A8).
- **Nature of Contribution**: Code generation and documentation, from Tailwind's documentation
  (fetched through Context7) and its v4.3.3 release. Found on the way: unprefixed utilities
  collide with app.css's .inline, .hidden, .outline and others, hence the prefix; and Tailwind's
  optimizer gives color-mix() a first-color fallback, hence app.css linked rather than imported.
  Verified: tw:block, tw:p-s4, tw:bg-brand and tw:text-h1 override app.css and resolve to its
  tokens in Chromium and WebKit; tools/check.sh shows only the four known local failures
  (Firefox does not launch here; the PDF test passes run directly).
- **Human Review Status**: Pending review
- **Git Hash**: 2fc63e7

## [2026-10-30 13:35 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Revert the Tailwind adoption (2fc63e7, f4785ec) at SK's direction: the
  interface stays on its own hand-written stylesheet, with no CSS framework.
- **Sections/Files Affected**: every file 2fc63e7 touched, back to c7fb55e (technical addendum A8
  removed before it was ever pushed; app.css out of its layer; build.css, tailwind.css and
  tools/tailwind.sh deleted). This log keeps the entry recording the adoption.
- **Nature of Contribution**: Revert (git revert, not a reset); the tree checked identical to
  c7fb55e apart from this log.
- **Human Review Status**: Pending review
- **Git Hash**: 61208ff

## [2026-10-30 13:51 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Typeface check, then adopting the result at SK's choice: Atkinson
  Hyperlegible Next, Regular and Bold, self-hosted, with tabular figures on times and tables.
- **Sections/Files Affected**: static/fonts/ (AtkinsonHyperlegibleNext-Regular.woff2,
  AtkinsonHyperlegibleNext-Bold.woff2, OFL.txt; new); static/css/app.css (@font-face, the font
  stack, tabular-nums on .when, .when1, .when2 and td); NOTICE; docs/INTERFACE.md ("Type").
- **Nature of Contribution**: Analysis (the font's OpenType features and digit advances read
  with fontTools; a contact sheet against the system face in Chromium and WebKit), then code
  and documentation. Verified: slashed zero and distinct I, l and 1; under tabular-nums every
  digit 632 units and every time the same rendered width at 400, 600 and 700 in both browsers;
  the files match the upstream repository's blob hashes; tools/check.sh shows only the four
  known local failures; before and after contact sheets of every page compared by eye.
- **Human Review Status**: Pending review
- **Git Hash**: f85f1d5

## [2026-10-30 14:00 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Type scale at SK's choice: five sizes (14/16/18/20/30 px) and two
  weights, every rule mapped onto them, kept by a guard; the smallest text up to small and the
  sidebar's group labels out of capitals.
- **Sections/Files Affected**: static/css/app.css (the --t-* values; 41 font-size and 28
  font-weight declarations mapped onto the tokens and 400/700; .navgroup without uppercase or
  tracking); tools/check_interface.sh (refuses any other size or weight); docs/INTERFACE.md
  ("Type": the scale and its uses).
- **Nature of Contribution**: Code (a mechanical mapping from SK's table), a guard, and docs.
  Verified: the guard fails a stray .8rem and 600 and passes otherwise; the accessibility sweep
  passes in Chromium and WebKit (Firefox does not launch on this Mac; CI runs it); contact
  sheets before and after the scale compared by eye.
- **Human Review Status**: Pending review
- **Git Hash**: f43789b

## [2026-10-30 14:14 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Color at SK's choices: one neutral surface, the club's tint only
  on what can be acted on, and the club's color as a panel only on the sign-in page.
- **Sections/Files Affected**: static/css/app.css (--card and --side become one --surface,
  #f4f4f6 light and #181b20 dark; the info message, acting banner, Open tag, open slot state
  and current step lose the club-tinted fill and keep a club-colored edge or word; the footer
  becomes the surface under a rule, its small print in the muted color; the header comment);
  docs/INTERFACE.md ("Color").
- **Nature of Contribution**: Code and documentation. Verified: the guards pass; the
  accessibility sweep, contrast included, passes in Chromium and WebKit (Firefox does not
  launch on this Mac; CI runs it); contact sheets before and after compared by eye.
- **Human Review Status**: Pending review
- **Git Hash**: 8de7dea

## [2026-10-30 14:25 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Shape: corners by hierarchy, and a card only for a thing that
  stands on its own; every other part of a page a section under a rule.
- **Sections/Files Affected**: static/css/app.css (--radius replaced by --r-field 4px,
  --r-button 6px, --r-card 8px across 22 rules, the pill tag-button squared; .section, sharing
  the card's first- and last-line rules); 42 sections in 20 templates moved from .card to
  .section (Manage, the event page, single-form pages, Settings, Status and others; the
  profile pages are left for an issue); tools/check_interface.sh (refuses any other radius);
  tools/a11y/test_card_spacing.py (measures sections too); docs/INTERFACE.md ("Shape").
- **Nature of Contribution**: Code, a classification of the 81 cards by the issue's rule (kept:
  list items, highlighted results and notices, the Captain card, the Danger zone, the message
  preview), a guard, docs. Verified: the guard fails a 999px radius; application tests pass;
  the accessibility sweep passes in Chromium and WebKit (Firefox does not launch here; CI runs
  it); contact sheets before and after compared by eye.
- **Human Review Status**: Pending review
- **Git Hash**: 898518b

## [2026-10-30 15:05 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: The club color, as the redesign's color rules amended it: its primary roles mixed in oklab,
  the AA check extended to every pair they make, the TR-5 addendum, and Material 3 mapped onto
  this stylesheet's terms.
- **Sections/Files Affected**: static/css/app.css (the three role mixes from srgb to oklab);
  apps/ops/config.py (contrast(), an oklab mix, ROLE_MIXES and role_contrasts(); accent_color()
  refuses a color any of whose pairs is under 4.5:1); apps/ops/tests/test_shell.py (a borderline
  grey refused; the stylesheet's mixes and ROLE_MIXES are one list); docs/TECHNICAL_REQUIREMENTS.md
  (A8); docs/INTERFACE.md ("Material 3, in our terms").
- **Nature of Contribution**: Code, tests and documentation. Mixed in oklab rather than the
  issue's oklch: with a nearly neutral partner oklch would turn the club's hue toward the dark
  page's blue, and oklab keeps the Python port exact. Pico's end of maintenance read from its
  repository (archived 2026-10-04, README) before it was written down. Verified: the Python mixes
  equal the browser's pixels in Chromium and WebKit for three colors (WebKit one unit off once);
  tools/check.sh shows only the four known local failures.
- **Human Review Status**: Pending review
- **Git Hash**: 92b13d7

## [2026-10-30 15:08 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: What the label work left after the redesign's type and color: labels at the regular weight, and Material 3's
  state layers in CSS.
- **Sections/Files Affected**: static/css/app.css (one state-layer rule for buttons, menu entries,
  icon buttons, the filter toggle, roster slot links and tag-buttons, replacing seven per-control
  hovers and brightness filters, and adding a pressed state; form labels at 400; the header
  comment); docs/INTERFACE.md (Color's wording; state layers in the Material 3 table).
- **Nature of Contribution**: Code and documentation. Verified: in Chromium and WebKit the painted
  color of a solid button, an outlined button and a menu entry darkens or veils on hover and
  more on press, a link-like button does not, and labels compute at 400; tools/check.sh shows
  only the four known local failures.
- **Human Review Status**: Pending review
- **Git Hash**: ac8d070

## [2026-10-30 15:17 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Without the roster's density (which goes with an issue): label/value
  details, the profile as sections, and desktop density for tables.
- **Sections/Files Affected**: static/css/app.css (.dl a two-column grid from 40rem with labels at
  the regular weight in the muted color; .table rows .35rem instead of .55rem);
  templates/accounts/member_detail.html, member_edit.html and _account_form.html (19 cards
  become sections; the highlights and both Danger zones stay cards).
- **Nature of Contribution**: Code. Verified: tools/check.sh shows only the four known local
  failures; contact sheets compared by eye (a member's own page 1950 to 1547 px tall, Edit
  profile 3060 to 2821 px); scenario scripts T06 40/0 and T07 61/0 locally.
- **Human Review Status**: Pending review
- **Git Hash**: 738535d

## [2026-10-30 15:30 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Home opens on what you do next, for a member, a captain, and
  somebody signed up for nothing; the greeting goes.
- **Sections/Files Affected**: apps/ops/views.py (the next slot and its one action, the other
  slots, open slots per upcoming event in one query, an invitation when you hold none, the next
  event a captain runs with its coverage); templates/ops/dashboard.html; apps/events/services/
  roster.py (the cell-to-count mapping at module level, and coverage(), the roster's counts
  without building the roster); apps/events/tests/test_roster.py (three Home tests);
  apps/accounts/tests/test_signin_messages.py (the sidebar, not a greeting, names you).
- **Nature of Contribution**: Code and tests. Found on the contact sheet and fixed: the member's
  open count left out setup slots, so the officer's Home showed 44 open beside 46; both now
  count as the roster does, and a test holds them equal. Verified: application tests pass;
  tools/check.sh shows only the known local Firefox failures; the scenario scripts T06, T11 to
  T14 and T17 pass locally, T17 with its new step 4.
- **Human Review Status**: Pending review
- **Git Hash**: f3ff20d

## [2026-10-30 15:43 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Middle-dot strings become what they are, and My Sked is one name.
  (The all-caps menu label went with the issue's scale.)
- **Sections/Files Affected**: 18 templates (accounts: _addresses, invitations, member_detail,
  member_edit, mentors; comms: announcements, my_messages; credentials: agreements, approvals;
  events: _slot_body, adults, confirm_bulk_cancel, confirm_remove, detail, manage, my_schedule;
  ops: dashboard, status); apps/comms/tests/test_push.py and apps/events/tests/test_roster.py
  (the new wording).
- **Nature of Contribution**: Editing, by the issue's rule: a dot stays only between items of one
  kind in a short run (links, counts, an event's two zones, the footer, the signed PDF); jammed
  pairs became sentences, commas or separate lines, and a slot's place reads "Run at Club
  station". Left for an issue: the sidebar's name and callsign, the roster cells and its key.
  Verified: tools/check.sh shows only the four known local failures; scenario scripts T06, T08,
  T11 to T13, T34, T38 and T46 pass locally after following the wording; contact sheet compared.
- **Human Review Status**: Pending review
- **Git Hash**: 3c96e30

## [2026-10-30 16:12 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Stages 1 and 2: runs of open hours on the roster fold into one row,
  after checking the design against FR-51, FR-55, FR-62, FR-65, FR-85, FR-95, FR-116 and TR-4.
- **Sections/Files Affected**: apps/events/services/roster.py (Fold; _fold_runs: three or more
  whole rows, every slot open, breaking at an occupied slot, a change of kind, a gap or the
  day's end; a run ending at midnight ends at 24:00; build(open_fold=...)); apps/events/views.py
  (?open=); templates/events/detail.html (the fold row, its hours hidden after it);
  static/js/app.js (Show them opens in place; the run's box selects its slots);
  static/css/app.css (the fold across every position; print shows every hour);
  apps/events/tests/test_roster.py (five tests).
- **Nature of Contribution**: Design and code. Not a <details>, as the issue suggested: FR-116's
  roster is an ARIA table, and details and summary take no ARIA roles, so rows inside one would
  leave the table. A fold is a row of its own with a link, which works without JavaScript.
  Verified: tools/check.sh shows only the four known local failures and one announcement test
  that fails under parallel load and passes alone (three times); the demo roster is 5,860 px
  tall on a phone before and 2,147 px after (desktop 3,827 to 1,500).
- **Human Review Status**: Pending review
- **Git Hash**: c25f3d6

## [2026-10-31 10:46 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Stage 3: UTC as the roster's axis, and UTC first on every page (SK's
  choice, recorded as functional addendum A12).
- **Sections/Files Affected**: apps/events/services/roster.py (UTC leads by default; rows and
  folds carry unlabelled strings for the grid, a row naming its zone only after a change of
  clocks; a column count); templates/events/detail.html (the time column headed UTC, the
  event's zone a column of its own, no Lead with link); static/css/app.css (the two-zone
  columns; narrow screens still stack); apps/events/templatetags/times.py (when: UTC first);
  apps/events/services/mentors.py and templates/accounts/mentors.html (UTC first);
  apps/events/views.py, views_slots.py, urls.py (the zone switch removed);
  apps/events/tests/test_roster.py (the axis, a change of clocks, no switch);
  tools/a11y/test_roster_rows.py (the zone column); docs/REQUIREMENTS.md (A12).
- **Nature of Contribution**: Code, tests and the addendum entry. A12 says what is built: every
  page leads with UTC; mail is not yet changed. Verified: tools/check.sh shows only the four known
  local failures; every scenario script run locally, the failures left being data one script
  leaves for another (T31's advisor count, T44's sysadmins, T22's audit rows) rather than code.
- **Human Review Status**: Pending review
- **Git Hash**: 40b50f6

## [2026-10-31 10:59 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Stage 4: the coverage strip above the roster, and the key as a list
  beside it.
- **Sections/Files Affected**: apps/events/services/roster.py (_strip: a line a day, a mark per
  time span, the most urgent state across positions, linking to the hour or through its fold, the
  whole event under Problems only; rows' anchors); templates/events/detail.html (the strip
  beside the key; the key's marks; anchors on each row's time); static/css/app.css (the strip
  and the key, stacking on narrow screens); apps/events/tests/test_roster.py (two tests).
- **Nature of Contribution**: Design and code. Each state is a symbol as well as a color (FR-62):
  an empty box open, ! needs, ✓ covered, – closed; "○" read as the letter O in the club's
  typeface, so open is an empty box. The strip is aria-hidden with its links out of the tab order,
  where an issue had asked for a word per mark for screen readers: the roster below says every slot's
  state in words (FR-116), and forty-eight links ahead of it would be noise. Verified:
  tools/check.sh shows only the four known local failures; the accessibility sweep passes in
  Chromium and WebKit; contact sheets at desktop and phone width looked at.
- **Human Review Status**: Pending review
- **Git Hash**: 2b121cd

## [2026-10-31 11:09 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Stage 5: a person on the roster reads one way, the role with marks
  rather than a string of middle dots; the sidebar's name likewise.
- **Sections/Files Affected**: apps/events/services/roster.py (a badge is a mark and its word);
  templates/events/_roster_cell.html (the role, then S, I and CO, confirmed or checked in, each a
  mark with its word for a screen reader; reminders off in words); templates/events/detail.html
  (the key lists every mark); templates/base.html (the sidebar's "Cy N0CAN"); static/css/app.css
  (.mk); apps/accounts/tests/test_signin_messages.py.
- **Nature of Contribution**: Code. FR-65 asks for compact credential badges and FR-116 for a text
  name read out, so each is a short visible mark with its word, explained in the key. Verified:
  tools/check.sh shows only the four known local failures; the accessibility sweep passes in
  Chromium and WebKit; contact sheet looked at.
- **Human Review Status**: Pending review
- **Git Hash**: ef994d4

## [2026-10-31 11:17 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Stage 6: the roster's desktop density, which the label work left to the roster's, and
  the done-also-means checks for the whole of an issue.
- **Sections/Files Affected**: static/css/app.css (from 48rem, roster rows a little tighter; a slot
  keeps 2.75rem).
- **Nature of Contribution**: Code and verification. The accessibility sweep passes in Chromium
  and WebKit; a temporary check, not committed, served every page for seven roles under the
  production security policy (no violation) and without JavaScript (every page answers, and a
  folded run opens by its link); contact sheets: the demo roster 5,860 to 2,415 px on a phone,
  3,827 to 1,751 px on a desktop.
- **Human Review Status**: Pending review
- **Git Hash**: cc6e8d8

## [2026-10-31 11:27 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: /reconcile after the UI polish milestone (ARCOps c7fb55e..515be10):
  bring the requirements and interface rules into step with the seven interface issues of
  the redesign.
- **Sections/Files Affected**: docs/REQUIREMENTS.md (functional addendum A13: FR-65 and FR-95,
  folded runs, the coverage strip, the marks); docs/INTERFACE.md (the feedback rule's example no
  longer names a greeting Home dropped); templates/events/token_confirmed.html and
  apps/events/tests/test_notify.py (Open My Sked, the page's one name since an issue).
- **Nature of Contribution**: Analysis and edit. A13 quotes only SK's own words; the issue's text,
  drafted by Claude, is not quoted as his. The link's old name was a defect, fixed rather than
  written into the plan. Verified: the guards pass; test_notify passes.
- **Human Review Status**: Pending review
- **Git Hash**: 73a92e7

## [2026-10-31 11:39 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: CI's lint step failed on 0895153 (ruff format): fix it before the dev deploy.
- **Sections/Files Affected**: apps/events/tests/test_notify.py (one assert split in two).
- **Nature of Contribution**: Edit. Verified: ruff check and ruff format --check pass; test_notify, 14 passed.
- **Human Review Status**: Pending review
- **Git Hash**: c113b68

## [2026-10-31 11:56 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Fix a defect T17 found on dev: a canceled event's sign-ups stayed on Home and My Sked (with Check in) and in the weekly digest.
- **Sections/Files Affected**: apps/ops/views.py (Home), apps/events/views.py (My Sked), apps/events/services/notify.py (the weekly digest), apps/events/tests/test_roster.py (a test).
- **Nature of Contribution**: Analysis and code. Canceling an event sets its state and leaves its slots, so the three lists, which filtered only canceled slots, still showed them; the iCal feed already skipped them. Present since the first build. Verified: the new test fails without the fix and passes with it; full suite 480 passed; ruff and the guards pass.
- **Human Review Status**: Pending review
- **Git Hash**: 915da1d

## [2026-10-31 12:09 EDT]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: SK's two decisions of 2026-10-31: Home's Check in first in the tab order (FR-116), and mail leading with UTC.
- **Sections/Files Affected**: templates/ops/dashboard.html (the next slot straight under the heading, its title plain text, Open the roster after the action); apps/events/services/notify.py (mail_when: UTC first, the event's zone beside it; when_text and the digest through it; the reminder's subject in UTC); apps/events/services/lifecycle.py (the published announcement); apps/comms/defaults.py (the reminder's When: UTC line first); docs/REQUIREMENTS.md (A12 amended for mail); apps/events/tests/test_roster.py (two tests).
- **Nature of Contribution**: Code and edit. Before this, most notices gave a slot in the event's zone alone. Verified: both new tests fail without the change and pass with it; full suite 481 passed; ruff and the guards pass; T11 to T14, T17, T19, T31, T32, T34, T45 pass locally on the W3USR overlay.
- **Human Review Status**: Pending review
- **Git Hash**: ba666a9

## [2026-11-02 08:54 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Pages kept for offline reading (FR-96) loaded without styles, because the service worker pre-cached unhashed static names the servers never serve.
- **Sections/Files Affected**: static/sw.js (no pre-cached shell; static files with a manifest hash in their name are cached as they are fetched; unhashed names go to the network; cache version v6 to v7).
- **Nature of Contribution**: Analysis and code. Verified: the hash pattern matches every static name a server page and its stylesheet ask for (fonts included) and none of the unhashed ones; node --check passes; ruff, the guards and the application tests pass (the PDF test with the Homebrew library path). The offline behavior itself is checked on the development server before this reaches main.
- **Human Review Status**: Pending review
- **Git Hash**: b386259

## [2026-11-02 17:29 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Acceptance T17 step 4: Home for a member with no slots, checked by the application test rather than a fresh account on the server.
- **Sections/Files Affected**: apps/events/tests/test_roster.py (test_home_offers_the_next_events_open_hours_to_somebody_signed_up_for_nothing also requires the next event's title and Open the roster).
- **Nature of Contribution**: Code (a test assertion). Verified: the test passes against main; no application code changed.
- **Human Review Status**: Pending review
- **Git Hash**: 6c5a110

## [2026-11-02 20:40 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Acceptance T52 step 3 found Add position solid in a small side form on Manage; outlined at SK's word.
- **Sections/Files Affected**: templates/events/manage.html (the Add position button takes class "secondary", as Appoint captain beside it does).
- **Nature of Contribution**: Code (one class). Verified: tools/check_interface.sh passes; apps/events tests pass (96); T52 step 3 passes against it locally on the W3USR overlay (private repo, testing/runs/2026-11-02_203905-w3usr).
- **Human Review Status**: Pending review
- **Git Hash**: bbcfdf5

## [2026-11-02 20:43 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Acceptance T52 step 6: turning club mail off on the only address answered Problem; SK decided it is a warning, Careful.
- **Sections/Files Affected**: apps/accounts/views_addresses.py (the refusal is messages.warning); apps/accounts/tests/test_addresses.py (the refusal's level is asserted).
- **Nature of Contribution**: Code. Verified: apps/accounts tests pass (234); tools/check_interface.sh passes; T52 passes in full against it locally on the W3USR overlay, 16 of 16 (private repo, testing/runs/2026-11-02_204248-w3usr).
- **Human Review Status**: Pending review
- **Git Hash**: efbfbd3

## [2026-11-02 21:42 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Two Declutter issues SK picked: Know before you go without the outline's empty headings on the event page, and roster cells reading their state only.
- **Sections/Files Affected**: apps/events/views.py and templates/events/detail.html (the event page shows notify.drop_empty_sections of the text, the reminder's own function, and the section only when something is left); apps/events/services/roster.py and templates/events/_roster_cell.html (an open cell reads Open; its link is named "Open: sign up for <position>, <Ddd HH:MM> UTC"); apps/events/tests/test_roster.py (a test for each).
- **Nature of Contribution**: Code and tests. Verified: lint, format and the guards pass; application tests 484 passed; the accessibility sweep in Chromium and WebKit 48 passed, 1 skipped (Firefox skipped at SK's word: it would not launch on this Mac, "Could not find profile folder"); acceptance T11 to T14 pass locally against it (private repo, testing/runs/2026-11-02_214145-w3usr).
- **Human Review Status**: Pending review
- **Git Hash**: e116910

## [2026-11-02 21:51 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: An opening announced twice when two runs of openings_announce overlapped; the waitlist's offer and expiry share the pattern.
- **Sections/Files Affected**: apps/events/services/lifecycle.py (announce_openings claims an opening in one conditional update before telling anyone); apps/events/services/waitlist.py (offer_next makes the offer in one conditional update, the entry still pending and no offer already out; expire_offers claims each lapse the same way); apps/events/tests/test_phase2.py (three tests, each running the second caller inside the first between its read and its write).
- **Nature of Contribution**: Code and tests. Conditional updates rather than select_for_update, which SQLite (the servers' database) ignores. Verified: each new test fails on the old code and passes on the new; application tests 487 passed; lint, format and the guards pass; the accessibility sweep in Chromium and WebKit 48 passed, 1 skipped (Firefox skipped at SK's word); acceptance T36 passes locally, 10 of 10 (private repo, testing/runs/2026-11-02_214849-w3usr).
- **Human Review Status**: Pending review
- **Git Hash**: 7036bde

## [2026-11-03 10:07 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: The captains' digest subject still said "at risk", which technical addendum A10 says no reader sees (SK, 2026-11-03).
- **Sections/Files Affected**: apps/comms/defaults.py (warning.captains subject "N slot(s) need attention in the next N hours"; its Settings label "Slots that need attention"); apps/events/tests/test_status_words.py (the digest's subject is checked as well as its body); apps/events/tests/test_notify.py (the new subject).
- **Nature of Contribution**: Code and tests. An unedited template is refreshed by the next deploy (seed_templates); an edited one keeps its wording. Verified: the subject check fails on the old default and passes on the new; tools/check.sh quick passes but for the PDF test, which passes run directly with pytest (macOS's /bin/bash drops DYLD_*); lint and format pass; acceptance T32 passes locally, 9 of 9 (private repo, testing/runs/2026-11-03_100541-w3usr).
- **Human Review Status**: Pending review
- **Git Hash**: dc1cbea

## [2026-11-03 11:32 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: The slot generator adds slots to the empty hours of an existing grid, after sign-ups too, instead of only replacing the whole grid (SK, 2026-11-03).
- **Sections/Files Affected**: apps/events/services/slots.py (empty_hours and fill_empty_hours; the cutting shared with generate_slots); apps/events/services/manage.py (generate_with_capacities takes fill); apps/events/views_manage.py (mode=fill: no sign-up refusal, no confirmation, nothing deleted; its messages; the audit row records the mode; the windows field's label shortened, the rest a help line); templates/events/manage.html (Generate slots on an empty grid; then Add slots to the empty hours, and Regenerate slots as a red link-style button only before sign-ups); apps/events/tests/test_slots.py (six tests), apps/events/tests/test_manage.py (two); docs/REQUIREMENTS.md (addendum A14, and the addendum's trailer).
- **Nature of Contribution**: Code, tests, and a requirements addendum entry, from SK's decisions (option 2 of the report; a canceled slot's hour is not refilled; operating slots only; no confirmation). Verified: each new test failed before the code existed; application tests 495 passed; lint and format pass; the accessibility sweep in Chromium and WebKit 48 passed, 1 skipped (Firefox skipped at SK's word; it found the windows label wrapping and the row uneven, fixed by the shorter label); acceptance T11, T12, T13, T14, T18, T35 and T52 pass locally (private repo, testing/runs/2026-11-03_112645-w3usr and 113006-w3usr).
- **Human Review Status**: Pending review
- **Git Hash**: 731cf6d

## [2026-11-03 12:20 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: The roster's Key moves behind a ? button beside Problems only and opens over the page (SK, 2026-11-02).
- **Sections/Files Affected**: templates/events/detail.html (a ? button named Key with popovertarget; the Key's div a native popover with a Close button; the list still named Key); static/css/app.css (the button, the open Key as a card over a dimmed page, the strip the full width; without popover support the button and Close are hidden and the Key stays in place; the button hidden in print); apps/events/tests/test_roster.py (a test for the button and the popover); tools/a11y/test_phone_layout.py (the Key opened before its lines are measured; closed at first and by Escape).
- **Nature of Contribution**: Code and tests. No script: the browser's popover. Verified: the new test failed before the change; application tests 496 passed; lint and format pass; the accessibility sweep in Chromium and WebKit 48 passed, 1 skipped (Firefox skipped at SK's word); acceptance T11 to T15 and T20 pass locally (private repo, testing/runs/2026-11-03_121808-w3usr), the open Key judged by eye from T12's screenshot.
- **Human Review Status**: Pending review
- **Git Hash**: b38da60

## [2026-11-03 13:31 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Manage split into tabs (Setup, Slots, Sign-up rules, Contest, Status), each a page of its own (SK, 2026-11-02).
- **Sections/Files Affected**: apps/events/urls.py (/events/<n>/manage/<tab>/); apps/events/views_manage.py (TABS, to_tab, the view takes a tab and /manage/ opens on the step to do next or Setup, the steps carry their tab, every save returns to its tab, a refused form renders on its own); apps/events/views_rules.py (its saves return to their tabs); templates/events/manage.html (a tab bar of links with aria-current under the four-step guide, the sections grouped by tab, the steps linking to their tabs, the tab in the page title); static/css/app.css (the tab bar); docs/INTERFACE.md (a page that edits more than a few things is split into tabs that are links); apps/events/tests/test_manage_tabs.py (new: five tests), apps/events/tests/conftest.py (the shared officer fixture, moved from test_manage.py); test_manage.py, test_phase2.py, test_announce.py, test_interface.py, test_permission_matrix.py (open the tab they read); tools/a11y/test_axe.py and test_form_layout.py (every tab).
- **Nature of Contribution**: Code, tests and an interface rule. Verified: the new tests pass and the old ones fail on their old URLs; application tests 501 passed; lint and format pass; the accessibility sweep in Chromium and WebKit 48 passed, 1 skipped (Firefox skipped at SK's word); contact sheets before and after, compared by eye (Manage at 1280 px from one 5,557 px page to five of 1,051 to 2,167 px; the tabs wrap at 390 px); every acceptance script run locally on the W3USR overlay, 45 passed, the 3 failing for reasons that predate this change (private repo, testing/runs/2026-11-03_132007-w3usr).
- **Human Review Status**: Pending review
- **Git Hash**: 8281326

## [2026-11-03 14:31 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Manage's small forms open in a dialog, each with a page of its own; the generator says what it will make before making it; the event's details are read on Setup and edited on a page (SK, 2026-11-02 and 2026-11-03).
- **Sections/Files Affected**: apps/events/form_pages.py (new: form_page, done, tab_url); apps/events/views_manage.py (LocationForm, PositionForm, CaptainForm; period, location, position, captain, single-slot and generator views answer GET with their page and POST through form_page and done; event_edit, the details' own page; _details, Setup's read; slots_preview; Manage binds no forms); apps/events/views_rules.py (OpeningForm with its role, date and categories; opening_add a page); apps/events/services/slots.py (plan_slots, the one plan generate_slots, fill_empty_hours and describe follow; describe, the generator's line); apps/events/urls.py; templates/events/manage.html (buttons that open the dialog, the dialog, the details as label and value), manage_form.html, _dialog_base.html, _dialog_link.html, forms/_fields.html, forms/generate.html, forms/generate_actions.html, confirm_regenerate.html (in the dialog too); static/js/app.js (the dialog: open on settle, focus, back to the button, fall back to the page); static/css/app.css (rich text beside its label); docs/INTERFACE.md (a small form opens in a dialog; read, then edit); apps/events/tests/test_manage_dialogs.py (new, eight tests), test_slots.py (the line), test_manage_tabs.py; tools/a11y/test_manage_dialog.py (new: focus, the live line, JavaScript off), test_axe.py and test_form_layout.py (the forms' pages).
- **Nature of Contribution**: Code, tests and interface rules, from SK's decisions (Edit details a page rather than a dialog, since the rich text editor's menus would sit behind a modal; the line in general terms). Found and fixed: replacing the grid with daily hours outside every period deleted the grid before finding nothing to build; it is now refused first. Verified: the new tests fail before the code; application tests 510 passed; lint and format pass; the accessibility sweep in Chromium and WebKit 54 passed, 1 skipped (Firefox skipped at SK's word); contact sheets before and after, compared by eye (Setup at 1280 px from 2,167 to 1,221 px, Slots 1,580 to 1,021, Sign-up rules 1,613 to 1,466; the reminder's empty value and a description's top margin fixed from it); acceptance scripts locally, 45 passed in the full run and the reruns of T11 to T14, T18 and T52 all passing (private repo, testing/runs/2026-11-03_140915-w3usr and later).
- **Human Review Status**: Pending review
- **Git Hash**: 2d9cbe8

## [2026-11-03 15:11 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: The generator dialog read as cluttered (SK, 2026-11-03); redesigned from form guidance SK asked to be researched (NN/g, GOV.UK Design System, W3C ARIA Authoring Practices, Carbon) and approved.
- **Sections/Files Affected**: apps/events/views_manage.py (_num: whole numbers as text boxes with the numeric keypad, no spinner; FieldGroups: fields drawn in fieldsets with legends; GenerateForm in three groups, the hours optional with a one-line hint, the seats named by role, setup and breakdown left out once only filling is possible; AddSlotForm's seats grouped; the line split into a headline and the rest; the preview built from the same form as the page); templates/events/forms/_field.html (new: one field), _fields.html (groups), _preview.html (new: the line), generate.html (the line as a panel); static/css/app.css (groups as quiet headings, numbers sized to what they hold, the line as a panel); apps/events/tests/test_manage_dialogs.py (two new tests and the line's markup).
- **Nature of Contribution**: Research summary, design and code. Verified: application tests 512 passed; lint and format pass; the accessibility sweep in Chromium and WebKit (52 passed with the two failures it found, a template's trailing newline and the preview's form, then fixed and rerun: the dialog checks 6 passed); screenshots of the generator (empty, fill-only) and Add a slot at 1280 and 390 px compared by eye; acceptance T11, T12, T13, T35, T43 and T52 pass locally (private repo, testing/runs/2026-11-03_150611-w3usr).
- **Human Review Status**: Pending review
- **Git Hash**: 16c8fd8

## [2026-11-03 15:36 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Two changes SK asked for: My Sked is now My schedule; the footer has no background of its own and sits in the page's column, not under the sidebar (SK, 2026-11-03).
- **Sections/Files Affected**: apps/ops/branding.py (SCHEDULE_FEATURE_NAME "schedule"); templates/ops/dashboard.html and apps/events/templatetags/times.py (the name where it was written out); apps/events/tests/test_notify.py; docs/NAME.md (a dated note below the names table); templates/base.html (a page column beside the sidebar holding banners, main and the footer), templates/_footer.html (new: the footer, unchanged); static/css/app.css (the column; the footer without a background, its rule kept; the layout note).
- **Nature of Contribution**: Code and docs. Verified: application tests 512 passed; lint passes; the accessibility sweep in Chromium and WebKit 54 passed, 1 skipped; screenshots of My schedule at 1280 and 390 px compared by eye; acceptance T11 to T14, T17, T20, T31, T37, T41, T46 and T47 pass locally (private repo, testing/runs/2026-11-03_153219-w3usr; T20 step 4 now checks the footer's background and that it starts where the sidebar ends).
- **Human Review Status**: Pending review
- **Git Hash**: d83a2b6

## [2026-11-03 20:12 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: On a phone, New event's first operating period ran off the screen (SK, 2026-11-03).
- **Sections/Files Affected**: static/css/app.css (fieldset min-width 0; date and time inputs may shrink; on iOS only, through @supports (-webkit-touch-callout: none), their native look off so the width holds, with a minimum height).
- **Nature of Contribution**: Code (CSS). Not reproduced here: Playwright's WebKit and Chromium at 390 px keep both fields inside the fieldset, so the fix follows iPhone Safari's known behaviour (a date box at a natural width that ignores width: 100%) and is to be checked on SK's phone on dev. Verified: the phone-layout, form-layout and axe checks in Chromium and WebKit, 26 passed.
- **Human Review Status**: Pending review
- **Git Hash**: 97a23db

## [2026-11-03 21:08 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Replace the unstyled click-to-expand disclosures (SK, 2026-11-03): a destructive act's confirmation opens in a dialog, a Danger zone is a row per act, and every remaining disclosure has one look.
- **Sections/Files Affected**: templates/accounts/member_edit.html (Danger zone rows for close, suspend, archive, delete and close my account; their confirmations, Revoke this approval, Set the license by hand and Convert to an adult account in dialogs), templates/accounts/_addresses.html (Remove this address), templates/events/manage.html (Cancel this event), templates/events/_slot_body.html (Cancel this slot, over the slot dialog), templates/events/my_schedule.html (Replace this address), templates/credentials/approvals.html (Decline, Reverse this decision), templates/credentials/access_rosters.html (Revoke); static/css/app.css (.dz-row, button.danger-outline, .confirm-dialog, .confirm-actions, a modal dialog centred even as a card's last child, one disclosure style; the old details.confirm, decide-decline and reverse rules removed); static/js/app.js (focus back to the button on closing, which Safari loses; opening by script where a browser predates invoker commands); tools/a11y/test_confirm_dialog.py (new); docs/INTERFACE.md (Danger zone rows, confirmations in a dialog, "Something more to read"); docs/TECHNICAL_REQUIREMENTS.md (addendum A9).
- **Nature of Contribution**: Code, tests and docs. Research: invoker commands support from MDN (Baseline since December 2025). Every form posts as before; no view changed. Verified: application tests 512 passed; lint, format and tools/check_interface.sh pass; the accessibility sweep in Chromium and WebKit passes (Firefox does not launch on this machine; CI runs it); the new dialog test passes in Chromium and WebKit, including axe with the dialog open and focus back on the button after Escape; screenshots at 1280 and 390 px compared by eye; acceptance T06, T07, T08, T18, T19, T33, T37, T38, T40, T42, T48, T52 and T53 pass locally (private repo, testing/runs/2026-11-03_205817-w3usr and the rerun after it), with T22 and T44 failing only on their known local causes.
- **Human Review Status**: Pending review
- **Git Hash**: 1345674

## [2026-11-04 10:22 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Manage as steps under one progress bar (SK, 2026-11-03, with the captains on Publish confirmed by SK on 2026-11-04), in place of the tabs and the four-step guide.
- **Sections/Files Affected**: apps/events/views_manage.py (stages(), _landing() and _step_page() replace TABS, setup_steps(), _first_tab() and _manage_page(); event_manage serves /manage/<step>/ and redirects setup and status with 301; every form returns to its step), apps/events/form_pages.py (step_url), apps/events/views_rules.py and apps/events/views.py (redirects to steps; publish returns to the Publish step when posted from it), apps/events/urls.py (event_step), templates/events/stages/ (new: _layout.html with the bar and the foot, one template per step; the sections moved unchanged from manage.html, which is removed; the state tag beside the title gone; Take it back to draft also on Publish), templates/events/confirm_regenerate.html, static/css/app.css (.stages and .stage-foot from the issue's mock; .steps and .tabs removed), docs/INTERFACE.md ("A page that edits many things"), apps/events/tests/test_stages.py (new; replaces test_manage_tabs.py), addresses in test_manage.py, test_manage_dialogs.py, test_permission_matrix.py, test_interface.py and tools/a11y (test_axe, test_form_layout, test_manage_dialog, test_confirm_dialog).
- **Nature of Contribution**: Code, tests and docs, from the issue's recommended steps and CSS. Verified: application tests pass (the PDF test needs DYLD_FALLBACK_LIBRARY_PATH on this Mac and passes with it); lint, format and the three guards pass; the accessibility sweep passes in Chromium and WebKit (Firefox does not launch on this machine; CI runs it); the contact sheet's Manage steps at 1280 and 390 px compared by eye with the tabs' shots; acceptance T11, T12, T13, T18, T26, T31, T35, T36, T37, T41, T42, T45 and T52 pass locally against the change (private repo, testing/runs of 2026-11-04).
- **Human Review Status**: Pending review
- **Git Hash**: 2eb105e

## [2026-11-04 18:35 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: The rest of the Setup steps milestone (decided by SK 2026-11-03, the open points confirmed 2026-11-04): a new event as the Details step, Know before you go as its own step, the Publish step's check, one field a line where it reads better, and a step's own forms saved in place with htmx.
- **Sections/Files Affected**: apps/events/views_manage.py (stages() for an event not made yet and the kbyg step; event_create renders the Details step, drops PeriodForm, lands on Operating periods with "Draft created."; Duplicate lands there too; EventForm drops kbyg_html and KbygForm holds it; _kbyg() saves the step; _details() loses its Know before you go row; _summary() for the Publish step's check; Edit details one field a line), apps/events/views_rules.py (LimitForm's boxes sized), apps/ops/middleware.py (event_step stays in place), templates/events/stages/ (new.html, kbyg.html and _in_place.html new; the layout copes with no event, gives the bar an id and carries the messages inside the step; publish.html's Summary; slots.html and contest.html one field a line; the in-place attributes on eight forms), templates/events/form.html removed, templates/events/forms/_one_per_line.html (new), templates/base.html (a messages block), static/css/app.css (.dl.summary; .stage select), static/js/app.js (focus after an in-place save), docs/INTERFACE.md ("In place, with htmx"), apps/events/tests/test_stages.py and tools/a11y/test_in_place.py (new tests), test_manage.py, test_phase2.py, test_settings_and_privacy.py, test_interface.py, tools/a11y/test_axe.py and test_form_layout.py.
- **Nature of Contribution**: Code, tests and docs, from the issues' recommended steps. One departure from the issue's suggested test: after an in-place save, focus goes to the message (the issue's step 4 rule), not the section's heading, because every save brings a message. Verified: application tests pass; lint, format and the guards pass; the accessibility sweep, the dialog tests and the new in-place tests pass in Chromium and WebKit, the in-place test also with JavaScript off (Firefox does not launch on this machine; CI runs it); the contact sheet's New event, Slots and Know before you go at 1280 and 390 px looked at by eye (the label's colon fixed); acceptance T11, T12, T13, T18, T26, T31, T35, T36, T37, T41, T42, T45 and T52 pass locally against the change (private repo, testing/runs of 2026-11-04). A draft's Publish step is covered by the application tests, not by the contact sheet, whose demo event is published.
- **Human Review Status**: Pending review
- **Git Hash**: 9e6becf

## [2026-11-05 20:25 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: On-air hours (SK, 2026-11-05): the operating periods are the contest's span, and the club chooses, and the event remembers, the hours it means to be on the air inside them; the generator and the fill use them.
- **Sections/Files Affected**: apps/events/models.py and migration 0008 (OnAirRange); apps/events/services/slots.py (merge, clip, periods_of, chosen, on_air, set_on_air, hour_grid, from_ticks; plan_slots and fill_empty_hours default to the on-air hours); apps/events/services/manage.py (Duplicate copies them); apps/events/views_manage.py (GenerateForm loses its daily hours; DailyHoursForm; on_air_save for the grid, a typed range, the same hours every day, Remove and Use the whole event; the Slots step's context; the generator's line names the on-air hours); apps/events/urls.py; templates/events/stages/slots.html (the On-air hours section); static/css/app.css (the grid); static/js/app.js (drag to paint, All and None per day); tools/check_interface.sh (a table marked data-scrolls does not stack); docs/REQUIREMENTS.md (functional addendum A15 only; the body is not edited); apps/events/tests/test_on_air.py and tools/a11y/test_on_air.py (new); test_manage_dialogs.py, test_phase2.py and test_stages.py for the moved daily hours.
- **Nature of Contribution**: Code, tests and docs, from the issue as SK decided it in two rounds of questions. Not done as the issue first said: the coverage strip does not mark off-air hours, because it draws marks only for slots, so an hour with no slot already shows nothing whether on the air or not. Verified: application tests pass; lint, format and the guards pass; the accessibility sweep and the grid's browser tests (drag, All and None, saved in place, and without JavaScript) pass in Chromium and WebKit (Firefox does not launch on this machine; CI runs it); the Slots step at 1280 and 390 px looked at in the contact sheet; acceptance T11 (new step 10), T12, T13, T18, T31, T35, T36, T37, T41, T42, T45 and T52 pass locally.
- **Human Review Status**: Pending review
- **Git Hash**: 4cc0da9

## [2026-11-05 20:31 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: The rest of an issue (SK, 2026-11-05: "do the part you didnt do"): the coverage strip tells an hour off the air from an hour on the air with no slot yet.
- **Sections/Files Affected**: apps/events/services/roster.py (_gaps; _strip marks every hour of the periods that no slot touches, off or none, as cells that link nowhere; build returns which the Key needs); templates/events/detail.html (the marks as spans; two Key lines, shown only when present); static/css/app.css (.sm-none dashed, .sm-off hatched without a box); apps/events/tests/test_on_air.py (a test).
- **Nature of Contribution**: Code and a test. Verified: application tests pass; lint, format and the guards pass; the accessibility sweep passes in Chromium and WebKit (Firefox does not launch here; CI runs it); acceptance T11 (step 10 checks the strip), T12, T13, T15 and T20 pass locally; the strip looked at in T11's screenshot.
- **Human Review Status**: Pending review
- **Git Hash**: fc4122d

## [2026-11-06 14:20 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: On-air hours as typed ranges only (SK, 2026-11-06, at the advisor's request): the hour grid and the same hours every day go; a range typed to the minute is the one way to choose the on-air hours.
- **Sections/Files Affected**: apps/events/services/slots.py (from_ticks and windows_from_daily deleted; hour_grid kept as the coverage strip's source); apps/events/views_manage.py (_daily, DailyHoursForm and on_air_save's grid and daily branches deleted; the Slots step's context); templates/events/stages/slots.html (the grid and daily forms deleted; the range form under the stretches with a line on how ranges add up); static/js/app.js (the grid's drag and All or None deleted); static/css/app.css (the grid's rules and button.small deleted); tools/check_interface.sh (the data-scrolls exemption, used only by the grid, deleted); docs/REQUIREMENTS.md (functional addendum A16 only; the body and A15 are not edited); apps/events/tests/test_on_air.py, tools/a11y/test_on_air.py, test_phase2.py, test_stages.py, test_manage_dialogs.py.
- **Nature of Contribution**: Research (what the grid and the shortcut reached: the strip depends on hour_grid, so it stays), code removal, tests and docs. Verified: 529 application tests pass; lint, format and the guards pass; the accessibility sweep (66 passed) and the new range browser tests, by keyboard in place and without JavaScript, pass in Chromium and WebKit (Firefox does not launch on this machine; CI runs it); the Slots step at 1280 and 390 px looked at in the contact sheet; acceptance T11 (step 10 with ranges), T12, T35 and T52 pass locally (private repo, testing/runs of 2026-11-06).
- **Human Review Status**: Pending review
- **Git Hash**: 9ed6e2a

## [2026-11-06 15:05 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Workspace redesign, the rules first: docs/INTERFACE.md rewritten to SK's decisions D1 to D8 of 2026-11-06, and technical addendum A10 for the ⋮ menus.
- **Sections/Files Affected**: docs/INTERFACE.md (Controls: buttons that look like buttons, the variants, sizes, icons, restyle don't rename; new Menus and Links sections; Destructive actions tier 2 as a red ghost button with a bin; Color: the club's color on the one primary, three neutral surfaces, state badges; Shape: panels on the canvas, cards inside them, the event as a workspace; the step foot's buttons; Material 3's roles); docs/TECHNICAL_REQUIREMENTS.md (addendum A10 only; the body is not edited).
- **Nature of Contribution**: Docs, from the plan and SK's decisions; the Popover API's and CSS anchor positioning's Baseline dates read on MDN. Departure: D6's tooltip on an icon-only button is drawn by CSS from its aria-label, not a title attribute, which tools/check_interface.sh refuses and a phone never shows. The guard needs no change yet (it enforces nothing about .linklike). Verified: the three repository guards pass.
- **Human Review Status**: Pending review (SK reads the diff)
- **Git Hash**: 6576a8a

## [2026-11-06 15:40 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Workspace redesign kit, first two parts: the surface tokens and the canvas (D1), and the icons the buttons and menus need (D6).
- **Sections/Files Affected**: static/css/app.css (--canvas, --panel, --panel-head, --line-strong, --tag-info, --tag-neutral, --menu-shadow, light and dark; --surface becomes the header band; the signed-in column on the canvas and the sidebar's column in the band to the foot of the page; cards, messages, notes, banners, previews, fields, filters and dialogs on the panel's white; fields outlined in --line-strong at 3:1; .icon.small); apps/ops/config.py (the club color checked on the canvas, light and dark); apps/ops/tests/test_shell.py; apps/ops/templatetags/nav.py (twenty-one icons drawn on the sidebar's grid; an optional small size); apps/ops/tests/test_icons.py (new); tools/a11y/test_on_air.py (formatting only, missed in 9ed6e2a).
- **Nature of Contribution**: Code and tests. --tag-info reuses --accent-soft rather than a new mix, so the server's contrast check already covers it; --line-strong chosen by measurement (3.41:1 on white, 3.07:1 on the canvas; dark 3.52:1). The icons are drawn here, not taken from a set, so NOTICE is unchanged; all looked at, at 20 and 16 px. Verified: 531 application tests pass; lint, format and the three guards pass; the accessibility sweep passes in Chromium and WebKit (Firefox does not launch here; CI runs it); the contact sheet looked at (the event page and a Manage step at 1280 px).
- **Human Review Status**: Pending review
- **Git Hash**: d159cd2

## [2026-11-06 16:20 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Workspace redesign kit, buttons (D2, D3, D4, D6).
- **Sections/Files Affected**: static/css/app.css (one button rule laying out an icon and a word; secondary neutral; ghost, ghost danger, danger, danger-outline; small; icon-only with its aria-label drawn under it on hover and focus; the club-colored outline rules removed; .navbtn and .linklike keep their own layout); docs/INTERFACE.md (`.icon-only`, since `.icon` is the SVG's class); tools/a11y/test_buttons.py (new: every button 24 px or more each way, every neutral and red outline 3:1 on its ground, light and dark).
- **Nature of Contribution**: Code and a test. Departures from the issue: no `templates/components/button.html`, because a button is one line of markup and a partial would only wrap it in parameters (the kit page, an issue, shows the markup); no `title` on an icon-only button, which tools/check_interface.sh refuses, its name drawn by CSS instead; the allauth button override needed no change, as it already maps onto secondary and danger. Found and fixed on the contact sheet: the sidebar's Sign out and Collapse centered by the new rule. Verified: 531 application tests pass; lint, format and the three guards pass; the accessibility sweep including the new test passes in Chromium and WebKit (Firefox does not launch here; CI runs it); the contact sheet looked at (Publish step, profile, sidebar).
- **Human Review Status**: Pending review
- **Git Hash**: 45da207

## [2026-11-06 16:50 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Workspace redesign kit, badges: one badge style, a tone and always a word.
- **Sections/Files Affected**: static/css/app.css (.tag as a filled badge in five tones, neutral, ok, warn, bad and info, with .note and .open kept as aliases); apps/ops/templatetags/badges.py (new: which state of an event, a member or an agreement takes which tone, and a `tone` filter; a slot's stays the roster's Presentation.tone); apps/ops/tests/test_badges.py (new: each tone's word on its fill at 4.5:1 or more, light and dark, read from app.css; every event state mapped).
- **Nature of Contribution**: Code and tests. Departure from the issue: a filter instead of `templates/components/badge.html`, since a badge is one span and the pages that show states adopt the filter as they are restyled. Verified: 533 application tests pass; lint, format and the guards pass; the accessibility sweep passes in Chromium and WebKit (Firefox does not launch here; CI runs it); the contact sheet looked at (the event's coverage counts, the roster, Members).
- **Human Review Status**: Pending review
- **Git Hash**: 0c47943

## [2026-11-06 17:05 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Workspace redesign kit, panels (D1).
- **Sections/Files Affected**: static/css/app.css (.panel, .panel-head, .panel-body, .panel-foot, .actions and .rows, with the markup in a comment); tools/check_interface.sh (a border-radius may list the corner tokens and 0, so a panel's footer rounds only its foot).
- **Nature of Contribution**: Code. Departure from the issue: no `templates/components/panel_head.html`, since an include cannot take the header's actions as a block and the header is three lines of markup; the markup is written in app.css and shown on the kit page. Verified: the three guards pass; the styles are first drawn and looked at on the kit page and the Locations pilot.
- **Human Review Status**: Pending review
- **Git Hash**: 767407a

## [2026-11-06 18:10 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Workspace redesign kit, the rest: ⋮ menus with the Popover API (D7), the toolbar, filter buttons and the switch, data tables with one link per row (D5), and the kit as a page for sysadmins.
- **Sections/Files Affected**: static/css/app.css (.menu, placed by CSS anchor positioning with a flip; .filter dashed until it narrows; .toolbar, .search, .count, .switch; table.data, its row actions unlabeled on a phone; the kit page's icon grid); static/js/app.js (a menu focuses its first entry, is placed by hand where anchoring has not, and gives focus back to its button on closing, Safari included; a dialog opened from a menu gives focus back to the menu's button); templates/accounts/_filter.html (a `set` class once a filter narrows); apps/ops/views.py and urls.py (`/ops/components/`, sysadmins only); templates/ops/components.html (new); docs/INTERFACE.md (the kit page); tools/a11y/test_kit.py (new: the menu by mouse and keyboard, its placement, Escape and an outside click, axe with it open, focus back from a dialog; one link per data-table row); tools/a11y/test_axe.py (the kit page in the sweep); apps/accounts/tests/test_permission_matrix.py (the kit page's gate); apps/accounts/tests/test_directory.py (a filter's class may now carry `set`).
- **Nature of Contribution**: Code and tests. Departures from the issues: no partials for the menu, toolbar, filter button or switch, each being a few lines of markup written in app.css and shown on the kit page; the filter summaries keep their words ("Any status", "Not archived"), which the plan and the scripts read, so only their look changed; the kit page shows the scheme the browser is in, not light and dark side by side, which would mean a second copy of the dark tokens (the sweep's button and badge tests measure both). Found by the tests and fixed: the menu flips above a button near the foot of the window (the test now allows it); WebKit, as Safari, drops focus on <main> when a menu closes, so the script puts it back on the ⋮ button; WebKit does not Tab to links, so the keyboard test checks the first entry's focus instead. One sweep page (officer, Chromium) failed once under parallel load and passed alone and on the full rerun. Verified: 533 application tests pass; lint, format and the three guards pass; the accessibility sweep, 72 tests, passes in Chromium and WebKit (Firefox does not launch here; CI runs it); the kit page looked at in the contact sheet at 1280 and 390 px.
- **Human Review Status**: Pending review
- **Git Hash**: f1d276f

## [2026-11-06 19:20 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Workspace redesign, phase 2's first two issues: the event as a workspace, one header with tabs (D8), and the Locations step in panels as the pilot for SK's look.
- **Sections/Files Affected**: apps/events/templatetags/workspace.py and templates/events/_event_header.html (new: the title with its state badge, a line of facts with icons, Announce and a ⋮ menu of what the state allows, and Roster, Manage and Who took part as tabs; the h1 keeps "Manage:" and "Who took part:" for a screen reader and the scripts, not shown); templates/events/detail.html, stages/_layout.html, participation.html (the header; the Coverage section's Export the roster, Who took part and Take it back to draft move to the menu and the tab); templates/events/stages/_in_place.html (the header swaps with a step's in-place saves, so a Lock shows in its badge); templates/events/stages/locations.html (a panel: Add location in its header, each location a group with Add position, each position a row with its slot count and a red Remove with a bin); templates/events/_dialog_link.html (an optional icon and small size); apps/events/views_manage.py (each position's live slot count); static/css/app.css (header, facts, tabs; the step bar in a panel, optional steps as chips; groups and row icons; ul.rows over .list); apps/events/tests/test_participation.py and test_manage_dialogs.py (the heading's hidden prefix; a small dialog link).
- **Nature of Contribution**: Code and tests. Verified: 533 application tests pass; lint, format and the guards pass; the accessibility sweep, 72 tests, passes in Chromium and WebKit (Firefox does not launch here; CI runs it); before-and-after screenshots of the Locations step at 1280 and 390 px, light and dark, looked at, the header's actions found below the title and moved to the right; acceptance T11, T12, T13, T14, T18, T26, T35, T37, T41 and T52 pass locally (private repo, testing/runs/2026-11-06_155556-w3usr). T22 breaks locally in the slot dialog's "I cannot make it", as it did on 2026-11-03 and 2026-11-04 before the redesign; it passed on dev.
- **Human Review Status**: Pending review (SK's verdict on the pilot)
- **Git Hash**: bb8dac5

## [2026-11-06 20:05 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Workspace redesign, every Manage step in panels, after SK approved the Locations pilot on 2026-11-06.
- **Sections/Files Affected**: templates/events/stages/details.html, periods.html, slots.html (On-air hours, Slots and Operating limits as panels; the stretches as rows; Add range and Save limits in panel footers; Use the whole event in the header), publish.html (Summary, Publish, Status with Lock, Unlock, Mark completed and Take it back to draft in its header, Announce, Captains as rows, Another copy; the Change links as small buttons), rules.html, contest.html, kbyg.html, new.html; static/css/app.css (a panel's form without gaps, one rule between a panel's parts); apps/events/tests/test_manage_dialogs.py (the Edit details link carries an icon).
- **Nature of Contribution**: Code and a test. Every section keeps its id, its words, its forms and their in-place saves; Remove on periods, positions, captains, openings and stretches is a red button with a bin. Verified: 533 application tests pass; lint, format and the guards pass; the accessibility sweep, 72 tests, passes in Chromium and WebKit (Firefox does not launch here; CI runs it); the contact sheet looked at (Slots, Publish, Sign-up rules at 1280 px); acceptance T11, T12, T13, T14, T18, T26, T35, T36, T37, T41, T42, T45 and T52 pass locally (private repo, testing/runs of 2026-11-06).
- **Human Review Status**: Pending review
- **Git Hash**: 42153b5

## [2026-11-06 20:45 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Workspace redesign, phase 3: the roster in a panel with a switch, and the slot dialog's people as rows.
- **Sections/Files Affected**: templates/events/detail.html (the roster as a panel: its header holds the zones, Every slot and Problems only as a switch with counts, and the Key as an icon button; the strip on the band; the bulk bar as the footer; Show them with a chevron); apps/events/services/roster.py (the count of what needs attention, which Problems only shows); templates/events/_slot_body.html (each person a row; Remove them as a red button with a bin; Check in, no-show and Leave the waitlist as small buttons; Close, Reopen and Cancel slot with icons); static/css/app.css (roster panel, switch in the zones line, Show them, the dialog's rows; .keybtn now only spacing); tools/check_interface.sh (a square corner, 0, is allowed for a part set flush inside a panel); apps/events/tests/test_phase2.py and test_roster.py (the switch and the Key's new markup).
- **Nature of Contribution**: Code and tests. The switch keeps the words the scripts read ("Problems only" in the zones line) and the same addresses; "Show every slot" became the switch's "Every slot". Verified: 533 application tests pass; lint, format and the guards pass; the accessibility sweep, 72 tests, passes in Chromium and WebKit (Firefox does not launch here; CI runs it); the contact sheet looked at (the event page, a slot); acceptance T11 to T20, T35, T36, T37, T41 and T52 pass locally (private repo, testing/runs of 2026-11-06).
- **Human Review Status**: Pending review
- **Git Hash**: 4b4fd88

## [2026-11-09 12:10 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Workspace redesign, phase 4's first two: Members as a table in a panel, and the Events list in panels.
- **Sections/Files Affected**: apps/accounts/views_members.py (the directory's columns: a member keeps Name and the surname initial; an officer gets one Name column, the club's name and the surname, sorted by surname, then Callsign, Class, Category, Positions, Status, Permission level; which rows the reader may edit); templates/accounts/members.html (a page header with Rosters and reports as a menu and Invite as the primary; a toolbar; one link per row with the address under it as text; status and archived as badges; a ⋮ per row with View and Edit profile); apps/events/views.py (each event's date tile in UTC and a captain's coverage counts); templates/events/list.html (Upcoming, Regular meetings and nets, and a quieter Past as panels; date tiles; state and coverage badges; Manage per event); static/css/app.css (page header, data-table names in row headers, date tiles, quiet panel, card titles without an underline); apps/accounts/tests/test_directory.py, test_members.py, test_archive.py and apps/events/tests/test_manage.py (the compact columns, one link per row, the phone on the profile, the canceled badge).
- **Nature of Contribution**: Code and tests, to SK's decisions of 2026-11-09 on an issue (compact columns keeping Positions; email and phone as text). Kept as decided before: a member's table (Name, the surname initial, sorted by it; NAF and the advisor, 2026-09-19 and 2026-09-20); the officer's Name column still leads with the name members see. Verified: 533 application tests pass; lint, format and the guards pass; the accessibility sweep, 72 tests, passes in Chromium and WebKit (Firefox does not launch here; CI runs it); the contact sheet looked at (Members, Events); acceptance T06, T07, T08, T11, T12, T13, T18, T37, T46, T52 and T53 pass locally (private repo, testing/runs of 2026-11-09).
- **Human Review Status**: Pending review
- **Git Hash**: fb87dd7

## [2026-11-09 12:35 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Workspace redesign, the rest of phase 4: Approvals and Agreements, the three reports, Messages, Announcements and the Outbox in panels.
- **Sections/Files Affected**: templates/credentials/approvals.html (a page header with Access rosters; the queue and the decisions log as panels with quiet tables; Approve a small primary, Decline a red button opening its confirmation; Download CSV in the log's header; Reverse this decision a small button, one act per row so no menu); templates/credentials/agreements.html (each agreement a panel with its state as a badge and Sign it in its footer); templates/credentials/access_rosters.html, templates/accounts/roster.html, templates/accounts/hours.html (the reports in panels with toolbars; downloads with icons; Revoke a red button); templates/ops/outbox.html, templates/comms/my_messages.html, templates/comms/announcements.html (one panel each, rows not boxes; Announce as the primary); static/css/app.css (message and announcement rows); tools/a11y/test_card_spacing.py (a panel's body and footer are measured as cards are).
- **Nature of Contribution**: Code and a test. Every control keeps its name, every section its id. Not done as the issues said: Reverse this decision is not in a ⋮ menu, because a row with one act has none (docs/INTERFACE.md); an unread message keeps its dot and bold rather than a new badge word, which the scenario scripts would read. Verified: 533 application tests pass; lint, format and the guards pass; the accessibility sweep passes in Chromium and WebKit after the spacing test learned panels (Firefox does not launch here; CI runs it); the contact sheet looked at (Approvals, Agreements); acceptance T06, T07, T08, T17, T25, T29, T38, T42, T46 and T52 pass locally, T19 and T43 skipped as dev-only (private repo, testing/runs/2026-11-09_120659-w3usr).
- **Human Review Status**: Pending review
- **Git Hash**: deb0a81

## [2026-11-09 13:05 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Workspace redesign, phase 5: Home and My schedule, the profile and Edit profile, one header and footer for every confirmation, the sysadmin pages, and the UTC clock (D9).
- **Sections/Files Affected**: static/css/app.css (a `.section` draws as a panel without a header band on the canvas, plain inside a panel or card; a confirmation's question as a header band and its choices as a footer band; data tables inset inside sections; the page bar and its UTC clock); templates/base.html (the page bar with the clock, drawn in UTC by the server); static/js/app.js (the clock kept current); every remaining `.linklike` action (addresses, Edit profile, invitations, entry links, permission levels, message text, adults, My schedule's feed, the generator's Regenerate, approvals' address confirm) as a small outlined button, the destructive ones as red ghost buttons with a bin (D2, D4); every remaining `table.table` as a data table; templates/ops/dashboard.html (Open the roster as a button); templates/ops/templates.html (an Edit button per message); templates/ops/components.html (the kit's dialog with the confirmation footer); docs/INTERFACE.md (sections as panels; the UTC clock).
- **Nature of Contribution**: Code and docs. A confirmation keeps its words and buttons; no close button was added to each, Escape and the safe choice close it as before. Verified: 533 application tests pass; lint, format and the guards pass; the accessibility sweep, 72 tests, passes in Chromium and WebKit (Firefox does not launch here; CI runs it); the contact sheet looked at (Home, Edit profile, the clock at 1280 and 390 px) and a confirmation screenshotted; 26 acceptance scenarios pass locally after three script fixes (private repo, testing/runs of 2026-11-09).
- **Human Review Status**: Pending review
- **Git Hash**: 58ba665

## [2026-11-09 14:20 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: The Events list was slow enough on dev to threaten the site (SK, 2026-11-09): find why and fix it.
- **Sections/Files Affected**: apps/events/views.py (the list works out coverage only for a published or locked event); apps/events/tests/test_manage.py (a test that a canceled or draft event's coverage is never worked out).
- **Nature of Contribution**: Diagnosis and a fix. Cause: an issue (bb8dac5's phase, 6e0ef1c's commit) gave every upcoming event a captain may manage its coverage counts, worked out slot by slot, and an upcoming event includes a canceled one whose dates are ahead; on dev an officer had 377 canceled acceptance-test events. Verified: 534 application tests pass; lint and format pass.
- **Human Review Status**: Pending review
- **Git Hash**: 3d1a108

## [2026-11-10 12:29 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Four layout fixes SK found (2026-11-10): a vertical scrollbar on the event's Roster / Manage / Who took part tab bar; the roster Key's symbols, badges and words not lined up; a slot's tone line stopping short of the cell's bottom on a setup or breakdown row; the calendar feed's address not centred on its Copy button.
- **Sections/Files Affected**: static/css/app.css (.tabs draws its line as an inset shadow and its tabs lose the -1px margin; the Key in the overview as two subgrid columns, every symbol 1.25rem on the middle of a 1.5rem first line; .r-cell a flex column whose .slot-link fills it; .copyrow centres its items); templates/events/detail.html (each Key entry's badge and words in a span.what); apps/events/tests/test_roster.py (the pinned Open row includes the span).
- **Nature of Contribution**: Diagnosis and code. Causes: overflow-x: auto also makes overflow-y auto, and the tabs' -1px bottom margin overflowed the bar by a pixel; the Key's symbols sat inline on the text baseline with their own margins; the slot link kept its min-height while its cell stretched to a row made taller by the setup or breakdown badge; .copyrow stretched its items, leaving the text at the top of a box as tall as the button. Verified on scratch pages with the real stylesheet in Chromium and WebKit at desktop and phone widths, measured before and after, screenshots compared: the tab bar no longer scrolls vertically and still scrolls sideways on a phone; Key symbols share one centre, the words one left edge; the slot link reaches its cell's bottom on every row (8px short before); a copy row's text sits on the button's middle (10px high before). Firefox not run locally (it does not launch on this Mac; CI covers it). test_roster, test_on_air and test_interface pass; ruff, the club-neutral and requirement-ID checks pass.
- **Human Review Status**: Pending review
- **Git Hash**: a2e4150

## [2026-11-10 12:48 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Two more alignment fixes SK found (2026-11-10): the Events list's rows not centred (an undated event's title above its Manage button's middle), and the Outbox's filter bar (the State label off the select's middle, the select stretched, the count pushed to a line of its own).
- **Sections/Files Affected**: static/css/app.css (.panel .eventcard no longer overrides the rows' centring with flex-start; a toolbar's label loses the form label's bottom margin and its select takes its own width); templates/events/list.html (the date line written only for an event with a start, Upcoming and Past).
- **Nature of Contribution**: Diagnosis and code. Causes: an issue set the event rows to align-items: flex-start, against every other row's centre, and an undated event wrote an empty date line; in a toolbar, form label's .25rem bottom margin lifted the label, and select's width: 100% (to 28rem) stretched it. Verified on scratch pages with the real stylesheet in Chromium and WebKit, desktop and phone, measured before and after: an undated event's title 7px above the button's middle before, centred after, and a full row's tile, text and button on one centre; the Outbox's label, select, button and count on one line and one centre at 1280px, the select 240px instead of 448px; the members search box centred on its button (2px off before); no sideways scroll on a phone. apps/ops and apps/events tests pass.
- **Human Review Status**: Pending review
- **Git Hash**: f5c8152

## [2026-11-10 13:24 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: The Events list's rows with no divider between them (SK, 2026-11-10: "event list should get divider lines").
- **Sections/Files Affected**: static/css/app.css (.panel .eventcard + .eventcard draws the 1px line between rows).
- **Nature of Contribution**: Diagnosis and code. Cause: .panel .eventcard's border: 0 outranked ul.rows > li + li's border-top. Verified on a scratch page with the real stylesheet in Chromium and WebKit: no line above the first row, 1px above each later one; apps/events tests and test_interface pass.
- **Human Review Status**: Pending review
- **Git Hash**: b3a4954

## [2026-11-10 14:26 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: FR-42 as written (SK, 2026-11-10, "let's do 1"): a duplicate asks when the copy starts and moves with it; it carries everything FR-42 lists.
- **Sections/Files Affected**: apps/events/services/manage.py (duplicate_event shifts periods, on-air hours, slots and openings; copies eligibility rules, event-wide and per slot, reminder_hours_before, display_only, recurrence_text); apps/events/views_manage.py (event_duplicate reads the start, refuses one it cannot read); templates/events/_event_header.html (the dialog; the menu item opens it); templates/events/stages/publish.html (the button opens it; the panel's words); apps/events/tests/test_manage.py (three tests).
- **Nature of Contribution**: Analysis and code. Found by reading the creation flow at SK's request: the copy kept the old dates, and its on-air hours fell back to the whole event once the periods moved. Verified: all application tests pass; ruff and the repository checks pass; T11, T12, T18, T26 pass locally. T22 not run locally (known local failure); dialog not inspected on screen before the dev deploy.
- **Human Review Status**: Pending review
- **Git Hash**: d3cec5c

## [2026-11-10 14:52 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: The event creation gaps SK asked to fix (SK, 2026-11-10, "let's tackle each of the gaps sequentially - reproduce first, research the fix and implement"): removing a period, publishing with steps undone, dates in the past.
- **Sections/Files Affected**: apps/events/services/slots.py (held_only_by); apps/events/views_manage.py (period_delete cancels the slots only it held and refuses while anyone is signed up in them; the Periods step's counts; not_ready/publish_blocker; the past-period warning; Regenerate counts only live slots); apps/events/views.py (publish refuses; the Draft banner's reason; a completed event under Past); templates/events/stages/periods.html (the removal dialog), stages/publish.html and detail.html (greyed Publish with the reason; no "Every slot is spoken for" without slots); static/css/app.css (disabled buttons); docs/REQUIREMENTS.md (functional A17, A18); docs/INTERFACE.md (a control not usable yet); apps/events/tests/test_manage.py (13 tests).
- **Nature of Contribution**: Analysis, code and documentation. Each gap reproduced with a test that failed first; two defects found on the way (Regenerate's count, a completed event under Upcoming). Verified: 548 application tests pass; ruff and the repository checks pass; T11, T12, T13, T18, T37 pass locally.
- **Human Review Status**: Pending review
- **Git Hash**: 536ace6

## [2026-11-10 15:15 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: SK's amendment after trying the greyed Publish on a phone (SK, 2026-11-10: "instead of the greyed outpublish button there should be a line").
- **Sections/Files Affected**: templates/events/stages/publish.html and detail.html (the line in place of the Publish form); static/css/app.css (the line as body text; the disabled-button comment); docs/REQUIREMENTS.md (A17's amendment); docs/INTERFACE.md (the rule); apps/events/tests/test_manage.py, test_stages.py (a line, no form).
- **Nature of Contribution**: Code and documentation. Verified: 548 application tests pass; ruff and the repository checks pass; T11, T12, T37 pass locally.
- **Human Review Status**: Pending review
- **Git Hash**: 3140717

## [2026-11-10 15:27 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: CI failed on a345f43 before the production deploy SK approved (SK, 2026-11-10: "go ahead with the prod deploy after ci and a6 level check"): find why and fix it.
- **Sections/Files Affected**: apps/comms/tests/test_announce.py (the unsubscribe test checks the page for the member's name with the token taken out).
- **Nature of Contribution**: Diagnosis and a test fix. Cause: the unsubscribe page carries its token in the form address; signing.dumps time-stamps the token, so about 1 in 100 contain "Mo", the test member's name, and the check for the name failed by chance. Not a product defect: the name is never shown. Verified with the clock pinned to a second whose token contains "Mo": the old check fails, the new one passes; the file's 11 tests pass.
- **Human Review Status**: Pending review
- **Git Hash**: 9dcdb5e

## [2026-11-10 15:53 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Record SK's decisions on three redesign choices (SK, 2026-11-10: "1. keep the button, because a menu holding one item hides it behind an extra tap 2. keep the dot, since a badge on every unread row is noisy and the dot is the familiar convention. A screen reader is told in words either way. 3. no ✕."), and make the second true.
- **Sections/Files Affected**: docs/INTERFACE.md (a row's one act a button; an unread message keeps its dot, said in words; a confirmation has no ✕); templates/comms/my_messages.html (a hidden "Unread:" before an unread subject); static/css/app.css (the dot kept from a screen reader, with a fallback); apps/comms/tests/test_messages.py (a test).
- **Nature of Contribution**: Documentation and a fix. Claude had told SK a screen reader hears an unread message in words; checking before recording it showed only a CSS-drawn dot, so the word was added. Verified: 549 application tests pass; the member accessibility sweep passes in Chromium and WebKit; ruff and the repository checks pass.
- **Human Review Status**: Pending review
- **Git Hash**: b2a9db9

## [2026-11-11 12:48 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Let a captain put right a location or a position after adding it, on Manage › Locations (FR-51), instead of in the admin (SK, 2026-11-11: "we want to be able to edit the already added locations").
- **Sections/Files Affected**: apps/events/views_manage.py (location_edit and position_edit; LocationForm drops "First position" when editing); apps/events/urls.py (two routes); templates/events/stages/locations.html (Edit beside Add position, Rename on each position row); apps/events/tests/test_manage_dialogs.py (the two forms in the dialog checks, a new test); tools/a11y/test_axe.py and tools/a11y/test_form_layout.py (the two forms in both sweeps).
- **Nature of Contribution**: Code generation, test first: the new test failed before the views existed. Each change that alters a value is written to the audit log as an event edit, with the old and new values. A blank position name is refused on rename. Verified: 550 application tests pass; the accessibility sweep passes in Chromium and WebKit (72 passed, 1 skipped); ruff, the repository guards and the migration check pass. Not done: removing a location, and a location's own directions, know before you go and viability rule (FR-51).
- **Human Review Status**: Pending review
- **Git Hash**: 8642511

## [2026-11-11 13:01 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: A tick box and its words on one line, the words wrapping there when the field is narrow (SK, 2026-11-11, on dev's Edit location dialog: "the check box and the text should be like one row (though wrap text if it's too long)").
- **Sections/Files Affected**: static/css/app.css (a tick box's label grows from nothing beside its box); tools/a11y/test_form_layout.py (Manage's forms at 360px: no label starts below its box).
- **Nature of Contribution**: Code generation, test first: the new check failed on Edit details' "Display only" label at 360px before the CSS changed. Verified: the accessibility sweep passes in Chromium and WebKit (72 passed, 1 skipped); the contact sheet's Edit location at 390px, Edit details at 390px, Generate slots and the announcement's categories at 1280px read correctly.
- **Human Review Status**: Pending review
- **Git Hash**: 4f3dc7e

## [2026-11-11 13:13 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: A tick box and its words on one line in a dialog (SK, 2026-11-11, after trying 4f3dc7e on dev: "just make the text and check box be on the same row, they visually make no sense right now").
- **Sections/Files Affected**: static/css/app.css (4f3dc7e's label rule taken out, since it also stretched the labels on Choose a level; a field of tick boxes in a row of fields is as wide as its words on one line, and moves to a line of its own when they do not fit); tools/a11y/test_form_layout.py (Manage's forms at 560px and 360px: a tick box's words wrap only when its field has the whole row).
- **Nature of Contribution**: Code generation, test first: the new check failed on Edit location's "This is the club station" and Add opening's "Community Member" before the CSS changed. Cause: a dialog's rows are 28rem wide and start each field at 8rem, so three fields shared about 138px each. Verified: the accessibility sweep passes in Chromium and WebKit (72 passed, 1 skipped); the Edit location dialog, opened from its button, screenshotted at 1280px and 390px, shows the box and its words on one line.
- **Human Review Status**: Pending review
- **Git Hash**: ae8157b

## [2026-11-11 13:47 EST]
- **Tool**: Claude (Anthropic), claude-fable-5-2
- **Session Purpose**: Analyze the gaps in creating and managing an event at SK's request, then close the ones he chose (SK, 2026-11-11: "Yeah, i'd fix all 6", "let's include the "This is a private residence" as a tick box", "confirmaton only", "yes, truly delete it").
- **Sections/Files Affected**: apps/events/views_manage.py (period_edit; PeriodForm refuses an overlap; SeatFields refuses every role at 0; LocationForm gains the private-residence tick box and stacks its fields; position_delete confirms, audits, takes an emptied location, keeps a published event's last position; event_delete; deletable); apps/events/services/slots.py (left_outside); apps/events/views.py (a private residence's address only to people signed up there, captains and officers, FR-51); apps/events/urls.py; templates/events/stages/periods.html, locations.html, publish.html; templates/events/detail.html; static/css/app.css (a tick box level with its words' first line); docs/REQUIREMENTS.md (addendum A19 to A22; A21 corrects A18's citation of FR-102); apps/events/tests/test_manage_gaps.py (new, seven tests), test_manage_dialogs.py, conftest.py; tools/a11y/test_axe.py, test_form_layout.py, test_in_place.py.
- **Nature of Contribution**: Analysis and code generation. Each gap was reproduced in a throwaway test before it was reported. The seven tests were written before the code but not run red before it. Verified: 557 application tests pass; the accessibility sweep passes in Chromium and WebKit (72 passed, 1 skipped); ruff, the repository guards and the migration check pass; the new dialogs screenshotted at 1280px and 390px. Not run: the scenario scripts.
- **Human Review Status**: Pending review
- **Git Hash**: 1811945

## [2026-11-11 13:58 EST]
- **Tool**: Claude (Anthropic), claude-fable-5-2
- **Session Purpose**: Build the two first-priority event tickets: a location's own directions, know-before-you-go text and viability rule (FR-51), and setup and breakdown slots of their own length (FR-47). SK, 2026-11-11: "let's work through the remaining ui tickets so that everything is compete".
- **Sections/Files Affected**: apps/events/views_manage.py (Edit location is a page holding the directions, the location's notes and its own rule; the generator asks each setup and breakdown slot's length); apps/events/services/slots.py and manage.py (the lengths carried to the plan); apps/events/views.py and templates/events/detail.html (Getting there on the event page, a private residence's only to people signed up there, captains and officers); apps/events/services/notify.py (the reminder names the address and leads with the directions); templates/events/stages/locations.html (Edit links to the page); apps/events/tests/test_location_details.py (new, three tests), test_manage_dialogs.py.
- **Nature of Contribution**: Code generation, test first: the three new tests failed before the code. No addendum: the code now does what FR-51 and FR-47 say. Verified: 560 application tests pass; the accessibility sweep passes in Chromium and WebKit (72 passed, 1 skipped); ruff, the repository guards and the migration check pass; the location's page and the event page's Getting there screenshotted at 1280px. Not run: the scenario scripts.
- **Human Review Status**: Pending review
- **Git Hash**: c7bb481

## [2026-11-11 14:14 EST]
- **Tool**: Claude (Anthropic), claude-fable-5-2
- **Session Purpose**: Re-time, split or merge a slot that has people in it (FR-46), on SK's four decisions of 2026-11-11: "Stay, told, confirm again"; "Both halves"; "Back-to-back only"; "Refuse" once a slot has started or has a check-in.
- **Sections/Files Affected**: apps/events/services/reshape.py (new: frozen, misfit, retime, split, merge); apps/events/views_slots.py (slot_retime, slot_split, slot_merge; the slot page's context); apps/events/urls.py; templates/events/_slot_body.html (Change the time, split or merge, in the captain's section); apps/comms/defaults.py (the "slot.changed" message); static/css/app.css; docs/REQUIREMENTS.md (addendum A23); apps/events/tests/test_slot_reshape.py (new, four tests).
- **Nature of Contribution**: Code generation, test first: the four tests failed before the code. Verified: 564 application tests pass; the accessibility sweep passes in Chromium and WebKit (72 passed, 1 skipped); ruff, the repository guards and the migration check pass; the slot page's new section screenshotted. Not run: the scenario scripts.
- **Human Review Status**: Pending review
- **Git Hash**: 38c6faa

## [2026-11-11 15:15 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Navigation in the Material 3 style with Material Symbols icons, at SK's word ("for 145, i want material 3 style", 2026-11-11); the pill for the navigation only, SK's choice the same day over the issue's corner rule.
- **Sections/Files Affected**: apps/ops/templatetags/nav.py (the icon table: 44 Material Symbols Outlined paths, 24 px, weight 400, in place of hand-drawn line icons; the tag draws them filled); apps/ops/templatetags/MATERIAL_SYMBOLS_LICENSE (new, Apache-2.0); NOTICE; static/css/app.css (drawer entries 56 px with 24 px icons and 14 px labels, the rail 80 px with 56 by 32 px pills, the --r-pill token); tools/check_interface.sh (the pill allowed on the navigation's entries alone); docs/INTERFACE.md (Icons, Shape, where our rules win).
- **Nature of Contribution**: Code generation and edit. The icon paths were copied unmodified from github.com/google/material-design-icons. Verified: 564 application tests pass; the accessibility sweep passes in Chromium and WebKit (72 passed, 1 skipped; Firefox does not launch on this machine, CI runs it); ruff and the repository guards pass, and the guard was seen to refuse the pill elsewhere; contact sheets before and after (361 shots each) and the rail, drawer and hover compared by eye.
- **Human Review Status**: Pending review
- **Git Hash**: 2aaaa37

## [2026-11-11 15:26 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: The navigation's entries 48 px high in place of Material 3's 56, at SK's word ("make it 48px", 2026-11-11), after trying an issue on dev.
- **Sections/Files Affected**: static/css/app.css (the drawer entry's height, and in the drawer under 60rem); docs/INTERFACE.md (Shape).
- **Nature of Contribution**: Edit. Verified: the interface guard passes; the accessibility sweep passes in Chromium and WebKit (72 passed, 1 skipped).
- **Human Review Status**: Pending review
- **Git Hash**: 2541de7

## [2026-11-11 21:51 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Rework the event's tabs, step bar and optional steps in the Material 3 style, at SK's word ("build it now", 2026-11-11), on his four choices that day: the bar on the canvas, 8px chips, the M3 tab indicator, round connected step marks. Also the sidebar marking Events on Manage and Who took part.
- **Sections/Files Affected**: static/css/app.css (.tabs; the .stages block, including the rule that leaked the current step's fill onto the current optional step's link; the state-layer list); templates/events/stages/_layout.html (the optional steps as whole-chip links with their state inside); apps/events/views_manage.py (a `filled` flag per optional step); templates/base.html (nav_active for event_manage, event_step, participation); templates/ops/components.html (the kit's tabs, steps and chips; the Icons line); docs/INTERFACE.md (Links, A page that edits many things, Color, Shape, the workspace); apps/events/tests/test_stages.py (the chip's markup; a new test for the sidebar, seen to fail on the old line).
- **Nature of Contribution**: Design research and code generation. A multi-agent workflow (research, three designs with rendered mockups, three judges, a synthesis) proposed it; SK chose among its options. Verified: 565 application tests pass; the accessibility sweep passes in Chromium and WebKit (72 passed, 1 skipped; Firefox does not launch on this machine, CI runs it); ruff and the repository guards pass; the built pages screenshotted at 1280 light and dark, 390 and 360, in W3USR's color, with no page or tab-strip overflow and every chip 32px.
- **Human Review Status**: Pending review
- **Git Hash**: 31168ed

## [2026-11-11 22:11 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Messages and banners in Material 3's tonal style, on SK's choices of 2026-11-11 from three mocked options ("A: tonal + icon"; banners "Yes, same style"): no thick left edge and outline, a tint, the level's icon and its word in the level's color.
- **Sections/Files Affected**: static/css/app.css (four icon tokens, Material Symbols as CSS masks; .msg and its levels; .banner, its Careful variants and read-only; a forced-colors outline); docs/INTERFACE.md (Color, Feedback).
- **Nature of Contribution**: Design and code generation. No template changes: the icon is drawn on ::before, so the inline messages across the templates keep their markup. Verified: contrast measured in the browser for every level word and icon on its tint, light and dark, for the generic and W3USR colors (lowest 5.2:1); 564 application tests pass; the accessibility sweep passes in Chromium and WebKit (72 passed, 1 skipped); the interface guard passes; rendered at 900 and 390 px in both themes.
- **Human Review Status**: Pending review
- **Git Hash**: 2eabcb0

## [2026-11-11 22:45 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: The slot generator's estimate in the same tonal style as the messages, at SK's word ("can you do something similar with the thing that estimates the slots", 2026-11-11).
- **Sections/Files Affected**: static/css/app.css (.preview: the Note tint and info icon in place of the thick left edge; it shares the messages' icon rule and forced-colors outline); docs/INTERFACE.md (Feedback).
- **Nature of Contribution**: Edit. Verified: 564 application tests pass; the accessibility sweep passes in Chromium and WebKit (72 passed, 1 skipped); the interface guard passes; the form screenshotted at 1280 light and dark and 390.
- **Human Review Status**: Pending review
- **Git Hash**: 332a200

## [2026-11-12 12:11 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Three gaps found by the 2026-11-12 analysis, at SK's word: a sign-up with attendance, on an ended slot or an event that is over, is no longer deleted by I cannot make it or a captain's removal; a waitlist offer on a canceled slot or event can no longer be made or taken; an event that is over is no longer canceled, nor a canceled one twice.
- **Sections/Files Affected**: apps/events/models.py (SignUp.kept); apps/events/views.py (cancel_signup, confirm_remove_signup, cannot_by_token); templates/events/token_kept.html (new), _slot_body.html, my_schedule.html; apps/events/services/waitlist.py (seats_open refuses a canceled slot or an event not published or locked); apps/events/views_member.py and templates/events/waitlist_accept.html (a refused offer comes back to the offer page, which says why); apps/events/views_manage.py (event_cancel as one conditional update); templates/events/stages/publish.html (no Danger zone on an event that is over); apps/events/tests/test_record_kept.py (new, 11 tests, written first and seen to fail for the right reason); apps/ops/tests/test_interface.py (its slot moved into the future: the fixture's had ended).
- **Nature of Contribution**: Code generation, test first. Verified: 575 application tests pass; the accessibility sweep passes in Chromium and WebKit (72 passed, 1 skipped); ruff, the interface guard and the migration check pass; scenario scripts T11 to T18, T36 and T37 run locally (W3USR) with one failure, T18 step 2's count of people, which failed the same way on 2026-11-11 before this change (local ordering with T14).
- **Human Review Status**: Pending review
- **Git Hash**: 06a293e

## [2026-11-12 12:33 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: The remaining bugs from the 2026-11-12 gap analysis, at SK's word ("let's work thru bugs"); Display only on SK's choice "Refuse both ways".
- **Sections/Files Affected**: apps/events/services/waitlist.py (seats_open: a closed slot takes nobody); apps/events/views_slots.py (added seats offered to the waitlist); apps/events/services/reshape.py (merge moves waiting entries with their own rows, offers seats it opens, keeps the later slot's rules where the earlier has none, closed if either was, and records rules dropped); apps/events/services/notify.py (no "Not checked in" for an event no longer running); apps/events/views_manage.py (EventForm.clean_display_only; removing a period clips the on-air hours); apps/ops/tables.py and apps/accounts/views_members.py (the filter summary is empty while it narrows nothing, and Members uses the shared helper); templates/accounts/_filter.html and members.html ("Any position"); static/css/app.css (the unread dot and badge in the theme's accent); apps/events/tests/test_bug_batch.py (new, 9 tests) and a test in apps/accounts/tests/test_directory.py, all written first and seen to fail.
- **Nature of Contribution**: Code generation, test first. Verified: 585 application tests pass; the accessibility sweep passes in Chromium and WebKit (72 passed, 1 skipped); ruff, the interface guard and the migration check pass; contrast of the unread dot measured in the browser (dark: 6.7:1 W3USR, 7.2:1 generic; it was about 1.5:1); scenario scripts T07, T08, T11, T12, T16, T36 pass locally (W3USR).
- **Human Review Status**: Pending review
- **Git Hash**: 980c261

## [2026-11-12 18:44 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Fields with a default show it filled in (NAF's tickets of 2026-11-12), at SK's word ("whatever it says in the ticket, we need to do it"), on SK's choices that day: untouched fields follow the club's default ("Follow"), a "Club default" tag, and setup and breakdown lengths that follow the slot length live.
- **Sections/Files Affected**: apps/events/views_manage.py (EventForm's reminder; GenerateForm's setup and breakdown lengths with their *_edited flags; LocationForm's needs, without the own-rule box); apps/events/views_rules.py (rules parsed with "Any class", saved equal to the club's or the event's as nothing, every role starting from the rule that applies); apps/events/views_slots.py and templates/events/_slot_body.html (the slot override starts from the event's rule per role, with credentials and "Any class"); apps/events/services/eligibility.py (club_default_rule, same_rule); apps/events/services/viability.py (club_rule); apps/events/models.py and migration 0009 (help text only); templates/events/forms/_field.html and _fields.html (the tag, in the label; hidden fields in grouped forms); templates/events/stages/rules.html; static/js/app.js; tools/check_interface.sh (rejects blank-means-default help text); docs/INTERFACE.md (Forms); apps/events/tests/test_defaults_shown.py (new, 8 tests, written first) and test_location_details.py.
- **Nature of Contribution**: Code generation, test first. Also found and fixed on the way: the rules form could not say "a license of any class", so saving any rule for Mentor dropped the club's license requirement; and the slot override had no credentials boxes, so saving one dropped the event's. Verified: 593 application tests pass; the accessibility sweep passes in Chromium and WebKit (72 passed, 1 skipped); ruff, the guards and the migration check pass; the forms and their script exercised in a browser.
- **Human Review Status**: Pending review
- **Git Hash**: 73a889e

## [2026-11-12 18:56 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Two production fixes from the 2026-11-12 compliance review, at SK's word ("lets fix the account-takeover fix and the pillow and brotli upgrade for production"): a join form with a former member's address no longer brings the account back or signs anyone in; and pillow and brotli upgraded past 42 known advisories.
- **Sections/Files Affected**: apps/accounts/views_entry.py (join_form sends the returning account a link and answers as for any address; return_through, new); apps/accounts/entry.py (return_token, from_return_token: signed, a week, spent once back); templates/accounts/return.html (new); config/urls.py; apps/comms/defaults.py (account.returning); apps/accounts/tests/test_returning_members.py (the test that pinned the old behaviour replaced; new tests written first and seen to fail); requirements.txt (pillow 13.0.0, brotli 1.2.1); .github/workflows/ci.yml (the dependency audit can fail the build); apps/events/tests/test_defaults_shown.py (a club's name out of a docstring, which the club-neutral guard caught).
- **Nature of Contribution**: Code generation, test first. Verified: 597 application tests pass, the PDF test included; pip-audit reports no known vulnerabilities; the accessibility sweep passes in Chromium and WebKit (72 passed, 1 skipped); ruff, the three guards and the migration check pass; scenario T53 passes locally (11).
- **Human Review Status**: Pending review
- **Git Hash**: d6e5511

## [2026-11-12 19:30 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: A faculty advisor may issue a temporary password (FR-7), at SK's word ("give this capability to a faculty advisor", 2026-11-12), bounded to accounts below the holder's own level so it cannot take over a peer or a sysadmin.
- **Sections/Files Affected**: apps/ops/groups.py (may_issue_temporary_password); apps/accounts/views_members.py and templates/accounts/member_edit.html (the action and the button use it); docs/REQUIREMENTS.md (functional addendum A24); apps/accounts/tests/test_members.py (two tests, the bound one seen to fail first). The capability itself is given to W3USR's advisors in the private repository's club overlay.
- **Nature of Contribution**: Code generation, test first. Verified: 599 application tests pass; the accessibility sweep passes in Chromium and WebKit (72 passed, 1 skipped); ruff and the three guards pass.
- **Human Review Status**: Pending review
- **Git Hash**: e9a4dab

## [2026-11-12 20:42 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: The compliance review's two data-loss findings, at SK's word ("let's fix the data loss", 2026-11-12): a slot cancel or an access removal no longer deletes a sign-up with attendance, and the nightly encrypted backup (TR-22) exists.
- **Sections/Files Affected**: apps/events/models.py (Slot.kept); apps/events/services/notify.py (cancel_slot_with_people refuses a kept slot; access_removed leaves kept sign-ups); apps/events/views_manage.py and templates/events/_slot_body.html (the refusal and its sentence in place of the cancel button); apps/ops/management/commands/backup_nightly.py (new); apps/ops/jobs.py (backup:nightly registered); config/settings/base.py (BACKUP_DIR, BACKUP_AGE_RECIPIENT, BACKUP_NAME, BACKUP_KEEP_DAYS); docs/TECHNICAL_REQUIREMENTS.md (addendum A11); apps/events/tests/test_record_kept.py (two tests, seen to fail on the old code); apps/ops/tests/test_backup.py (three tests, new, with a stand-in age).
- **Nature of Contribution**: Code generation. Verified: 604 application tests pass, the PDF test included; ruff, the three guards and the migration check pass; the accessibility sweep passes except three Firefox tests, which fail because Firefox does not launch on this Mac (CI runs them).
- **Human Review Status**: Pending review
- **Git Hash**: 77061fb

## [2026-11-12 21:08 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Six of the open event and interface items from the 2026-11-12 gap analysis, at SK's word ("let's work on other tickets"): canceling an empty slot asks first; adding a period, location or position, and closing or reopening one slot, are audited; an error about a whole form is a Problem message; breadcrumbs are underlined only under the pointer and on focus; the stepper's done mark is the check icon and a table's last row has no stray line; fold-out headings take the same hover and focus as every other control.
- **Sections/Files Affected**: apps/events/views_manage.py; templates/events/_slot_body.html; templates/events/stages/_layout.html; templates/ops/template_edit.html (the crumb no longer repeats the heading, which axe flagged once crumbs lost their underline); static/css/app.css; config/settings/base.py (FORM_RENDERER, django.forms); templates/django/forms/errors/list/ul.html (new); apps/events/tests/test_slot_cancel_and_audit.py (new); apps/accounts/tests/test_flows.py; tools/a11y/test_crumbs.py (new, seen to fail without the rule); apps/events/tests/test_manage.py, test_record_kept.py, test_defaults_shown.py (a cancel now confirms; the override form sliced by its fold-out).
- **Nature of Contribution**: Code generation. Verified: 607 application tests pass; ruff and the guards pass; the accessibility sweep passes in Chromium and WebKit (72 passed, 1 skipped) with the new crumb test; Firefox does not launch on this Mac (CI runs it). The slot page and the new dialog were screenshotted and looked at.
- **Human Review Status**: Pending review
- **Git Hash**: 307189b

## [2026-11-12 21:30 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Five interface items from the 2026-11-12 gap analysis, with SK's choices of 2026-11-12: highlighted cards made neutral; Info and Open badges on the neutral tint with the word in the club's color; the white .note boxes drawn as Careful or Note messages; a switch's current choice drawn as the navigation's pill; the level page marks the current level by its fill; the coverage overview's weeks as a switch, its table in a panel.
- **Sections/Files Affected**: static/css/app.css; docs/INTERFACE.md (the badge line; Shape: the pill on a switch's choices); tools/check_interface.sh (the pill allowed on `.switch a`); apps/events/views_member.py (the week choices); templates: ops/dashboard.html, events/my_schedule.html, events/health_overview.html, credentials/password.html, accounts/acting_view.html, accept_invitation.html, accept_invitation_guardian.html, entry_links.html, invitations.html, join.html, member_detail.html, member_edit.html; tests: apps/ops/tests/test_badges.py (the info pair), apps/ops/tests/test_interface.py (the coverage overview), apps/accounts/tests/test_acting_view.py (the level page).
- **Nature of Contribution**: Code generation. Verified: 609 application tests pass; ruff and the guards pass; the accessibility sweep passes in Chromium and WebKit (74 passed, 1 skipped); the badge's contrast measured in a browser at 5.5:1 or more in both themes with the default navy and a dark purple; each changed page screenshotted light and dark and looked at.
- **Human Review Status**: Pending review
- **Git Hash**: bfde20c

## [2026-11-12 22:14 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: SK's decision of 2026-11-12: marking an event completed early tells each person with a slot still to come that their slots will not run (a new message, `event.completed_early`, in the mandatory cancellation category), and the confirmation dialog says how many first.
- **Sections/Files Affected**: apps/events/models.py (Event.signups_ahead, people_ahead); apps/events/services/lifecycle.py (set_state); apps/comms/defaults.py (the message and its description); templates/events/stages/publish.html (the dialog); apps/events/tests/test_record_kept.py (one test).
- **Nature of Contribution**: Code generation. Verified: 610 application tests pass; ruff and the guards pass; the accessibility sweep passes in Chromium and WebKit (74 passed, 1 skipped).
- **Human Review Status**: Pending review
- **Git Hash**: 7e66d35

## [2026-11-12 22:58 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Two findings of the 2026-11-12 compliance audit, at SK's word, and the decisions behind them and a third in the functional addendum (A25 to A27): adding or confirming an address on another account is bounded to accounts below the actor's level (A24's bound, now one `outranks()`); mail from the sign-in library reaches a minor's guardians, carries the club Reply-To, and is filed in My messages without its link.
- **Sections/Files Affected**: apps/ops/groups.py (outranks; may_issue_temporary_password uses it); apps/accounts/views_addresses.py (may_edit, may_correct); apps/accounts/views_members.py (the two flags for the page); templates/accounts/_addresses.html (draws only what the reader may use); apps/accounts/adapter.py (render_mail: guardians and Reply-To; send_mail: the filed copy); docs/REQUIREMENTS.md (addendum A25, A26, A27); apps/accounts/tests/test_addresses.py and test_phase7.py (one test each, both seen to fail on the old code).
- **Nature of Contribution**: Code generation and documentation. Verified: 613 application tests pass; ruff and the guards pass; the accessibility sweep passes in Chromium and WebKit (74 passed, 1 skipped) after the address change; check.sh's one failure is the PDF test without the Homebrew library path, which passes with it.
- **Human Review Status**: Pending review
- **Git Hash**: 9c378ce

## [2026-11-15 22:02 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5; four subagents on claude-opus-5-5, each in its own git worktree, one area each
- **Session Purpose**: Work through the over-engineering tickets at SK's word ("let's work thru these tickets"), about fifty of them. SK's decisions on 2026-11-15: the publish and openings announcements go to people_who_may("view_directory"); seats_open replaces the hand check only in the bulk sign-up; the Pillow item is not done.
- **Sections/Files Affected**: 72 files under apps/, config/, static/ and tools/, 50 commits (from 54ff8c0, one per ticket; the range is listed in the hash field). New: apps/ops/forms.py (NoColon); apps/comms/migrations/0004 (drops Outbox.channel and two states never set). Deleted: apps/events/services/calendar.py and its test; apps/accounts/management/. Net 1,189 lines out, 474 in.
- **Nature of Contribution**: Code generation (refactoring). The behaviour changes are only the ones the tickets state:
  - A two-level account gets one announcement, not two, and superusers are now included (new test, seen to fail on the old code).
  - A slot that misses both rules shows one error, not two.
  - The club_import allow-list gains h5, details, summary and small.
  - The outbox filter loses two options that matched nothing.
  - The components page lists three fewer icons.
  - Announce filters from the raw POST are not whitespace-stripped.
  Verified: ruff, the three guards, compile_locale and the migration check pass; every application test passes; the accessibility sweep passes in Chromium and WebKit (74 passed, 1 skipped). Firefox does not launch on this Mac; CI covers it.
- **Human Review Status**: Pending review
- **Git Hash**: 632a17f to 77d3695 (code), b3017cf (this entry)

## [2026-11-16 12:21 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Fix the app tests' random failures under xdist, at SK's word.
- **Sections/Files Affected**: conftest.py (an autouse fixture that clears the cache before each test, so allauth's rate-limit counters do not carry from one test to the next in a worker).
- **Nature of Contribution**: Code generation. Verified: ruff passes; `pytest apps -n auto` passed five runs in a row (609 passed each); the a11y sysadmin role passes in Chromium and WebKit with the fixture in place.
- **Human Review Status**: Pending review
- **Git Hash**: 7c53c5a

## [2026-11-16 12:45 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Build two of NAF's tickets at SK's word ("let's work through NAF tickets"): the member picker (SK, 2026-11-16: the role first) and Manage this slot.
- **Sections/Files Affected**: New: apps/accounts/pick.py, templates/_member_pick.html, templates/events/forms/_captain_pick.html, tools/a11y/test_member_pick.py, apps/accounts/migrations/0027 (the user ordering ignores case). Changed: apps/events/views_slots.py, views_manage.py, views_adults.py, views_rules.py; templates/events/_slot_body.html, adults.html; static/css/app.css; apps/accounts/models.py, apps/comms/announce.py, apps/credentials/views_reports.py (case-insensitive ordering); docs/INTERFACE.md (the heading and the disclosure exceptions); apps/events/tests/test_roster.py.
- **Nature of Contribution**: Code generation. Sign someone up, Appoint a captain and a responsible adult choose a member by typing part of a name or callsign; the page answers ?q= itself, so Find (script off) and as-you-type (htmx) share one server path. The slot's captain box is a closed disclosure, Manage this slot, open again after an action from inside it, with its two inner folds flattened. Verified: ruff, the three guards and the migration check pass; app tests 613 passed; the a11y sweep 76 passed, 1 skipped (Chromium and WebKit); the new browser test passes in both and was looked at in screenshots at desktop and phone width. The scenario suite has not yet been run on this change.
- **Human Review Status**: Pending review
- **Git Hash**: e8d5730

## [2026-11-16 12:47 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Build NAF's ticket on the "depends on one person" state (NAF, 2026-11-12: remove it everywhere, the warning emails included).
- **Sections/Files Affected**: apps/events/services/viability.py (evaluate no longer produces at_risk; would_break and the reasons follow), roster.py, notify.py, slots.py, participation.py; apps/events/views_member.py; apps/comms/announce.py and views_announce.py (the filter choice goes; a saved "thin" means covered); templates/events/health_overview.html; tests in apps/events/tests (test_viability, test_roster, test_status_words).
- **Nature of Contribution**: Code generation (removal). A slot that can run is Covered with no note; no warning email, role-change confirmation, announce filter or count for depending on one person; "below preferred class" kept (FR-61). The setting defaults.at_risk_horizon_hours keeps its key: it is still the warnings' horizon and its words on Settings already read "short of people". Verified: ruff, the guards, app tests 613 passed.
- **Human Review Status**: Pending review
- **Git Hash**: 25bafe0

## [2026-11-16 12:54 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Build NAF's ticket on the club station as a new event's location (SK, 2026-11-16: created with the event, with the station's address, directions and notes as club settings).
- **Sections/Files Affected**: apps/events/views_manage.py (event_create makes the club station location and a position, Station, for every event that is not display-only); apps/ops/views_settings.py and templates/ops/settings.html (club.station_address, club.station_directions_html, club.station_kbyg_html; a rich-text kind for Settings); config/club.example.yaml; tests: test_manage.py (new test; two helpers clear the default location so the tests that add their own keep their meaning), test_manage_gaps.py, apps/ops/tests/test_settings_and_privacy.py (new test).
- **Nature of Contribution**: Code generation. Verified: ruff, the guards and the migration check pass; app tests 615 passed; the sysadmin a11y sweep passes in Chromium and WebKit with the Settings page's three editors.
- **Human Review Status**: Pending review
- **Git Hash**: d9225f8

## [2026-11-16 13:13 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Build NAF's tickets on changing seats across many slots (SK, 2026-11-16: set, add or remove N) and on the roster marks saying what they mean; record SK's and NAF's decisions of 2026-11-12 and 2026-11-16 as functional addendum A28 to A31.
- **Sections/Files Affected**: apps/events/views_slots.py (seats_refused and set_seats shared by Save seats and the new Change seats bulk action); templates/events/confirm_bulk_seats.html (new: choose, review, apply); templates/events/detail.html (Change seats in the bulk bar, Select every slot for captains, the Key's line on the license letter); static/js/app.js (Select every slot); templates/events/_roster_cell.html, static/css/app.css, apps/accounts/models.py (license_letter_says; a hover tooltip on each mark and on the letter); docs/REQUIREMENTS.md (A28 to A31); tests in apps/events/tests/test_roster.py and apps/accounts/tests/test_entry_links.py.
- **Nature of Contribution**: Code generation and documentation. The tooltip shows on hover only: the marks sit inside the slot's link and take no focus of their own; keyboard and touch users have the Key and the slot's dialog. Verified: ruff and the guards pass; app tests 617 passed; the a11y sweep 76 passed, 1 skipped (Chromium and WebKit); the roster, the tooltip and the review page looked at in screenshots, where a wrap of the lettered name was found and fixed.
- **Human Review Status**: Pending review
- **Git Hash**: 7afd51f

## [2026-11-16 13:24 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Record SK's decision (2026-11-16: one start and end per event; a split contest's break as on-air hours) as functional addendum A32. The build waits on a findings report to SK.
- **Sections/Files Affected**: docs/REQUIREMENTS.md (A32; the addendum's footer).
- **Nature of Contribution**: Documentation (decision record, drafted from SK's message).
- **Human Review Status**: Pending review
- **Git Hash**: b0cedfa

## [2026-11-16 13:54 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: As SK decided on 2026-11-16: one start and end per event, as two fields on Event (OperatingPeriod deleted); a split contest's break as time outside the on-air hours; the start and end edited, never removed; an operating slot has to fit inside the on-air hours. No page says "operating period".
- **Sections/Files Affected**: apps/events/models.py, migrations/0010_one_start_and_end_per_event.py (merges each event's periods, keeps breaks off the air); services/slots.py (span_of, left_outside on the event, fits_on_air, on-air helpers), reshape.py, manage.py (duplicate), participation.py (a row per stretch of on-air hours), roster.py, notify.py, lifecycle.py, mentors.py; views_manage.py (span_edit and SpanForm replace period_add, period_edit, period_delete and the overlap check; the step "span", the old "periods" address redirects), views.py, views_member.py, views_slots.py, urls.py, admin.py, templatetags/workspace.py; apps/ops/api.py, views.py, seed_demo.py; templates (events/stages/span.html, renamed from periods.html, and the stages, header, participation, dashboard and list pages); docs: REQUIREMENTS.md (A32 completed), TECHNICAL_REQUIREMENTS.md (A12), INTERFACE.md; tests across apps/events, apps/accounts, apps/comms, apps/ops and tools/a11y, and a new migration test.
- **Nature of Contribution**: Code generation, data migration, documentation. The edit refusal counts people, not sign-ups (the part of an issue still on this path). Verified: ruff, the guards and the migration check pass; app tests 615 passed, including the migration test (a split contest, own hours running into a gap, touching periods, none); the a11y sweep 76 passed, 1 skipped (Chromium and WebKit). Dev and production hold no event with more than one period (read-only checks).
- **Human Review Status**: Pending review
- **Git Hash**: 27ee4d4

## [2026-11-16 14:43 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Build NAF's ticket on when a regular meeting or net meets (SK, 2026-11-16: weekly, monthly on a weekday, monthly on a date; an optional note; the old text read where it can be; the next date shown). Record it as functional addendum A33.
- **Sections/Files Affected**: apps/events/services/meets.py (new: the line, the next meeting, the parser for old text); apps/events/models.py and migrations/0011 (fields; recurrence_text renamed meeting_note and read into the fields); views_manage.py (EventForm's fields, reveal and checks; the details summary; times kept as text in the audit row); services/manage.py (duplicate carries them); templatetags/times.py (meets_line, next_meets); templates/events/forms/_field.html (data-reveal attributes), list.html, detail.html; static/js/app.js (reveals nest and take several values); docs/REQUIREMENTS.md (A33); tests: test_meets.py (new), test_migration_one_span.py, test_manage.py, test_phase2.py, test_bug_batch.py.
- **Nature of Contribution**: Code generation, data migration, documentation. A real bug found on the way: saving the details wrote a time into the audit row's JSON and failed; fixed. Verified: ruff, the guards, the migration check; app tests 621 passed; the a11y sweep 76 passed, 1 skipped (Chromium and WebKit); the form looked at in a browser, where the fields stay hidden until Display only is ticked and hide again when it is unticked.
- **Human Review Status**: Pending review
- **Git Hash**: 83dd539

## [2026-11-16 14:53 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: NAF's ticket on dates and times, first half: one form for every date and time shown (SK, 2026-11-16: the year dropped in rows and lists; plain dates as 21 Nov 2026; ISO kept for machines). The UTC entry boxes follow in the next commit.
- **Sections/Files Affected**: apps/ops/when.py (new: utc, utc_span, day, local, local_span); apps/events/templatetags/times.py (the when tag through it; filters utc_time, utc_time_short, plain_day; tag utc_span); services/roster.py (_span), notify mail through it; 21 templates (accounts, comms, credentials including the agreement PDF, events, ops); Python messages and mail in apps/accounts, apps/credentials, apps/events (views, views_manage, views_rules, views_slots, services eligibility, mentors, reshape); Slot.__str__; tools/check_interface.sh (refuses a hand-written UTC format); docs/INTERFACE.md (Dates and times); tests updated for the wording, and apps/ops/tests/test_when.py (new).
- **Nature of Contribution**: Code generation and documentation. One wording change beyond the format: a slot clash now reads "already has a slot at <span>" (it said "from … to …"). CSV, the calendar feed, the audit log's values and value= attributes keep ISO 8601. Verified: ruff, the guards (the new rule included), app tests 624 passed.
- **Human Review Status**: Pending review
- **Git Hash**: cf10c8e

## [2026-11-16 15:00 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Second half: UTC typed as numbers whatever the browser's locale (SK, 2026-11-16: 2100 accepted); record 274 as functional addendum A34.
- **Sections/Files Affected**: apps/ops/when.py (parse_utc, typed, HELP), apps/ops/forms.py (utc_field: a plain text box); apps/events/views_manage.py (SpanForm, which the on-air range form shares, and AddSlotForm; span_edit), views_rules.py (OpeningForm), views_slots.py (_typed_utc for re-time, split and duplicate); templates/events/_slot_body.html, _event_header.html (text boxes with their help); plain dates typed as 2026-11-21: apps/accounts/views_entry.py, templates/accounts/member_edit.html, templates/credentials/password_manage.html; docs/REQUIREMENTS.md (A34); tests: apps/ops/tests/test_when.py, test_manage_gaps.py (through the form), test_manage.py, test_slot_reshape.py, tools/a11y/test_manage_dialog.py.
- **Nature of Contribution**: Code generation and documentation. The boxes take 2026-11-21 21:00, 2026-11-21 2100 and ISO's 2026-11-21T21:00, and refuse anything else with how to write it (a US browser's 11/21/2026 09:00 PM included). Verified: ruff and the guards; app tests 626 passed; the a11y sweep 76 passed, 1 skipped (Chromium and WebKit); the dialog looked at in a browser set to en-US, where the boxes stay 24-hour.
- **Human Review Status**: Pending review
- **Git Hash**: 3ae3369

## [2026-11-16 15:16 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Fix two faults the scenario suite found in the first half of the dates-and-times work.
- **Sections/Files Affected**: apps/ops/when.py (an ISO date stored as text is read as a date, and anything else shown as it is); apps/ops/tests/test_when.py; templates/accounts/member_detail.html, member_edit.html, templates/credentials/agreements.html, password_manage.html (dates printed with no filter now read 21 Nov 2026).
- **Nature of Contribution**: Bug fix. The signed agreement's PDF answered 500 right after an approval: the approval keeps the typed expiry as text on the record it renders, which Django's own date filter had silently printed as nothing and the new filter refused (scenario T40). Four places printed a date with no filter at all, in Django's "Sept. 1, 2027" (scenario T08). Verified: app tests 627 passed; the guards.
- **Human Review Status**: Pending review
- **Git Hash**: a3ef631

## [2026-11-16 16:52 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Review the interface for inconsistency across pages, then fix the two findings SK chose: a license expiry still printed in Django's US format, and the Outbox's one-off state filter.
- **Sections/Files Affected**: templates/accounts/member_detail.html (license expiry through plain_day, missed by the dates-and-times work); apps/comms/views.py, templates/ops/outbox.html (the state filter is now the shared filter panel with a Search button, as on Members and Approvals; it holds a set, and paging keeps it); apps/comms/tests/test_messages.py (two states at once).
- **Nature of Contribution**: Review and bug fix. The review walked a dozen pages of the seeded demo at desktop and phone width; its other findings (page headers, notices, card headings) are not acted on here. Verified: ruff and format; app tests 627 passed; the a11y sweep for the officer role passed in Chromium and WebKit (Firefox not run locally); Outbox looked at in a browser with no filter, two states ticked, and at phone width; the profile reads "expires 4 May 2029".
- **Human Review Status**: Pending review
- **Git Hash**: 60fb11a

## [2026-11-16 17:08 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Fix the one finding from a review of 60fb11a: an Outbox link from before the shared filter (`?state=`, the old drop-down's "All") showed an empty table under a filter reading "Any state".
- **Sections/Files Affected**: apps/ops/tables.py (`chosen` skips blank values, for every page that uses it: Outbox, Approvals, Access rosters); apps/comms/tests/test_messages.py (`?state=&page=1` shows every message).
- **Nature of Contribution**: Review and bug fix. Verified: ruff and format; app tests passed; the new check fails without the fix. The a11y sweep was not re-run: no page markup changed.
- **Human Review Status**: Pending review
- **Git Hash**: 9fb2ee7

## [2026-11-16 17:58 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Message text listed the slot-changed message by its key, "slot: changed", with no Who gets it.
- **Sections/Files Affected**: apps/comms/defaults.py (`TEMPLATE_WORDS` gains `slot.changed`: "A slot's time was changed", everybody in the slot); apps/comms/tests/test_messages.py (every message in `DEFAULTS` has an entry in `TEMPLATE_WORDS`).
- **Nature of Contribution**: Bug fix and test. Verified: the new test fails without the entry and passes with it, so slot.changed was the only one missing; ruff and format; app tests passed; scenario T29 against a local server, 20 pass, 0 fail (its script fix is in the private repository).
- **Human Review Status**: Pending review
- **Git Hash**: 39c5e4b

## [2026-11-16 18:33 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: At SK's word, replace the typed time boxes with the browser's own date and time picker, with a switch to enter times in UTC or the event's own zone, because, as NAF raised, some people know only US time while contests run in UTC (functional A35).
- **Sections/Files Affected**: apps/ops/forms.py (`utc_field` is a datetime-local box that reads the event's zone when told; `clock()` sets that from the posted switch); apps/ops/when.py (`typed` gives the box value 2026-11-21T21:00; the typed-box help goes); apps/events/views_manage.py, views_rules.py, views_slots.py (every time form passes the event's zone: start and end, on-air hours, Add a slot, Move, Split, The copy starts, Opens at; the form intro no longer says "in UTC"); apps/events/templatetags/times.py (`zone_name`); templates/events/_slot_body.html, _event_header.html (picker boxes carrying the zone); apps/accounts/views_entry.py, templates/accounts/member_edit.html, templates/credentials/password_manage.html (date pickers for plain dates); static/js/app.js (the Times in switch: converts the boxes, relabels them, shows the other clock beneath, remembers the choice); static/css/app.css (the switch on one line); docs/REQUIREMENTS.md (addendum A35); tests: apps/ops/tests/test_when.py, apps/events/tests/test_manage.py, test_manage_gaps.py, test_slot_reshape.py.
- **Nature of Contribution**: Code generation, documentation (addendum), tests. Verified: ruff, format and the interface guard; app tests passed, with two new (a form reads Eastern only when its switch says so; a slot moved in Eastern lands at the right UTC); the switch's conversion checked in Node across both 2026 DST changes (the repeated 01:30 in November reads as the first, as the server does); the a11y sweep in Chromium and WebKit (its demo club is UTC, so the switch itself is not swept); in a browser, an event in America/New_York shows the switch, converts to Eastern, and saving in Eastern keeps the same UTC start and end. The scenario suite against a local generic server: 45 passed, 5 errors (T08, T16, T25, T31, T51), none in a time box: the generic club's UTC zone and mail off, a button row's layout, a level marking.
- **Human Review Status**: Pending review
- **Git Hash**: ddc7720

## [2026-11-16 18:50 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Reconcile the requirements with the 12 to 16 November window (fbcaae8..242faf9), from the private repository's /reconcile.
- **Sections/Files Affected**: docs/TECHNICAL_REQUIREMENTS.md (addendum A13: `Outbox` has no channel, and its two never-written states are gone, after an issue; the footer's date list).
- **Nature of Contribution**: Analysis and documentation (addendum). Every behaviour change in the window was checked for its functional addendum (A24 to A35, all present); the one requirement left untrue was the technical data-model table's `Outbox` channel. The body is not edited. Verified: the club-neutral and requirement-ID guards.
- **Human Review Status**: Pending review
- **Git Hash**: bc265c8

## [2026-11-16 19:05 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: After research into dual UTC/local time entry (SK's request), refuse a local time the clocks skip or repeat instead of guessing it, and make the line under each time box readable by a screen reader (A35).
- **Sections/Files Affected**: apps/ops/when.py (`in_zone`: a box's time on the event's clock, refused in the hour the clocks go forward and the hour they go back); apps/ops/forms.py (`utc_field` reads through it); apps/events/views_slots.py (`_typed_utc` returns why a local time was refused; Move and Split say so); apps/events/views_manage.py (The copy starts says so); static/js/app.js (the switch finds none or two instants for such a time, warns under the box, empties the box rather than guess when switching, and links the line to its box with aria-describedby); docs/REQUIREMENTS.md (A35's line on repeated times now says they are refused); tests: apps/ops/tests/test_when.py, apps/events/tests/test_slot_reshape.py.
- **Nature of Contribution**: Research, code generation, documentation, tests. The research (practitioner docs and threads, no usability study found) mostly confirmed A35; it found that at 2:30 AM on the night the clocks go forward the switch's line said 06:30 UTC while the server stored 07:30 UTC, which was reproduced before the fix. Verified: ruff, format and the interface guard; app tests passed with the new cases; the switch's arithmetic checked in Node (8 Mar 2:30 none, 1 Nov 1:30 two, ordinary times unchanged); the a11y sweep in Chromium and WebKit; in a browser, 2:30 AM on 8 Mar on Eastern warns under the box and is refused on save with the form kept.
- **Human Review Status**: Pending review
- **Git Hash**: 9d49c2d

## [2026-11-17 12:43 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: The quick interface fixes from SK's 2026-11-16 review: the Outbox's dates, one "Mail is not being sent" notice, and page names that agree between sidebar, tab title and heading.
- **Sections/Files Affected**: templates/ops/_mail_off.html (new: the one notice; on the Outbox it ends "They are all below." instead of linking to itself); templates/ops/dashboard.html, templates/accounts/invitations.html, templates/ops/outbox.html (use it; the Outbox's column reads When and its dates carry the year; the unused `nav` load goes); apps/ops/views.py, apps/comms/views.py (the duplicate `delivery_mode` goes; the club context processor's `email_delivery_on` serves all three); templates/credentials/approvals.html (heading Approvals); templates/comms/my_messages.html (tab title Messages); templates/accounts/invitations.html (tab title Invite a member); apps/comms/tests/test_messages.py.
- **Nature of Contribution**: Code generation, tests. Verified: ruff, format, the three repository guards, makemigrations --check; app tests all passed, with the extended Outbox test (the notice on Home, Outbox and Invite; the Outbox not linking to itself); the a11y sweep in Chromium and WebKit.
- **Human Review Status**: Pending review
- **Git Hash**: 01f7cfb

## [2026-11-17 12:58 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: One page header for every page with actions, after SK's 2026-11-16 interface review: Approvals and Invite laid out their heading rows differently.
- **Sections/Files Affected**: templates/accounts/invitations.html, member_detail.html, member_edit.html (`titlerow` becomes `page-head`, the button inside `.actions`); static/css/app.css (`.titlerow` deleted; `.page-head` leaves 1rem below, the same as a plain heading, where it left 1.25rem and `titlerow` .5rem plus the lede's margin; print hides every header's actions).
- **Nature of Contribution**: Code generation. Verified: the three repository guards; app tests all passed; the a11y sweep in Chromium and WebKit; screenshots of the profile and Invite pages.
- **Human Review Status**: Pending review
- **Git Hash**: 2469de9

## [2026-11-17 13:22 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Card headings, after SK's 2026-11-16 interface review: every box's name reads as a panel header's does.
- **Sections/Files Affected**: static/css/app.css (a section's or card's `h2` at `--t-lede`, as a panel header's; a card's padding 1rem 1.25rem, as a section's, so every box's name sits 17 px from its edge); templates/accounts/invitations.html (Invitations so far is a panel with a header, as Approvals' Decisions taken); docs/INTERFACE.md (the type table: a box's name is 18 px).
- **Nature of Contribution**: Code generation, documentation. Measured before and after in a browser on the demo, every page the sidebar reaches plus an event, its Manage page, profile editing and mentors: box names were 18 px in panels and 20 px in sections and cards, cards 4 px lower; after, all 29 read 18 px at 17 px. Verified: the three repository guards; app tests all passed; the a11y sweep in Chromium and WebKit; screenshots of the profile and Invite at desktop and phone width.
- **Human Review Status**: Pending review
- **Git Hash**: 908e7c9

## [2026-11-17 14:02 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Fix CI's Firefox accessibility failure on Invite (axe scrollable-region-focusable on `.table-wrap` at 390 px) at its root, and, at SK's word, set a stacked table's rows apart by a rule instead of drawing each as a card.
- **Sections/Files Affected**: static/css/app.css (under 40rem a table's header row is hidden as Tailwind's `sr-only` hides a thing, a 1px clipped box, not moved off to the left at full height; a stacked row has a rule below it, not a border and corners of its own, and every line of it sits at one inset); docs/INTERFACE.md (Tables: both, with the reason).
- **Nature of Contribution**: Bug fix, research, design change. Research: MDN's overflow page (`overflow-x: auto` makes `overflow-y` auto too) and Tailwind's `sr-only` declarations from its source. Measured in Chromium and WebKit: the hidden header of the empty Approvals log reached 236 px below its wrapper, counted by neither; Approvals passed in Firefox only because its header holds sort links, which axe accepts as focusable content; after the change the header is a 1px box inside the wrapper on every page measured. Verified: the interface guard; the a11y sweep in Chromium and WebKit, twice (one member-picker timing failure that passed alone); screenshots at 390 px of Outbox, Invite, Members, Approvals and the profile. Firefox does not launch on this Mac (an upstream bug), so CI is its only check.
- **Human Review Status**: Pending review
- **Git Hash**: 8236517

## [2026-11-17 14:37 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Fix the findings of SK's 2026-11-17 code audit of the 16 and 17 November work (SK: "now you can go ahead").
- **Sections/Files Affected**: apps/ops/when.py (a local span across a clock change names each end's zone; one 12-hour clock, `twelve_hour`); apps/events/templatetags/times.py (a meeting's Next reads in the one local form); apps/events/services/meets.py (uses `twelve_hour`; a weekday starts a word); apps/events/views_slots.py (Change seats is every slot or none; a seat's waitlist offer goes once the change is saved); apps/events/views_manage.py (saving start and end is one transaction); apps/events/services/participation.py, views_member.py, templates/events/participation.html (Hours with someone signed up, and Hours covered for slots that can run, as the roster says); static/css/app.css (the at-risk rule goes); docs/REQUIREMENTS.md (addendum A36); tests: apps/ops/tests/test_when.py, apps/events/tests/test_meets.py, test_roster.py, test_participation.py, test_bug_batch.py.
- **Nature of Contribution**: Code generation, documentation (addendum), tests. The partial Change seats was first reproduced on a throwaway demo database with a real SQLite lock (2, 2, 2 became 3, 2, 2, then 4, 3, 3 on retry); the new test fails without the transaction and passes with it. Verified: ruff, format, the three guards, makemigrations --check; app tests all passed; the a11y sweep in Chromium and WebKit; scenarios T11, T12, T37 and T41 locally.
- **Human Review Status**: Pending review
- **Git Hash**: 25399b7

## [2026-11-17 15:47 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: FR-67: A member's email and phone, and a surname or a first name kept behind a preferred one, no longer reach members through the responsible-adult page or the directory's search. SK chose the shape for 327 on 2026-11-17: the picker keeps offering any adult member by name; their details stay with captains and officers.
- **Sections/Files Affected**: apps/events/models.py (`ResponsibleAdult.contact_email` and `contact_phone`: a named member's own details); apps/events/views_adults.py (naming a member, by the picker or from the saved list, links them and copies nothing); apps/events/migrations/0012_a_named_member_is_a_link_not_a_copy.py (clears the copies already stored on rows that link a member); templates/events/_slot_body.html (captains read the contact details; others the phone a guardian typed, never a member's); apps/accounts/views_members.py (a member's search matches the preferred name, the first name where there is none, and the callsign; the surname, the first name and the addresses are an officer's search); tests: apps/accounts/tests/test_phase7.py, test_members.py.
- **Nature of Contribution**: Code generation, a data migration, tests. Each new test fails against the code before it and passes after. Verified: ruff, format, the three guards, makemigrations --check; app tests all passed; the a11y sweep in Chromium and WebKit (one member-picker timing failure under load, passing alone twice; that test covers the slot dialog, untouched here); scenarios T07, T11, T22, T23, T24, T38, T44, T47 and T53 locally.
- **Human Review Status**: Pending review
- **Git Hash**: ee8f191

## [2026-11-17 16:00 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: FR-7: A temporary password works for exactly one sign-in.
- **Sections/Files Affected**: apps/accounts/signals.py (at the sign-in that uses it, the temporary password is made unusable and the session keeps its auth hash, so that session can only set the member's own password; audit row `password.temporary_spent`; the flag also clears on allauth's `password_set`); apps/accounts/middleware.py (the forced step is Set Password, `/accounts/password/set/`, which asks for no current password); tests: apps/accounts/tests/test_flows.py (new: one sign-in, a second refused, the session sets a password and goes on), test_profile_and_invites.py and apps/ops/tests/test_bootstrap_sysadmin.py (the forced step's new address).
- **Nature of Contribution**: Code generation, tests. The new test fails on the old signals at the second sign-in ("assert not True") and passes on the new. Verified: ruff, format, the three guards, makemigrations --check; app tests all passed; the a11y sweep in Chromium and WebKit; scenarios T07, T22, T46 and T48 locally.
- **Human Review Status**: Pending review
- **Git Hash**: e94914e

## [2026-11-17 16:16 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: FR-100 and FR-44: a reminder's links each do their own thing, only for the time the reminder was sent; on a locked roster the I cannot make it link changes nothing.
- **Sections/Files Affected**: apps/events/services/notify.py (`confirm_token(su, action)` carries `confirm` or `cannot` and the slot's start and end; `signup_from_token(token, action)` refuses another action's token and one for a slot moved, split or merged since); apps/events/views.py (`cannot_by_token` reads a `cannot` token, and on a locked event shows Nothing changed naming the captains, as the signed-in cancel refuses); templates/events/token_kept.html (says why, and the club's address); templates/events/token_invalid.html (a moved slot and the other link among the reasons); tests: apps/events/tests/test_notify.py (new), test_record_kept.py and test_status_words.py (the cannot token).
- **Nature of Contribution**: Code generation, tests. The new test fails on the old code, where a Confirm link's token cancelled the sign-up at the cannot address, and passes on the new. Reminders sent before this deploy carry the old token and now open This link is no longer valid, with a way to sign in. Verified: ruff, format, the three guards, makemigrations --check; app tests all passed; the a11y sweep in Chromium and WebKit; scenarios T52 (generic) and T31 (W3USR club, mail on) locally.
- **Human Review Status**: Pending review
- **Git Hash**: edb03fd

## [2026-11-17 16:39 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: FR-99, TR-18: a locked account's owner is told, once per lockout; and TR-17: a session not remembered ends after 12 hours idle.
- **Sections/Files Affected**: apps/accounts/adapter.py (`pre_authenticate`: when the account's own limit, `10/5m/key`, refuses a sign-in, its owner gets `account.locked_out` once per window, deduplicated by the audit row of the same name; the per-address limit tells nobody; reads allauth's internal rate-limit module, marked as a shortcut); apps/comms/defaults.py (the `account.locked_out` message, category security, and its line on the templates page); apps/accounts/middleware.py (a session that expires with the browser records its last request at most every five minutes and is signed out after 12 hours idle; a remembered one keeps its 14 days); tests: apps/accounts/tests/test_flows.py (two new).
- **Nature of Contribution**: Code generation, message text, tests. Each new test fails on the code before (no notice; the idle session stayed signed in) and passes after. Verified: ruff, format, the three guards, makemigrations --check; app tests all passed; the a11y sweep in Chromium and WebKit; scenarios T21 and T22 locally. Noted, not changed: the rate limits are counted in each gunicorn process's memory (no CACHES setting), so with two workers a limit can take up to twice its count.
- **Human Review Status**: Pending review
- **Git Hash**: 17cf9af

## [2026-11-17 17:25 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: With SK's decision of 2026-11-17 ("under-18 account only up to member"): a minor's account holds at most the Member level, and the two routes that issue a minor a temporary password stay within it.
- **Sections/Files Affected**: apps/ops/groups.py (`MINOR_LEVELS`, `within_minor_levels`; `assignable_groups` offers a minor only Provisional and Member; `set_groups` refuses more); apps/accounts/account.py (no Sysadmin checkbox for a minor); apps/accounts/guardian.py (`ward_password` refused for a ward holding more than Member); apps/accounts/views_members.py (conversion at 18 refused for an account holding more than Member); docs/REQUIREMENTS.md (addendum A37); tests: apps/accounts/tests/test_phase7.py (new).
- **Nature of Contribution**: Code generation, documentation (addendum), tests. The first version bound the conversion by `may_issue_temporary_password`, which needs a capability the generic club file gives no level, so the generic advisor could no longer convert (caught by test_acting_view and T48); it is bound by the minor's level instead, as the guardian's reset is. Each part of the new test fails without its fix. Verified: ruff, format, the three guards, makemigrations --check; app tests all passed; the a11y sweep in Chromium and WebKit; scenarios T07, T46, T47 and T48 locally; dev holds no under-18 accounts.
- **Human Review Status**: Pending review
- **Git Hash**: bf318f6

## [2026-11-17 18:26 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: The data-correctness bugs, five issues, with SK's decisions of 2026-11-17: the access roster lists only accounts with access; a member holding a slot cannot wait for another role in it; a callsign change drops a license override and tells whoever may set one.
- **Sections/Files Affected**: apps/events/services/waitlist.py (`access_removed`: off every waitlist, a held offer passed on; `offer_next` passes over anyone without access; `accept` refuses someone already in the slot or no longer eligible and passes the offer on); apps/events/services/notify.py (`access_removed` calls it, and offers each place a removed sign-up freed); apps/events/views_member.py (`waitlist_join` refused while holding the slot); apps/credentials/views_reports.py (the access roster and its CSV list accounts with access only); apps/accounts/models.py (`Invitation.is_expired`); templates/accounts/invitations.html (Expired, no link, Make a new link only; Emailed or Link only on every row); apps/accounts/services.py (`_drop_license_override` on a callsign change); apps/credentials/services.py (its comment); apps/comms/defaults.py (the `license.override_dropped` message); tests: apps/events/tests/test_bug_batch.py (two), apps/credentials/tests/test_phase4.py, test_uls.py, apps/accounts/tests/test_flows.py.
- **Nature of Contribution**: Code generation, message text, tests. Each new test fails on the code before and passes after. Verified: ruff, format, the three guards, makemigrations --check; app tests all passed; the a11y sweep in Chromium and WebKit; scenarios T05, T11, T12, T13, T15, T24, T36, T37, T38, T40, T44 (after its two roster checks were brought to the new rule) and T52 locally; T51 fails locally as before (its level marking), unrelated.
- **Human Review Status**: Pending review
- **Git Hash**: cc367c1

## [2026-11-17 18:51 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: The quick fixes, five issues, with SK's decision of 2026-11-17 for 317 (the reminder job looks further, rather than the form refusing).
- **Sections/Files Affected**: apps/comms/defaults.py (the digest's subject says the next two weeks, its line on the templates page The weekly digest; an edited template is kept, as before); apps/events/services/notify.py (`send_reminders` looks as far ahead as the longest reminder time any event or the club default asks for); templates/accounts/invitation_invalid.html, verify_result.html (a sign-in link on each); apps/accounts/services.py (the ready-to-send text opens with who is inviting); apps/ops/jobs.py (`backup:nightly` is not stale where no backup recipient is set); config/env.example (the three backup settings, with placeholders only); tests: apps/ops/tests/test_jobs.py, apps/events/tests/test_notify.py, apps/accounts/tests/test_flows.py (two), apps/comms/tests/test_messages.py.
- **Nature of Contribution**: Code generation, wording, tests. Each of the five new tests fails on the code before and passes after. Verified: ruff, format, the three guards, makemigrations --check; app tests all passed; the a11y sweep in Chromium and WebKit; scenarios T05 and T24 locally on the generic club, T34 and T42 on the W3USR club (mail on).
- **Human Review Status**: Pending review
- **Git Hash**: 9d741e0

## [2026-11-17 19:26 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Two accessibility issues: a roster cell at phone width loses its position, and small gaps (two status messages not announced, a group without a legend, two marks told apart by color, My schedule's Confirm after the event's link).
- **Sections/Files Affected**: templates/events/_roster_cell.html, static/css/app.css (a grid cell carries its position as `r-where`, shown only once the columns stack; the header row is hidden as a 1px clipped box with no padding or border, not removed); templates/events/detail.html (the bulk bar's count in a polite live region; the Key's !! mark); templates/base.html, static/js/app.js (one polite live region, `#said`, through which Copy says Copied); templates/comms/announce.html (Category a fieldset with its legend); apps/events/services/roster.py (the within-48-hours mark !!); templates/events/my_schedule.html (the Actions column second, so Confirm comes before the event's link); tests: tools/a11y/test_roster_rows.py (a phone-width browser test, Chromium and WebKit), apps/events/tests/test_roster.py (Home's and My schedule's Confirm order pinned; the other gaps).
- **Nature of Contribution**: Code generation, tests. The new tests fail on the code before and pass after. Verified: ruff, format, the three guards, makemigrations --check; app tests all passed; the a11y sweep in Chromium and WebKit (the member-picker test timed out once under load and passed alone); 18 scenarios locally, T12 and T17 after their checks were brought to the new header, mark and column order.
- **Human Review Status**: Pending review
- **Git Hash**: fececcf

## [2026-11-18 11:09 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Functional addendum A38, NAF's priority of user convenience over the requirements as written and SK's decision of 2026-11-18: for now pages show the viewer's own time zone only, never UTC; storage and logic stay UTC; times travel as ISO 8601.
- **Sections/Files Affected**: apps/ops/middleware.py (`ViewerZoneMiddleware`: the `tz` cookie, else the club's zone); config/settings/base.py (the middleware); apps/ops/when.py (`local`, `local_span` and `typed` default to the viewer's zone; `parse_box` and `has_offset` read ISO 8601 with an offset, else the viewer's wall clock; the clock-change refusals reworded); apps/ops/forms.py (`utc_field` on the viewer's clock, refilled after an error; `clock()` and the UTC switch removed); apps/events/templatetags/times.py (the filters print `<time datetime>` in the viewer's zone; `utc_record` keeps UTC for the agreement PDF); apps/events/services/roster.py (one time column in the viewer's zone, 12-hour rows, US day headings; mail's `_span` unchanged); apps/events/services/mentors.py, eligibility.py, reshape.py, views.py, views_slots.py, views_manage.py, views_rules.py (messages and refusals in local time; the event's zone field renamed The event's time zone); static/js/app.js (the UTC clock and the A35 switch removed; the browser names its zone in a cookie and sends each time box with its offset, refusing a time the clocks skip or repeat); static/css/app.css; templates (base.html, the roster, slot, event header, span step, hours, status, mentors, the agreement PDF); docs/REQUIREMENTS.md (addendum A38); docs/INTERFACE.md (Dates and times; the UTC clock paragraph removed); tests: apps/ops/tests/test_when.py, apps/events/tests/test_roster.py, test_manage.py, test_on_air.py, test_stages.py, test_slot_reshape.py; tools/a11y/test_roster_rows.py, test_manage_dialog.py, test_on_air.py.
- **Nature of Contribution**: Code generation, documentation (addendum), tests. SK chose the browser naming its zone to the server over the browser rewriting every time. Testing found and fixed: a roster cell's aria-label would have carried `<time>` markup; a time box came back empty after a form error; a viewer in UTC got the old span format; a first version moved mail's span too, caught by the mail test and reverted. Verified: ruff, format, the three guards, makemigrations --check; app tests all passed; the a11y sweep in Chromium and WebKit, including a New York browser's typed time stored as the right UTC instant and rosters read from Los Angeles and Kolkata; the pages looked at on a demo server from a Los Angeles browser at 1280 and 390 px; the acceptance scenarios on the generic club, brought to A38 in the private repository.
- **Human Review Status**: Pending review
- **Git Hash**: 1b7e015

## [2026-11-18 11:43 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: CI's accessibility job failed on 2bc2d75 (A38): a browser test read the roster before the browser's zone cookie was set.
- **Sections/Files Affected**: tools/a11y/test_roster_rows.py, tools/a11y/test_manage_dialog.py (after signing in, open Home and wait for the `tz` cookie before the page under test).
- **Nature of Contribution**: Test fix. CI's Chromium run for Asia/Kolkata left the landing page before its script set the cookie, so the roster was drawn in the club's zone (UTC there); the dialog test had the same race and had passed by luck. The application is unchanged: a browser's first page is in the club's zone by design (A38). Verified: both tests and test_on_air in Chromium and WebKit.
- **Human Review Status**: Pending review
- **Git Hash**: 1e242c3

## [2026-11-18 11:56 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: CI's accessibility job failed again on c75a4c5: a browser in India's zone had its roster drawn in the club's zone. Chromium names the zone Asia/Calcutta, and Ubuntu 26.04 (CI, and the dev server, checked) ships that old name only in tzdata-legacy, which is not installed; the server could not read the cookie's zone.
- **Sections/Files Affected**: requirements.in, requirements.txt (tzdata 2026.6, released 2026-10-28: Python's zoneinfo falls back to it for a name the system lacks); apps/events/tests/test_roster.py (an Asia/Calcutta cookie reads IST).
- **Nature of Contribution**: Diagnosis, dependency, test. Verified: with zoneinfo's system path emptied, Asia/Calcutta resolves from the package; app tests all passed.
- **Human Review Status**: Pending review
- **Git Hash**: 6055b99

## [2026-11-19 12:06 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: One cache the web processes share, so allauth's sign-in limits (FR-99, TR-18) count across both gunicorn workers and survive a restart.
- **Sections/Files Affected**: config/settings/base.py (CACHES: Django's database cache; a key function that HMACs each key with SECRET_KEY, so the client's IP address in allauth's rate-limit keys is not stored, REQUIREMENTS §4.2); apps/ops/migrations/0011_cache_table.py (createcachetable from migrate, so a deploy, a laptop and CI get the table with no extra step); config/settings/test.py (tests keep a per-process cache, cleared before each test as before); apps/accounts/tests/test_flows.py (a failed sign-in under the real settings is a row in the database whose key holds no address).
- **Nature of Contribution**: Code generation, test. The database cache chosen over the file cache because allauth's lock relies on cache.add being atomic, which the database cache is under SQLite's IMMEDIATE transactions and the file cache is not. Verified: the new test and the lockout test; all 255 accounts tests under the database cache; two separate processes on one migrated database, the second's add refused while the first held the key; tools/check.sh passed but for the known local failures (WeasyPrint's library path, which passes run directly, and Firefox).
- **Human Review Status**: Pending review
- **Git Hash**: f3f14e2

## [2026-11-19 12:20 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: The two mails T19 found with one link and no button (account.locked_out, license.override_dropped) given their call to action as a button, and a crash in the button rule found on the way.
- **Sections/Files Affected**: apps/comms/defaults.py (each template's link on a line of its own: Reset my password, Open their profile); apps/comms/layout.py (a lone link with an empty href stays a link instead of raising TypeError, which would have failed that mail's send); apps/comms/views.py (the preview's sample context carries reset_link); apps/comms/tests/test_messages.py (every default rendered with the sample context: one link means a button; the empty href).
- **Nature of Contribution**: Edit, bug fix, test. Verified: the new test fails on the old templates (naming the two) and on the old layout (the TypeError), and passes now; comms tests 35 passed; tools/check.sh passed but for the known local failures; T19 locally on the W3USR club passed, its sweep reporting no template with one link and no button.
- **Human Review Status**: Pending review
- **Git Hash**: ed705a1

## [2026-11-19 13:06 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: The member-picker browser test that timed out under parallel load: the wait it lacked found and added.
- **Sections/Files Affected**: tools/a11y/test_member_pick.py (waits for the slot dialog's content, then for htmx to settle it, before typing).
- **Nature of Contribution**: Diagnosis, test fix. htmx 2.0.11 attaches a swapped element's hx-* listeners at settle, after the swap the dialog opens on; a name typed in between sends no search. The test's to_be_hidden check also passed before the dialog's content existed. Verified: with htmx's settle delay forced to 1.5 s the old test failed every time and the new one passed (Chromium, WebKit); the a11y sweep under -n auto passed; tools/check.sh twice, the picker test passing both times, failing only on the known local items (WeasyPrint's library path, Firefox).
- **Human Review Status**: Pending review
- **Git Hash**: 97f4cf8

## [2026-11-19 13:15 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: The application's own page for a web server's rate limit to show (TR-18; the limit itself is configured in the deployment).
- **Sections/Files Affected**: apps/ops/views.py (too_many_requests: templates/429.html with status 429); config/urls.py (/too-many-requests/); apps/ops/tests/test_health_and_import.py (the page answers 429 with its heading).
- **Nature of Contribution**: Code generation, test. Verified: the new test; tools/check.sh quick passed but for the known local WeasyPrint library path.
- **Human Review Status**: Pending review
- **Git Hash**: 12e1d09

## [2026-11-19 14:05 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Production settings refuse to start without a usable FIELD_ENCRYPTION_KEY (TR-19, TR-20), rather than failing the first time the shared password is saved or shown.
- **Sections/Files Affected**: config/settings/prod.py (the key parsed as a Fernet key at start-up, a RuntimeError naming it otherwise); apps/ops/tests/test_prod_settings.py (the settings imported in a fresh process with no key, an empty one, a malformed one, and a valid one).
- **Nature of Contribution**: Code generation, test. Verified: the test fails on the old settings and passes now; tools/check.sh quick passed but for the known local WeasyPrint library path.
- **Human Review Status**: Pending review
- **Git Hash**: 0d36e10

## [2026-11-19 14:28 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: The breached-password check TR-15 names (REQUIREMENTS §2.6 Should): a password found by Have I Been Pwned's range API is refused.
- **Sections/Files Affected**: apps/accounts/pwned.py (PwnedPasswordValidator: the first five characters of the SHA-1 sent with Add-Padding, padding decoys of count 0 ignored; an unreachable service lets the password through and logs a warning); config/settings/base.py (last in AUTH_PASSWORD_VALIDATORS); config/settings/test.py (left out of the test suite's validators, so no test calls the service); apps/accounts/tests/test_pwned.py (refused, decoy and absent accepted, unreachable accepted and logged, the prefix and header sent, wired into the real validators).
- **Nature of Contribution**: Code generation, test. Verified: the four new tests; tools/check.sh quick passed but for the known local WeasyPrint library path; the same lookup run with the development server's Python against the real service refused a well-known breached password and accepted a random one (replies of about 2,075 lines each, padded). From this Mac the call failed its TLS check (the python.org build has no CA certificates installed), which showed the fail-open path.
- **Human Review Status**: Pending review
- **Git Hash**: 053b1bf

## [2026-11-19 14:52 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: A signature records the signer's IP address on production (FR-22): behind nginx on a unix socket REMOTE_ADDR is empty, so every signature stored none.
- **Sections/Files Affected**: apps/accounts/adapter.py (client_ip: X-Real-IP, then X-Forwarded-For, then REMOTE_ADDR, or "" when none; the adapter's get_client_ip keeps its 0.0.0.0 sentinel for allauth's limiter); apps/credentials/views.py (the sign view stores client_ip, or nothing when unknown); apps/credentials/tests/test_phase4.py (a sign POST with REMOTE_ADDR empty and X-Real-IP set records the address).
- **Nature of Contribution**: Bug fix, test. Verified: the new test fails on the old view (None stored) and passes now; the accounts and credentials tests pass, the signed-PDF test among them with WeasyPrint's library path set.
- **Human Review Status**: Pending review
- **Git Hash**: a37f42e

## [2026-11-19 15:06 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: What deleting an account clears and keeps (FR-118), with SK's decisions of today recorded as addendum A39.
- **Sections/Files Affected**: apps/accounts/services.py (delete_account: responsible-adult rows naming them blanked to "Deleted member"; their authenticators deleted; messages to them lose addresses and text but keep date, kind and subject; invitations to their addresses or accepted by them lose the address; their notes on remaining sign-ups cleared; the audit entry counts instead of copying name, callsign and addresses; deletion_effects counts the sign-ups actually withdrawn); apps/events/services/notify.py (withdrawable_signups, shared by access_removed and the count); templates/accounts/member_edit.html (the confirmation says what is cleared and what stays); apps/accounts/tests/test_phase6.py (two new tests; the existing one now pins an audit entry without the name); docs/REQUIREMENTS.md (addendum A39; the body unchanged).
- **Nature of Contribution**: Code generation, test, documentation. Verified: the count test fails on the old code (2 promised, 1 withdrawn); accounts and events tests 484 passed; tools/check.sh quick passed but for the known local WeasyPrint library path; the interface guard passed; T44 (deleting an account in a browser) passed locally on the W3USR club.
- **Human Review Status**: Pending review
- **Git Hash**: 1c6c6de

## [2026-11-19 23:02 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Reconciliation after the 17 to 19 November batch: the technical requirements brought into step with two of the day's changes.
- **Sections/Files Affected**: docs/TECHNICAL_REQUIREMENTS.md (addendum A14: the database cache and its table, which TR-26's table did not name, and why it was chosen; addendum A15: TR-15's breached-password check accepts the password when the service is unreachable and runs where a password is set, not at sign-in; the addendum's attribution line). The body is unchanged.
- **Nature of Contribution**: Documentation, from the day's dated decisions and the code (apps/accounts/pwned.py, config/settings/base.py, apps/ops/migrations/0011). Verified: the club-neutral guard passes.
- **Human Review Status**: Pending review
- **Git Hash**: 41edbf0

## [2026-11-23 12:17 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: A guardian signed up for the same slot as their ward is named the ward's responsible adult automatically, and the designation goes when the guardian leaves (SK's choices of 2026-11-23).
- **Sections/Files Affected**: apps/events/services/adults.py (new: name_guardians_on_slot, release_guardian); apps/events/models.py (ResponsibleAdult.automatic); apps/events/migrations/0013 (the field; pairs already on a slot ahead named); apps/events/services/viability.py (an automatic designation counts only while the guardian is on the slot); the sign-up paths in apps/events/views.py, views_slots.py, services/waitlist.py, services/reshape.py (merge names, split keeps the flag) and the withdrawal paths in views.py and services/notify.py; apps/events/tests/test_guardian_on_slot.py (new, 7 tests); docs/REQUIREMENTS.md (addendum A40 and its attribution line; the body unchanged).
- **Nature of Contribution**: Code generation, tests, documentation. Verified: 3 of the new tests fail against the previous code (the bug, the cancel, the merge); all 669 application tests, ruff, the three guards and the migration check pass; the accessibility sweep in Chromium and WebKit passes (81 passed, 2 skipped).
- **Human Review Status**: Pending review
- **Git Hash**: dbb69dc

## [2026-11-23 12:20 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: The CI accessibility sweep split into one job per browser, side by side, to shorten the build (SK's suggestion).
- **Sections/Files Affected**: .github/workflows/ci.yml (the accessibility job as a matrix over chromium, firefox and webkit, fail-fast off; each installs only its browser and runs only its share; the Chromium job also takes the tests with no browser fixture).
- **Nature of Contribution**: Configuration, from the timings of the last four runs on main (the sweep 8 to 10 minutes of a 10 to 11 minute job). Verified: the three -k filters collect 40, 39 and 39 of the 118 sweep tests, each once; the workflow parses as YAML. Not yet run on GitHub.
- **Human Review Status**: Pending review
- **Git Hash**: 99648ec

## [2026-11-23 12:32 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: A minor's message says whose it is, so a guardian who is also a member can tell it from their own; and, at SK's instruction, the four commits from the previous entry onward rebuilt so that addendum A40's attribution and a test docstring name no member.
- **Sections/Files Affected**: apps/comms/services.py (compose: for a minor with an active guardian, the subject starts [For <short name>] and a first line names the minor in full, under 18, and that it goes to the guardians; in the outbox, My messages, the push and the email alike); apps/comms/tests/test_messages.py (one test, made-up names); docs/REQUIREMENTS.md (addendum A41 and its attribution line). The rebuild: aaf247c, 742e320, 8ac70c5, 7f58b7b became dbb69dc, c2703b2, 99648ec, f03e2ea, differing only in A40's attribution line, the docstring of apps/events/tests/test_guardian_on_slot.py and the two log hashes; force-pushed to main.
- **Nature of Contribution**: Code generation, tests, documentation, history edit. Verified: the new test fails against the previous compose(); all 670 application tests, ruff, the three guards and the migration check pass; the plain text reads cleanly (a first wording put a space before a comma after the bold name, so it was reworded). The rebuilt history was compared with the old line by line before the push.
- **Human Review Status**: Pending review
- **Git Hash**: cd7ce9f

## [2026-11-23 13:49 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Make the stylesheet readable without changing what any page draws: app.css split into eleven files, one declaration per line, comments giving reasons rather than history, and the stacking levels, scrims, a shadow and a duration named as tokens (SK's choice over SCSS; MDN and Prettier documentation consulted).
- **Sections/Files Affected**: static/css/app.css removed; static/css/{tokens,base,shell,signed-out,footer,components,forms,tables,manage,roster,pages}.css (new, cut at the old file's sections, in its order; Prettier 3.6.2; issue numbers, dates and who decided taken out of comments; --z-raised/sticky/overlay/drawer/skip, --scrim, --scrim-light, --popover-shadow, --motion); templates/base.html (the eleven links in cascade order); tools/check.sh and .github/workflows/ci.yml (prettier --check through npx); tools/check_interface.sh (reads every stylesheet; a selector split over lines is joined); apps/ops/tests/test_badges.py, test_shell.py (read tokens.css); apps/ops/config.py, templates/events/detail.html, tools/a11y/test_form_layout.py (comments name the new files); docs/INTERFACE.md (the files' names); docs/TECHNICAL_REQUIREMENTS.md (addendum A16 and its attribution line).
- **Nature of Contribution**: Refactoring, configuration, documentation. Verified: the eleven files joined in order equal the old stylesheet token for token once comments are set aside; a throwaway computed-style snapshot (not committed) of every element and its ::before and ::after, every page, every demo role, at 390, 700, 860 and 1280 px in light and dark and in print and forced colors at 1280, matched the old stylesheet on all 1,770 page variants (487,840 elements), with custom properties left out since Prettier writes .875 as 0.875 in their text; one element on the editor page differed once and matched on a rerun. The one intended change, a [data-tip] hint stacking with the other tooltips, shows only on hover. The interface check was shown to catch a stray pill and a raw radius in a selector list over two lines. All 670 application tests, ruff, Prettier, the three guards and the accessibility sweep in Chromium and WebKit pass.
- **Human Review Status**: Pending review
- **Git Hash**: c988d15

## [2026-11-23 14:35 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Spacing on a scale: every margin, padding and gap on nine steps of a 4px grid (SK's choice of scale A from three measured scales), enforced; and the two faults the before-and-after contact sheet showed SK, fixed.
- **Sections/Files Affected**: static/css/*.css (--space-1 to --space-9 in tokens.css in place of --s1 to --s4; 286 declarations snapped to the nearest step, a tie to the larger, the two values under 2px to 0; the grid roster's time column 9.5rem to 11rem, as the list's); tools/check_interface.sh (refuses any other margin, padding or gap, reading whole declarations; em, vw, % and env() allowed; the coverage strip's 2px the one exception); templates 403, 404, accounts/member_edit, accounts/roster, comms/announce, events/confirm_bulk_seats (two rows), events/confirm_remove, events/forms/generate_actions, events/manage_form, ops/template_edit (each row of buttons class "actions"); tools/a11y/test_roster_rows.py (a time label's text inside its column, member and officer, 1280 and 800px, UTC and a :30 zone); tools/a11y/test_buttons.py (no two buttons stacked at 390px closer than 4px, every officer page); docs/INTERFACE.md (the steps, in Shape); docs/TECHNICAL_REQUIREMENTS.md (addendum A17 and its attribution line).
- **Nature of Contribution**: Code, tests, documentation. Verified: the scales measured against all 403 rem spacing values before SK chose; the check flagged exactly the 286 declarations the conversion rewrote, passes after it, and catches an off-scale rem, a raw px and the old token; the contact sheet before and after (354 screenshots, side by side with a changed-pixel mask) went to SK, who found the time column and the touching buttons; the roster test failed by up to 21px on the old column and the buttons test by 0.0px on both Announce pages with the old markup, and both pass now. All 670 application tests, ruff, Prettier, the three guards and the accessibility and layout tests in Chromium and WebKit (96 passed, 1 skipped) pass.
- **Human Review Status**: Partially reviewed (the contact sheet, by SK)
- **Git Hash**: cd1e0aa

## [2026-11-23 14:43 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Center the signed-in content on a wide screen instead of standing it against the sidebar (SK, from a screenshot on a 2,500 px screen).
- **Sections/Files Affected**: static/css/shell.css (.content centered by margin-inline auto, keeping its 72rem; .page > .banner the content's width less its side padding, centered with it); tools/a11y/test_wide_layout.py (new: equal space either side of the column at 1,920 and 2,560 px); docs/TECHNICAL_REQUIREMENTS.md (addendum A18 and its attribution line).
- **Nature of Contribution**: Code, test, documentation. Verified: the test failed before the change (0 px left, 520 px right at 1,920) and passes in Chromium and WebKit; at 1,920 px an acting banner's edges meet the content's inner edges exactly (556 and 1,612 px); a page marked wide still fills the column (2,312 of 2,312 px at 2,560); a 2,560 px screenshot looked at. All 670 application tests, ruff, Prettier, the guards and the accessibility and layout tests (100 passed, 1 skipped) pass.
- **Human Review Status**: Pending review
- **Git Hash**: 81077b8

## [2026-11-23 14:47 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: The hand-written scripts formatted by Prettier, as the stylesheets are, and checked (SK).
- **Sections/Files Affected**: static/js/app.js, nav-state.js, push.js, richtext-check.js and static/sw.js (Prettier 3.6.2; 137 lines become 404, no code changed); .prettierignore (new: static/js/vendor/, so htmx stays as published); tools/check.sh and .github/workflows/ci.yml (the Prettier check covers static/js and static/sw.js).
- **Nature of Contribution**: Formatting, configuration. Verified: every file still parses (node --check); the vendored htmx file is untouched; the accessibility and layout tests, which drive app.js in Chromium and WebKit, pass (100 passed, 1 skipped), as do all 670 application tests. sw.js is the service worker: browsers will install the reformatted one on their next visit; its cache name is unchanged.
- **Human Review Status**: Pending review
- **Git Hash**: e0977ad

## [2026-11-23 15:07 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: djLint for the templates (SK): the lint enforced; the formatter tried, shown to change what pages draw, and deferred at SK's choice.
- **Sections/Files Affected**: requirements-dev.txt (djlint==1.49.10, the newest release at least two weeks old); pyproject.toml ([tool.djlint]: django profile, indent 2, 100 columns, attributes on one line, H015 and H021 off); tools/check.sh and .github/workflows/ci.yml (djlint templates --lint); 23 buttons given type="submit" (what a button without a type already does) across accounts/_addresses, accounts/entry_links, accounts/invitations, accounts/member_edit, events/_slot_body, events/adults, events/stages/publish, rules and slots; base.html and ops/components.html (an entity each written as its character); base.html and credentials/agreements.html (H025 marked off where its parser misreads); docs/TECHNICAL_REQUIREMENTS.md (addendum A19 and its attribution line).
- **Nature of Contribution**: Configuration, template fixes, analysis, documentation. Verified: the lint reports 0 errors and fails on a probe template with an untyped button; all 670 application tests and the accessibility and layout tests (100 passed, 1 skipped) pass. The formatter was run (three passes to settle) and checked with a throwaway snapshot of every page each demo role reaches at 390 and 1280 px (computed style, boxes, visible text; two baseline runs compared to set the noise aside): 33 page views changed, from a space stripped inside {% block main_class %} (the four wide pages) and a line break inside a <summary> (a heading moved 5 px), and 13 application tests failed. The templates were put back to the linted state; formatting filed as an issue.
- **Human Review Status**: Pending review
- **Git Hash**: 582d2a0

## [2026-11-23 15:33 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: NAF, 2026-11-21: Checking in for a slot checks the member in for the whole run of back-to-back slots in the same event, with one tap.
- **Sections/Files Affected**: apps/events/models.py (SignUp.checkin_run; SignUp.kept lets a checked-in sign-up go until its slot starts, so leaving early still drops the rest of a run); apps/events/views.py (check_in records the run, one audit row listing it, a minor's adults matched slot by slot; My schedule offers one button per run); apps/events/services/viability.py (checkin_ready); apps/ops/views.py (Home offers one button per run); apps/ops/when.py (clock_span); apps/events/templatetags/times.py (checkin_label); templates/ops/dashboard.html, templates/events/my_schedule.html, templates/events/_slot_body.html (the button names the span, e.g. "Check in, 5:00–7:00 PM (2 slots)"); apps/events/tests/test_checkin_run.py (new, 5 tests); docs/REQUIREMENTS.md (functional addendum A42, with the accepted consequence for hours and a minor's adult decided by SK, and its attribution line).
- **Nature of Contribution**: Code generation, tests, documentation. Verified: the 5 new tests pass (a two-slot run checked in by one POST with no not-checked-in notice for the second slot, one button on My schedule and Home; a gap or a canceled slot ends the run; another event's adjacent slot is not in it; a captain checks in the run and the member can still leave a later slot; a minor's run records the adult only where named). The full tools/check.sh passed except three Firefox accessibility tests (Firefox does not launch on this machine; CI runs them) and the signed-PDF test, which passes run directly with Homebrew's libraries on the library path. A self-review raised the hours consequence, now recorded in A42, and a missing Home test, now added.
- **Human Review Status**: Pending review
- **Git Hash**: c019f24

## [2026-11-23 15:39 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Comments added in the day's commits (SK): those that restate the code or a nearby docstring removed, docstrings kept as the standard.
- **Sections/Files Affected**: apps/events/views.py (three bare "# A40" tags; check_in's inline comment made its docstring); apps/events/views_slots.py (two "# A40" tags); apps/events/services/notify.py and waitlist.py (one "# A40" tag each); apps/events/tests/test_checkin_run.py (one comment restating its assert); tools/check.sh (a comment restating the Prettier command).
- **Nature of Contribution**: Edit (comments only; no behavior changed). Verified: ruff check and format pass; bash -n tools/check.sh passes; the events app's tests pass. Comments that give a reason (a decision, a browser's behavior, a test's choice) were kept, and the CSS and JavaScript comments that only moved with the day's split and formatting were left alone.
- **Human Review Status**: Pending review
- **Git Hash**: 762761c

## [2026-11-23 22:03 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Comments and docstrings state the rule or purpose as a fact and cite only the public record (SK): names, decision dates, quotes, private tracker numbers, bare issue numbers, design-note labels and test-plan IDs taken out, and a guard so they stay out.
- **Sections/Files Affected**: comments and docstrings across apps/ (accounts, events, credentials, ops, comms), config/, templates/, static/js/app.js, tools/ (the a11y tests, check_interface.sh) and .github/workflows/ci.yml — 216 files; tools/check_no_attributions.sh (new guard, run by tools/check.sh and CI); apps/events/migrations/0014_reminder_help_text_plain.py (a field's help text loses its issue number). Two strings a person sees changed: the under-18 level error and that help text each lose a private reference.
- **Nature of Contribution**: Edit (comments only, apart from the two strings). Where a quote carried a rule, the rule is stated; where a public record covers the decision, it is cited (A28, A29, A30, A31, A37, A39, A41, A42 and others). The original text of each of the 762 changes is kept outside this repository. Done in four parallel forks of the session (stopped at SK's word) and finished inline; a fault in the forks' shared scan hid issue numbers followed by ")", which the new guard found and which were then fixed by hand and script. Verified: tools/check.sh passes lint, format, all four guards (no-attributions included), the migration check and the application and accessibility tests, apart from three Firefox tests (Firefox does not launch on this machine; CI runs it) and the signed-PDF test, which needs Homebrew's libraries on the library path.
- **Human Review Status**: Pending review
- **Git Hash**: ab3faf5

## [2026-11-23 22:48 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Stale text brought up to date (SK): CLAUDE.md's description of the stack, web/ and check.sh; and, for this change only at SK's word, the requirements' three citations of the private repository's answer sheet and dictation, which moved there.
- **Sections/Files Affected**: CLAUDE.md (the stack is decided and built on, not awaiting decisions; web/ is the deploy's fallback holding page; check.sh runs four guards; no test count; the tree's TECHNICAL_REQUIREMENTS.md line); docs/REQUIREMENTS.md lines 2257, 2302 and 2403 (the paths of the answer sheet and the dictation in the private repository; nothing else in the body).
- **Nature of Contribution**: Edit. Verified: every citation of the old paths across both repositories' documents was found and repointed (the AI logs, a record, were left as written).
- **Human Review Status**: Pending review
- **Git Hash**: 9f90e6c

## [2026-11-24 14:35 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: The dates left in comments and docstrings after 2026-11-23's sweep taken out now rather than file by file (SK), and the guard taught to refuse them.
- **Sections/Files Affected**: comments, docstrings and three assertion messages across apps/ (accounts, comms, credentials, events, ops), templates/, static/js/app.js and richtext-check.js, tools/a11y/, tools/check_interface.sh, .github/workflows/ci.yml, locale/en/LC_MESSAGES/django.po and templates/account/messages/logged_in.txt; tools/check_no_attributions.sh (a "dated note" rule: a date inside parentheses, or after since, until, before, found, observed, reported or amended). Kept: migration headers, example and test values, the frozen clock in test_roster.py and the date contest_fields.py's fields were checked against the WA7BNM calendar.
- **Nature of Contribution**: Edit (comments only; no behavior changes). A pattern pass for parenthesised dates, then 33 rewordings by hand where the date was part of the sentence; three parentheticals naming the advisor went with their dates. Verified: the guard passes and flags 83 of the original lines; ruff, the four guards and the migration check pass; the application tests pass (675) run directly with Homebrew's libraries on the path. The accessibility sweep was not run (comments only).
- **Human Review Status**: Pending review
- **Git Hash**: dbd1cf3

## [2026-11-24 15:02 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: SK: The templates made safe for djLint's formatter, formatted, and shown to draw the same; djLint's format check added to tools/check.sh and CI.
- **Sections/Files Affected**: templates/ (104 files reformatted by `djlint --reformat`; base.html and the four wide pages' `main_class` blocks; `events/_slot_body.html`'s summary fenced with djlint:off); pyproject.toml (`[tool.djlint]` max_line_length 1000 so a tag stays on one line; its comments); tools/check.sh and .github/workflows/ci.yml (`djlint templates --check`); tools/a11y/test_page_snapshot.py and tools/a11y/compare_snapshots.py (new, opt-in), tools/a11y/conftest.py (`--page-snapshot`); apps/events/tests/test_manage_dialogs.py and test_roster.py (two assertions no longer depend on a newline); docs/TECHNICAL_REQUIREMENTS.md (technical addendum A20 and the addendum's footer; the body unchanged).
- **Nature of Contribution**: Code generation and edit, with verification. The snapshot was itself checked against two runs of the same code before use (sorting custom properties and stripping the server's origin were needed to make it repeatable). Verified: the snapshot before and after formatting, 0 of 354 page views different (the one page that drifted also drifts between two runs of the same code); every changed template's text identical but for whitespace and quote style inside template tags; the 908 added whitespace runs grouped by their neighbours and the 29 not at a block, table-cell or flex boundary read against the CSS; the application tests (675) pass; tools/check.sh passes but for three Firefox tests that cannot launch on this machine and the signed-PDF test, which needs Homebrew's libraries (it passes run directly). Not run: the scenario scripts over dialogs, confirmation and error states; CI's Firefox jobs.
- **Human Review Status**: Pending review
- **Git Hash**: ceb3ef5

## [2026-11-24 15:27 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Three small bugs from the open list (SK): a position's Remove counted sign-ups as people; the hours CSV exported addresses without an audit row; the privacy page had no H1, and the accessibility sweep ignored moderate problems.
- **Sections/Files Affected**: apps/events/views_manage.py (the Locations step's per-position count and the refusal to remove a position count distinct people); apps/accounts/views_members.py (the hours CSV records `report.hours_exported` with the course, the row count and `contacts`); apps/ops/views_settings.py and templates/ops/privacy.html (the notice's opening H1 becomes the page's H1, the rest keeps its levels, any later H1 becomes an H2; "Privacy notice" when the notice has none); tools/a11y/test_axe.py (fails on moderate as well as serious and critical); tests in apps/events/tests/test_manage_gaps.py, apps/events/tests/test_preferred_and_hours.py and apps/ops/tests/test_settings_and_privacy.py.
- **Nature of Contribution**: Code generation and tests. The tracker's other places for the first bug (the operating period's Remove and edit) no longer count this way or no longer exist. Verified: the two new assertions on counts and the audit row fail against the old code and pass against the new; the privacy test covers a leading H1, a later H1 and none; the Chromium and WebKit sweep passes on every page at the new threshold (Firefox cannot launch on this machine; CI runs it); tools/check.sh quick passes but for the signed-PDF test, which needs Homebrew's libraries.
- **Human Review Status**: Pending review
- **Git Hash**: b377a29

## [2026-11-24 15:32 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: SK: FR-39's operating-time limits counted every position's slots separately and ignored the minimum break.
- **Sections/Files Affected**: apps/events/services/slots.py (`limit_report`: a day's on-air time is the clock time any operating slot covers, positions at once counted once, and a gap shorter than the minimum break counted in; the over-limit slots follow from that); apps/events/tests/test_phase2.py (new test: a 5-minute gap under a 10-minute break, two positions over the same hours, a real break); apps/events/tests/test_manage.py (the end-to-end event's Coverage reads 24 operating hours, not 48: two positions over the same 24 hours).
- **Nature of Contribution**: Code generation and tests. The tracker said "per person"; FR-39's words and its School Club Roundup example are the station's time, which is what this implements. Verified: the new test fails against the old code and passes; the application tests (677) pass; scenario T11 passes locally with its step 7 updated in the private repository.
- **Human Review Status**: Pending review
- **Git Hash**: 5a31e8f

## [2026-11-24 15:37 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: SK: The roster folded open time by rows, not by A13's three hours.
- **Sections/Files Affected**: apps/events/services/roster.py (`FOLD_MIN` of three hours replaces `FOLD_MIN_ROWS`; a run of open rows folds when it covers three hours of clock time, and in the list layout, a row per slot, the run goes on while each row starts no later than the run so far ends); apps/events/tests/test_roster.py (the tracker's four cases: 20-minute slots over an hour and 30-minute slots over two do not fold; 2-hour slots over four hours and five positions over four hours do).
- **Nature of Contribution**: Code generation and tests. Verified: the four cases fail against the old code and pass; the application tests (681) pass; scenarios T11, T12, T13, T16, T20, T38 and T40 pass locally (`--club=w3usr`).
- **Human Review Status**: Pending review
- **Git Hash**: 5039bdb

## [2026-11-24 15:40 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: SK: My schedule and My messages stayed readable offline after sign-out, from the service worker's cache.
- **Sections/Files Affected**: static/sw.js (a "signed-out" message deletes the offline pages, query strings included; a redirected response, which is the sign-in page, is not kept as the member's page); static/js/app.js (a signed-out page, `<main class="plain">`, sends the message); tools/a11y/test_offline_sign_out.py (new: signed in, both pages are cached; after Sign out both are gone, and offline neither shows the member's callsign).
- **Nature of Contribution**: Code generation and a browser test. A first version of the test waited with async predicates that Playwright did not await, so it passed vacuously on its waits; replaced with a loop that awaits the cache check. Verified: the test fails against the old scripts ("signing out removes both": [True, True]) and passes against the new in Chromium and WebKit (Firefox cannot launch on this machine; CI runs it); tools/check.sh quick passes but for the signed-PDF test, which needs Homebrew's libraries.
- **Human Review Status**: Pending review
- **Git Hash**: a52328e

## [2026-11-24 15:43 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: SK: Edge cases in re-time, split and merge (A23).
- **Sections/Files Affected**: apps/events/views_slots.py (re-time refuses a start that has already begun); apps/events/services/reshape.py (merging someone who is in both slots keeps a responsible adult named only on the later sign-up, and the audit row counts them); apps/events/tests/test_slot_reshape.py (the two cases, and the refusals that had no test: a started slot, a no-show, a completed or canceled event, each refusing re-time, split and merge).
- **Nature of Contribution**: Code generation and tests. The tracker's second case (a merge across two touching periods) no longer arises: the on-air hours are stored merged, so touching ranges are one, and `held_only_by` is gone. Verified: the two new tests fail against the old code and the four refusal cases pass on both; the application tests (687) pass.
- **Human Review Status**: Pending review
- **Git Hash**: 2faa0b1

## [2026-11-24 16:00 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: SK: FR-113's check-in window, "configurable per event", came only from the club setting, and its refusal always said 30 minutes, even after the slot had ended.
- **Sections/Files Affected**: apps/events/models.py and migration events/0015 (`Event.checkin_opens_minutes_before`, empty follows the club); apps/events/views_manage.py (the details form shows the club's value filled in and tagged Club default, as the reminder does, and stores nothing while it holds it; the Details step lists it); apps/events/services/viability.py (`checkin_opens()`: the event's minutes or the club's, 0 meaning at the start); apps/events/views.py (the refusal names the time check-in opens, or says the slot has ended); apps/events/services/manage.py (a duplicate copies it); apps/ops/views_settings.py (the setting's description: an event may set its own); apps/events/tests/test_defaults_shown.py (new test).
- **Nature of Contribution**: Code generation and tests. Verified: the new test's refusal assertion fails against the old view; the application tests (688) pass; the migration check passes; scenarios T11 to T14 and T17 pass locally with T17's refusal check updated in the private repository.
- **Human Review Status**: Pending review
- **Git Hash**: 7ab6a9b

## [2026-11-24 16:08 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: SK: FR-25's approver could not set an agreement's expiry, and the thirty-day window for reversing a decline was only a hidden button.
- **Sections/Files Affected**: apps/credentials/views.py (the queue's rows and reversible declines carry the default expiry; `decide` takes `expires_on`, refuses a date of today or earlier, and refuses to reverse a decline older than `DECLINED_WINDOW_DAYS`); templates/credentials/_expiry_field.html (new: Access expires, filled in with the default and tagged Club default through the existing data-default script); templates/credentials/approvals.html (the field in the Approve form and in the reversal dialog); apps/credentials/tests/test_phase4.py (new test).
- **Nature of Contribution**: Code generation and a test. Verified: the new test fails against the old view and template; the application tests (689) pass; the Chromium accessibility sweep passes; screenshots of the queue at 1280 and 390 px read well, and Approve and Decline stack at 1280 as they did before; scenarios T08, T22, T29, T33, T40 and T52 pass locally, with T08's dialog-label locator narrowed in the private repository.
- **Human Review Status**: Pending review
- **Git Hash**: 4ff7a4a

## [2026-11-24 16:09 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: CI failed on `1f5da3f`: the new sign-out offline test timed out in Firefox waiting for the service worker to control the page.
- **Sections/Files Affected**: tools/a11y/test_offline_sign_out.py (waits up to ten seconds for the worker; in Firefox, where CI's Playwright never put the page under it, the test skips with that reason; elsewhere a missing worker still fails it; the wait no longer throws where `navigator.serviceWorker` is absent).
- **Nature of Contribution**: Test fix. Verified: passes in Chromium and WebKit locally; the Firefox path cannot be run on this machine and is CI's to confirm.
- **Human Review Status**: Pending review
- **Git Hash**: a6e64f8

## [2026-11-24 16:46 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Reconciliation of the 20 to 24 November window (SK, /reconcile): the requirements' addendum for what is now built and said nowhere, and a defect the new scenario scripts found.
- **Sections/Files Affected**: docs/REQUIREMENTS.md (functional addendum A43, FR-96: signing out takes the offline copies with it; A44, FR-39: on-air time is the station's; the addendum's footer; the body unchanged); apps/accounts/views_members.py (Security reads On for a required account only once a factor is enrolled, so an officer with nothing enrolled reads Off, required, beside the deadline); apps/accounts/tests/test_two_factor.py (Off before the key, On after).
- **Nature of Contribution**: Draft and code edit. Verified: the changed test fails against the old line; the application tests pass (689); scenario T2 step 7, which found it, now passes locally. The reconciliation note, with the window and every change, is in the private repository.
- **Human Review Status**: Pending review
- **Git Hash**: aaa16a0

## [2026-11-24 16:52 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Decided by SK: a captain sees the contacts of the people on their own event, as FR-67 and §2.1's matrix say, governed by the capability that until now did nothing.
- **Sections/Files Affected**: apps/events/views_slots.py (`sees_contacts`: the level holds view_participant_contacts, or the viewer captains this event); templates/events/_slot_body.html (each person's email and phone, as links, beneath their name, for those viewers); apps/events/tests/test_roster.py (new test: a member-level captain sees them once made captain, an officer through the capability, an ordinary member and another event's captain do not); docs/REQUIREMENTS.md (functional addendum A45; the body unchanged).
- **Nature of Contribution**: Code generation, a test, and a draft. Verified: the new test fails against the old view and template; the application tests (690) pass; djLint lint and format clean; scenario T26, with a new check in the private repository, passes locally.
- **Human Review Status**: Pending review
- **Git Hash**: a29010b

## [2026-11-24 17:30 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: SK found the signed-out pages' half-page club panel beside a right-hand form counterintuitive and asked for a centered form. Practitioner guidance (web.dev's sign-in form article among it) favors a centered card for a page whose only job is signing in; on a phone the panel stacked above the form and pushed the fields below the first screen.
- **Sections/Files Affected**: templates/allauth/layouts/base.html (the panel becomes a header inside the card: logo, callsign, club name); static/css/signed-out.css (one card centered on the canvas, auto margins so a long join form scrolls rather than losing its top; the sticky panel and the half-and-half grid gone; signed-in account pages unchanged); apps/ops/tests/test_shell.py (asserts the card's header and no panel); docs/INTERFACE.md (Color: the one club-colored panel replaced by this decision, SK 2026-11-24; Type: the callsign moves from the h1 size to the h2 size).
- **Nature of Contribution**: Research summary, code edit and doc edit. Verified: screenshots of sign-in at 1280 and 390 px and in the dark theme read well; the application tests in test_shell and test_phase4 pass; the accessibility sweep passes in Chromium and WebKit (102 passed, 8 skipped), the join-pages layout test among it; djLint and check_interface clean. Firefox does not launch on this machine and is CI's to confirm. The join and invitation forms were not looked at by eye.
- **Human Review Status**: Pending review
- **Git Hash**: 53ceb0f

## [2026-11-25 11:31 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Record TR-30's measured memory for a scheduled job and SK's decision to hold jobs to a 400 MB soft limit.
- **Sections/Files Affected**: docs/TECHNICAL_REQUIREMENTS.md (technical addendum A21; the drafting line; the body unchanged).
- **Nature of Contribution**: Draft. Verified: the figures against the job's own memory reports on the development server (the weekly import at 576 MB unlimited, and at 400 MB with 218 MB in swap and 14 minutes under the limit) and against the measurements already recorded privately for production; no host name, address or server path in the entry.
- **Human Review Status**: Pending review
- **Git Hash**: 8769fa2

## [2026-11-25 11:44 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: SK found two quirks on the signed-out card: the page read white, grey, white (the band above, the canvas round the card, the footer), and a message such as "You have signed out." took a band of its own above the card, pushing the card down so the page scrolled.
- **Sections/Files Affected**: static/css/signed-out.css (the canvas is the whole page's when the card is on it, footer included; the message list has no margin of its own inside the card); templates/allauth/layouts/base.html (signed out, the messages render inside the card under the club's mark, not above it; signed in, where they were); apps/ops/tests/test_shell.py (new test: after signing out there is one message list and it is inside the card).
- **Nature of Contribution**: Code edit and a test. Verified: the new test fails against the old template and passes with the new one; signed out and redirected to sign-in at 1280 and 390 px in Chromium, screenshotted and read: one background color under the card and the footer, the message inside the card, the card's whole form on the first screen at 1280×800; the accessibility sweep passes in Chromium and WebKit (102 passed, 8 skipped); `tools/check.sh quick` passes but for the WeasyPrint PDF test, which passes when run with the Homebrew library path this Mac needs. Firefox does not launch here and is CI's to confirm; the dark theme was not looked at by eye.
- **Human Review Status**: Pending review
- **Git Hash**: c894b68

## [2026-11-25 12:01 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Technical A21 corrected: it said the weekly FCC import was the one job to reach the 400 MB limit, and the nightly backup reaches it too. SK decided that an addendum entry wrong in fact is corrected where it stands, and both addenda's rule now says so.
- **Sections/Files Affected**: docs/TECHNICAL_REQUIREMENTS.md (A21's last sentence replaced by the backup's measured peaks; "How it grows"); docs/REQUIREMENTS.md ("How it grows"). Neither body above the addenda changed.
- **Nature of Contribution**: Edit. Verified: the backup's figures against its own memory reports on the production server for 22 to 25 November (353 to 515 MB peak, about 32 s); no host name, address or server path in the text.
- **Human Review Status**: Pending review
- **Git Hash**: 88349c4

## [2026-11-25 12:32 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Build and tooling at SK's direction: the tools TR-35 and TR-37 name (coverage with the service layer's floor, mypy, pre-commit, model factories); TR-26 and TR-39 narrowed by SK's decisions; the accessibility sweep extended to the pages reached signed out (FR-117); weekly Dependabot version updates (TR-24).
- **Sections/Files Affected**: pyproject.toml (mypy and coverage settings); requirements-dev.txt (pytest-cov, factory-boy, mypy, django-stubs, pre-commit, pinned); tools/check.sh (mypy, coverage and its 80 % floor on the service layer; Homebrew's library path set on a Mac so the PDF test runs); .github/workflows/ci.yml (the same mypy and coverage steps); .github/dependabot.yml (new: pip and GitHub Actions, weekly); .pre-commit-config.yaml (new: tools/check.sh quick); CLAUDE.md (the check's contents, pre-commit install); apps/factories.py and apps/ops/tests/test_factories.py (new: twelve factories, each shown to save a row); apps/accounts/services.py, apps/events/services/{eligibility,hours,meets,participation,viability}.py (type annotations for mypy; no behavior changed); tools/a11y/test_axe.py (signed out: 21 pages, each with the status it should answer, live and dead links from the demo data, the 404 page); docs/TECHNICAL_REQUIREMENTS.md (technical addendum A22 to A24; the body unchanged).
- **Nature of Contribution**: Code generation, configuration, tests and drafts. Verified: `tools/check.sh quick` all clear with no environment set (mypy clean on 18 files; service layer 96 %, the application 93 %); the coverage floor shown to fail at 99 %; the factory tests (14) pass; the accessibility sweep passes in Chromium and WebKit (102 passed, 8 skipped), the 21 signed-out pages among them; `pre-commit run --all-files` passes; the YAML files parse. Firefox does not launch here and is CI's to confirm; the CI workflow change runs for the first time on push.
- **Human Review Status**: Pending review
- **Git Hash**: 0446ffd

## [2026-11-25 12:40 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: TR-33's structured logs: one JSON line per log record, per request and per job.
- **Sections/Files Affected**: config/logjson.py (new: a standard-library JSON formatter; a call's own fields beside time, level, logger and message); config/settings/base.py (LOGGING uses it; RequestLogMiddleware outermost); apps/ops/middleware.py (RequestLogMiddleware: method, the matched route rather than the path, status, milliseconds, the account id); apps/ops/jobs.py (a JSON line per job, ok or failed, beside the operator's existing stdout line); apps/ops/tests/test_logjson.py (new: four tests).
- **Nature of Contribution**: Code generation and tests. Verified: the four tests pass, among them a request to a token URL whose line names the route and not the token, and a signed-in request whose line carries the account id and neither name nor address; `tools/check.sh quick` all clear. Not yet seen in a server's journal.
- **Human Review Status**: Pending review
- **Git Hash**: 2cacb26

## [2026-11-25 12:57 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: The compliance review's small observations, each fixed, tested or decided (SK chose FR-5's and FR-34's).
- **Sections/Files Affected**: apps/accounts/services.py (FR-5: a returning member takes the invitation's category); apps/credentials/services.py (FR-34: the rotation summary to whoever rotated and each sysadmin); apps/ops/retention.py (§4.3: an ended guardian link's note is cleared only once the minor is converted or closed); apps/credentials/admin.py (FR-21: a version's key, number, title and text read-only, none added in admin); apps/accounts/admin.py (FR-109: under 18 read-only in admin); tests: test_returning_members.py, test_phase4.py (rotation summary; the signed PDF tagged), test_phase6.py (the note kept until conversion), test_phase7.py (§2.4: a guardian resets their minor's password), test_profile_and_invites.py (FR-104: the invitation's link and text, each with a copy button; FR-112: the push test's four answers), apps/ops/tests/test_admin_readonly.py (new); docs/REQUIREMENTS.md (functional A46, FR-34); docs/TECHNICAL_REQUIREMENTS.md (technical A25: the addendum, not ADRs; no vapid_keys command). §5.9's UTC-first mail already had a test (test_roster.py).
- **Nature of Contribution**: Code edits, tests and drafts. Verified: the FR-5, FR-34 and §4.3 tests fail against the old code and pass with the new; the tagged-PDF test fails with tagging off and passes with it on; the sysadmin query corrected from a group to superusers, which the new test caught; `tools/check.sh quick` all clear (coverage 96 % on the service layer, 94 % overall).
- **Human Review Status**: Pending review
- **Git Hash**: 249976c

## [2026-11-25 13:08 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: SK's decision that this public repository's documents, like its commits, cite no private tracker number: every reference taken out, and the guard extended to the documents.
- **Sections/Files Affected**: docs/REQUIREMENTS.md (functional A25 to A45: "Record: this addendum" for a tracker's number, and the decisions' dates, deciders and quotes kept; one quote that was only a number dropped); docs/TECHNICAL_REQUIREMENTS.md (A12 to A21 likewise; in A15 a pronoun for a person made neutral); docs/INTERFACE.md (two); code comments in apps/accounts/models.py, apps/accounts/services.py, apps/accounts/views_members.py and apps/events/templatetags/times.py (the FR or addendum entry alone); tools/check_no_attributions.sh ("tracker" followed by a number refused, as well as "private tracker", in code and now in docs/*.md and the README).
- **Nature of Contribution**: Edit. Verified: no "tracker" followed by a number and no "private tracker" left in docs, code or the README; the guard passes, and refuses a test line in docs/ and a reference split across two comment lines; each rewritten sentence read in its paragraph. This log's own earlier entries, which name tracker numbers, were left as they are.
- **Human Review Status**: Pending review
- **Git Hash**: 32bbbfd

## [2026-11-25 13:16 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: SK: this log, which is public, cites no number from the club's private issue tracker either. Every such reference in earlier entries taken out; what each entry records as done is unchanged.
- **Sections/Files Affected**: ai/ai_usage_log.md (138 lines in 116 earlier entries: "private tracker" with a number, bare issue numbers, the private repository's name before a number, and numbers used as labels; sentences that opened on a number now open on their subject, and the few that read badly without it were reworded). Kept: ARCOps' own pull request numbers and the acceptance scenarios' labels.
- **Nature of Contribution**: Edit, by script and then by hand. Verified: every changed line read in its finished form; the same line count as before; no private issue number left (a CSS color and a test count, which look like one, checked and kept). The map from each entry to the issues it cited is kept in the club's private records.
- **Human Review Status**: Pending review
- **Git Hash**: 8faedee

## [2026-11-25 13:24 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Found on the development server's journal after the JSON logs went live there: Django's own request logger still wrote the full path of every 4xx answer, a link's token with it. It now reports only 5xx answers, which keep their traceback; the request line already records every status by route.
- **Sections/Files Affected**: config/settings/base.py (LOGGING: `django.request` at ERROR); apps/ops/tests/test_logjson.py (no log record at all, of any logger, carries the token).
- **Nature of Contribution**: Code edit and a test. Verified: the stricter test fails against the old settings and passes with the new; the logging tests pass.
- **Human Review Status**: Pending review
- **Git Hash**: 8515b96

## [2026-11-25 15:17 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: CI on main failed after SK merged the first Dependabot updates. The cause: requirements.in never named polib or phonenumbers, so the recompiled requirements.txt dropped both, and every job stopped there before any test ran. Behind it, the updates' own breaks, fixed: django-allauth 65.22.1 changed two internal functions this code calls, and django-tinymce 5.0.0 bundles TinyMCE 7.
- **Sections/Files Affected**: requirements.in (every package the application imports, polib and phonenumbers among them, with the comments the recompile dropped); requirements.txt (the two pins; its header says it is compiled); apps/accounts/reauth.py (allauth's `did_recently_reauthenticate` and `get_authentication_records(request, user)`; the docstring says what the library now checks itself); apps/accounts/adapter.py (the lockout notice's rate-limit call passes `app`); apps/accounts/tests/test_acting_view.py, test_reauthenticate.py (records written with whose they are, as the library now requires); config/settings/base.py (TinyMCE's `license_key: "gpl"`); NOTICE (TinyMCE 7, GPL-2.0-or-later); docs/TECHNICAL_REQUIREMENTS.md (technical A26).
- **Nature of Contribution**: Diagnosis, code edits and a draft. Verified with every merged version installed locally (allauth 65.22.1, tinymce 5.0.0, gunicorn 27.0.1, django-ninja 1.8.0, django-stubs 6.1.2, djLint 1.54.0, ruff 0.17.6, pytest 9.2.0, Playwright 1.65.2): `tools/check.sh quick` all clear (718 application tests; mypy clean; service layer 96 %); the accessibility sweep 102 passed and 8 skipped in Chromium and WebKit, the editor's pages among them. Firefox is CI's to confirm.
- **Human Review Status**: Pending review
- **Git Hash**: a55cd65

## [2026-11-25 15:42 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: FR-116 for the rich-text editor: a screen reader heard its editing area as "Rich Text Area", whatever the field (two on a location's page, both alike), and the skipped-heading warning appeared without being announced.
- **Sections/Files Affected**: static/js/richtext-check.js (each editor's iframe takes its title from the field's own label; the warning, made when the editor starts, is a `role="status"` region); tools/a11y/test_heading_note.py (the iframe named by its label, the note a status region before anything is typed); docs/ACCESSIBILITY_WALK.md (row 10 checks the name too).
- **Nature of Contribution**: Code edit, a test and a doc edit. Verified: the browser test fails against the old script ("named 'Rich Text Area', not its label 'Description'") and passes with the new one in Chromium and WebKit; the accessibility sweep 102 passed, 8 skipped; `tools/check.sh quick` all clear. Not heard with a screen reader; Firefox is CI's to confirm.
- **Human Review Status**: Pending review
- **Git Hash**: c3fe12b

## [2026-11-25 16:16 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Two behaviors of django-allauth 65.22.1, found by the acceptance scenarios on the development server: Confirm Access began offering "Send me a sign-in code", and a fresh sign-in stopped counting as recent proof before adding a second factor. The first switched off; the second kept, by SK's decision.
- **Sections/Files Affected**: config/settings/base.py (`ACCOUNT_REAUTHENTICATION_METHODS`: a password and a second factor, no mailed code); apps/accounts/tests/test_reauthenticate.py (Confirm Access offers no code by mail); docs/TECHNICAL_REQUIREMENTS.md (technical addendum A27).
- **Nature of Contribution**: Analysis, a configuration edit, a test and a draft. Verified: the new test fails without the setting and passes with it; `tools/check.sh quick` all clear. The screenshot that showed the mailed-code button read; the library's default list of methods read in its source.
- **Human Review Status**: Pending review
- **Git Hash**: 3fb1275

## [2026-11-25 16:36 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: CI on main failed in the tagged-PDF test (written earlier today), which had passed on three earlier commits. The test's own stream reader was at fault, not the PDF.
- **Sections/Files Affected**: apps/credentials/tests/test_phase4.py (`_pdf_objects` keeps a carriage return that ends a compressed stream and decompresses with `decompressobj`, which leaves trailing bytes alone; a new test with such a stream).
- **Nature of Contribution**: Diagnosis and a test fix. Found: the reader cut each stream at an optional carriage return before "endstream", so a compressed stream whose last byte is that character lost it, failed to decompress and was skipped, about one stream in 256; the PDF changes each run (it carries the signing time), so the test failed now and then. Verified: the mechanism reproduced (the old reader raises "incomplete or truncated stream" on such a stream, the new one reads it); the new test fails against the old reader and passes with the new; forty local renders all read whole; `tools/check.sh quick` all clear.
- **Human Review Status**: Pending review
- **Git Hash**: 8d002cd

## [2026-11-26 16:35 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Acknowledge NASA award 80NSSC25K7026 (issue #21): a footer credit on every installation, an Acknowledgments page with the award's sentence and NASA's disclaimer, and the same text in the README, NOTICE and onboarding page; recorded as functional addendum A47 (SK).
- **Sections/Files Affected**: templates/_footer.html (the credit, linking the page); templates/ops/acknowledgments.html (new); config/urls.py (`/acknowledgments/`); apps/ops/tests/test_shell.py (the footer link; the page's sentence and disclaimer, signed out); apps/accounts/tests/test_permission_matrix.py (open to everyone); tools/a11y/test_axe.py, test_contact_sheet.py, test_page_snapshot.py (the page joins the signed-out lists); README.md (Acknowledgments, before License); NOTICE (funding acknowledgment); docs/ONBOARDING.md (a paragraph linking the README's Acknowledgments); docs/REQUIREMENTS.md (addendum A47); CLAUDE.md and .claude/rules/ai-governance.md §5 (the funder named).
- **Nature of Contribution**: Code generation, tests and drafts. Verified: `tools/check.sh` all clear except Firefox, which is not installed locally for this Playwright version (CI runs it); the axe and wide-layout tests pass in Chromium and WebKit; the page and footer read at 390 and 1280 px from the contact sheet. The club-neutral guard refused the subaward sentence on the page, so the page leaves it out and the README carries it. The wording for W2NAF's review, as the issue asks.
- **Human Review Status**: Reviewed and verified (SK)
- **Git Hash**: cf2451f

## [2026-11-26 16:48 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Record the nightly backup's first run under the 400 MB limit in technical addendum A21, and add SK's two sign-in card refinements of 2026-11-25 to INTERFACE.md.
- **Sections/Files Affected**: docs/TECHNICAL_REQUIREMENTS.md (A21's last sentence: the run's time, peak and swap, corrected in place); docs/INTERFACE.md (the sign-in card: one color behind it, footer included; a message to someone signed out inside the card).
- **Nature of Contribution**: Edits. Verified: A21's figures read from the job's own record of 2026-11-26 and compared with the six nights before; the INTERFACE.md sentence against the stylesheet and template it describes; `tools/check.sh quick` all clear.
- **Human Review Status**: Reviewed and verified (SK)
- **Git Hash**: c2d3138

## [2026-11-26 17:11 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Issue #22: a short overview of where ARCOps is going, from scheduling operators to getting them on the air for space weather (HamSCI QRV), from W2NAF's outline, linked from the README.
- **Sections/Files Affected**: docs/SPACE_WEATHER.md (new: why, Phase 1, Phase 2, the acknowledgment); README.md (a sentence and the link under the opening paragraph; a row in the layout).
- **Nature of Contribution**: Draft. Kept to the outline: the QRV gloss corrected to the Q-code's meaning; a paragraph of the drafter's own argument removed; the station-access wording taken from the README. Not verified by the drafter and left for W2NAF: that students learn space weather at the contest sessions, and the names FRC and HIDRA, not spelled out. `tools/check.sh quick` all clear.
- **Human Review Status**: Pending review (W2NAF, as the issue asks)
- **Git Hash**: 411a50f

## [2026-11-26 18:04 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: FR-8: check a callsign for a plausible shape on every field that takes one, with no portable suffix (functional addendum A48, SK). FR-53: the slot page lists each role you cannot take, with the reason, before any attempt.
- **Sections/Files Affected**: apps/accounts/models.py (`validate_callsign`, on the User model's callsign); apps/accounts/migrations/0028_callsign_shape.py (the field's validator; no database change); apps/accounts/views.py (the invitation and guardian forms), apps/accounts/views_entry.py (the join form); apps/accounts/tests/test_account_form.py (accepted and refused shapes; the check on all four forms); apps/events/views_slots.py (`slot_detail` keeps the reason for each role refused); templates/events/_slot_body.html ("Not open to you here:" and the reasons); apps/events/tests/test_phase2.py (a Technician against a General-only mentor rule and a faculty-only operator rule); docs/REQUIREMENTS.md (A48).
- **Nature of Contribution**: Code generation, tests and a draft. Verified: `tools/check.sh quick` all clear; the accessibility sweep in Chromium and WebKit (102 passed, 8 skipped), Firefox left to CI; on the development server, no stored callsign the new rule refuses. The club-neutral guard refused the club's own callsign in the first test data; made-up calls used instead.
- **Human Review Status**: Pending review
- **Git Hash**: f92a269

## [2026-11-27 12:09 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: FR-103's table: the license notice as a banner on the member's profile and the agreement notice as an expiry countdown there; an unread license expiry notice earns the Home banner (FR-108).
- **Sections/Files Affected**: apps/accounts/views_members.py (`_standing` works out the days left inside FR-17's 90-day window and the agreement notice setting's); templates/accounts/member_detail.html (the License section's warning, "renew with the FCC" on the member's own page; "Expires in N days" beside an agreement, with a link to re-sign on the member's own page); apps/comms/categories.py (`license_expiry` in BANNER); apps/accounts/tests/test_profile_readonly.py (inside and outside both windows, member and officer; the banner).
- **Nature of Contribution**: Code generation and tests. Verified: `tools/check.sh quick` all clear; the accessibility sweep in Chromium and WebKit (102 passed, 8 skipped), Firefox left to CI; the banner test fails without the BANNER change; the profile looked at in Chromium at desktop and phone width with an expiring license and agreement, as the member and as an officer.
- **Human Review Status**: Pending review
- **Git Hash**: 829168a

## [2026-11-27 12:31 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: FR-66: the roster's Coverage carries the number of sign-ups unconfirmed in the next 48 hours, the figure only the Upcoming coverage page showed.
- **Sections/Files Affected**: apps/events/services/slots.py (`health()` counts the sign-ups starting within 48 hours that are neither confirmed nor checked in, skipping canceled slots); apps/events/views_member.py (the Upcoming coverage page reads that count instead of its own query); templates/events/health_overview.html; templates/events/detail.html (the line under the Coverage tags); apps/events/tests/test_roster.py (inside and beyond the 48 hours; gone once confirmed).
- **Nature of Contribution**: Code generation and a test. Not linked to the slots: the roster's Problems only filter does not hold a covered slot with an unconfirmed sign-up. Verified: `tools/check.sh quick` all clear; the accessibility sweep in Chromium and WebKit (102 passed, 8 skipped), Firefox left to CI.
- **Human Review Status**: Pending review
- **Git Hash**: 046606c

## [2026-11-27 13:10 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: FR-72 as amended by functional addendum A49: one reminder per member, event and club-local day, with one link that confirms them all.
- **Sections/Files Affected**: docs/REQUIREMENTS.md (A49: the decision, NAF's request quoted); apps/events/services/notify.py (`send_reminders` groups due sign-ups by member, event and club-local day; the reminder's per-slot and shared parts split out of `send_one_reminder`; `send_day_reminder`; the confirm-all token, which names each sign-up with its slot's time); apps/comms/defaults.py (the `reminder.day` template, with a line that a slot the member cannot make is canceled first with its own link); apps/comms/views.py (a two-slot sample for the template's preview); apps/events/urls.py, apps/events/views.py, templates/events/token_confirmed_all.html (the confirm-all link and its page); apps/events/tests/test_notify.py (a day's three slots in one reminder and the next day's alone; confirm all with one slot moved; a late sign-up; one slot canceled, then the rest confirmed).
- **Nature of Contribution**: Code generation, tests and a draft (A49). A day with one slot still sends the single reminder unchanged; warnings and cancellation notices stay one per slot. A sign-up the member canceled with its slot's own link is left out of the confirm-all page without the "changed or ended" warning, which is for a slot that moved. Verified: `tools/check.sh quick` all clear; the accessibility sweep in Chromium and WebKit (102 passed, 8 skipped), Firefox left to CI, run before the last two changes (the canceled-slot count and the mail's added line); the day reminder and the confirm-all page rendered and looked at. Not tested: a minor's guardians receiving the day reminder, which goes through the same send as every reminder.
- **Human Review Status**: Pending review
- **Git Hash**: 4752fc2

## [2026-11-27 13:24 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: FR-9: privilege fields show where their value came from and when; and a test that a minor's day reminder reaches every guardian (A49, FR-70).
- **Sections/Files Affected**: apps/accounts/account.py (`set_by`: the latest audit row that changed category, club positions or permission level, else the joining date; `profile_rows` adds it when asked, `readonly_rows` always); apps/accounts/views_members.py (the lines for the member and whoever manages them; the approver fetched with the agreements); templates/accounts/member_detail.html (the line under each such row; the license's retrieval date; an approved agreement's approver and date); templates/accounts/_account_readonly.html; apps/accounts/tests/test_profile_readonly.py (the member and an officer see the lines, another member does not); apps/events/tests/test_notify.py (a minor's day reminder: one message to the minor and both guardians, named as theirs, delivered, its confirm-all link working).
- **Nature of Contribution**: Code generation and tests. A first draft reused the name of an existing constant in account.py and broke four account tests; renamed. A change made through Django's admin pages is not audited, so such a field still reads "Since joining". Verified: `tools/check.sh quick` all clear; the accessibility sweep in Chromium and WebKit (102 passed, 8 skipped), Firefox left to CI; a member's profile looked at as an officer at phone width.
- **Human Review Status**: Pending review
- **Git Hash**: d7f3459

## [2026-11-27 13:39 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: FR-4: the invitation and join forms look the callsign up as it is typed and show the FCC's record in place of the name fields, with "This is me" and an "I do not have a callsign" choice.
- **Sections/Files Affected**: apps/accounts/callsign_first.py (new: the shared form behavior, the FCC row looked up from what was typed, the rules on submit, the name block for the lookup); templates/accounts/_names.html (new: the record and "This is me", or the name fields); apps/accounts/views.py (AcceptForm uses it; the invitation's lookup view; the callsign's help text); apps/accounts/views_entry.py (JoinForm uses it; the join link's lookup view); apps/accounts/urls.py, config/urls.py (the two lookup addresses, each under its own open invitation or link); templates/accounts/accept_invitation.html, templates/accounts/join.html (the name block in place of the name fields); apps/accounts/tests/test_callsign_first.py (new).
- **Nature of Contribution**: Code generation and tests. Without JavaScript the names are typed as before, or a known callsign with no name redraws the page with the record. Verified: `tools/check.sh quick` all clear; the accessibility sweep in Chromium and WebKit (102 passed, 8 skipped), Firefox left to CI, run before the help-text change; the invitation form driven in Chromium at phone width (the callsign typed, the no-callsign box both ways, "This is me", submitted; the account took the FCC's name).
- **Human Review Status**: Pending review
- **Git Hash**: 6a34ad4

## [2026-11-27 13:49 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: FR-4 on the guardian's form for a minor: the member's callsign first, looked up the same way, in words addressed to the guardian.
- **Sections/Files Affected**: apps/accounts/callsign_first.py (the labels, the refusal and the record's help as form attributes; the callsign and the no-callsign choice placed before the names); apps/accounts/views.py (GuardianAcceptForm uses it, with "They do not have a callsign", "This is them" and its own help; the callsign's help text; the lookup answers for a minor's invitation with the guardian's words); templates/accounts/_names.html (the record's help from the form); templates/accounts/accept_invitation_guardian.html (the name block); apps/accounts/tests/test_callsign_first.py (the guardian's form).
- **Nature of Contribution**: Code generation and a test. Verified: `tools/check.sh quick` all clear; the accessibility sweep in Chromium and WebKit (102 passed, 8 skipped), Firefox left to CI; the guardian's form looked at in Chromium at phone width with a callsign typed.
- **Human Review Status**: Pending review
- **Git Hash**: 5db8424

## [2026-11-27 14:00 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: FR-28: the re-sign queue worked through in bulk: tick signatures, confirm a page that names the count, and each is approved as its own decision.
- **Sections/Files Affected**: apps/credentials/views.py (the queue shared by the page and `approve_many`, which lists the ticked signatures with their default expiry, then approves each through `approve()`, leaving out and naming any FR-27 holds back); apps/credentials/urls.py; templates/credentials/approvals.html (a tick box on each row that can be approved; "Select every signature" and "Approve the ticked ones"); templates/credentials/approve_many.html (new: the confirmation); static/js/app.js (a "select every" box for a form whose boxes join it by `form=`); apps/credentials/tests/test_phase4.py.
- **Nature of Contribution**: Code generation and a test. Bulk uses each signature's default expiry; one wanting another date is approved from its own row, which the confirmation page says. Verified: `tools/check.sh quick` all clear; the accessibility sweep in Chromium and WebKit (102 passed, 8 skipped), Firefox left to CI; Approvals driven in Chromium with three signatures (select every, the confirmation naming three).
- **Human Review Status**: Pending review
- **Git Hash**: e3900c7

## [2026-11-27 14:17 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: TR-8: token authentication waits with FR-97 (technical addendum A28), and the API's events endpoint reads through the service layer the Events page uses.
- **Sections/Files Affected**: docs/TECHNICAL_REQUIREMENTS.md (A28); apps/events/services/lifecycle.py (`visible_events`, the rule the Events page held); apps/events/views.py (the Events page calls it); apps/ops/api.py (`/api/v1/events` calls it; the module says why there is no token authentication); apps/events/tests/test_flows.py (the API and the page list the same events for a member and an officer).
- **Nature of Contribution**: Code generation, a test and a draft (A28). The API now lists drafts to whoever may see them on the Events page, where it listed published, locked and completed events to everybody. Verified: `tools/check.sh quick` all clear; the accessibility sweep not run again, the Events page's logic being moved, not changed.
- **Human Review Status**: Pending review
- **Git Hash**: d642ef2

## [2026-11-27 14:31 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: FR-112: tapping a browser notification opens the page the message is about, falling back to My messages.
- **Sections/Files Affected**: apps/comms/models.py and apps/comms/migrations/0005_outbox_link.py (Outbox's `link`); apps/comms/services.py (`compose` and `send` take a link; a message about a slot or an event opens it; `_push` sends the stored link or My messages); apps/credentials/services.py and apps/credentials/views.py (agreement notices open Agreements or Approvals, license notices the profile, the password rotation its page); apps/events/services/notify.py (the reminder and the at-risk warning open their slot); apps/comms/tests/test_messages.py.
- **Nature of Contribution**: Code generation and a test. A context's own `link` is never taken by itself, since some are one-use tokens that opening would spend. `push_test` already had a test. Verified: the application tests (750 passed) and `tools/check.sh quick` all clear; no page changed, so the accessibility sweep was not run.
- **Human Review Status**: Pending review
- **Git Hash**: 0b51183

## [2026-11-27 14:31 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: TR-8, technical addendum A28 amended: the API lists announced events only, still taken through the Events page's service.
- **Sections/Files Affected**: docs/TECHNICAL_REQUIREMENTS.md (A28: an "Amended 2026-11-27" paragraph naming the sentence that no longer holds); apps/ops/api.py (`/api/v1/events` narrows the page's list to published, locked and completed events); apps/events/tests/test_flows.py (a draft and a canceled event on an officer's page, not in the API for an officer or a member).
- **Nature of Contribution**: Code generation, a test and a draft (the amendment). A first draft recorded the decision as a separate entry, A29, which left A28's sentence standing unchallenged; folded into A28 as an amendment, as the functional addendum's A12 does. A first attempt to commit this ahead of the browser-notification change failed its check and went in with that change under its title; both were taken back locally (never pushed) and committed apart. Verified: the API tests and `tools/check.sh quick` all clear.
- **Human Review Status**: Pending review
- **Git Hash**: 9c1da1a

## [2026-11-27 15:21 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: The data model's unnamed tables recorded (technical addendum A29), and the event header one row shorter on a phone.
- **Sections/Files Affected**: docs/TECHNICAL_REQUIREMENTS.md (A29: `UlsLicense`, `UlsStaging`, `CredentialDecision`, `SlotWarning`, `Waitlist` as the code names it, and Outbox's `link`; TR-26's table untouched); templates/events/_event_header.html (Announce's word in a span of its own); static/css/components.css (at phone width the actions share the state tag's line, Announce as its megaphone with the word kept for a screen reader).
- **Nature of Contribution**: Draft (A29, checked against the models) and code generation. The header: 305 to 269 px on the Roster, 351 to 315 on Manage, at 390 px in Chromium and WebKit; desktop unchanged; Announce still found by its name. Verified: `tools/check.sh quick` all clear (its guard caught a date in the CSS comment, reworded); the accessibility sweep in Chromium and WebKit (102 passed, 8 skipped), Firefox left to CI.
- **Human Review Status**: Pending review
- **Git Hash**: d61d518

## [2026-11-27 15:21 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: FR-4 fix: on the joining forms, ticking "This is me" no longer loses the tick.
- **Sections/Files Affected**: apps/accounts/callsign_first.py (the callsign field asks for the name block on typing only, not also when it loses focus); apps/accounts/tests/test_callsign_first.py (the trigger).
- **Nature of Contribution**: Code generation and a test. Found by the T3 scenario on the development server: clicking "This is me" took focus from the callsign field, whose change event asked again before the box ticked, and the answer redrew the block unticked. Reproduced in Chromium with the old trigger (two lookups, tick lost) and checked with the new one in Chromium and WebKit (one lookup, tick kept). Verified: `tools/check.sh quick` all clear.
- **Human Review Status**: Pending review
- **Git Hash**: 5e06dc2

## [2026-11-27 16:07 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: The README states that the repository contains AI-assisted work, as the governance rules ask of code released publicly.
- **Sections/Files Affected**: README.md (new "AI use" section, before Acknowledgments).
- **Nature of Contribution**: Draft. Every tool named in ai/ai_usage_log.md is Claude (Anthropic); the section says so and points to the log as the record.
- **Human Review Status**: Pending review
- **Git Hash**: 3ed7a6e

## [2026-11-30 10:43 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Six fixes from an AI-assisted audit of the application, each checked against the code before it was made: nobody admits themselves or waives their own verification (FR-120, FR-121); a verification link signs in only on a community account's first activation, and never brings an archived account back; the announcement's "Sent by" line is escaped; no retention period below 30 days (technical addendum A30, decided by SK); the outbox records "failed" or "not sent" when no mail left; the From header quotes the club's sending name.
- **Sections/Files Affected**: apps/accounts/views_members.py, templates/accounts/member_edit.html (the review and waiver controls, checked and drawn only for those who may use them); apps/accounts/views_entry.py, apps/accounts/entry.py (verification sign-in, archived accounts); apps/comms/announce.py (escaping); apps/ops/retention.py (the 30-day floor); apps/comms/services.py, apps/accounts/adapter.py (sent, failed, not sent; formataddr); docs/TECHNICAL_REQUIREMENTS.md (addendum A30); tests in apps/accounts/tests/test_entry_links.py, test_phase6.py, test_phase7.py, apps/comms/tests/test_announce.py, test_messages.py.
- **Nature of Contribution**: Code generation and tests (the self-review test was run against the old view and failed there, as the others would); draft (A30). Full application suite passes (756); the accessibility sweep passes in Chromium and WebKit, Firefox left to CI.
- **Human Review Status**: Pending review
- **Git Hash**: 5b97139

## [2026-11-30 10:57 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Seats and the waitlist, from the same audit: the last seat in a role could go to two people at once; an open offer did not hold its seat (FR-57); a slot that had ended still took sign-ups; the waitlist stopped moving after a withdrawn offer, an accept, or a rejoin, and could offer a seat to somebody already in the slot.
- **Sections/Files Affected**: apps/events/services/waitlist.py (`seats_open` counts others' live offers and refuses an ended slot; new `take_seat`, the check and the write in one transaction; `join`, `withdraw`, `offer_next`, `accept`); apps/events/views.py (`sign_up`), apps/events/views_slots.py (`slot_assign`, bulk sign-up), apps/events/views_member.py (`signup_change_role`), each through `take_seat`; tests in apps/events/tests/test_bug_batch.py (three new, one updated for the passed-over holder) and test_roster.py (five tests whose 2026 fixture slots have ended read the clock a week before, as two others there already did).
- **Nature of Contribution**: Code generation and tests. Application suite and the accessibility sweep pass, Firefox left to CI. The concurrent case is not tested directly: the test database cannot run two requests at once; the transaction is what closes it.
- **Human Review Status**: Pending review
- **Git Hash**: 375f5c8

## [2026-11-30 11:31 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: The rest of the audit's application findings but two (the sign-in limits wait on SK; announcement delivery is its own piece of work): a superseded agreement valid through its re-sign date and told when it ends (FR-28, FR-30); unmatched request paths logged by their first segment only (TR-33); a verification link for an address another account confirmed answers in words, and "verify all" goes past it; push only to the browsers' push services, and a device failing five sends in a row dropped (FR-112); slot regeneration, event duplication, slot cancellation and account deletion each in one transaction, the slot's mail sent after it is saved; the slot page reads its own slot, the members directory and the roster's access badges far fewer queries; the job-run table indexed and pruned at 90 days, each job's last good run kept; a broken FCC file fails the run, and a download cut off midway is never reused (TR-13).
- **Sections/Files Affected**: apps/credentials/services.py; apps/ops/middleware.py; apps/accounts/views_entry.py, templates/accounts/verify_result.html; apps/accounts/views_push.py, apps/comms/push.py; apps/events/views_manage.py, apps/events/services/manage.py, apps/events/services/notify.py, apps/accounts/services.py; apps/events/services/roster.py, apps/accounts/models.py (`in_group`), apps/accounts/account.py (`may_manage`); apps/ops/models.py, apps/ops/migrations/0012_jobrun_last.py, apps/ops/jobs.py, apps/ops/retention.py; apps/credentials/uls.py; tests in apps/accounts/tests/test_address_clash.py, test_phase6.py, apps/comms/tests/test_push.py, apps/credentials/tests/test_phase4.py, test_uls.py, apps/events/tests/test_bug_batch.py, test_manage_gaps.py, apps/ops/tests/test_logjson.py.
- **Nature of Contribution**: Code generation and tests. Measured in a test database: the slot page 108 queries for a two-hour or a day-long event (122 and 408 before); the members directory 49 for 10 members and 79 for 40 (91 and 241 before). Application suite and the accessibility sweep pass, Firefox left to CI.
- **Human Review Status**: Pending review
- **Git Hash**: d4d2d25

## [2026-11-30 11:37 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: The per-address sign-in limits sized for a room behind one address (technical addendum A31, decided by SK): 60 failed sign-ins and 30 reset requests per address in 5 minutes, the per-account lock unchanged at 10. Job runs kept 90 days recorded as technical addendum A32 (decided by SK).
- **Sections/Files Affected**: config/settings/base.py (ACCOUNT_RATE_LIMITS); apps/accounts/tests/test_flows.py (a room on one address signs in after seven typos; a comment); docs/TECHNICAL_REQUIREMENTS.md (A31, A32); apps/ops/retention.py (a comment citing A32).
- **Nature of Contribution**: Edit, a test, and draft (A31, A32). The new test fails on the old limit. Acceptance scenario T21's steps 3 and 5 were rewritten to match in the orchestration repository and pass locally.
- **Human Review Status**: Pending review
- **Git Hash**: d1b176e

## [2026-11-30 11:55 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Two findings of an AI-assisted review of the day's changes: a push failure on the server's side or the network's no longer counts toward dropping a device (only the push service refusing it does); removing someone's access saves the withdrawal before the captains are told and the freed seats offered, and deleting an account withdraws first and erases the identity in a transaction of its own.
- **Sections/Files Affected**: apps/comms/push.py; apps/events/services/notify.py (`access_removed`); apps/accounts/services.py (`delete_account`, new `_erase`); tests in apps/comms/tests/test_push.py and apps/accounts/tests/test_phase6.py.
- **Nature of Contribution**: Code generation and tests; both tests fail on the previous code. Application suite passes (768).
- **Human Review Status**: Pending review
- **Git Hash**: 542b6df

## [2026-11-30 14:38 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Mail to many people leaves the web request (technical addendum A33, decided by SK): an announcement and an event's publication with Announce to members queue their messages, and a new one-minute job, outbox:send, claims and sends them. Then, from an AI-assisted review, the Outbox page's summary line counts what is waiting to go out.
- **Sections/Files Affected**: apps/comms/models.py (Outbox state "queued"), apps/comms/migrations/0006_outbox_queued.py; apps/comms/services.py (`deliver_queued`, `send(queued=)`, the early states save their error); apps/comms/announce.py; apps/events/services/lifecycle.py (`announce_published`); apps/comms/management/commands/outbox_send.py (new); apps/ops/jobs.py (outbox:send registered); apps/comms/views_announce.py, apps/events/views.py (the officer's confirmations); apps/comms/views.py, templates/ops/outbox.html (the queued count); apps/ops/management/commands/seed_demo.py (the demo announcement is sent at once); docs/JOBS.md; docs/TECHNICAL_REQUIREMENTS.md (A33); apps/comms/tests/test_announce.py.
- **Nature of Contribution**: Code generation, tests and draft (A33). Application suite passes (771). The acceptance scenarios T42 and T29, updated in the orchestration repository, pass locally.
- **Human Review Status**: Pending review
- **Git Hash**: 08b80a0

## [2026-11-30 15:03 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Reconciliation after the audit's fixes: functional addendum A50 records two promises the fixes changed (a slot that has ended takes no sign-up, a captain's included; a waitlist offer holds its seat for its window), decided by SK in asking for the findings fixed as filed.
- **Sections/Files Affected**: docs/REQUIREMENTS.md (A50; the addendum's footer).
- **Nature of Contribution**: Draft, from the code as built (apps/events/services/waitlist.py seats_open) and FR-55, FR-57, FR-58, FR-86 as written.
- **Human Review Status**: Pending review
- **Git Hash**: 01cbca5

## [2026-11-30 15:19 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Fix a regression of the same day's waitlist change (an offer holds its seat): the offer page counted the member's own offer against them, so it read "This offer has lapsed or the place is gone" with no Take the place button; the join path did the same for its message. Found while writing acceptance scenario T36's checks.
- **Sections/Files Affected**: apps/events/views_member.py (waitlist_join, waitlist_accept pass the member to seats_open); apps/events/tests/test_bug_batch.py (the offer page shows Take the place, and posting it takes the seat).
- **Nature of Contribution**: Code generation and a test; the test fails on the previous code. Application suite passes (771).
- **Human Review Status**: Pending review
- **Git Hash**: 4a48e00

## [2026-11-30 15:54 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: In-app help, first part: the decision recorded as functional A51 (shown to SK and approved before any code), then the /help/ frame.
- **Sections/Files Affected**: docs/REQUIREMENTS.md (A51; the addendum's footer); config/urls.py (/help/); templates/help/index.html (new); templates/_footer.html (Help link); apps/ops/tests/test_shell.py (footer link; /help/ signed out in the club's words); apps/accounts/tests/test_permission_matrix.py (/help/ open to everyone); tools/a11y/test_axe.py (/help/ in the signed-out and signed-in sweeps).
- **Nature of Contribution**: Draft (A51) and code generation. tools/check.sh quick clear; axe signed out in Chromium and WebKit, and as a member in Chromium, pass; the page looked at in a browser at 1280 and 390 px. No topic pages yet.
- **Human Review Status**: Pending review
- **Git Hash**: 0c27f7e

## [2026-11-30 16:28 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: The member help pages (functional A51): your account, your license, station access, signing up for a slot, guardians, your mail; a test that opens every help page, so a dead link from one fails the build; the help in the page snapshot tool's signed-out list.
- **Sections/Files Affected**: templates/help/_topic.html, account.html, license.html, station.html, slots.html, guardians.html, mail.html (new); templates/help/index.html (the Using ARCOps list); config/urls.py (HELP_TOPICS and their routes); apps/ops/tests/test_shell.py (every help page has a route, opens signed out and is on the index; every topic the index lists opens); tools/a11y/test_axe.py (every help page in the signed-out sweep); tools/a11y/test_page_snapshot.py (/help/ signed out).
- **Nature of Contribution**: Draft and code generation. Each step's wording was read from the templates and views it names; the passkey page's labels from the page rendered locally. tools/check.sh: all clear except the three Firefox tests, Firefox not being installed on this machine (CI runs it). Not yet walked on the development server.
- **Human Review Status**: Pending review
- **Git Hash**: 68524d9

## [2026-11-30 16:58 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: The captain help pages (functional A51), under Running an event: creating an event, publishing and after, on the day.
- **Sections/Files Affected**: templates/help/creating.html, publishing.html, on-the-day.html (new); templates/help/index.html (the Running an event list); config/urls.py (HELP_TOPICS).
- **Nature of Contribution**: Draft. Each step's wording read from the step templates, views and services it describes (Manage's steps and what holds Publish back, the captains panel, the slot dialog, the warnings and late-arrival notices); three claims corrected against the code before saving. tools/check.sh: all clear except the three Firefox tests, Firefox not being installed on this machine (CI runs it). The labels the pages name checked on a published test event by the acceptance script T54 in the club's private repository.
- **Human Review Status**: Pending review
- **Git Hash**: 29a109e

## [2026-11-30 17:30 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: The club help pages (functional A51), under Running the club: bringing people in, mail to members, approving station access, permission levels. Each names the capability it needs in the Permission levels page's own words, never a group.
- **Sections/Files Affected**: templates/help/bringing-in.html, mail-to-members.html, approving.html, levels.html (new); templates/help/index.html (the Running the club list); config/urls.py (HELP_TOPICS).
- **Nature of Contribution**: Draft. Wording read from the templates, views and services each page describes (invitations, entry links, the review card, announcements, the outbox's states, message text, approvals and the expiry job, access rosters, permission levels, the acting level). A review then corrected two claims: the expiry notice comes the day after the date, not on it; and reviewing a provisional member also needs a capability that opens the edit page. tools/check.sh: all clear except the three Firefox tests, Firefox not being installed on this machine (CI runs it). The labels checked by the acceptance script T54 in the club's private repository.
- **Human Review Status**: Pending review
- **Git Hash**: 09a4757

## [2026-11-30 17:56 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Fix a gap a review of the club help found: Home listed the members waiting for review to anyone who may open member pages, but the edit page holding Admit as member opened only for someone who could also change something on the account.
- **Sections/Files Affected**: apps/accounts/account.py (may_manage: a provisional account's edit page opens for a reader who may open member pages, not their own); templates/accounts/_account_form.html (Save only when the reader has a field to save); templates/help/bringing-in.html (reviewing needs the one capability again); apps/accounts/tests/test_entry_links.py (a level with only the directory and member pages reviews a provisional member, and gets no edit page for anyone else).
- **Nature of Contribution**: Code generation and a test; the test fails on the previous code, at the missing edit link. tools/check.sh: all clear except the three Firefox tests, Firefox not being installed on this machine (CI runs it).
- **Human Review Status**: Pending review
- **Git Hash**: 6a88310

## [2026-12-02 13:02 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Forms that add one thing (an address, a permission level, a guardian) put the label above the field instead of beside it, at body size and as close as any form's label.
- **Sections/Files Affected**: static/css/pages.css (.row-form > label).
- **Nature of Contribution**: Edit. Checked on the Email form of the demo data at 1280px and 390px in Chromium; tools/check.sh quick: all clear.
- **Human Review Status**: Reviewed and verified (screenshots seen by SK)
- **Git Hash**: 0b2a8de

## [2026-12-02 13:11 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: On Approvals, the box that adds an applicant's institution address no longer touches the Approve button below it. The other one-line add forms were checked with the label-above change.
- **Sections/Files Affected**: static/css/pages.css (.row-form + .decide-row).
- **Nature of Contribution**: Edit. Checked in Chromium at 1280px and 390px on demo data (Approvals, Groups, member edit).
- **Human Review Status**: Reviewed and verified (screenshots seen by SK)
- **Git Hash**: 55bd7dc

## [2026-12-02 13:32 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: The filter toolbars on Members, Access rosters and Approvals' decisions are cleaned up: the Search button sits beside the search box, and the filters move to their own row under it as smaller chips, with Clear at the end of that row.
- **Sections/Files Affected**: templates/accounts/members.html, templates/credentials/access_rosters.html, templates/credentials/approvals.html (toolbar markup); static/css/shell.css (.toolbar .filters).
- **Nature of Contribution**: Edit. Checked in Chromium at 1280px on demo data (all three) and 390px (Members); tests for the members list, credentials, filter layout and buttons pass; tools/check.sh quick: all clear.
- **Human Review Status**: Reviewed and verified
- **Git Hash**: edf1d57

## [2026-12-02 13:43 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: A flash message that takes focus no longer draws the white :focus-visible halo after a key press (seen after changing a password with the keyboard); the profile's two notification buttons sit in an actions row. Both were left uncommitted by an earlier session and committed here after checking.
- **Sections/Files Affected**: static/css/components.css (.messages:focus); templates/accounts/member_edit.html (Browser notifications buttons); tools/a11y/test_flash_focus.py (new).
- **Nature of Contribution**: Edit and a browser test, from an earlier session; this session verified them: the new test fails without the CSS line and passes with it (Chromium, WebKit), the notifications section checked at 1280px and 390px, tools/check.sh quick: all clear.
- **Human Review Status**: Reviewed and verified
- **Git Hash**: 417c9c0

## [2026-12-02 16:30 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Stacks are spaced by their gap alone: on Agreements the line with an agreement's state and the button to open it stood three gaps apart, because a paragraph's own margins add to a flex gap. Settings' fields and Announce's Subject and Message, which sat flush on the box above, are now stacks too.
- **Sections/Files Affected**: static/css/forms.css (.stack > * margin 0, help text included); static/css/pages.css (.reshape top margin removed); templates/ops/settings.html (sections are stacks); templates/comms/announce.html ("What it says" fieldset is a stack); tools/a11y/test_stack_spacing.py (new).
- **Nature of Contribution**: Edit and a browser test, test first: the new test failed on Agreements, Settings and Announce and passes after. Every page each role reaches compared before and after in Chromium at 1280px and 390px (432 screenshots; the remaining differences were intended or ports, tokens and timestamps); tools/check.sh: all pass bar three Firefox tests, Firefox not installed here (CI runs it).
- **Human Review Status**: Reviewed and verified (by Claude's screenshot comparison; SK reviewed the summary)
- **Git Hash**: d02d8d0

## [2026-12-03 01:31 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: A trial, on a branch, of server-side components for the interface: a page's buttons, fields, panels, page head, search box and confirmations become `<c-…>` components (django-cotton) instead of markup copied from page to page, with a guard that refuses new hand-written parts. Approvals, Members, Settings and the kit page converted first. Drafted by Claude from the project lead's request; the wording awaits their confirmation.
- **Sections/Files Affected**: templates/components/ (new: button, field, panel, page_head, search, confirm, confirm/actions); apps/ops/templatetags/components.py (new: button variants, trim); config/settings/base.py (cotton loader, builtins, isolation); requirements.in, requirements.txt (django-cotton 2.9.0); templates/credentials/approvals.html, templates/accounts/members.html, templates/ops/settings.html (help now follows its box), templates/ops/components.html (drawn with the components; new Fields section), templates/credentials/_expiry_field.html, templates/events/forms/_field.html; tools/check_interface.sh and tools/interface_debt.txt (new: 398 hand-drawn parts in 74 templates, counts that may only fall); apps/ops/tests/test_components.py (new), apps/ops/tests/test_icons.py (icons named on components); docs/INTERFACE.md ("Components"), docs/TECHNICAL_REQUIREMENTS.md (addendum A34), CLAUDE.md.
- **Nature of Contribution**: Code generation and documentation. Checked by a snapshot of every page for seven roles at 1280px and 390px before and after (370 pages): Members and every event form unchanged; Approvals and Settings changed only as meant; the other differences recurred between two runs of the unchanged code. Screenshots of Approvals, Settings and the kit page compared by eye. tools/check.sh quick: all clear (786 application tests); accessibility sweep in Chromium: 55 passed, 8 skipped. Firefox and WebKit not installed here and not run (CI runs them).
- **Human Review Status**: Pending review
- **Git Hash**: 0a88931

## [2026-12-03 04:23 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Load the stylesheets into cascade layers, so that which file a rule is in says what it may override instead of the length of its selector, as the deliberate change technical addendum A16 left for later. The project lead asked for the work and for it to be committed pending review; the wording here is Claude's.
- **Sections/Files Affected**: static/css/app.css (new: the layer order and [hidden]), static/css/flow.css (new: the first- and last-child margins of a card, a section, a panel body and a definition, moved from components.css); templates/base.html (links app.css alone); static/css/base.css (h3 from manage.css, the print link rule from roster.css); static/css/tables.css (the empty state from pages.css); static/css/forms.css ([hidden] to app.css); static/css/roster.css (two rules name their case; comment); static/css/tokens.css (overview); docs/INTERFACE.md ("Stylesheets"), docs/TECHNICAL_REQUIREMENTS.md (addendum A35), CLAUDE.md.
- **Nature of Contribution**: Code generation and documentation. Checked by comparing every element's computed style (::before and ::after included) against the eleven stylesheets as linked before, page by page: for a member and signed out at 390, 700, 860 and 1280px, dark and forced colors, no difference; printed, signed out, one (the skip link's color), fixed afterwards and checked on its own. The sysadmin's pages and print for every role are not yet compared in full: the run was stopped to commit and is to be repeated. tools/check.sh: lint, format, guards, types, migrations and coverage pass; application tests pass; accessibility sweep passes in Chromium; Firefox and WebKit not installed here and not run (CI runs them).
- **Human Review Status**: Pending review
- **Git Hash**: 7d07026

## [2026-12-03 05:25 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Finish checking the cascade layers (technical addendum A35) for a sysadmin and in print, and fix the first of the 2026-12-02 interface review's tickets: a member's edit page lost a change in one form when another form's button or a link left the page, while the next page said "Saved". The project lead asked for the tickets to be worked and committed pending review; the wording here is Claude's.
- **Sections/Files Affected**: docs/TECHNICAL_REQUIREMENTS.md (A35's verification, now complete); static/js/app.js (a guard on leaving a page with a changed form); templates/base.html (a block for attributes on main); templates/accounts/member_edit.html (opts into the guard); tools/a11y/test_unsaved_changes.py (new).
- **Nature of Contribution**: Code generation, a browser test and documentation. The layers' comparison, every element's computed style with its pseudo-elements, for a sysadmin (54 pages), a member and signed out, at four widths, dark, forced colors and print: no difference in any of the 21 runs. The guard's test was seen to fail with the guard switched off and to pass with it on. tools/check.sh quick: all clear. Not tried on a real phone or in Firefox or WebKit (not installed here; CI runs them).
- **Human Review Status**: Pending review
- **Git Hash**: 71e31f2, e7c15ad

## [2026-12-03 05:37 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Fix the rest of the 2026-12-02 interface review's tickets on a phone: stacked buttons of uneven widths, a panel footer's lone button pushed right, a tick box with its words dropped under it, the roster's bulk bar three rows deep, touch targets under 44 px, the search button wrapping under its box, a bin on an act that replaces, and the footer short of the screen's bottom on a short page. The project lead asked for the tickets to be worked and committed pending review; the wording here is Claude's.
- **Sections/Files Affected**: static/css/components.css (phone button rows; the search box and its button on one line); static/css/forms.css (44 px buttons on a phone; a tick box keeps its words beside it); static/css/pages.css (44 px tick-box rows; the Danger zone's button fills the line); static/css/roster.css (the bulk bar in two rows on a phone); static/css/shell.css (the footer at the bottom on a short page); templates/components/search.html; templates/events/detail.html (the bulk note's placeholder shortened, "(optional)" kept in its label); templates/events/my_schedule.html and templates/accounts/member_edit.html (a lone button in an actions row; Replace this address takes a refresh icon); apps/ops/templatetags/nav.py (the refresh icon, Material Symbols); docs/INTERFACE.md (Controls, Filters).
- **Nature of Contribution**: Code generation and documentation. Checked with screenshots at 390 px before and after on Manage, Members, Approvals, My schedule, Agreements, profile edit and the roster's bulk bar; tools/check.sh quick: all clear. Not covered: the TinyMCE toolbar's 28 px buttons (the editor's own styles); a real phone; Firefox and WebKit (not installed here; CI runs them). The page-by-page computed-style comparison against the state before was still running at commit. The refresh icon on Replace this address was confirmed by the project lead afterwards (2026-12-03), recorded in docs/INTERFACE.md. Left to the project lead: that act's tier, and whether a panel footer's button sits left or right on a wide screen (unchanged: right).
- **Human Review Status**: Pending review
- **Git Hash**: 673969c

## [2026-12-03 05:51 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Finish checking the phone layout fixes (673969c) against the state before them, and give Access rosters the search component so its Search button stays beside its box like Members' and Approvals'.
- **Sections/Files Affected**: templates/credentials/access_rosters.html (the search box as `<c-search>`); tools/interface_debt.txt (its count lowered from 10 to 9).
- **Nature of Contribution**: Code generation and verification. Every element's computed style and box, page by page for seven roles at 390 and 1280 px, compared with the state before 673969c: at 1280 px no element moved; the style differences there are computed values only (a tick box's no-wrap, its input's flex, a search box's min-width), and the pages that gained an element (Members, Approvals, profile edit) were checked by screenshot at 1280 px. At 390 px the differences are the intended ones (44 px buttons, rows of buttons filling the line), spot-checked by screenshot on the slot page, Access rosters, the Slots stage and the Outbox. tools/check.sh: lint, guards, types, migrations, coverage, application tests and the Chromium accessibility sweep pass; the Firefox sweep could not run (Firefox not installed here; CI runs it).
- **Human Review Status**: Pending review
- **Git Hash**: 6ec27d5

## [2026-12-03 13:33 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Carry out two decisions of the project lead's (2026-12-03): Replace this address goes down a tier, keeping its confirmation, and a panel footer's buttons stay on the right.
- **Sections/Files Affected**: templates/events/my_schedule.html (Replace this address a neutral small button; its confirming button no longer red); docs/INTERFACE.md (tier 1's one exception; the tier 2 row as before; footers' buttons on the right).
- **Nature of Contribution**: Edit and documentation. Checked with a phone screenshot of My schedule, the confirmation-dialog browser test (Chromium) and the roster tests, which pass.
- **Human Review Status**: Pending review
- **Git Hash**: 49d4aec

## [2026-12-03 14:01 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: The project lead saw Copy and Replace this address staggered on My schedule on a phone (Copy narrow under the address, Replace full width under it); put them in one row.
- **Sections/Files Affected**: templates/events/my_schedule.html (the calendar address on a line of its own, then Copy and Replace this address in one row of buttons, the same size).
- **Nature of Contribution**: Edit. Checked with a phone screenshot, the feed and roster tests, the confirmation-dialog browser test (Chromium) and the interface check, which pass.
- **Human Review Status**: Pending review
- **Git Hash**: 1483a8c

## [2026-12-03 14:50 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: At the project lead's request, map the interface's remaining phone-layout gaps of the kind the 2026-12-02 review found, then fix the first group they chose: search placeholders cut off, Manage's Back and Continue staggered, lone link-buttons outside a row of buttons, and controls under 44 px on a phone.
- **Sections/Files Affected**: static/css/components.css (forms in a row of buttons fill it; the switch's choices); static/css/forms.css (fields and a tick box's line 44 px); static/css/pages.css (Manage's Back left and Continue right, filling the line on a phone; folds, Manage's steps and optional steps, a field of tick boxes 44 px); static/css/shell.css (filter chips; the top bar's and the drawer's menu buttons); static/css/tables.css (a table cell that is only a tick box); templates/events/stages/_layout.html; templates/accounts/members.html and templates/credentials/approvals.html (shorter placeholders, the full scope in the hidden label); templates/ops/dashboard.html (Confirm and Open the roster in one row); lone link-buttons put in a row of buttons in templates/404.html, accounts/invitation_guardian_signin.html, accounts/mentors.html, accounts/member_edit.html, comms/announce_outside.html and events/token_*.html; templates/events/my_schedule.html (a comment's attribution moved to the docs, which the repository guard requires); docs/INTERFACE.md (Controls, Filters).
- **Nature of Contribution**: Analysis, code generation and documentation. The gaps were found by a scratch browser script (not committed) that measured every page each of seven roles reaches at 390 and 1280 px: stacked buttons of different widths, controls side by side at different heights, words cut off, anything wider than the screen, and targets under 44 px. After the fixes it finds none of those but the ones left for the project lead to decide (the roster's tick boxes, Locations and positions, Hours by course, the event header's ⋮ beside Announce on a wide screen) and a long example note on the slot page. Checked by screenshot at 390 px on the pages changed. tools/check.sh: lint, guards, types, migrations, coverage, application tests and the Chromium accessibility sweep pass; the Firefox sweep could not run (Firefox not installed here; CI runs it).
- **Human Review Status**: Pending review
- **Git Hash**: 3586761

## [2026-12-03 16:02 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: At the project lead's request, fix the five phone-layout gaps left from the earlier map: the roster's tick boxes (18 px), Locations and positions, Hours by course, the ⋮ beside Announce on a wide screen (38 px next to 42 px), and the slot page's example note cut off on a phone.
- **Sections/Files Affected**: templates/events/_roster_cell.html and templates/events/detail.html (a slot's tick box, and the fold's, inside a label); static/css/roster.css (that label a 44 px strip the cell's height at its left, the slot's words past it; the day picker 44 px on a phone); static/css/forms.css (a button with only an icon square and as tall as a button of its size with words, never under 44 px on a phone); static/css/components.css (a group heading's actions on a line of their own on a phone); templates/events/stages/locations.html and templates/events/_dialog_link.html (a location's Edit and Add position in one row of actions, Rename as a ghost button); templates/accounts/hours.html (Download CSV in the page heading's actions, the course picker on its own); templates/components/page_head.html (an actions slot that turns out empty draws no box); templates/events/_slot_body.html (a shorter example note); tools/interface_debt.txt (hours.html down to 4); tools/a11y/test_roster_pick.py (new: the strip is at least 44 px, tapping it ticks the box and opens nothing, tapping the slot's words opens the slot); apps/events/tests/test_manage_dialogs.py (accepts the ghost button); docs/INTERFACE.md (phone, Icons).
- **Nature of Contribution**: Code generation, edit and documentation. Checked with the scratch layout script (not committed) over every page each role reaches at 390 and 1280 px, which now finds no controls at mixed heights, no words cut off and no targets under 44 px; with screenshots at 390 and 1280 px of the event page, Locations and positions, Hours by course and the slot page; and with the new roster test (Chromium). tools/check.sh quick (lint, guards, types, migrations, coverage, application tests) passes; the full browser sweep was not rerun for this change.
- **Human Review Status**: Pending review
- **Git Hash**: e81cd5e

## [2026-12-03 16:38 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: At the project lead's request, review the slot generator (Manage, Slots) and fix the six problems found, with every Manage form's buttons moved to the right: Setup and breakdown in two rows that line up, the slot length's label no longer wrapping, the group headings drawn alike, the seats in one row on a phone, the dialog named for what it does with its button gone where it would add nothing, and a plainer introduction.
- **Sections/Files Affected**: apps/events/views_manage.py (FieldGroups takes rows of fields that pair up; the generator's setup over its breakdown; its length tags under their boxes; its heading named for its button; a plainer introduction; the preview marks when nothing would be added); apps/events/services/slots.py (that line as a constant); templates/events/forms/_fields.html (paired rows); templates/components/field.html (a default's tag under its box where a field asks for it); templates/events/forms/_preview.html; templates/events/forms/generate_actions.html and templates/events/manage_form.html (Cancel then the primary, at the right; Regenerate slots drawn at the left but last in the form, so Enter never presses it); static/css/roster.css (paired rows in the same two columns, by subgrid; groups apart by space, no rule; a group's fields their own width in a dialog; buttons at the right, the primary on top on a phone; the fill button not drawn where its line says nothing would be added); apps/events/tests/test_manage_dialogs.py (the heading, the paired rows, the tags, the button order, the mark); docs/INTERFACE.md (Forms).
- **Nature of Contribution**: Analysis, code generation, edit and documentation. Checked by screenshots at 390 and 1280 px of the generator in its three states (no slots yet; slots with sign-ups; slots without, where Regenerate slots shows), as a dialog and as a page, and of Add a slot and Add a location, which share the changes. tools/check.sh quick (lint, guards, types, migrations, coverage, application tests) passes, and the Chromium accessibility sweep for the sysadmin role passes; the Firefox and WebKit sweeps could not run (neither browser installed here; CI runs them).
- **Human Review Status**: Pending review
- **Git Hash**: 59bc7e0

## [2026-12-03 17:05 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: At the project lead's request, measure how much of each form's panel its fields use on a wide screen and fix the three cases found: Operating limits stacked one short box a line, boxes wider than their answers (a callsign, a phone number, a year, the settings page's numbers), and Sign-up rules' columns pushed apart.
- **Sections/Files Affected**: static/css/forms.css (a box sized by its size attribute, in characters, and the whole-number boxes' sizing moved here from roster.css; a row of fields at their own widths, side by side at the left); static/css/roster.css (the sizing moved out; paired rows spaced only inside a fieldset, so a stack keeps its gap); templates/events/stages/slots.html (Operating limits two a line through the field component; tools/interface_debt.txt lowered to 7); apps/events/views_rules.py (its comment); apps/accounts/account.py and templates/accounts/_account_form.html (callsign, mobile number and graduation year sized to their answers, the graduation semester and year side by side); templates/ops/settings.html (whole numbers in short boxes with the numeric keypad); templates/events/stages/rules.html (a role's columns together at the left); docs/INTERFACE.md (Forms).
- **Nature of Contribution**: Analysis, code generation, edit and documentation. A scratch browser script (not committed) measured, at 1440 px, the share of each form's panel its fields reach on every page a sysadmin and a member open. Checked with screenshots at 1440 and 390 px of Manage's Slots and Sign-up rules, a member's profile and Settings. tools/check.sh quick passes, and the Chromium accessibility sweep for the sysadmin and member roles passes (it caught the paired rows' margin inside a stack, fixed); the Firefox and WebKit sweeps could not run here (CI runs them).
- **Human Review Status**: Pending review
- **Git Hash**: 2d3136f

## [2026-12-03 17:21 UTC]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: At the project lead's request, bring the day's interface work back in line with the component library and the stylesheet layers: move three rules into the components layer, draw four templates touched today with the components instead of by hand, and document the field component's new options.
- **Sections/Files Affected**: static/css/forms.css (paired rows, the tag under a box, a form's buttons at the right, and a set of tick boxes, moved here into the components layer); static/css/roster.css (those rules out; the generator's own rule stays); templates/components/field.html (a set of tick boxes as a fieldset with its legend, by `set` or for a multiple-choice field; a single tick box keeps its help line); templates/events/manage_form.html and templates/events/forms/generate_actions.html (buttons through `<c-button>`; Regenerate slots marked data-apart); templates/events/stages/rules.html (fields and buttons through the components; the minors box is now a set headed "Minors", its box "May sign up"); templates/accounts/_account_form.html and apps/accounts/account.py (every field through `<c-field>`, the student fields' reveal set on the form); templates/ops/components.html (the kit shows short boxes in a row and a set of tick boxes); tools/interface_debt.txt (three templates off the list, rules.html from 8 to 2); docs/INTERFACE.md (the field component's options).
- **Nature of Contribution**: Code generation, edit and documentation. Checked with screenshots at 1440 and 390 px of Sign-up rules, a member's edit page as a sysadmin and as the member, Announcement (whose hand-drawn set of tick boxes now shares the set's look) and the slot generator in its three states; the rendered markup of the generator's buttons and a rule's fields read back. tools/check.sh quick passes, and the Chromium accessibility sweep passes for the sysadmin, member and officer roles; the Firefox and WebKit sweeps could not run here (CI runs them).
- **Human Review Status**: Pending review
- **Git Hash**: c13618f

## [2026-12-03 13:06 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: At the project lead's request, find and fix why the sidebar's links lost their hover highlight once the stylesheets moved into cascade layers (A35).
- **Sections/Files Affected**: static/css/shell.css (sidebar entries, the current entry, the icon buttons and a filter's chip set background-color instead of the background shorthand); static/css/roster.css (a red slot likewise); static/css/forms.css (the state layers' comment says why); tools/a11y/test_state_layers.py (new: hovers a sidebar entry, the current one, the menu button and a filter chip and checks the veil is drawn).
- **Nature of Contribution**: Debugging, code generation and a test. Cause: the hover veil is a background-image in the components layer, and the shorthand in the later frame and pages layers reset it. The new test fails without the fix and passes with it; a red slot's hover was checked in Chromium with screenshots. tools/check.sh quick passes, and the accessibility sweep passes in Chromium and WebKit; Firefox is not installed here (CI runs it).
- **Human Review Status**: Reviewed and verified
- **Git Hash**: c04a581

## [2026-12-04 11:54 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Reconcile the requirements and the interface rules with the component-library work (PR #31), and fix a defect found on the way.
- **Sections/Files Affected**: apps/events/views_manage.py (`_preview` no longer appends the on-air ranges to the "nothing would be added" line, which had kept Add slots to the empty hours on screen); apps/events/tests/test_on_air.py (asserts the line and its mark on an event with on-air ranges); docs/INTERFACE.md ("A page that edits many things": the unsaved-changes guard as a rule); docs/TECHNICAL_REQUIREMENTS.md (A34 and A35 record their merge into main on 2026-12-04; trailer).
- **Nature of Contribution**: Analysis, edit, code generation and a test. The new assertion failed before the fix and passes after; tools/check.sh quick passes.
- **Human Review Status**: Pending review
- **Git Hash**: e591657

## [2026-12-04 12:09 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Record the project lead's adoption of technical addendum A34 and A35 by the merge of 2026-12-04.
- **Sections/Files Affected**: docs/TECHNICAL_REQUIREMENTS.md (A34 and A35, their last lines; the trailer).
- **Nature of Contribution**: Edit.
- **Human Review Status**: Reviewed and verified (the project lead's words quoted)
- **Git Hash**: 834862d

## [2026-12-04 13:15 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Stop My schedule's Confirm and Cannot make it buttons stacking in their table cell, keeping the Actions column second (Confirm first, FR-116).
- **Sections/Files Affected**: templates/events/my_schedule.html (the Actions cell takes `row-actions`, so its buttons keep one line and a phone drops the cell's label; both buttons `small`; the Responsible adults link on a line of its own under them).
- **Nature of Contribution**: Analysis and edit. Cause: two inline forms in a cell the table's auto layout narrowed below their combined width, without the `row-actions` nowrap other tables use. Checked by a throwaway Playwright measure (deleted) in Chromium and WebKit at 1280, 1024 and 390 px: both buttons on one line in every row, no sideways overflow; the events and accounts tests that render the page pass.
- **Human Review Status**: Pending review
- **Git Hash**: 99e998e

## [2026-12-04 13:39 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Find why the Members toolbar's rows stood far apart, measure every page a sysadmin reaches for the same kind of fault, and fix what the measurement found.
- **Sections/Files Affected**: static/css/components.css (a toolbar's divs and search label carry no margin of their own; a row-actions cell's form of buttons does not wrap); static/css/flow.css (a stack's disclosure, and a link-button in an actions, filters or stage-foot row, carry no block margin; a panel's toolbar no bottom margin); templates/accounts/entry_links.html (Actions: Pause or Resume on the row, the rest under a ⋮ menu built from c-button, as on Members); tools/interface_debt.txt (entry_links.html 9 to 4).
- **Nature of Contribution**: Analysis, edit. Cause: field and disclosure margins added to flex gaps (form > div, form label, details, a.button) and a search row's margin inside a panel. A throwaway Playwright sweep (deleted) measured all 54 sysadmin pages in Chromium at 1280 and 390 px for margins on top of a gap, misaligned controls in a row, buttons stacked in a table cell, space inside a box beyond its padding, and spacing between parts from page to page; after the fix it finds no stacked cell and no misaligned row, and spacing between parts is the same on every page. The new menu was opened in Chromium and WebKit at both widths, and its Give it 30 more days button posted and extended the link. The layout browser tests (Firefox skipped locally) and the entry-link application tests pass.
- **Human Review Status**: Pending review
- **Git Hash**: 754a713

## [2026-12-04 14:01 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Measure the pages of every other role for the spacing faults found on the sysadmin pages, and fix the two found.
- **Sections/Files Affected**: static/css/signed-out.css (the sign-in card's paragraphs carry no margin of their own; the header, logo and heading margins of the spacing pass are kept); static/css/manage.css (a section in .cols carries no margin, as a card there already did).
- **Nature of Contribution**: Analysis, edit. A throwaway Playwright sweep (deleted) over 262 page renders for the signed-out, member, officer, advisor, guardian and minor accounts in Chromium at 1280 and 390 px: Password reset's paragraphs stood 32px apart in a 16px gap, and Responsible adults' sections 36px. After the fix both are 16px and nothing new appears. tools/check.sh quick passes, and the accessibility sweep passes in Chromium and WebKit (Firefox is left to CI).
- **Human Review Status**: Pending review
- **Git Hash**: 46006c7

## [2026-12-04 14:28 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Bring the day's spacing fixes in line with the component and cascade-layer rules of docs/INTERFACE.md: each fix in the part's own rule, a tag rule in base, the ⋮ menu as a component, and the buttons touched drawn with c-button.
- **Sections/Files Affected**: static/css/base.css (the disclosure's margin, moved from pages.css, so a card's, a section's and a stack's own rules win); static/css/components.css (c-search's boxes carry no form margin; a menu's icons at the small size; the toolbar override removed); static/css/forms.css, shell.css, pages.css (a link-button carries no block margin in an actions, filters or stage-foot row, each in that row's own rule; a confirmation does not inherit a table cell's alignment or nowrap); static/css/manage.css (a search row carries no margin of its own); static/css/flow.css (today's overrides removed); templates/components/menu.html (new: <c-menu>); templates/accounts/members.html, templates/events/_event_header.html, templates/accounts/entry_links.html, templates/ops/components.html (menus drawn by <c-menu>; the kit shows a menu with words); templates/accounts/entry_links.html (Revoke in the menu opens a confirmation, as docs/INTERFACE.md "Menus" requires); templates/events/my_schedule.html (Confirm and Cannot make it as c-button); tools/check_interface.sh (a hand-written menu is refused); tools/interface_debt.txt (_event_header 9 to 5, my_schedule 8 to 6); docs/INTERFACE.md (<c-menu> in the components table and Menus).
- **Nature of Contribution**: Analysis, code generation, edit. Page snapshots (tools/a11y/test_page_snapshot.py) for every role before and after: the moves changed no page beyond Hours' search panel (16 to 20px under it, as every panel) and a card or section drawn as a disclosure (now its component's spacing, 20px as its neighbours); the rest was token wrapping. The members menus render identically. A throwaway Playwright run (deleted) opened every converted menu in Chromium and WebKit, and walked Revoke through Keep the link and Revoke the link; it found the confirmation cut short inside the actions cell, fixed in the dialog's own rule. A throwaway sweep (deleted) over every role at 1280 and 390 px finds no stacked cell, no misaligned row, and the same spacing between parts on every page. tools/check.sh quick passes; the accessibility sweep passes in Chromium and WebKit (Firefox is left to CI).
- **Human Review Status**: Pending review
- **Git Hash**: 480515a

## [2026-12-04 14:51 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Put the remaining stylesheet rules in the cascade layer docs/INTERFACE.md assigns them: the disclosure's tag rules in base, the dialog box and confirmation with the components, the filter chips with the components.
- **Sections/Files Affected**: static/css/base.css (a disclosure's summary, chevron and phone height, from pages.css); static/css/components.css (the dialog box every dialog shares, from roster.css; the confirmation's header and footer bands and .confirm-actions, from pages.css; what an open disclosure sets in, from pages.css); static/css/forms.css (the filter chips and their panel, from shell.css); static/css/roster.css (the slot page's own headings name their case, not a dialog's over it); static/css/pages.css, static/css/shell.css (the rules moved out).
- **Nature of Contribution**: Edit. Meant to change no page. Checked with page snapshots for every role (tools/a11y/test_page_snapshot.py) before and after, and a throwaway Playwright probe (deleted) that opened every dialog and every disclosure on every sysadmin page at 1280 and 390 px and compared the computed style of everything inside. The probe found two changes the moves made, both put back: lists in an open disclosure on Acting level lost 4px of inset (what a disclosure opens stays with the components, not in base), and the slot page's Remove confirmation lost its heading band (the slot page's heading rule no longer reaches into a dialog). What remains differs only in time and token text. The styling sweep over every role is unchanged; tools/check.sh quick passes; the accessibility sweep passes in Chromium and WebKit (Firefox is left to CI).
- **Human Review Status**: Pending review
- **Git Hash**: 3eec9fc

## [2026-12-07 10:25 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Small fixes left from 4 December: Responsible adults' ", as Observer" on a line of its own, a page's class in base.css, and Dependabot opening a pull request for each Django 6.x release.
- **Sections/Files Affected**: templates/events/adults.html (the slot's time by the inline `utc_span` tag instead of `when`, whose block `.when1` broke the sentence); static/css/base.css (the phone's finger-height summary no longer names `.msglist`); static/css/pages.css (My messages' summary reverts that height and flex in the pages layer); .github/dependabot.yml (Django >=6 ignored: 5.2 LTS stays, TR-1).
- **Nature of Contribution**: Analysis, edit. A throwaway Playwright probe (deleted) at 390 px in Chromium and WebKit: on Responsible adults the time and ", as Observer" share one line; on My messages a message's summary computes as before (list-item, no minimum height). tools/check.sh passes except its three Firefox browser tests, Firefox not being installed here (left to CI).
- **Human Review Status**: Pending review
- **Git Hash**: 43d2f4a

## [2026-12-07 11:03 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: A sign-in pressed again while its next page loaded answered 403 (CSRF verification failed) though the person was signed in: send a form once per press.
- **Sections/Files Affected**: static/js/app.js (a post that leaves the page is not sent again by the same form within 10 seconds; a form htmx or a script sends, a GET, and a form with another target are left alone; a page the browser restores from its back-forward cache may send again); tools/a11y/test_double_submit.py (new).
- **Nature of Contribution**: Analysis, code generation. Cause, from the development server's log: two posts of the sign-in in one second; the first signed in and rotated the CSRF token, and the second carried the new cookie with the old form token ("CSRF token from POST incorrect"). Every download is a GET, so none is held back. The new test holds the first post and presses again 300 ms later; it failed before the change (two posts) and passes after, in Chromium and WebKit. tools/check.sh passes except its three Firefox browser tests, Firefox not being installed here (left to CI).
- **Human Review Status**: Pending review
- **Git Hash**: 7e7ff79

## [2026-12-07 11:22 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Reconciliation after PR #32, <c-menu> and the double-submit guard: write the guard down as an interface rule.
- **Sections/Files Affected**: docs/INTERFACE.md (Forms: "A form is sent once per press": a second press dropped for ten seconds or until a page is restored from Back; posts that leave the page only; the server's guards stay where a duplicate would record something twice, FR-22).
- **Nature of Contribution**: Edit. tools/check.sh quick passes.
- **Human Review Status**: Pending review
- **Git Hash**: e072798

## [2026-12-07 11:51 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: An advisor could shut, archive or restore a sysadmin's account by posting the member edit form directly: those three actions checked archive_members but not rank (FR-125). Reproduce it with a failing test, then fix it.
- **Sections/Files Affected**: apps/accounts/views_members.py (member_edit: shut, archive and restore also require may_set_access, as close does); apps/accounts/tests/test_archive.py (new test_an_advisor_cannot_take_a_sysadmin_out_of_service, one case per action).
- **Nature of Contribution**: Analysis, code generation. The test failed first, 3 of 3: the post was accepted (302), and a direct check showed the sysadmin archived with is_active False and groups cleared, a peer advisor closed, and an archived sysadmin restored. After the change all three return 404 and the account is unchanged. An advisor may still shut or archive a peer advisor, as with close and the groups (SK's decision). Full suite and ruff pass. Tried locally against a seeded database: an advisor's shut, archive and restore on a sysadmin return 404 and change nothing; a sysadmin does them only after raising to the Sysadmin level; an advisor still archives and restores a member and shuts a peer advisor.
- **Human Review Status**: Pending review
- **Git Hash**: 731aaed

## [2026-12-07 12:13 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: A guardian accepting a minor's invitation could take over a closed account whose address was never confirmed, by typing that address as the member's: the account came back with access and the guardian's chosen password, as the guardian's ward (FR-125). Reproduce it with a failing test, then fix it; and stop an officer inviting a minor at a closed account's address.
- **Sections/Files Affected**: apps/accounts/views.py (GuardianAcceptForm.clean refuses an address any account holds, confirmed or not; InviteForm.clean refuses a minor's invitation at a closed account's address and points to restoring it from Members); apps/accounts/tests/test_returning_members.py (two new tests).
- **Nature of Contribution**: Analysis, code generation. The guardian test failed first (the closed account regained access) and passes after; the officer test failed first (the invitation was accepted) and passes after. The accounts, comms and credentials suites pass (403) and tools/check.sh quick is clear; the accessibility sweep was not run. Nothing deployed.
- **Human Review Status**: Pending review
- **Git Hash**: a5e2d49

## [2026-12-07 12:38 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Message subjects showed HTML entities ("Field Day &amp; BBQ", "O&#x27;Brien") in the email Subject header, the push title and My messages, because the subject was rendered with autoescaping (FR-78). Reproduce it with a failing test, then fix it.
- **Sections/Files Affected**: apps/comms/services.py (render_message renders the subject with autoescape off and the body with it on); apps/comms/tests/test_messages.py (new test_subject_is_plain_text_while_the_body_stays_escaped).
- **Nature of Contribution**: Analysis, code generation. The test failed first (the subject came out "Approved: Field Day &amp; O&#x27;Neil&#x27;s BBQ") and passes after; the body is still escaped. Rendering without escaping was chosen over unescaping afterwards, which would also decode entities an officer typed on purpose. Every page that shows a subject escapes it on display, and none marks it safe. tools/check.sh is clear apart from Firefox, which is not installed locally; the accessibility sweep passes in Chromium and WebKit. Nothing deployed.
- **Human Review Status**: Pending review
- **Git Hash**: a453957

## [2026-12-07 13:34 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5, directing six claude-sonnet-5-5 agents (each in its own git worktree, one group of fixes each); claude-opus-5-5 reviewed every change, combined the branches and ran the checks
- **Session Purpose**: Fix the defects and gaps found in a whole-repository review, each reproduced by a failing test before it was fixed: expiry notices for licenses with an override (FR-17); a re-sign date warned of like any expiry (FR-28, FR-30); the only confirmed address, a "Mark verified" clash, a mailed return link after its join link is revoked or paused (FR-125), the two-step grace period, and the guardian and restore paths; the roster's query count and clock-change labels, and course hours rounded once (FR-124); mail sent only after a slot change commits, and cancel and complete mail queued (FR-44); double submits; Home's upcoming events; the roster CSV's queries and a rotated key on the computer password page (FR-33, FR-87); and one way to close or cancel a slot and to remove a sign-up (FR-52).
- **Sections/Files Affected**: apps/credentials/services.py, views.py, views_reports.py; apps/accounts/addresses.py, entry.py, guardian.py, services.py, views.py, views_entry.py, views_members.py; apps/events/services/hours.py, lifecycle.py, notify.py, reshape.py, roster.py, slots.py, viability.py; apps/events/views.py, views_manage.py, views_slots.py, urls.py, new forms.py; apps/ops/config.py (read_once: each setting read once per page), apps/ops/views.py; tests in each app, new test_double_submit.py (accounts, events) and test_close_and_remove.py.
- **Nature of Contribution**: Analysis, code generation, refactoring. Every new test was seen failing for the stated reason before its fix. Measured: a captain's event page went from 193 queries (5 slots) and 613 (20 slots) to 58 for both. Bulk close, reopen and cancel now write one audit row per slot instead of one count per event. tools/check.sh passes in full apart from the Firefox accessibility tests, as Firefox is not installed locally; tools/check.sh quick passes after the last change. Nothing deployed.
- **Human Review Status**: Pending review
- **Git Hash**: e865111..d4b65eb

## [2026-12-07 15:46 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Merge the five Dependabot pull requests of 7 December (#33 to #37) at SK's direction, and get CI to run on the result after GitHub left the first run queued.
- **Sections/Files Affected**: requirements.txt (Django 5.2.20, django-allauth 65.23.1, cryptography 51.0.1, phonenumbers 9.0.45); requirements-dev.txt (djLint 1.54.5, Playwright 1.65.3); no other file.
- **Nature of Contribution**: Analysis, edit. #34, #36, #35 and #33 merged as merge commits after each passed CI on its own; cryptography 51 checked against this code's use (Fernet only; 51.0.1 fixes 51.0.0's two Fernet regressions). The CI run on e226b3e and Dependabot's rebase job for #37 stayed queued over an hour, and GitHub refused to cancel, rerun or force-cancel either; at SK's go an empty commit (7093a66) started CI again. #37 conflicted with the Django line next to it; rebased by hand onto main, the only change kept being the allauth line, and force-pushed to Dependabot's branch with a lease; SK had it merged before its own checks ran. CI on the merged main (8c9bd00) passed: tests, and accessibility in Chromium, Firefox and WebKit. Deployed to production at SK's go (logged in the orchestration repository).
- **Human Review Status**: Pending review
- **Git Hash**: 7093a66 (empty), 6d83eba (rebased #37), merged as 8c9bd00

## [2026-12-08 10:39 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Confirm Access looked pinned to the left of the content area. Draw it as the centred sign-in card instead.
- **Sections/Files Affected**: templates/allauth/layouts/base.html (the wrapper's class is an auth_class block; the default is unchanged); templates/account/reauthenticate.html (asks for the card); tools/a11y/test_confirm_access_layout.py (checks the card is centred in the content).
- **Nature of Contribution**: Analysis, code generation. Signed in, the account pages used the bare left-aligned column; only Confirm Access moves to the card, while password change and two-step setup keep the column. Checked by eye in a Chromium screenshot; the layout test passes in Chromium and WebKit, and the reauthentication unit tests pass; tools/check.sh quick passes. Firefox not run locally; CI covers it.
- **Human Review Status**: Reviewed and verified
- **Git Hash**: 7356b13

## [2026-12-08 11:15 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Confirm the unsaved-changes guard on a member's edit page covers every case the interface review found, and test the two that had no test.
- **Sections/Files Affected**: tools/a11y/test_unsaved_changes.py (new test: Done with a changed name, and a notification box ticked then the details' Save, each ask before leaving).
- **Nature of Contribution**: Code generation (test). The new test fails with the page's data-unsaved-guard removed and passes with it; the file's three tests pass in Chromium; tools/check.sh quick all clear. The guard itself (e7c15ad) is unchanged.
- **Human Review Status**: Pending review
- **Git Hash**: b9a41eb

## [2026-12-08 12:46 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Start #38 (a club is set up in the app) with its first part: sysadmins add and edit the club's agreements in the interface, and the configuration's import leaves an agreement edited there alone.
- **Sections/Files Affected**: apps/credentials/views_agreements.py (new: the Agreement text list, edit and add pages); templates/credentials/manage.html, manage_edit.html (new); apps/credentials/services.py (publish_agreement, the versioning by content hash moved out of the import); apps/ops/management/commands/club_import.py (publishes through it; skips an agreement published in the interface unless --reset); apps/credentials/models.py and migration 0014 (AgreementTemplate.source); apps/ops/capabilities.py and migration 0013 (the configuration capability's label names agreement text); apps/ops/urls.py, templates/base.html (routes, the Sysadmin tools entry); templates/help/approving.html, index.html, mail-to-members.html (the help follows the page); config/README.md; docs/REQUIREMENTS.md (addendum A52); apps/credentials/tests/test_agreements_page.py (new, 5 tests); tools/a11y/test_axe.py (both pages in the sysadmin sweep).
- **Nature of Contribution**: Code generation, documentation. Found and closed while building: the editor re-spaces untouched HTML, which would have published a version on every save (compared with whitespace normalised; confirmed through the real editor in Chromium); a past re-sign date shown with the current version could have carried onto new text and ended every earlier approval at once (refused, with a test); saving untouched no longer marks an imported agreement as edited here. tools/check.sh passes except Firefox, not installed locally; CI covers it. Pages checked by eye at 390 and 1280 px. Drafts and retiring an agreement are not built: drafts next, retirement deferred (SK).
- **Human Review Status**: Partially reviewed (SK reviewed the design and behavior as summarized, not the code line by line)
- **Git Hash**: 9b1c5aa

## [2026-12-08 12:58 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Drafts as an intermediate step before publishing an agreement (SK), refs #38; retiring an agreement deferred (SK).
- **Sections/Files Affected**: apps/credentials/models.py and migration 0015 (AgreementDraft, one per agreement); apps/credentials/views_agreements.py (Save draft, Publish, Discard the draft; a new agreement can be drafted before its first version; a draft's name is taken like a version's); templates/credentials/manage.html (drafts on the list, unpublished ones as "not yet published"), manage_edit.html (the draft notice, the discard confirmation, the two buttons); templates/help/approving.html; docs/REQUIREMENTS.md (addendum A53); apps/credentials/tests/test_agreements_page.py (2 new tests); tools/a11y/test_agreement_draft.py (new: the flow in a browser, axe on the page and on the open dialog).
- **Nature of Contribution**: Code generation, documentation. Members never see a draft: their pages read published versions only. tools/check.sh passes except Firefox, not installed locally; CI covers it. The draft page, the confirmation and the list checked by eye at 1280 px and the page at 390 px.
- **Human Review Status**: Pending review
- **Git Hash**: 0316d9d

## [2026-12-08 13:13 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: #38's next part: a credential added or renamed on the settings page exists at once, so an agreement can be written for it without waiting for a deploy, and the import no longer puts the file's list back over the page's.
- **Sections/Files Affected**: apps/credentials/services.py (credential_type_problems, sync_credential_types); apps/ops/views_settings.py (the credentials list checked before anything saves, and synced on save); apps/ops/management/commands/club_import.py (syncs from the setting as it stands, not the file); templates/help/approving.html; docs/REQUIREMENTS.md (addendum A54); apps/credentials/tests/test_agreements_page.py (1 new test).
- **Nature of Contribution**: Code generation, documentation. The new test fails against the previous import (a label renamed on the page was reset by the file) and passes now. tools/check.sh passes except Firefox, not installed locally; CI covers it. The list is still edited as JSON on the settings page.
- **Human Review Status**: Pending review
- **Git Hash**: a83ad7f

## [2026-12-08 13:58 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: #38 part 2: a first-run checklist on Settings naming what still holds the shipped example values, until a sysadmin marks the club set up; the club's mail cannot be switched on before then.
- **Sections/Files Affected**: apps/ops/setup.py (new: is_set_up, mark_set_up, checklist); apps/ops/views_settings.py (the checklist, the set-up action, the mail refusal, stable section anchors, the mail setting's help); templates/ops/settings.html (the "Setting up the club" panel); apps/ops/migrations/0014_existing_clubs_are_set_up.py (an installation already sending mail is marked set up); apps/ops/tests/test_setup_checklist.py (new, 3 tests); docs/REQUIREMENTS.md (addendum A55).
- **Nature of Contribution**: Code generation, documentation. The refusal is on the settings page only, not in the sending path, so a club left unmarked by mistake cannot have its mail stopped. Read on dev: its mail is on, so its migration will mark it set up. tools/check.sh quick all clear; the full check passed except Firefox (not installed locally; CI covers it) before the last two edits, a help string and the addendum. The panel checked by eye at 1280 and 390 px. One local run stalled in the agreement-PDF rendering tests while the machine was heavily loaded; they pass on their own and in the next run.
- **Human Review Status**: Pending review
- **Git Hash**: 5dd9155

## [2026-12-08 14:27 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: #38 part 3: `club_import` creates a club once, in an empty database; the club overlay is retired; what a release adds reaches an existing club through `migrate`; a capability granted to the shipped levels is granted by a data migration (SK's choice).
- **Sections/Files Affected**: apps/ops/management/commands/club_import.py (rewritten: create once, no --reset or --resign-by); apps/ops/apps.py (after every migrate: ensure_permissions, seed_templates); apps/ops/config.py (no overlay; a key with no row takes the shipped default; load_yaml lays a named directory over the defaults); config/settings/base.py, config/env.example (CLUB_OVERLAY_DIR and the overlay's templates and static removed); apps/ops/capabilities.py (the rule for adding a capability); comments and docstrings in apps/comms/models.py, apps/credentials/models.py, apps/credentials/views_agreements.py, apps/ops/admin.py, apps/ops/branding.py, tools/check_club_neutral.sh; templates/ops/settings.html, templates/ops/templates.html, templates/credentials/manage.html (no word of re-imports); config/README.md, config/club.example.yaml (how a club is created and made its own); docs/TECHNICAL_REQUIREMENTS.md (addendum A36); docs/REQUIREMENTS.md (amendment lines on A52 and A54); tests: apps/ops/tests/test_health_and_import.py (create once; a release reaches an existing club after migrate; directory laid over defaults; re-import, reset and re-sign tests removed), apps/comms/tests/test_messages.py, apps/credentials/tests/test_agreements_page.py, apps/ops/tests/test_settings_and_privacy.py.
- **Nature of Contribution**: Code generation, documentation. 849 application tests pass; tools/check.sh passes except Firefox, not installed locally (CI covers it). Not pushed: an installation's branding that pointed into the overlay shows no image until uploaded on Settings, so the push waits until dev's six images are uploaded (SK).
- **Human Review Status**: Pending review
- **Git Hash**: cf439da

## [2026-12-08 14:55 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Fixes from a review of #38 part 3: the club import runs as one transaction, so a failed one leaves no half-made club; the rule for adding a capability says the migration creates the permission row itself; the import no longer repeats what `migrate` does.
- **Sections/Files Affected**: apps/ops/management/commands/club_import.py (transaction.atomic; no ensure_permissions or seed_templates calls, no message-template line); apps/ops/capabilities.py (the note on adding a capability; ensure_permissions docstring); apps/ops/tests/test_health_and_import.py (a failed import leaves no club behind, shown to fail without the transaction).
- **Nature of Contribution**: Code generation. tools/check.sh quick passes.
- **Human Review Status**: Pending review
- **Git Hash**: ba84fce

## [2026-12-08 15:10 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: A club created from its own directory brings its images: `club_import` copies the files the directory's `branding` names to where Settings keeps uploads, so a development reset can rebuild a club whole (SK: "rebuild W3USR on reset").
- **Sections/Files Affected**: apps/ops/management/commands/club_import.py (`_bring_images`; docstring); apps/ops/tests/test_health_and_import.py (a club's own images come with its directory); config/README.md; docs/TECHNICAL_REQUIREMENTS.md (A36, one sentence).
- **Nature of Contribution**: Code generation, documentation. Rehearsed locally with production settings: a new database created from a club directory gets its settings, four agreements and six images, served with status 200 on sign-in and in the app manifest; a second run changes nothing.
- **Human Review Status**: Pending review
- **Git Hash**: a7d2d60

## [2026-12-08 16:01 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: #38 part 4, first piece: member categories move from a JSON box on Settings to a page of their own: add, rename (the key made once and kept), remove only when unused, with where each is used.
- **Sections/Files Affected**: apps/ops/views_lists.py (new: the list pages, one entry per list); templates/ops/list.html, templates/ops/list_item.html (new); apps/ops/urls.py; apps/ops/views_settings.py and templates/ops/settings.html (a list with its own page shows its names and an Edit link); templates/credentials/manage_edit.html (its buttons at the right, as INTERFACE.md says; the class that lays them out was missing); docs/REQUIREMENTS.md (addendum A56); apps/ops/tests/test_lists.py, tools/a11y/test_club_lists.py (new); tools/a11y/test_axe.py (the pages in the sweep).
- **Nature of Contribution**: Code generation, documentation. tools/check.sh passes except Firefox, not installed locally (CI covers it); pages looked at in screenshots at 1280 and 390 px.
- **Human Review Status**: Pending review
- **Git Hash**: d9c409b

## [2026-12-08 16:12 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: #38 part 4, second piece: club positions on a page of their own, on the categories' terms, except that the last position can be removed (a club may have none).
- **Sections/Files Affected**: apps/ops/views_lists.py (positions entry; at_least_one per list); apps/ops/views_settings.py (help text); templates/ops/list.html, templates/ops/list_item.html (wording that reads for any list); docs/REQUIREMENTS.md (A56 amended); apps/ops/tests/test_lists.py; tools/a11y/test_axe.py (positions pages in the sweep).
- **Nature of Contribution**: Code generation, documentation. tools/check.sh quick clear; the sysadmin sweep and the list browser test pass in Chromium and WebKit; pages looked at in screenshots at 1280 and 390 px.
- **Human Review Status**: Pending review
- **Git Hash**: 07fa768

## [2026-12-08 16:25 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: #38 part 4, third piece: slot roles on a page of their own, with their two ticks (Operates the station, Needs an amateur license); in use while an event names the role.
- **Sections/Files Affected**: apps/ops/views_lists.py (roles entry; tick boxes an item carries, shown on the list); apps/ops/views_settings.py (help text); templates/ops/list.html, templates/ops/list_item.html; docs/REQUIREMENTS.md (A56 amended); apps/ops/tests/test_lists.py; apps/ops/tests/test_settings_and_privacy.py (the JSON example is the license ladder, slot roles having moved); tools/a11y/test_axe.py.
- **Nature of Contribution**: Code generation, documentation. tools/check.sh quick clear; sysadmin sweep and list browser test pass in Chromium and WebKit; pages looked at in screenshots at 1280 and 390 px.
- **Human Review Status**: Pending review
- **Git Hash**: 2e2cb63

## [2026-12-08 16:34 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: #38 part 4, fourth piece: the other kinds of slot on a page of their own, each with what a slot of that kind needs, ticked from the credentials; `operating` never made for a new kind.
- **Sections/Files Affected**: apps/ops/views_lists.py (kinds entry; a chosen list an item carries; reserved keys); docs/REQUIREMENTS.md (A56 amended); apps/ops/tests/test_lists.py; tools/a11y/test_axe.py.
- **Nature of Contribution**: Code generation, documentation. tools/check.sh quick clear; sysadmin sweep and list browser test pass in Chromium and WebKit; pages looked at in screenshots at 1280 and 390 px.
- **Human Review Status**: Pending review
- **Git Hash**: a61f407

## [2026-12-08 16:57 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: #38 part 4, fifth piece: credentials on a page of their own (how one is held chosen once, approval length for agreement-given ones, in use while an agreement, signature or rule holds it, the three the code relies on kept); the club's default rule for an operating slot (FR-61) read under its stored key, which it never was.
- **Sections/Files Affected**: apps/ops/views_lists.py (credentials entry; one-of choices, set-once choice, kept keys, words, after-save sync); templates/ops/list_item.html; apps/ops/views_settings.py and apps/credentials/services.py (the Settings-only credential validation removed); apps/events/services/viability.py (club_rule reads viability_rule_default.require_all_of); templates/help/approving.html; docs/REQUIREMENTS.md (A56 amended); apps/ops/tests/test_lists.py, apps/credentials/tests/test_agreements_page.py, apps/events/tests/test_defaults_shown.py, apps/events/tests/test_roster.py; tools/a11y/test_axe.py.
- **Nature of Contribution**: Code generation, bug fix, documentation. tools/check.sh quick clear (863 application tests); sysadmin sweep and list browser test pass in Chromium and WebKit; pages looked at in screenshots at 1280 and 390 px.
- **Human Review Status**: Pending review
- **Git Hash**: b68bb96

## [2026-12-08 17:39 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: #38 part 4, last piece: the plain lists on Settings without JSON (license classes and trusted domains one to a line, checked; what an operating slot needs and the two-step levels as tick boxes), then two review fixes made test-first (an untouched set of ticks is not rewritten for its order; a removed credential is not offered), the second carried to a location's rule.
- **Sections/Files Affected**: apps/ops/views_settings.py (line and tick kinds, the JSON branch removed); templates/ops/settings.html; apps/credentials/services.py (credential_choices, the club's list); apps/ops/views_lists.py and apps/events/forms.py (use it); docs/REQUIREMENTS.md (A56 amended); apps/ops/tests/test_lists.py, apps/ops/tests/test_settings_and_privacy.py, apps/events/tests/test_defaults_shown.py, apps/events/tests/test_location_details.py.
- **Nature of Contribution**: Code generation, review and fixes (failing test first for each fix), documentation. tools/check.sh quick clear (869 application tests); sysadmin and officer sweeps and the list browser test pass in Chromium and WebKit; the Settings section looked at in screenshots at 1280 and 390 px.
- **Human Review Status**: Pending review
- **Git Hash**: 36a78cc

## [2026-12-08 17:52 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: A credential the club removed no longer offered by an event's sign-up rules, a slot's own rule, or a new agreement; each made test-first through its page.
- **Sections/Files Affected**: apps/credentials/services.py (club_credential_types); apps/events/views_rules.py; apps/events/views_slots.py; apps/credentials/views_agreements.py (the choice set per form, so a change to the list is seen); apps/events/tests/test_defaults_shown.py; apps/credentials/tests/test_agreements_page.py.
- **Nature of Contribution**: Bug fixes, failing test first for each. tools/check.sh quick clear (872 application tests); sysadmin and officer sweeps pass in Chromium and WebKit.
- **Human Review Status**: Pending review
- **Git Hash**: 7e5a71a

## [2026-12-08 18:19 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Stale comments and requirements reconciled after #38 (a club set up in the app): one docstring still named the settings page as where credentials are saved; A54 described a settings-page list and refusal that are gone; A56 had no line for removed credentials being offered nowhere.
- **Sections/Files Affected**: apps/credentials/services.py (sync_credential_types docstring); docs/REQUIREMENTS.md (A54 and A56 amended, by dated lines).
- **Nature of Contribution**: Edit (comment and documentation; no behaviour changed). tools/check.sh quick clear.
- **Human Review Status**: Pending review
- **Git Hash**: 1ddab39, 921361d (the docstring)

## [2026-12-09 11:31 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: The agreement watermark's seal found an uploaded logo only by a path relative to the directory the server starts in; it now looks under MEDIA_ROOT, so it holds wherever the application runs (a container, another working directory).
- **Sections/Files Affected**: apps/credentials/services.py (_seal_data_uri); apps/credentials/tests/test_phase4.py (one test: an uploaded logo is found with the working directory elsewhere).
- **Nature of Contribution**: Code generation, test-first (the test failed before the fix). tools/check.sh quick clear; the agreement tests pass, the PDF ones with WeasyPrint's libraries on the path.
- **Human Review Status**: Pending review
- **Git Hash**: e244964, 3477462 (follow-up)
- **Follow-up (2026-12-09 11:38 EST, from a review)**: a shipped path is read with normalise_static_path, as the pages read it, so an "assets/" default is found too; tests and tools/check.sh quick clear.

## [2026-12-09 12:24 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Four wording defects found by walking the acceptance scenarios for the club's lists and agreement text: the credentials list lowercased month names in an expiry; an agreement published with no text said "This field is required." instead of "The agreement needs its text."; a member's re-sign date was written in Django's default format instead of the application's; a sentence ending on a short name with an initial ("A B.") got a second full stop.
- **Sections/Files Affected**: apps/ops/views_lists.py (_credential_words); apps/credentials/views_agreements.py (AgreementForm.html's required message); templates/credentials/agreements.html (re-sign date through plain_day); apps/ops/templatetags/labels.py (new full_stop filter), used in templates/credentials/manage_edit.html (the draft notice), templates/base.html (the viewing-as banner) and apps/accounts/impersonate.py (its message); tests in apps/ops/tests/test_lists.py and apps/credentials/tests/test_agreements_page.py.
- **Nature of Contribution**: Code generation, test-first (four tests failed before the fixes). tools/check.sh: all clear but three accessibility tests in Firefox, which is not installed on this machine; the same tests pass in Chromium and WebKit, and CI runs Firefox.
- **Human Review Status**: Pending review
- **Git Hash**: 1fecd2f

## [2026-12-09 12:40 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Cut database queries per page, for a networked database: the club's settings are read once a request, all in one query, and a member without a license no longer costs a query on each license check.
- **Sections/Files Affected**: apps/ops/config.py (read_once's first read takes every stored setting in one query; set_setting writes into the request's reads, so a page that saves and then renders shows the saved value, which the per-call cache got wrong before); apps/ops/middleware.py (settings_once) and config/settings/base.py (every request is one read_once call, before the viewer-zone middleware); apps/credentials/services.py (has_valid_license takes a fetched empty license as the answer); tests in apps/ops/tests/test_settings_once.py (new) and apps/credentials/tests/test_uls.py.
- **Nature of Contribution**: Code generation, test-first (three tests failed before: four settings queries in one call, a stale value after a save, 32 settings queries on the members list; and one query for a member without a license). A guard test that a license created after the member was read still counts passed before and after. Measured on the demo club, queries per page: home 50 to 23, members 52 to 13, events 40 to 18, an event 59 to 37, its participation 116 to 38, a member's schedule 35 to 13. tools/check.sh quick clear.
- **Human Review Status**: Pending review
- **Git Hash**: 7dd50b8

## [2026-12-09 12:59 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Two follow-ups from a code review of the settings-once change: the settings page asked once per setting whether it was edited there, and the event page's own read_once is redundant now that every request is one.
- **Sections/Files Affected**: apps/ops/views_settings.py (the interface-edited keys read once); apps/events/views.py (event_detail's read_once and its import removed); apps/ops/tests/test_settings_once.py (one test).
- **Nature of Contribution**: Code generation, test-first (the settings page made 51 settings queries; now at most 4). tools/check.sh: all clear but three accessibility tests in Firefox, not installed on this machine; Chromium and WebKit pass, and CI runs Firefox. The review's other findings were judged and left, with reasons given to SK: a license created on another instance of the member is not reachable from any caller today; no setting is saved inside a transaction; loading every setting row is the intended trade.
- **Human Review Status**: Pending review
- **Git Hash**: 6af5137

## [2026-12-09 13:23 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Finish the query-count work, test-first: four events pages that asked the database again for every row now read a fixed number of queries however much they show.
- **Sections/Files Affected**: apps/events/views.py (a member's schedule loads each sign-up's member with it; the events list reads the viewer's captaincies once and works out coverage for all its live events together); apps/events/services/roster.py (coverages(), coverage() for several events from one read of their slots; coverage() now asks it for one); apps/events/services/participation.py (slots load their position and location, everyone's credentials in one query, first-time participants in one query); tests in apps/events/tests/test_query_counts.py (new, four pages each read at two sizes), apps/events/tests/test_participation.py (a member who checked in to an earlier event is no first-timer; passes on the old code and the new) and apps/events/tests/test_manage.py (its coverage spy follows the list to coverages()).
- **Nature of Contribution**: Code generation, test-first, one page at a time; each page test failed first (schedule 16 vs 31 queries at 5 and 20 sign-ups, member's events list 16 vs 31, participation 45 vs 120, officer's events list 26 vs 71). On the demo club, participation went from 38 to 21 queries and a member's schedule from 13 to 11. tools/check.sh: all clear but three accessibility tests in Firefox, not installed on this machine; CI runs Firefox.
- **Human Review Status**: Pending review
- **Git Hash**: 3cfba36

## [2026-12-09 13:59 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Message templates, which a sysadmin edits in the interface, could print anything reachable from a record in their context: a member's password hash, every address on file, the superuser flag. They now read only the fields a message shows.
- **Sections/Files Affected**: apps/comms/services.py (SHOWN, the fields a template may read of a member, an event and a slot; render_message turns every record in its context, nested in lists, dicts and querysets too, into those fields; printed whole, a record still reads as it did); apps/comms/tests/test_messages.py (two tests).
- **Nature of Contribution**: Code generation, test-first. The first test failed by printing a password hash, an email address, the member's addresses and the superuser flag from an edited template; the second by printing a dict where a template printed a member whole. The members, events and slots that reach templates were found by recording render_message's context across the test suite; the shipped templates read only fields now in SHOWN. tools/check.sh quick clear.
- **Human Review Status**: Pending review
- **Git Hash**: b0e3c3e

## [2026-12-09 14:08 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: A page that failed with a server error alerted nobody. Server errors are now counted, /healthz reports them, and the five-minute self-check fails while one is recent, so the healthchecks.io check already watching it alerts.
- **Sections/Files Affected**: apps/ops/models.py and migration 0015 (ServerError: when, route, status); apps/ops/middleware.py (the request log middleware counts a 5xx, and only logs a warning if the database will not take it); apps/ops/views.py (/healthz's server_errors_24h); apps/ops/management/commands/selfcheck.py (fails while a server error is under ten minutes old); apps/ops/retention.py (counts kept thirty days); apps/ops/tests/test_server_errors.py (new, three tests through a deliberately failing page added beside the application's own URLs); docs/TECHNICAL_REQUIREMENTS.md (addendum A37, the body unchanged).
- **Nature of Contribution**: Code generation, test-first, one slice at a time; each test failed first (no count in /healthz; selfcheck passed after a server error; retention reported no count). SK chose the design (a table; any error, not a threshold). tools/check.sh: all clear but three accessibility tests in Firefox, not installed on this machine; CI runs Firefox.
- **Human Review Status**: Pending review
- **Git Hash**: a159063

## [2026-12-09 14:25 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Two small fixes before a production batch: the Settings form asks the browser not to restore values, and the calendar feed folds long lines as the calendar standard requires.
- **Sections/Files Affected**: templates/ops/settings.html (autocomplete="off" on the settings form: Firefox put a value back into a field after a reload, and saving stored it); apps/events/views_member.py (_ics_fold: every feed line at most 75 octets, continued on lines that begin with a space, never splitting a character, RFC 5545 section 3.1); tests in apps/ops/tests/test_settings_and_privacy.py and apps/events/tests/test_roster.py.
- **Nature of Contribution**: Code generation, test-first; both tests failed first (the form had no autocomplete; a long title with accented letters made a 200-octet SUMMARY line). tools/check.sh: all clear but three accessibility tests in Firefox, not installed on this machine; CI runs Firefox.
- **Human Review Status**: Pending review
- **Git Hash**: 87f78b4

## [2026-12-09 14:40 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Two gaps a code review found beside the previous commit: a carriage return in a name could break a calendar feed line, and the browser could restore a stale box or choice in forms other than Settings.
- **Sections/Files Affected**: apps/events/views_member.py (_ics_escape turns a Windows or lone carriage return into a line break before escaping); templates: 26 forms that post a checkbox, radio or select now carry autocomplete="off" (acting view, member edit, announcements, agreements, approvals, the slot's forms, responsible adults, bulk seats, event detail, my schedule, publish, rules, permission levels), among them the "I understand this cannot be undone" boxes on deleting and cancelling an event; tests in apps/events/tests/test_roster.py and apps/ops/tests/test_forms_keep_no_stale_state.py (new, a guard over every template, so a new form of the kind must carry it too).
- **Nature of Contribution**: Code generation, test-first; both tests failed first (a raw CR in the feed; the guard listed the 26 forms). The attribute was added by a script to exactly the forms the guard listed, right after method="post". tools/check.sh: all clear but three accessibility tests in Firefox, not installed on this machine; CI runs Firefox.
- **Human Review Status**: Pending review
- **Git Hash**: 53fb561

## [2026-12-09 15:09 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: A review found the previous commit's form guard blind: it read checkboxes and selects from template markup, but many forms draw their fields through Django or <c-field>, so about twenty forms kept the stale-restore bug. Every form that posts now refuses restored values, and the fields where people type their own details say what they are, so autofill keeps working there.
- **Sections/Files Affected**: 46 templates (autocomplete="off" on all 111 forms that post, added by a script right after method="post"); apps/accounts/forms.py (OWN_DETAILS, name_own_details, the OwnDetails mixin); apps/accounts/views_entry.py and apps/accounts/views.py (joining, accepting an invitation and a guardian accepting one name the typist's own fields; a guardian's own only, never the minor's name or first password); apps/accounts/account.py (the account form names them only on the member's own account); tests: apps/accounts/tests/test_autofill.py (new), apps/ops/tests/test_forms_keep_no_stale_state.py (now every form that posts), apps/events/tests/test_manage_dialogs.py (the form tag it compares), apps/ops/tests/test_settings_and_privacy.py (the Settings-only test removed, as the guard covers it).
- **Nature of Contribution**: Code generation, test-first; the four autofill tests and the widened guard (111 forms) failed first. SK chose naming the fields over exempting the forms; the field names follow WCAG 1.3.5's input purposes. The review's own claim that the app's sign-up fields already named their purpose was wrong and was corrected before the change. All 900 application tests pass; tools/check.sh: all clear but three accessibility tests in Firefox, not installed on this machine; CI runs Firefox.
- **Human Review Status**: Pending review
- **Git Hash**: 542309a

## [2026-12-09 15:24 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Reconcile the documents with the work of 7 December afternoon to 9 December: the decisions taken today recorded where they belong.
- **Sections/Files Affected**: docs/REQUIREMENTS.md (functional addendum A57, FR-78: a message template reads only the fields a message shows; the addendum's dated footer; the requirements above unchanged); docs/INTERFACE.md (Forms: a form shows what is saved, not what the browser remembers; a person's own details say what they are, WCAG 1.3.5).
- **Nature of Contribution**: Draft, from the code at 6ecb7f9 and SK's decisions of 2026-12-09. Technical addendum A37 was written with its change earlier today.
- **Human Review Status**: Pending review
- **Git Hash**: efe2ad1

## [2026-12-09 15:48 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Record SK's decision to keep the event header's Announce as its icon alone on a phone.
- **Sections/Files Affected**: docs/INTERFACE.md (Icons: the phone-only exception for Announce, with the word kept for a screen reader).
- **Nature of Contribution**: Edit, from SK's decision of 2026-12-09 and the rule already in `static/css/components.css` (40rem).
- **Human Review Status**: Pending review
- **Git Hash**: b3c96ed

## [2026-12-09 16:02 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: A way to cause one deliberate, counted server error, so an operator can prove the server-error alert end to end without breaking a page (technical addendum A37).
- **Sections/Files Affected**: apps/ops/management/commands/server_error_drill.py (new); apps/ops/tests/test_server_errors.py (one test: the drill is counted in /healthz and fails the self-check).
- **Nature of Contribution**: Code generation, test first (the test failed before the command existed). SK chose a command that works on any server over a page shown on the development server only.
- **Human Review Status**: Pending review
- **Git Hash**: 5cdfbbb

## [2026-12-09 17:43 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Three audit findings: the reminder's confirm link no longer confirms just by being opened (addendum A59); September calendar addresses stop working (A58); seat and join-link caps lock their row so they hold on Postgres. Plus a Settings bug: a refused save re-ticked only the last tick box.
- **Sections/Files Affected**: apps/events/views.py (confirm_by_token, confirm_all_by_token: GET shows a Confirm page, POST confirms); templates/events/token_confirmed.html, token_confirmed_all.html (the asking page); apps/events/views_member.py (ical_feed: the signed-address fallback and FEED_SALT removed); apps/events/services/waitlist.py (take_seat locks the slot row); apps/accounts/entry.py (join_through_link locks the link row); apps/ops/views_settings.py (a refused save keeps every ticked box); docs/REQUIREMENTS.md (functional addendum A58, A59); apps/events/tests/test_notify.py, test_roster.py, apps/ops/tests/test_settings_and_privacy.py.
- **Nature of Contribution**: Code generation, test first: each test failed before its fix. The row locks have no test, since SQLite ignores `select_for_update`; Postgres was not available to check them against. Addendum entries drafted at SK's direction.
- **Human Review Status**: Pending review
- **Git Hash**: 8568c70

## [2026-12-10 11:14 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Three bugs. Confirming access to add a passkey left a fresh confirmation that a Sysadmin raise or the computer password page then used without asking; a confirmation now counts only when given after the guarded act asked for it (`apps/accounts/reauth.py`). Saving an event's or a slot's sign-up rules kept credential names that are not on the club's list. Decline dropped under Approve on the approvals page at 1280 px with macOS fonts.
- **Sections/Files Affected**: apps/accounts/reauth.py, apps/accounts/views_acting.py, apps/credentials/views.py, apps/events/views_rules.py, static/css/pages.css; tests in apps/accounts/tests/test_acting_view.py, apps/credentials/tests/test_phase4.py, apps/events/tests/test_defaults_shown.py
- **Nature of Contribution**: Code generation, test first: the two behaviour tests failed before their fixes; two test helpers now ask before confirming, as the rule requires. The CSS change was checked in a browser by an acceptance scenario, at desktop and phone widths. `tools/check.sh` passes except the three Firefox accessibility tests, which need Firefox (run in CI).
- **Human Review Status**: Pending review
- **Git Hash**: a4fc3ee

## [2026-12-10 11:31 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Findings of a code review of `a4fc3ee`. The ask was one session key that nothing cleared, so after one confirmed raise a confirmation given for something else raised the level again unasked; each guarded act (raising the level, the computer password) now keeps its own ask, and spending a confirmation clears that act's ask. The acting view's docstring said a recent confirmation is not asked for twice and is rewritten. Saving a slot's override unchanged stored an override when the event's rule still held a credential since taken off the club's list.
- **Sections/Files Affected**: apps/accounts/reauth.py, apps/accounts/views_acting.py, apps/credentials/views.py, apps/events/views_rules.py; tests in apps/accounts/tests/test_acting_view.py, apps/credentials/tests/test_phase4.py, apps/events/tests/test_defaults_shown.py
- **Nature of Contribution**: Code generation, test first: three new tests, each failing before its fix (the one across the two acts also run against the committed code, where it fails). `tools/check.sh` passes except the three Firefox accessibility tests, which need Firefox (run in CI).
- **Human Review Status**: Pending review
- **Git Hash**: f3a1df7

## [2026-12-10 11:54 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: A second review of today's confirmation change found that an ask left unanswered never expired: asked to confirm a raise (or the computer password) and backed out, a confirmation given much later for something else completed it. An ask now stands for five minutes, the window a pending raise already waits. Also, the slot override builds the club's credential list once rather than once per credential.
- **Sections/Files Affected**: apps/accounts/reauth.py, apps/events/views_rules.py; test in apps/accounts/tests/test_acting_view.py
- **Nature of Contribution**: Code generation, test first: the new test failed before the fix (the level rose without asking). `tools/check.sh` passes except the three Firefox accessibility tests, which need Firefox (run in CI).
- **Human Review Status**: Pending review
- **Git Hash**: f126b6b

## [2026-12-10 12:30 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Two findings of a read-only quality audit of this repository. A waitlist allowed only one open offer per slot and role, so when two seats freed at once the second person waiting got nothing and a direct sign-up could take the second seat ahead of them; an offer is now made under the slot's row lock, as taking a seat is, and the seat count (which already counts open offers) decides. CSV exports wrote member-typed text raw, so a cell starting with =, +, - or @ ran as a formula when opened in a spreadsheet; every export now writes through one writer that puts an apostrophe before such text.
- **Sections/Files Affected**: apps/events/services/waitlist.py, apps/ops/tables.py (csv_writer), apps/events/views_member.py, apps/accounts/views_members.py, apps/credentials/views_reports.py, apps/credentials/views.py; tests in apps/events/tests/test_bug_batch.py, apps/events/tests/test_phase2.py
- **Nature of Contribution**: Code generation, test first: both new tests failed before their fixes. All 910 application tests pass; `tools/check.sh quick` is clear.
- **Human Review Status**: Pending review
- **Git Hash**: 33dc942

## [2026-12-10 12:58 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Four further findings of the read-only quality audit. Rotating the computer password queues each holder's message for outbox:send instead of sending them inside the request (technical A33). The roster CSV, the warnings job and the weekly digest read everyone's credentials in one query (held_for), as the roster page does. Every job runs inside read_once, so a setting is read once per run rather than once per member, and the shipped defaults file is parsed once per process (a copy handed out each time). A browser notification's tag comes from zlib.crc32 rather than hash(), which differs per process, so a repeated title replaces the earlier notification.
- **Sections/Files Affected**: apps/credentials/services.py, apps/events/views_member.py, apps/events/services/notify.py, apps/ops/jobs.py, apps/ops/config.py, apps/comms/push.py; tests in apps/credentials/tests/test_phase4.py, apps/events/tests/test_phase2.py, apps/events/tests/test_notify.py, apps/comms/tests/test_push.py
- **Nature of Contribution**: Code generation, test first: each new test failed before its fix (query counts compared for 2 and 6 people; the tag against a value computed separately). No test for the defaults-file cache, as agreed. All 915 application tests pass; `tools/check.sh` passes except Firefox accessibility tests, which need Firefox (run in CI).
- **Human Review Status**: Pending review
- **Git Hash**: bf462b3

## [2026-12-10 15:45 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Requirements brought into step with the day's work: functional addendum A60 (a confirmation counts only for the act that asked for it, within five minutes of the ask), technical A38 (how reauth.py keeps each act's ask) and A39 (every CSV export escapes a cell that would run as a formula). A58 and A59 already matched the code and were left alone. Decisions are SK's, 2026-12-10.
- **Sections/Files Affected**: docs/REQUIREMENTS.md (addendum A60, trailer dates); docs/TECHNICAL_REQUIREMENTS.md (addendum A38, A39, trailer dates)
- **Nature of Contribution**: Draft (addendum entries), written by a delegated Claude session running the reconciliation, checked against the code at 438a8cf; read before committing. Body text unchanged.
- **Human Review Status**: Pending review
- **Git Hash**: 3602a28

## [2026-12-10 16:06 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: A defect the day's reconciliation found: places opened together (seats raised, a merge) offered only the first to the waitlist, leaving the rest open to a direct sign-up ahead of those waiting (FR-57). The shared hook now offers until no place is open or nobody waits.
- **Sections/Files Affected**: apps/events/services/waitlist.py (on_place_opened); apps/events/tests/test_bug_batch.py
- **Nature of Contribution**: Code generation, test first: the new test failed before the fix (B left pending). All events tests pass; tools/check.sh quick clear.
- **Human Review Status**: Pending review
- **Git Hash**: eeadf90

## [2026-12-11 10:57 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: mypy widened from the service layer to the whole application (technical addendum A40, SK 2026-12-11): `strict_optional = false` dropped, and the 71 findings that remained fixed. Two were defects: approving an agreement with no template failed writing the approval message (the credential's name now stands in), and the weekly digest failed on an event with a start and no end (listed without its time). The mentor list skips an event with no start, which failed the same way.
- **Sections/Files Affected**: pyproject.toml, requirements-dev.txt, tools/check.sh, .github/workflows/ci.yml, CLAUDE.md, docs/TECHNICAL_REQUIREMENTS.md (addendum A40, trailer dates); 28 files under apps/ and config/ (annotations, casts, None guards, page-only attributes kept with type: ignore); tests: apps/credentials/tests/test_notices.py and apps/events/tests/test_notify.py (one new test each), test_directory.py, test_badges.py, test_components.py
- **Nature of Contribution**: Code generation and edit; draft (addendum A40). The two defect tests were written after their fixes, not test first. mypy clean on 328 files; tools/check.sh passes except three Firefox accessibility tests, which need Firefox (run in CI).
- **Human Review Status**: Pending review
- **Git Hash**: eca17bc

## [2026-12-11 12:12 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: A leaderboard of hours and QSOs (functional addendum A61, decided by SK 2026-12-11). Hours are credited as course hours are; QSOs come from each event's ADIF log, uploaded by its captains, credited by the OPERATOR field, with call, band and mode dupes counted once. The period is the academic year from 1 August on the club's clock. Members see it; Provisional accounts and visitors do not; a member can leave it from their profile; archived and deleted members are left off.
- **Sections/Files Affected**: apps/events/services/leaderboard.py and qso_log.py (new); apps/events/models.py (LogImport, OperatorCount) and migration 0016; apps/accounts/models.py (on_leaderboard) and migration 0029; apps/events/views_member.py, urls.py, templatetags/workspace.py; templates/events/leaderboard.html and log.html (new), _event_header.html (Log tab), base.html (nav link), accounts/member_edit.html (the switch), help/index.html, slots.html, publishing.html; docs/REQUIREMENTS.md (addendum A61, trailer dates); tools/a11y/test_axe.py (two pages in the sweep); apps/events/tests/test_leaderboard.py (new, 10 tests)
- **Nature of Contribution**: Code generation; draft (addendum A61, help text). Tests written first. tools/check.sh passes except three Firefox accessibility tests, which need Firefox (run in CI). Both pages looked at in Chromium at 1280 and 390 px. Not checked: an export from N1MM Logger+ itself; the parser is tested on made-up logs only.
- **Human Review Status**: Pending review
- **Git Hash**: bd5195f

## [2026-12-11 12:30 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Seven defects a code review found in the leaderboard (functional addendum A61), fixed test first by two parallel Claude subagents at SK's request, then reviewed by the main session: the board's year list failed when the first event is in a later academic year; the board listed people who are not members; a deleted account's callsign stayed tied to it in imported logs (FR-118); and on the log page, a "no operator" row credited to a member with no callsign could not be changed, a callsign set aside stayed set aside once a member took it, saving dropped a credit to someone since archived, and a form opened before a re-upload cleared the new choices.
- **Sections/Files Affected**: apps/events/views_member.py (leaderboard years; the assign POST; _to_credit); apps/events/services/leaderboard.py (members only, through people_who_may); apps/events/services/qso_log.py (a member's own callsign clears "set aside"); apps/accounts/services.py (_erase deletes the account's log rows); templates/events/log.html (a credited member no longer offered stays shown); apps/events/tests/test_leaderboard_board.py and test_leaderboard_log.py (new, 7 tests)
- **Nature of Contribution**: Code generation (bug fixes) and review. Each new test was seen failing before its fix, except the POST half of the archived-credit fix, found by reading. tools/check.sh passes except three Firefox accessibility tests, which need Firefox (run in CI).
- **Human Review Status**: Pending review
- **Git Hash**: 10834bb

## [2026-12-11 12:51 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Findings of a second review (/ponytail-review, run by a subagent at SK's request) of the leaderboard (functional addendum A61). Fixed test first by a subagent: a callsign held by two accounts is left for the captain, and stays changeable once credited; an OPERATOR longer than 20 characters is cut to what the column holds (Postgres refuses longer); crediting a log's QSOs is written to the audit log. Then by the main session: a log is refused until its event has a start, since the board finds a log by it; LogImport's unused file hash dropped; the log page's unmatched rows computed once.
- **Sections/Files Affected**: apps/events/services/qso_log.py; apps/events/views_member.py (event_log, _to_credit); apps/events/models.py (LogImport.sha256 removed) and migration 0017; apps/events/tests/test_leaderboard_review.py (new, 5 tests) and test_leaderboard.py (1 test)
- **Nature of Contribution**: Code generation (bug fixes) and review. Each new test was seen failing before its fix. The length bug is shown with full_clean(), not on Postgres. tools/check.sh passes except three Firefox accessibility tests, which need Firefox (run in CI).
- **Human Review Status**: Pending review
- **Git Hash**: c15cb25

## [2026-12-11 12:57 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Reconciliation after the leaderboard and its two reviews (/reconcile, SK's request): addendum A61 amended with what the reviews changed; the upload message's singular ("1 dupe", "1 QSO"), found while checking the test plan against the code.
- **Sections/Files Affected**: docs/REQUIREMENTS.md (A61's amendment); apps/events/views_member.py (the upload message); apps/events/tests/test_leaderboard.py (asserts it)
- **Nature of Contribution**: Edit; draft (the amendment). The message fix's assertion was written with the fix, not before it.
- **Human Review Status**: Pending review
- **Git Hash**: 87b17af

## [2026-12-11 14:24 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: The Settings page's "remove" tick box sat misaligned with its word, which a later code review (/code-review, at SK's request) traced to tick boxes being hand-written on each page. At SK's request: a tick-box component, every page moved onto it, and the review's Settings findings fixed.
- **Sections/Files Affected**: templates/components/check.html (new <c-check>); 19 templates moved onto it (accounts, account/login, comms/announce, credentials/agreements and approvals, events detail, _slot_body, my_schedule, stages/publish and rules, ops/components, ops/settings, _member_pick); templates/ops/settings.html (remove box named for its image, preview alt text, the privacy notice drawn with <c-field>, Save at the right); apps/ops/views_settings.py (remove plus a new file refused, not the upload dropped); tools/check_interface.sh (a hand-written tick box refused); docs/INTERFACE.md (<c-check> row); apps/ops/tests/test_settings_and_privacy.py (the remove box's markup; remove plus upload refused)
- **Nature of Contribution**: Code generation and edit. The component and the Settings image row, privacy section and kit section were screenshotted in Chromium (WebKit for the first fix only); the roster's and Approvals' select-all boxes were not seen on screen, since the demo has neither. The guard was seen refusing a hand-written tick box. tools/check.sh passes except three Firefox accessibility tests, which need Firefox (run in CI). Not fixed: a ticked remove box comes back unticked after a validation error.
- **Human Review Status**: Pending review
- **Git Hash**: fc8262b

## [2026-12-14 12:29 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Pylance's errors in apps/factories.py (factory_boy is py.typed but re-exports without `__all__`), silenced for that file; then, at SK's request, a pyright check (basic mode) of apps/ and config/. Its 634 findings are Django typing gaps that mypy's Django plugin covers. The one real finding was `timezone.timedelta`, which isn't a public Django API; it's replaced with `datetime.timedelta`.
- **Sections/Files Affected**: apps/factories.py (pyright file directive); apps/ops/views.py (healthz, status), apps/comms/views.py (outbox), apps/accounts/tests/test_returning_members.py (_link): timezone.timedelta replaced
- **Nature of Contribution**: Analysis and edit. ruff and mypy pass; the 83 tests covering the changed files pass; tools/check.sh not run. The remaining pyright findings were left as they are.
- **Human Review Status**: Pending review
- **Git Hash**: 1aaf71f

## [2026-12-14 13:13 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: A repository audit found ten of the twelve model factories used only by the factories' own test. At SK's request they are removed, keeping the account and guardian-link factories that tests use, and the change is recorded as technical addendum A41.
- **Sections/Files Affected**: apps/factories.py (invitation, entry-link, event, location, position, slot, role-capacity, sign-up, waitlist and captain factories removed; docstring); apps/ops/tests/test_factories.py (their cases removed); docs/TECHNICAL_REQUIREMENTS.md (addendum A41, the addendum footer's dates)
- **Nature of Contribution**: Analysis (usage of each factory across the tests); edit; draft (A41). tools/check.sh quick passes; the accessibility sweep was not run (no page changed).
- **Human Review Status**: Pending review
- **Git Hash**: 1c5812e

## [2026-12-15 09:40 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: At SK's request, a map of how ARCOps uses the Django ORM, then a check of apps/events/views_manage.py for N+1 queries. Every Manage step and dialog reads a fixed number of queries; the slot generator and its preview read one query per position when filling empty hours. Fixed in the shared slot service, with a query-count test.
- **Sections/Files Affected**: apps/events/services/slots.py (plan_slots reads every position's slot times in one query; empty_hours takes them as an argument); apps/events/tests/test_query_counts.py (the generator page and its preview at 1 and 5 positions)
- **Nature of Contribution**: Analysis (ORM usage map; query counts of every page views_manage serves at two sizes, from a temporary test since removed); code generation (the fix and the test). The new test fails without the fix (17 against 21 queries); tools/check.sh quick passes; the accessibility sweep was not run (no page changed).
- **Human Review Status**: Pending review
- **Git Hash**: a76305d

## [2026-12-15 14:36 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: At SK's request, reword the event log's Operators line (A61), which ended in two full stops when the uploader's name ends in an initial ("by Test C.."). It now reads "Uploaded by <name> on <date>.", and counts one QSO in the singular.
- **Sections/Files Affected**: templates/events/log.html (the Operators panel's line); apps/events/tests/test_leaderboard.py (an assertion on the line, for a name ending in an initial)
- **Nature of Contribution**: Code generation (the template change and the assertion). The assertion fails before the change and passes after; tools/check.sh quick passes; the accessibility sweep was not run (only the line's words changed).
- **Human Review Status**: Pending review
- **Git Hash**: 576d40f

## [2026-12-15 16:30 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: At SK's request, a security scan (Claude Security plugin, medium effort) of the sign-in, two-step verification and session code and the settings and templates around it reported 13 findings (7 medium, 6 low). All 13 are fixed here; a /code-review of the fixes then found four more problems in them, also fixed.
- **Sections/Files Affected**: apps/accounts/addresses.py, entry.py, models.py, migrations/0030_user_joined_with.py (only the address a class link was joined with signs in unproved during its window; the migration records it and clears sign-in rows the rule no longer allows); views_entry.py, views.py, mfa.py (return and invitation links leave an enrolled second factor to the sign-in page; switching two-step on again keeps a required account's grace period; switching it off asks for Confirm Access); guardian.py (no acting for a ward whose access was removed); forms.py, config/settings/test.py (a timing floor on the password-reset page); views_addresses.py, views_members.py, reauth.py, apps/credentials/views.py (adding or removing one's own address asks for Confirm Access); adapter.py (the per-account sign-in lock keyed on the address alone; the lockout notice queued); signals.py (sign-ins that offered no "remember" end with the browser); services.py (deletion clears the joined address); config/urls.py (the sign-in library's own address pages lead to the profile); templates/account/email/password_reset_key_message.html (the club's short name escaped); tests for each in apps/accounts/tests/ and apps/credentials/tests/test_phase4.py
- **Nature of Contribution**: Analysis (the scan and its verified report); code generation (the fixes, the migration and its data step, the tests). tools/check.sh quick passes; the accessibility sweep was not run. The fixes were not reviewed by the scan's independent verifier panel. Open: an address typed into a class-link join can still keep its owner from confirming it for up to seven days, and a reset mail slower than the reset page's timing floor still shows.
- **Human Review Status**: Reviewed and verified
- **Git Hash**: 511a0f6

## [2026-12-15 23:02 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: At SK's request, a security scan (Claude Security plugin, medium effort) of the acting-for, guardian, impersonation, capability and permission-level code reported 5 findings (2 medium, 3 low). The plugin then drafted a fix for each, reviewed by a panel of agents; one passed and is applied here: a deactivated account ranked as holding no capabilities, so an officer outranked a deactivated advisor. The other four findings remain open.
- **Sections/Files Affected**: apps/ops/groups.py (capabilities_held reads an inactive, non-superuser account's rank from its groups and its own permissions); apps/accounts/tests/test_appointments.py (test_a_deactivated_account_keeps_its_rank)
- **Nature of Contribution**: Analysis (the scan and its verified report); code generation (the fix and its test). tools/check.sh passes, apart from three Firefox accessibility tests that could not start because Playwright's Firefox is not installed; the same tests pass in Chromium.
- **Human Review Status**: Pending review
- **Git Hash**: 0382fa4

## [2026-12-15 23:32 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: At SK's request, fixes for the four findings left open by the earlier security scan of the acting-for, guardian, impersonation and capability code (the plugin's own drafted fixes had not passed its review). At SK's direction, deleting an account is made a sysadmin's alone, as FR-118 already says, recorded as technical addendum A42; the binding of Confirm Access to the page it was given for is recorded as A43, which amends A38.
- **Sections/Files Affected**: apps/accounts/models.py (by_address matches a confirmed address on the same row); views_members.py (a guardian is linked only by an address they have confirmed, and only when one account holds it); guardian.py, adapter.py (no acting for a ward above Member, and no password-reset copy to their guardians); services.py, apps/ops/capabilities.py, apps/ops/views_groups.py, apps/ops/migrations/0016_deleting_accounts_is_sysadmin_only.py (deletion is a sysadmin's alone; the Permission levels page no longer offers it; the migration removes existing grants); reauth.py, signals.py, views_acting.py, views.py, views_addresses.py, apps/credentials/views.py (each Confirm Access counts only for the page it was given for); docs/TECHNICAL_REQUIREMENTS.md (A42, A43, the addendum footer); tests in apps/accounts/tests/ (test_phase7, test_acting_view, test_addresses, test_two_factor), apps/ops/tests/test_groups_page.py, apps/credentials/tests/test_phase4.py and apps/events/tests/test_bug_batch.py
- **Nature of Contribution**: Code generation (the fixes, the migration, the tests); draft (A42, A43). Each new test fails without its fix and passes with it. tools/check.sh passes, apart from three Firefox accessibility tests that could not start because Playwright's Firefox is not installed; the quick check passes after the addenda and the migration. The fixes were not reviewed by the scan's independent verifier panel. Open: a link that sends the person to Confirm Access for a page they did not ask for (accepted in A43), and a confirmation for one's own address change is bound to the member page rather than to the address.
- **Human Review Status**: Pending review
- **Git Hash**: 2ed6291

## [2026-12-16 00:18 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: At SK's request, the roster no longer folds a run of three or more open hours into one "N open hours · Show them" row; every slot shows in its own row again. Recorded as requirements addendum A62, which reverses that part of A13 and keeps its coverage strip. With the fold gone the roster test measured hours it used to hide, and the widest label ("11:00 AM–12:00 PM") ran past the time column, so the column is widened.
- **Sections/Files Affected**: apps/events/services/roster.py (the Fold class, the run finder and the open_fold parameter removed; the strip links each hour to its row); apps/events/views.py (no ?open= parameter); templates/events/detail.html (the folded row and the hidden rows removed); static/js/app.js (the fold's open and select handlers removed); static/css/roster.css (the fold's rules and its print rule removed; the time column 11rem to 12rem, named once as --time-col); static/css/app.css (a comment); apps/events/tests/test_roster.py (the fold tests removed; the strip and midnight tests read rows); tools/a11y/test_roster_rows.py (selectors no longer skip folded rows); docs/REQUIREMENTS.md (A62, the addendum footer)
- **Nature of Contribution**: Code generation (the removal, the column width, the test changes); draft (A62). tools/check.sh passes, apart from three Firefox accessibility tests that could not start because Playwright's Firefox is not installed; tools/a11y/test_roster_rows.py passes in Chromium and WebKit.
- **Human Review Status**: Pending review
- **Git Hash**: ea73c5a

## [2026-12-16 10:54 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5 (five subagents of the same model converted the templates; their work was reviewed and finished in the main session)
- **Session Purpose**: At SK's request, the templates' hand-written interface parts moved to the components (tools/interface_debt.txt, 367 parts in 71 files to 30 in 12), and findings 1–7 of a UI and CSS audit fixed: confirmation dialogs pinned to the foot of the screen; tables scrolling their actions out of view; the Approvals Decide column; field help and errors missing the ids their inputs point to; no focus ring on date and time boxes; small targets; no way to sort a table on a phone.
- **Sections/Files Affected**: 77 templates in templates/ (accounts, account, events, events/stages, credentials, comms, ops, base.html, 403, 404); templates/components/button.html, panel.html (a class option for a page's own layout class), field.html (help and error ids, the error class, the required mark); apps/ops/templatetags/components.py (button_class joins the page's class); static/css/flow.css (dialogs left out of a box's first and last child), base.css (focus ring on date and time boxes), components.css (row actions pinned while a table scrolls, above phone width), tables.css (the sort links shown on a phone; moved from pages.css), shell.css (icon buttons at least 44 px on a phone; the top bar keeps 44 px up to 60rem; the sidebar name links, moved from pages.css, 24 px), roster.css (coverage strip marks 24 px), forms.css, pages.css; apps/credentials/views_reports.py and templates/credentials/access_rosters.html (Personal email, Phone and Approver shown under Contact and Approved; the screen sorts by its own columns, the folded ones falling back to Last; the CSV unchanged); templates/credentials/approvals.html (a row that cannot be approved shows Careful and no Approve); templates/accounts/roster.html (wide, plain dates); docs/INTERFACE.md (the class option); tools/interface_debt.txt; tests: apps/ops/tests/test_components.py (new test), apps/credentials/tests/test_phase4.py, apps/events/tests (five tests no longer pin attribute order), tools/a11y/test_confirm_dialog.py (the dialog opens centered), tools/a11y/test_form_layout.py
- **Nature of Contribution**: Code generation (the conversions, the CSS and component fixes, the tests). A /code-review run found three faults in the change (header color, top-bar button size, folded-column sort), each fixed and measured. tools/check.sh quick passes; the accessibility sweep passes in Chromium and WebKit; Firefox not run (not installed). Visible changes: a red * on required fields drawn from a Django form, and no colon after their labels. Open: Access rosters still wider than its panel at 700–1024 px; the greyed "Send to 0" button (finding 8).
- **Human Review Status**: Pending review
- **Git Hash**: 7617c32

## [2026-12-16 11:11 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: At SK's request, after a look at ops-dev, where Access rosters still scrolled at 1280 px and hid its Status column: Status folded into the Expires cell, the Active or Expired tag under the date.
- **Sections/Files Affected**: templates/credentials/access_rosters.html (the Status cell under Expires; the empty row's colspan); apps/credentials/views_reports.py (status among the folded columns; the comment)
- **Nature of Contribution**: Code generation. The app tests pass; the accessibility sweep for the sysadmin pages passes in Chromium and WebKit; locally the table fits at 1280 px and still scrolls 120–146 px at 700–1024 px with Revoke in view. The Status filter still narrows by it; the CSV keeps Status as its own column; the folded column no longer sorts.
- **Human Review Status**: Pending review
- **Git Hash**: 9833d3e

## [2026-12-16 11:20 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: At SK's request, after ops-dev showed Access rosters still 18 px too wide at 1280 px because a full address stayed on one line: an email address on the roster may wrap after its @.
- **Sections/Files Affected**: apps/ops/templatetags/labels.py (break_after_at, built with format_html so the address stays escaped); templates/credentials/access_rosters.html (the Contact column's two addresses); apps/ops/tests/test_labels.py (the wrap point, escaping, an address with no @)
- **Nature of Contribution**: Code generation. The app tests pass and the interface check is clean. Measured locally with 44-character addresses: the table fits at 1280 px in Chromium and WebKit, and still scrolls 141–215 px at 800–1024 px with Revoke in view. The accessibility sweep was not rerun for this change.
- **Human Review Status**: Pending review
- **Git Hash**: c8dfa48

## [2026-12-16 13:07 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: At SK's request, after SK saw a white Actions column on My schedule and Messages: a data table's pinned actions cell was painted the white of a panel even where the table stands on the gray canvas. It now takes the color of what the table stands on.
- **Sections/Files Affected**: static/css/components.css (the pinned cell takes --under, the canvas by default; .card, .section and .panel set it to the panel's white); static/css/pages.css (.eventcard sets it too); docs/INTERFACE.md (the surfaces table: what --under is for); tools/a11y/test_kit.py (the pinned cell matches the ground under its table on the components page and Messages, light and dark)
- **Nature of Contribution**: Code generation. The new test fails without the change and passes with it in Chromium and WebKit; tools/check.sh passes apart from three Firefox tests, Firefox not being installed on this machine (CI runs them).
- **Human Review Status**: Pending review
- **Git Hash**: 2496265

## [2026-12-16 13:19 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: At SK's request, after SK saw Make a new link and Revoke stacked in the Invitations table: its Actions cell was the only one without the row-actions class, so its buttons wrapped and did not stay pinned. The cell takes the class; the invitation link box, which then shrank to two letters, keeps a minimum width.
- **Sections/Files Affected**: templates/accounts/invitations.html (the Actions cell's class); static/css/forms.css (.copyrow.tight input, min-width 8rem)
- **Nature of Contribution**: Code generation. Measured locally in Chromium with three invitations: the buttons sit on one line at 1024, 1280 and 1440 px; the table fits at 1440 and scrolls 67 px at 1280, the actions pinned. tools/check.sh passes apart from three Firefox tests, Firefox not being installed on this machine (CI runs them). No test was added.
- **Human Review Status**: Pending review
- **Git Hash**: bb9089e

## [2026-12-16 13:30 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: At SK's request: the Status page's Detail column showed each job's result as the stored dictionary ({'db': 'ok', 'outbox_failed_24h': 0}), which officers of other clubs should not have to read. It now reads as words ("Database: ok · Messages failed in the last day: 0").
- **Sections/Files Affected**: apps/ops/templatetags/labels.py (job_detail and its labels for the keys the jobs report; an unlisted key reads as its own words); templates/ops/status.html (the Detail cell); apps/ops/tests/test_labels.py (the filter)
- **Nature of Contribution**: Code generation. The label tests pass; the page was looked at locally with four sample runs. tools/check.sh passes apart from three Firefox tests, Firefox not being installed on this machine (CI runs them).
- **Human Review Status**: Pending review
- **Git Hash**: 33e52d4

## [2026-12-16 14:10 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: At SK's request, who found the Invitations table worse with its two buttons on one line: each row's actions go under a ⋮ menu, as on Members, and the column has no visible heading. Revoke now asks first, as Entry links' does, since a revoked invitation cannot be brought back. Also at SK's request: the ⋮ button's name, shown on hover or focus, was cut off at the table's right edge and covered by the next row's pinned cell; it now opens leftward and its cell rises above the next row's.
- **Sections/Files Affected**: templates/accounts/invitations.html (the Actions cell and its heading; the Revoke confirmation); static/css/forms.css (a row-end button's name opens leftward); static/css/components.css (a hovered or focused pinned cell above the next row's)
- **Nature of Contribution**: Code generation. Looked at locally in Chromium at 1280 px: the Invitations table fits with no scroll, the menu and the confirmation pass the axe check and revoke the row, and the name on Members' ⋮ shows whole. tools/check.sh passes apart from three Firefox tests, Firefox not being installed on this machine (CI runs them). No test was added for the tooltip.
- **Human Review Status**: Pending review
- **Git Hash**: e8fa4ec

## [2026-12-16 14:50 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: At SK's direction, fix the findings of the security scan of the accounts entry flows (join links, invitations, the address book) that an outsider can reach or that are cheap to close. Four of the patches were suggested by the scan and reviewed here before applying; the rest were written here.
- **Sections/Files Affected**: apps/accounts/services.py (returning_account finds only an account that confirmed the address; bring_back keeps a never-admitted account Provisional; an invitation brings a member back only from its mailed link); apps/accounts/views.py, views_entry.py, views_members.py, entry.py (the copied-link answer, the come-back mail to confirmed addresses only, the waiver confirms only the joined address and only on accounts the officer may edit); apps/accounts/adapter.py (the lockout notice goes to the account that confirmed the address); apps/accounts/addresses.py and views_addresses.py (an added address must be a bare email address); config/settings/base.py (the cache holds up to 100,000 entries, so a burst cannot cull the sign-in lockout counters); tests in apps/accounts/tests; docs/REQUIREMENTS.md (addendum A63)
- **Nature of Contribution**: Code generation and review; tests. tools/check.sh passed but for the three Firefox tests that cannot run on this machine.
- **Human Review Status**: Pending review
- **Git Hash**: 007ec4b

## [2026-12-16 15:03 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: At SK's request, secret scanning with gitleaks: a hook that refuses a secret in what is staged, and a CI job that scans the whole history on every push.
- **Sections/Files Affected**: .pre-commit-config.yaml (the gitleaks hook, pinned to v8.30.1); .github/workflows/ci.yml (the secrets job: gitleaks 8.30.1, checked against the release's published checksum, over the full history); .gitleaksignore (three findings in the history that are not secrets: a migration's dependency name, a made-up test password, a test's credential-type key); CLAUDE.md
- **Nature of Contribution**: Configuration. A full-history scan finds nothing beyond the three ignored findings; the hook refused a planted fake token, which was never committed. The CI job has not run yet.
- **Human Review Status**: Pending review
- **Git Hash**: 567c0be

## [2026-12-17 12:23 EST]
- **Tool**: Claude (Anthropic), claude-fable-5-2
- **Session Purpose**: At SK's request, browser tests for the small page scripts that had none, and a fix found while writing them: the closed phone drawer was still in the Tab order.
- **Sections/Files Affected**: tools/a11y/test_small_scripts.py (new: the copy button, the sidebar's rail and drawer, fields shown while a box is ticked or a choice is made, the roster's count of ticked slots, the role choice of a slot's override, a field that follows another and its tag, "select every", the same pages with JavaScript off, and the closed drawer's Tab order); static/css/shell.css (the closed drawer is hidden once it has slid away, in its own rule)
- **Nature of Contribution**: Code generation; tests. The drawer test failed before the fix and passes after it. Run in Chromium and WebKit with the axe sweep; Firefox cannot run on this machine.
- **Human Review Status**: Pending review
- **Git Hash**: 76e8961

## [2026-12-17 12:44 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Security audit 2.1: a low-effort Claude Security scan of the events views, notify service and token/list/detail templates, then a test-first fix for its one finding, a stored javascript: link in a contest's "Log submission: upload URL" on the event page.
- **Sections/Files Affected**: apps/events/views_rules.py (contest_save checks the upload URL as http(s) and the log e-mail; a refused save redraws the contest step with what was typed and saves nothing); apps/events/contest_fields.py (present(): a URL that is not http(s) is shown as text, not a link); templates/events/stages/contest.html (each field shows its error); apps/events/tests/test_contest_links.py (new, 6 tests); tools/a11y/test_contest_form.py (new: the refused save in place and with JavaScript off, and a stored javascript: value shown as text)
- **Nature of Contribution**: Analysis (security scan); code generation; tests. The reproduction failed before the fix and passes after it; the browser test of a stored value failed with the display guard turned off. tools/check.sh all clear, Chromium, Firefox and WebKit.
- **Human Review Status**: Pending review
- **Git Hash**: 76e8961

## [2026-12-17 14:58 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: At SK's request, take a slot's captain controls out of their fold and stop the slot dialog's buttons from each taking a line of their own; then, on SK's choice between the options offered, give the controls a tab of their own: Slot | Manage.
- **Sections/Files Affected**: templates/events/_slot_body.html (the Slot and Manage tabs; each form's button at the right, or beside its one field; Close slot and Cancel this slot in one row at the foot); templates/events/_slot_manage.html (new: the Manage tab, its sections headed Seats, Sign someone up, Change the time, split or merge, and the override); apps/events/views_slots.py (the tab, and every captain's action comes back to Manage); apps/events/views.py (signing up comes back to the slot's own tab); apps/accounts/pick.py (Find keeps a URL's own query); static/css/forms.css (.submit-beside), roster.css (the slot's one-field width leaves .submit-beside rows alone), pages.css (the fold's rules removed); static/js/app.js (a tab pressed keeps focus on the tab row); docs/INTERFACE.md, templates/help/on-the-day.html; tools/interface_debt.txt (the override's three hand-drawn fields moved with it to _slot_manage.html); tests in apps/events/tests and tools/a11y
- **Nature of Contribution**: Design options and code generation; looked at in screenshots of both tabs at desktop and phone width. tools/check.sh: the application tests and the accessibility sweep pass in Chromium, Firefox and WebKit; the interface guard passes after the debt line was moved.
- **Human Review Status**: Pending review
- **Git Hash**: 9be67a2

## [2026-12-18 21:37 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: At SK's request, a whole-application audit of ARCOps (ponytail-audit, then subagent passes over the remaining code, every template, the accessibility tests and a throwaway Postgres 17 run), findings ranked P0–P3 and fixed test-first by subagents (reproduce, research, tdd, verify), with SK's decisions on advisors, guardian-approved addresses and required settings, then five /code-review passes whose confirmed findings were fixed the same way.
- **Sections/Files Affected**: apps/accounts (advisors cannot edit other advisors; a guardian approves a minor's address; entry-link expiry and revoke race; hours and contacts exports gated); apps/credentials (renewals supersede only older approvals of the same agreement; PDF fetches no outside URL, renders UTC, names the signer as they signed, migration 0016, render version 2); apps/events (local slot dates, one seat count with offers out, event move and cancel, limits across midnight, rule input validation, reminder of 0); apps/ops (Settings refuses to empty required fields, stored nulls kept, audit-log indexes 0017 and the Postgres append-only trigger 0018, pg_dump backup, admin read-only fields, route-only request logs); apps/comms; config/logjson.py and settings; static/js/app.js (push unsubscribe on sign-out, rich copy); templates (field error ids, gated buttons, help text corrected); tools/a11y (tests that fail when they should, more pages and dialogs); tools/check_migrations_deploy_safe.sh (new) and tools/check_no_requirement_ids.sh; .github/workflows/ci.yml; docs/REQUIREMENTS.md addenda A64–A66, docs/TECHNICAL_REQUIREMENTS.md addendum A44; new tests in apps/*/tests.
- **Nature of Contribution**: Analysis (audit and code review); code generation; tests. Every fix began from a test that failed for the stated reason. tools/check.sh quick all clear (95% coverage); accessibility suite passes in Chromium and WebKit (Firefox left to CI); the Postgres tests pass on Postgres 17.
- **Human Review Status**: Pending review
- **Git Hash**: 8473c4f

## [2026-12-19 00:51 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: At SK's request, fixes for six smaller audit findings by two subagents, test-first, then a /code-review whose two confirmed findings were fixed; then, on SK's decisions, a one-off migration clearing two-step grace dates left from a member's own choice, and a second join through the same link no longer refused, following allauth's documented approach and the published account pre-hijacking research.
- **Sections/Files Affected**: apps/events/views_slots.py (only a checked-in sign-up can be marked a no-show); apps/events/views_member.py (the health overview's weeks parameter read safely, 1 to 52); apps/ops/views.py (a visitor's /healthz answers only whether the database does); apps/accounts/views.py, middleware.py, models.py (the grace period starts only from the club's requirement) and migrations/0031_two_factor_dates_from_a_choice.py (new); apps/accounts/entry.py and views_entry.py (holders_of: a community join never confirmed keeps no one out; the same form sent twice, same link and password, still makes one account; a self-service return logged as the member's own); docs/REQUIREMENTS.md addenda A67, A68; docs/TECHNICAL_REQUIREMENTS.md addendum A45; tests in apps/accounts/tests (test_small_fixes.py, test_migration_two_factor_dates.py, test_double_submit.py, test_two_factor.py), apps/events/tests/test_small_fixes.py, apps/ops/tests/test_healthz_public.py.
- **Nature of Contribution**: Code generation; tests; research (Django migration docs, allauth configuration docs, the pre-hijacked accounts paper). Every fix began from a test that failed for the stated reason. tools/check.sh quick all clear (95% coverage); the accessibility suite passed in Chromium and WebKit before the last two changes, which touch no page (Firefox left to CI); the migration was not run on Postgres.
- **Human Review Status**: Pending review
- **Git Hash**: de31dfa

## [2026-12-21 09:59 EST]
- **Tool**: Claude (Anthropic), claude-opus-5-5
- **Session Purpose**: Security audit 2.1: the clean-tree medium-effort Claude Security scan of the events views, notify service and token/list/detail templates (three findings; the earlier javascript: link finding stays fixed), then, at SK's request, one fix per finding with tests.
- **Sections/Files Affected**: apps/events/services/notify.py and roster.py (a reminder to someone not yet admitted as a member gives counts by class instead of names, no control operator, and the club's contact address instead of the captains' and advisors' contact details; the count by class shared with the roster); apps/events/views.py (the locked roster's cannot-make-it page names no captain to such a reader; the confirm, confirm-all and cannot-make-it links refuse a minor's sign-up unless a guardian is signed in and acting for them); templates/events/token_kept.html (its comment); apps/ops/views.py (every branding file is served with a Content-Security-Policy that allows no script and sandboxes it); tests in apps/events/tests/test_notify.py and apps/ops/tests/test_settings_and_privacy.py.
- **Nature of Contribution**: Analysis (security scan); code generation; tests. Each finding's new tests failed before its fix and pass after it. tools/check.sh quick all clear before each commit; the accessibility sweep passes in Chromium and WebKit (Firefox left to CI).
- **Human Review Status**: Pending review
- **Git Hash**: f872829 (reminders, F1); e2ebe51 (minor links, F2); 98efc13 (branding files, F3)
