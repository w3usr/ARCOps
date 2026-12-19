# ARCOps: Requirements

*ARCOps is the product; `ops.w3usr.org` is W3USR's installation of it. See `NAME.md`.*

**Status: DRAFT FUNCTIONAL REQUIREMENTS, awaiting review and adoption.**

This document turns the faculty advisor's first-pass description of the application (dictated
2026-09-12) into numbered functional requirements. Section 3 is the substance. Sections 4 to 6
hold what is known about data, non-functional constraints, and technology, and are deliberately
thin: the advisor's direction was *"We are going to focus on functional requirements first. Once
we get that figured out, we can move onto technical requirements."*

Every requirement below is a **proposal** until the status table says otherwise. Where the
drafting session filled a gap in the dictation or resolved a problem it found, the requirement
says so and section 9 records the reasoning, so that a reviewer can tell the advisor's
instructions from the assistant's inferences.

Do not build against this document until its status line says the requirements are adopted,
with a date and the name of the person who adopted them.

| | |
|---|---|
| **Document status** | Draft; all section 8 questions answered 2026-09-13; the build began the same day on the advisor's instruction; formal adoption pending his read |
| **Last revised** | 2026-09-13 |
| **Owner** | Nathaniel A. Frissell, W2NAF (faculty advisor), pending a project lead |
| **Adopted by** | {{NAME, CALLSIGN}} on {{YYYY-MM-DD}} |

---

## 0. How to read this document

**Requirement IDs.** Each functional requirement has a permanent ID, `FR-n`. Issues, commits,
and later sessions cite the ID. Retire a requirement by marking it `[RETIRED YYYY-MM-DD]` with a
pointer to what replaced it; never reuse a number.

**Priority.** Each requirement carries one of three tags for the first release:

| Tag | Meaning |
|---|---|
| **Must** | v1 is not usable by the club without it |
| **Should** | Expected in v1; may slip to v1.1 if it threatens the schedule |
| **Could** | Wanted, and designed for now so it stays cheap later; built when there is time |

Items marked **Later** are recorded so the design leaves room for them, and are out of scope for
v1 unless the priority is changed here.

**Source.** Requirements taken directly from the dictation carry no marker. Requirements the
drafting session added carry **(added)** and a one-line reason; the fuller reasoning is in
section 9. Where the dictation was ambiguous and the draft picked a reading, the requirement
says **(interpretation)** and section 8 lists the question.

**Terms.** *Event*: anything the club schedules people for (a contest, JOTA, a special-event
station, a work party). *Operating period*: a contiguous span of time within an event during
which the station may be on the air. *Slot*: a bookable interval within an event. *Sign-up*: one
person in one slot in one role. *Credential*: a verified fact about a person that a slot may
require (a license of a given class, current station access, a current IT agreement).

---

## 1. Purpose and scope

### 1.1 Problem statement

W3USR runs contests and operating events with volunteer operators drawn from students,
faculty, staff, and community members. Today the club coordinates them by hand: who covers
which hours, whether each hour has someone legally able to operate and someone physically able
to open the station, who has signed which access agreement, and who needs to be told what. The
same by-hand process handles station swipe-card access, the shared computer account, and the
paper agreements behind both. The application replaces that coordination with one system of
record.

The advisor's framing, verbatim:

> This is going to be a webapp to support and manage amateur radio operations at the W3USR
> University of Scranton amateur radio club. While this website is going to be specifically for
> W3USR, it should be sufficiently modular and adaptable so that any club could make use of it.
> Also, while it will primarily support contesting operations, it might also be used to support
> other events, such as JOTA, CQ Santa, etc.

### 1.2 In scope for v1

1. **Events and scheduling**: create events (imported from a contest calendar or by hand),
   generate bookable time slots that respect each contest's operating rules, and let members
   sign up.
2. **People**: an invitation-only user database with the profile fields the club needs, four
   access groups, per-event captains, and guardian-managed accounts for minors.
3. **Credentials and access**: FCC license class and expiration kept current automatically;
   digital signing, advisor approval, and expiry of the station and computer access agreements;
   controlled display of the shared computer account password.
4. **Schedule health**: for every slot, whether the people signed up satisfy the legal and
   physical requirements to operate, surfaced on a roster page and pushed out as warnings.
5. **Communications**: transactional email from `ops@w3usr.org` (invitations, reminders,
   warnings, announcements), with guardians copied on everything sent to a minor.
6. **Reports**: who currently holds station access and computer access; per-event rosters.

### 1.3 Out of scope for v1 (adopted by the advisor 2026-09-13, Q1)

The requirements skeleton that preceded this draft listed several candidate areas. None were
mentioned in the dictation. The draft proposes deferring them so that v1 is finite:

- **QSO logging and scoring.** The club runs N1MM Logger+ and the station log lives on the
  station computers (the Computer Account Usage Agreement names both). Reproducing or ingesting
  that is a separate project. See section 3.11.
- **Equipment and antenna inventory, band plans, fault tracking.** Section 3.11.
- **Public-facing content.** The University page at `scranton.edu/w3usr` is the club's public
  face and `w3usr.org` redirects there. `ops.w3usr.org` shows a visitor a sign-in page and
  nothing that names a member (FR-98).
- **Native mobile apps.** The v1 web application must work well on phone browsers and be
  installable as a progressive web app; a native app is a later path (section 5.4).
- **SMS notifications.** Designed for (FR-83), built later. Browser notifications are in v1
  (FR-112).
- **Membership dues, finances, meeting minutes, inventory of club property.**

### 1.4 Definition of done for v1 (proposed)

An officer imports the next School Club Roundup and the next Pennsylvania QSO Party from the
contest calendar, accepts the offered slot schedule (which respects each contest's operating
periods and hour limits), names a captain for each, and opens sign-ups: mentor and observer
roles to anyone available at once, operator roles to students first and to everyone later.
Members sign up from their phones. Every member who will open the station has
signed the current station access agreement in the application and the advisor has approved it
there. The roster page shows, for every slot, whether it can legally and physically run, and
the captains and the people signed up have received a warning for any slot that cannot. Every
person signed up received a reminder 24 hours before their slot and confirmed by clicking a
link. The advisor can print a roster of who currently holds station and computer access.
Every step of this also works with outbound email switched off: the officer hands the
invitation links over by other means, and members see their reminders and warnings in the
application (FR-103).

### 1.5 Portability principle

Anything that is a fact about W3USR is configuration, never code: the club name and callsign,
the sending and reply-to addresses, the list of member categories, the list of club positions,
the license class ladder, the agreement texts, and the credential types. A second club adopts
the application by editing configuration and supplying its own agreement texts. Requirements
below that exist mainly to keep this true are marked **(portability)**.

---

## 2. Users, roles, and permissions

### 2.1 Permission levels: capabilities and groups

**What a person may do is item-by-item, and a group is a named set of the items.** The advisor,
2026-09-17:

> I am thinking the correct way to do this is actually have access be item-by-item, and then
> define configurable access groups (member, officer, faculty advisor, etc). Systemic is
> superuser. I think this is the best forward-thinking access model to use.

**On a page this is called a permission level**, and the page that edits the groups is
**Permission levels** (2026-09-20). "Access" was the word until then, and it collided with the
station and computer access a member signs an agreement for and an advisor approves (FR-21, and
the **Access rosters** page two buttons away on the same screen):

> Should we call this Permission Level instead of Access, to not get confused with Station and
> building access? — NAF, 2026-09-20

The model keeps its own words: a **group** is still a group in the code, the configuration and
the audit log, because that is what Django calls the thing and a rename there buys nothing.

So the application declares **capabilities** (one list, in `apps/ops/capabilities.py`), and every
permission decision asks whether the account holds one. A **group** holds a set of capabilities;
an account is in the groups somebody puts it in; an account in no group can do nothing, which is
what having no access means. A **sysadmin is a superuser** and holds every capability without
being in any group. A sysadmin edits the groups, and may invent a group this application has
never heard of, which is what makes the model fit a club whose structure differs from W3USR's.

A **sysadmin** is not a group: it is the account flag that holds every capability, set on a
member's own page (the advisor, 2026-09-17: "I mean sysadmin and superuser to mean the same
thing"). A fresh installation starts with four groups, seeded from `access_groups` in the club's
configuration, which reproduce the ladder this section used to describe:

| Group | Who | What it holds |
|---|---|---|
| **Faculty advisor** | The faculty member answerable for the club | Everything an officer holds, and: approve a signed access agreement, convert a minor's account at 18, archive a former member, read the archive |
| **Club officer** | Elected officers | Invitations and entry links, events and sign-ups, announcements, the outbox, reports, the directory and member records, another member's club position and addresses |
| **Member** | An admitted member in good standing | The member directory. Everything else a member does (their own profile, sign-ups, agreements, the computer password when eligible) belongs to the account rather than to a capability |
| **Provisional** | Someone who joined through a community entry link (FR-119) and has not been reviewed | Nothing beyond signing in and seeing the club's events. No directory, no other names or contact details, no agreements. Becomes a Member on an officer's review (FR-121) |

**A session acts at one level, and it is not always the highest one it could.** The advisor,
2026-09-17:

> I don't always like being logged in with the superuser view, even though my account has
> superuser capabilities. I want it so that supervisors can change the view level of their
> account view easily to any level by clicking on their user name on any page. By default, it is
> set to the highest level below superuser. To get superuser, the user has to explicitly change
> the view and re-authenticate. I think this will provide a cleaner experience, better debugging,
> and better security.

So a session carries a **view**: one of the groups whose capabilities the account already holds.
Signing in sets it to the club's configured everyday view (`defaults.default_view`; Faculty
advisor for W3USR), and the name in the sidebar shows it and leads to the page that changes it.
Raising the view asks the person to prove who they are again; lowering it does not. A view above
what the account holds is never offered, so this grants nothing.

**The proof is the sign-in library's**, on the page it already uses before a second factor is
added, so it accepts **a password or a passkey**, whichever the account carries, and it does not
ask twice inside the window that guards those other acts (TR-17). **Both are offered on the one
page that asks**: the library gives each method a page of its own and links between them, which
made confirming with a passkey two Confirm Access screens in a row (2026-09-20).

> I should be able to use a passkey in addition to a password here. — NAF, 2026-09-20

**The lower view is real.** `User.has_perm` answers from it, so a request the view does not allow
is refused exactly as it would be for somebody who genuinely held that group; it is not a filter
over what the pages draw. That is what makes it usable for seeing the application as a member
sees it, and what makes it worth anything as a precaution. What it protects against is a session
somebody else picks up, a stray click on a page that deletes things, and a mistake made while
tired. What it does not protect against is somebody who has the password, because they can raise
the view too.

Two kinds of rule are deliberately outside this model. **Whether an account may be used at all**
is a state rather than a capability: signing in, the verification deadline (FR-120), a minor's
read-only session (§2.4), and the archive (FR-125). And **a rule about one record** (captain of
*this* event, guardian of *this* minor, the owner of *this* sign-up) needs the record in front of
it, so those stay in the code that knows about it.

Verbatim:

> Members should be able to update their personal details, but not things that grant privileges
> (like Faculty / Staff / Student / Community Member - that should be set in initial iniviation,
> or license class, which should be from FCC lookup or sysadmin override, or station/IT access
> approval, or club position)

### 2.2 Event captain (a per-event grant)

Any member may be made a captain of a specific event by an officer or sysadmin. Within that
event, and only there, a captain has officer-equivalent powers: edit the event and its slots,
adjust capacities and eligibility, move or remove sign-ups, send messages to the event's
participants, and see participants' contact details. Captains receive every notification the
event generates. An event has one or more captains.

### 2.3 Club positions and derived capabilities

Club position (Faculty Advisor, Associate Faculty Advisor, President, Vice President, Secretary,
Treasurer, Trustee, and so on) is a profile field set by a **faculty advisor or a sysadmin**,
from a configurable list **(portability)**, **on any account including their own**: the person
who records the club's offices holds some of them (2026-09-20). An officer says who is a member
(FR-91); who holds which office is the advisor's to record.

**An account carries any number of positions, and a position any number of accounts.** Neither
side is exclusive: one member is both the faculty advisor and the club's license trustee, and a
club with a board elects several members to the same seat. The field is a set ticked from the
configured list, the roster names every office a member holds in the order the club lists them,
and ticking a position in the filter finds everybody who holds it.

> I am both Faculty Advisor and Club License Trustee. I should be able to be marked and listed as
> both. Some clubs may have a Board of Trustees, where multiple members hold the position of
> Board Member. We should make sure our design allows for this. — NAF, 2026-09-20

*(This supersedes "an account carries one position", written earlier the same day when the field
held one value. The advice that came with it, to leave a hat out of the configured list because
it is always worn with another one, goes with it: the list holds the offices the club elects.)*

> Only Faculty Advisors and above should be able to set club position. — NAF, 2026-09-19 It is displayed, and one capability derives from it:

- **Default reply-to.** Announcement replies route to the sender, the event's captains, and the
  club address (`w3usr@scranton.edu`), per the dictation.

Approving an access agreement was a flag on the position until 2026-09-17; it is now the Faculty
advisor group's capability (§2.1), so a position the club elects cannot carry it.

### 2.4 Guardians and minors (added; the dictation states the rules, the account model is the draft's)

A member under 18 cannot manage their own account. The dictation:

> If someone is under 18, they are not able to manage their own account. They must have a
> designated parent/guardian manage it for them. We also need to keep track of the
> parent/guardian phone numbers and emails. A parent or guardian must be CC'd on every
> communication to a minor. The minor does not have to provide an email or phone number of
> their own; only the parent/guardian is required. A responsible adult authorized by the
> parent/guardian is required to chaperone minors at all W3USR events.

The draft models this as follows:

- A **guardian** is an account that is linked to one or more minor member accounts and acts for
  them: completes the application, edits the profile, signs up for slots, and
  receives every message. A minor may have **more than one guardian account** linked; every
  linked guardian can act and every one receives every message. A guardian need not be a
  member; if the guardian is also a member, one account holds both.
- The minor's own account **can sign in, read-only** (NAF, Q6): the minor sees their own
  schedule, the rosters of events they are in (short names, FR-67), and the messages sent to
  them, and can change their own password. They cannot sign up, cancel, change role, check in,
  sign anything, or edit the profile; those are the guardian's. The guardian sets the minor's
  initial password and can reset it (as FR-7, from the guardian's account). Read-only is a
  restriction that follows from the under-18 flag, and no access group is introduced for it.
- The guardian record holds the guardian's name, relationship, email(s), and phone. The minor's
  own email and phone are optional.
- When a guardian signs the minor up for a slot, the guardian designates the **responsible
  adult(s)** who will accompany the minor for that slot (FR-64). A responsible adult takes no
  place in the slot and need not be a member; the guardian may name themselves. The system
  keeps the adults a guardian has named before, so a repeat designation is a pick from a list.
  This is how the University's policy on minors in campus programs is met: the advisor's
  statement (Q14) is that the policy is satisfied so long as a guardian-approved responsible
  adult chaperones the minor at all times, and that is the rule the application enforces. The
  responsible adult is expected for the whole slot, and the minor's check-in records who is
  present (FR-113).
- **No date of birth is stored.** Under-18 is a flag set at invitation. When the member turns
  18, they or the guardian tell a faculty advisor, who converts the account by hand (FR-109).
  Nothing changes automatically, because the system has no date to change it on.

### 2.5 Permission matrix

`✓` may do; `E` may do within events they captain; `own` on their own record only; `·` may not.

| Action | Sysadmin | Faculty advisor | Club officer | Captain | Member | Guardian (for linked minor) |
|---|---|---|---|---|---|---|
| Send invitation | ✓ | ✓ | ✓ | · | · | · |
| Set member category (on the invitation) | ✓ | ✓ | ✓ | · | · | · |
| Create or edit account manually | ✓ | · | · | · | · | · |
| Reset another user's password | ✓ | · | · | · | · | · |
| Decide an account's permission level | ✓ | up to their own level | members and below | · | · | · |
| Tick **Sysadmin** on an account | ✓ | · | · | · | · | · |
| Set the club positions another member holds, their own included | ✓ | ✓ | · | · | · | · |
| Set another member's category, names, and student fields | ✓ | ✓ | · | · | · | · |
| Delete a user account (FR-118) | ✓ | · | · | · | · | · |
| Override license class or expiration | ✓ | · | · | · | · | · |
| Edit own name, callsign, emails, phone, preferences | ✓ | ✓ | ✓ | ✓ | own | for minor |
| Sign an access agreement | ✓ | ✓ | ✓ | ✓ | own | own only, never for the minor (FR-22) |
| Approve an access agreement | ✓ | ✓ | · | · | · | · |
| Convert a minor's account to an adult's (FR-109) | ✓ | ✓ | · | · | · | · |
| Designate responsible adults for a minor's slot | ✓ | ✓ | ✓ | E | · | for minor |
| View a minor's responsible adults and guardians, with contact details | ✓ | ✓ | ✓ | E | · | for minor |
| Set or rotate the computer password | ✓ | ✓ | · | · | · | · |
| View the computer password | with current IT agreement | | | | | · |
| Create event, import from calendar | ✓ | ✓ | ✓ | · | · | · |
| Name event captains | ✓ | ✓ | ✓ | · | · | · |
| Edit event, slots, capacities, eligibility | ✓ | ✓ | ✓ | E | · | · |
| Move or remove another person's sign-up | ✓ | ✓ | ✓ | E | · | · |
| Sign up for a slot, cancel own sign-up | ✓ | ✓ | ✓ | ✓ | ✓ | for minor |
| View roster (names, callsigns, roles, health) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| View participants' phone and email | ✓ | ✓ | ✓ | E | · | · |
| Send announcement to event participants | ✓ | ✓ | ✓ | E | · | · |
| Send announcement to all members | ✓ | ✓ | ✓ | · | · | · |
| View access rosters and reports | ✓ | ✓ | ✓ | · | · | · |
| View audit log | ✓ | · | · | · | · | · |
| Edit club configuration | ✓ | · | · | · | · | · |

### 2.6 Authentication

**Decided by the dictation: club-managed accounts, invitation only.** Community members have no
University login, so University SSO cannot be the only door, and the dictation describes
passwords and sysadmin resets directly. Specifics:

- Sign-in by email address and password. **An account is a key of its own** (`public_id`, a
  value that never changes and is never typed), and every address on it is a row. Any address
  the member has **confirmed** signs them in, by following a link sent to that address or by an
  officer saying it is theirs (the same waiver as FR-120). An address that is not yet confirmed
  still receives club mail, so nothing waits on delivery (FR-103). A confirmed address belongs
  to one account. An account keeps at least one address, so nobody can remove their own last way
  back in, and a member changes an address by adding the new one and removing the old. A member
  under 18 may hold none at all: their guardians are written to and act for them (FR-70).
  Correcting an address cannot lock anyone out, and the temporary password (FR-7) remains the
  path that needs no mail at all. *(Decided 2026-09-17. The advisor: "Either one can sign-in, so
  there should not be a separate 'sign-in' email. The user should not be allowed to delete their
  last email. They can change an email to a different verified email. To keep accounts 'unique',
  they should each be given a unique key/id." This supersedes the 2026-09-17 clarification
  earlier the same day, which kept one address as the account's sign-in and let confirmed others
  sign in beside it.)*
- Password strength enforced (at least twelve characters), and **what was typed is what is
  stored**: nothing trims a password at either end. A form that strips whitespace, which is the
  web framework's default and is right for a name, made twelve characters into eleven and
  refused them as too short, and stored something other than what the member typed (found
  2026-09-20). Breached-password check **Should**.
- Self-service reset from a "Forgot username or password?" link on the sign-in page (FR-107),
  which needs working email. The sysadmin temporary-password path (FR-7) is the fallback and
  never depends on email.
- Second factor: **TOTP and passkeys are both built in v1 (Must)**, optional for every member by
  default, with a sysadmin setting that makes a second factor required for a given access group
  (sysadmin, officer, member); a passkey can also sign a member in with no password at all
  (NAF, 2026-09-13; TR-16). The application displays a shared password to eligible members
  (FR-33), which raises the value of any compromised account.

  **A passkey is a way to sign in. Two-step verification is a switch of its own**, and nothing
  turns it on but the member (2026-09-20). The sign-in library asks for a second factor as soon
  as an account holds any enrolled authenticator, which made adding a passkey turn on something
  nobody asked for:

  > I created a passkey, but did not enroll an authenticator app. So, I did not actually enable
  > 2fa. — NAF, 2026-09-20

  > We should make enabling 2fa explicit. I also want to make it optional right now. So, a user
  > can enable or disable it. There should be a sysop option to make 2fa mandatory. — NAF,
  > 2026-09-20

  So: the account carries the answer, the member turns it on and off from their own page, and
  turning it off leaves the keys alone, because they are how the member signs in. Turning it on
  needs something that can answer the second step, and the page says so rather than switching on
  an empty promise.

  **A club can require it of an access group**, by naming the group keys in a setting (FR-89),
  with `sysadmin` standing for the accounts holding that flag. Shipped empty: nobody has to. Where
  it is required, the member cannot turn it off, is told on their own page with the date, and is
  sent to enroll once the club's grace period (a setting, a fortnight by default) has passed.
  Nobody is shut out without having been told.

  **The second step offers what the account holds.** The library's page leads with an
  authenticator code whatever is enrolled and demotes the security key to an alternative; a
  member whose only factor is a key met a box they could not fill. The page leads with the key
  where there is one, and calls the code box what it is for an account with no authenticator
  app: a recovery code.
- **Confirming it is you is one screen, and it is asked for every time.** Raising a session to
  Sysadmin (§2.1) and viewing the shared computer password (FR-33) are both guarded by **Confirm
  Access**, which offers **a password or a passkey** and nothing else:

  > TOTP tokens/authenticator app is ONLY used for 2fa. So, it does not show up on any initial
  > screen. Passwords or passkeys are the first line of entry. I actually like how it looks on
  > the login screen. — NAF, 2026-09-20

  An authenticator code proves a second factor at sign-in; it is not a way of saying who you
  are, and the sign-in library offered it here only because its own list treats every enrolled
  method as interchangeable. Nobody is shut out by dropping it: every account has a password.
  The page is laid out like the sign-in page, the one members meet most: the password box with a
  solid **Confirm**, the passkey as an outlined button under it.

  **A confirmation is spent by the act it was given for.** The library's own test is true for
  five minutes after *any* authentication, signing in included, and stays true however many
  guarded things are done in that window. Two conditions are added: the proof must be a
  reauthentication, so arriving from the sign-in page never counts, and it is consumed, so the
  next guarded act asks again.

  > Let's also make elevate to sysadmin an every time operation. We don't want people
  > accidentally logging in as sysadmin. — NAF, 2026-09-20

  This supersedes the five-minute grace those two acts shared until 2026-09-20. Dropping a level
  still asks for nothing; only a raise does.
- **An address records how it came to be trusted.** Confirming one answers *whether* it is
  theirs; three different things can make that true, and only two of them are evidence that the
  institution knows this person (FR-27):

  | Proof | What happened |
  |---|---|
  | **mailbox** | They opened a link sent to that address and nowhere else: an emailed invitation, or a confirmation link they asked for |
  | **officer** | Somebody with the standing to say so confirmed it by hand (FR-126) |
  | **vouched** | Whoever made the account typed it in, and the person arrived by a link that could have been passed to them |

  **Signing in treats all three alike**, because nothing may wait on mail arriving (FR-103): a
  member who joins from a link an officer passed on by hand must still be able to sign in.

  The distinction is possible because **the emailed invitation carries a second token that the
  link on the invitations page does not**. Possession of a link proves nothing on its own; the
  copy that went to the mailbox is the one that does.

  > if a member joins through an invitation to their {{institution}} email, that should count as
  > confirming the email address. Maybe put an extra token on the invitation that actually gets
  > sent, as opposed to the invitation link that someone can copy and paste. — NAF, 2026-09-20

  An address vouched for can be raised without being unconfirmed first: the member proves it
  from their own page, or an officer confirms it. **Addresses confirmed before this was recorded
  carry no proof and count as unproven**, by the advisor's decision on 2026-09-20 ("Keep it this
  way"): nothing recorded how they were confirmed, and asserting otherwise would defeat the
  point of asking. Each needs one deliberate confirmation before it grants access again.
- Sessions expire; "remember this device" is allowed on members' own devices.
- University SSO as an *additional* sign-in method for `@scranton.edu` accounts: **not pursued
  in this version**, by NAF's decision of 2026-09-13; the option stays open for a future
  version. Nothing in the account model may assume its absence is permanent: a user record
  can later carry a University identity beside its password.

### 2.7 Invitations, entry links, and applications

Verbatim (2026-09-12; the first sentence was superseded on 2026-09-15 by entry links, FR-119, on the
advisor's direction quoted there):

> Users will only be able to access the system by an invitation generated by a sysadmin or club
> officer. The sysadmin or club officer will be able to enter a person's email address into the
> system. An invitation email will be sent where a person can then fill out an application.
> Sysadmins can also create and edit user accounts manually, including resetting passwords by
> generating a temporary password that needs to be reset on next user login. Club officers can
> only send invitations.

Flow as drafted (the review step and expiry are the draft's additions; see FR-3 to FR-7):

1. Officer or sysadmin enters an email address and selects the member category the person will
   hold (Faculty / Staff / Student / Community Member), since the dictation says category is
   "set in initial invitation". For an applicant under 18, the inviter marks the invitation as
   a minor's and enters the guardian's email instead.
2. The system creates a single-use invitation link that expires (default 14 days), shows it to
   the inviter with a ready-to-send text (FR-104), and emails it if email delivery is on. The
   inviter can resend or revoke it.
3. The invitee completes the application, callsign first: the system looks the callsign up in
   FCC ULS at once and fills in the name and license fields (FR-4); an invitee with no callsign
   enters their name by hand. Then the remaining profile fields of FR-8, a password, and consent
   to the privacy notice (FR-101).
4. Completing the application admits the person: the account becomes a **Member** with the
   category the invitation carried, at once, with no review step (NAF, Q3). The inviter and the
   officers are told who joined, with the callsign and ULS name, and an officer or sysadmin can
   set the account to No access if something is wrong (FR-91).
5. On completion, the system sends a welcome message; the FCC lookup already ran during the
   application (FR-4).

**Entry links (added 2026-09-15).** Two use cases drove them, verbatim:

> Use case 1: A professor requires students to spend a certain number of hours working at W3USR
> as a course requirement. The professor sends everyone in the class a link that students can
> then see what the availability is for signing up. Students can sign up for (or request)
> Operator slots even though they are not licensed or have access. The mentor slots will have
> the people that carry the slot viability requirements. I don't want these students to be in
> "Observer" slots because I want them to actively participate, rather than sit in the
> background.

> Use case 2: We want to recruit members of the Frankford Radio Club (FRC), Murgas Amateur Radio
> Club, or local amateur community to help serve as mentors. I want to send an email blast out
> to these organization email lists. Someone who receives this email can easily see what is
> requested and offer to volunteer as a mentor. I want people to get enough information to know
> that they want to volunteer and sign up for a slot without me having to vet each application.
> At the same time, I want to maintain information security enough so that people that have
> not been vetted by club officials don't get all of the student names and other sensitive
> information.

Flow: an officer creates a link (FR-119) and sends it themselves. A person who opens it completes
the same join form as an invitee (step 3 above). Through a *class* link they are a Member at once
and must verify their address within seven days unless an officer waives it (FR-120). Through a
*community* link they become Provisional once the address is verified, officers are told, and an
officer admits or declines them (FR-121). Every account records the link it joined through.

---

## 3. Functional requirements

### 3.1 Accounts and profiles

- **FR-1 [Must]** Access is by an invitation from a sysadmin or officer (FR-2), or by an **entry
  link** an officer created (FR-119). There is no public registration form; the sign-in page
  offers no way to create an account. *(Rewritten 2026-09-15; the original read "Access is by
  invitation only.")*
- **FR-2 [Must]** Sysadmins and officers can issue an invitation to an email address, choosing
  the member category the invitee will hold and whether the invitee is a minor.
- **FR-3 [Must]** An invitation is a single-use link that expires; the issuer can resend it or
  revoke it, and always sees the link itself and a text to send by hand (FR-104). The system
  shows the issuer the state of each invitation (created, emailed or not, opened, completed,
  expired, revoked). **(added)**: the dictation does not mention expiry; an unexpiring invite in
  a mailbox is a standing door. **(added 2026-09-19)**: one live link per person. Issuing an
  invitation withdraws any earlier one still open to the same address, and the page says how
  many it withdrew; a minor with no address of their own is matched by their guardian's (§2.4).
  **(added 2026-09-20)**: the link is shown on the card *and* on every row still open, with a
  copy control, so an officer who closed the card can hand it on again without reissuing — which
  would withdraw the invitation already sent and leave its email dead in the member's inbox. A
  revoked, expired or completed row shows no link, because it has none that works.

  **(added 2026-09-19) A member who left comes back to their own record.** An address that
  belongs to a **closed or archived** account may be invited, and completing that invitation
  brings the record back rather than starting an empty one: their callsign, agreements,
  addresses, participation and history are all still there, and the password they choose is set
  on the account they already had. The officer is told so before they send it. An address that
  signs somebody in already is refused, as before, and a **suspended** account is refused with
  the reason, because a suspension is lifted by a faculty advisor (FR-91) and not by inviting
  somebody again. The same rule governs an entry link (FR-119).

  > We need some mechanism that if an archived member decides to come back (and is eligible to
  > do so, i.e. not suspended), when an officer or someone else sends them an invite or that
  > person tries to join, it searches the closed and archived membership to bring that account
  > back, rather than creating a completely new account. — NAF, 2026-09-19
  Two live links to one account mean that revoking either withdraws nothing, and that the
  person is invited twice.
- **FR-4 [Must]** The application opens by asking for a callsign. On entry, the system looks it
  up in FCC ULS immediately (FR-14) and fills in the licensee's first, middle, and last name,
  license class, expiration, and status; the applicant confirms it is them and continues. The
  ULS name is shown as read-only. An applicant with no callsign chooses "I do not have a
  callsign" and enters their name by hand. If the lookup fails or the callsign is not yet in
  the ULS data (a fresh grant), the applicant may enter their name by hand and the license
  record is held as *unverified* until the daily sync finds it. The application then collects
  the remaining FR-8 fields, a password, and consent to the privacy notice. The inviter is told
  who completed the invitation, with the callsign and ULS name beside the invitation's email
  address (FR-5), which is where a callsign entered by the wrong person is noticed.

  > I think the registration path should be for the person to enter their call sign first, and
  > have it do an immediate automated lookup and fill in the name and license info. A person
  > cannot edit their ULS name, but they can edit their preferred name. There needs to be an
  > option for someone with no callsign to just enter a name. — NAF, 2026-09-13

- **FR-5 [Must]** Completing an invitation's application admits the applicant as a Member with the
  category set on the invitation; there is no review queue (for entry links see FR-120). The inviter and the officers receive a notice
  naming who joined, with callsign and ULS name, so a wrong person or a mistyped callsign is
  caught by a human after the fact and answered with No access (FR-91) if need be.

  > completing the form admits — NAF, 2026-09-13, Q3
- **FR-6 [Must]** Sysadmins can create and edit any account manually, including every privilege
  field. An account's page **reads**: the name, callsign, license, agreements, addresses, and
  guardians, with no control on it that changes anything. Everything that does change something
  is on an edit page behind an **Edit profile** button, which appears only for a reader who may
  change something on that account. **A member's own profile is that same page**: `/me/` forwards
  to their own member page and `/me/edit/` to its edit page, so there is one page, one template,
  and one set of rules, and a member may always read and edit their own record whatever else they
  may see. The sections that are nobody else's business (the FCC name question, the members they
  act for, what reaches them, their password, closing the account) appear only when the page is
  their own. A member under 18 has no edit page: their guardian edits the account while acting
  for them (§2.4). Saving returns to the page that reads.

  > When you click on someone's name, it should take the person to a read-only view of their
  > profile page. […] This will allow for potential public views of profiles, as well as make it
  > more difficult to accidentally change information. — NAF, 2026-09-19

  > These should be the same thing. […] That way there is a more unified codebase and interface.
  > — NAF, 2026-09-19, on his profile page beside his member page
- **FR-7 [Must]** Sysadmins can reset any account's password to a generated temporary,
  one-time password. It works for exactly one sign-in, which must set a new password before
  anything else; it expires unused after a configurable period (default 72 hours); and it is
  shown once to the sysadmin, who passes it to the member by whatever means they choose. The
  system never emails it. This is the password-reset path that does not depend on email
  (FR-103).
- **FR-119 [Must] Entry links.** An officer or sysadmin creates a multi-use link with: a **label**
  (a course or an organization), recorded on every account that joins through it; a **kind**,
  *class* or *community*; for a class link a **required email domain**, chosen from the club's
  trusted domains (configuration, `trusted_email_domains`; W3USR: `scranton.edu`); an **expiry
  date**, required; an optional **cap** on the number of accounts; an optional **landing page**
  (an event, the events list, or the mentor-needs page, FR-123). The creator and any officer can
  pause, resume, revoke, extend, and see who joined through it. A link that is paused, revoked,
  past its expiry, or at its cap admits nobody and says so plainly.

  > a time-limited invitation link for community clubs similar to classes could be useful. This
  > would allow me to track which link a person joined on (e.g., are they FRC or Murgas club?)
  > and prevent links leaking onto the internet becoming permanent entry ways. — NAF, 2026-09-15

- **FR-120 [Must] Joining through an entry link.** The person completes the join form (callsign
  first, FR-4; consent, FR-101). Through a **class** link: the address must be at the link's
  domain; the account is a **Member** at once, category Student unless the person chooses Faculty
  or Staff (an officer can correct it); a verification email goes out, and if its link is not
  followed within seven days the account is set to No access until it is, or until an officer or
  sysadmin **marks the address verified**, for one account or for every account from one link.
  Through a **community** link: the account is created only when the verification link is
  followed, as **Provisional** (FR-121). Responses to the form never reveal whether an address is
  already known (FR-107).

  > allow for an officer/sysadmin override if necessary. I don't want people to get frustrated if
  > our email system goes pear-shaped. — NAF, 2026-09-15

- **FR-121 [Must] Provisional review.** A Provisional account (§2.1) is shown to every officer on
  Home until one acts, and officers are emailed when it appears. An officer admits the person as
  a **Member** or declines with a reason; declined accounts are set to No access and the person
  is told. Provisional members cannot open the agreements pages or sign an agreement; station and
  IT access remain behind the agreements once they are Members. On a roster a Provisional member
  sees their own name and, for each slot, the count of people by license class.

  > provisional members should only see their names, and counts of people by license class (i.e.
  > 2 U, 1 T, 3 G, 1 E). True provisional members will quickly be promoted to regular member and
  > be able to see more information. — NAF, 2026-09-15

  > Only members or higher can view and sign access agreements. — NAF, 2026-09-15

- **FR-123 [Must] Mentor-needs page.** A page reachable without signing in, from a community
  entry link: the upcoming events that want mentors, when (event zone and UTC), open Mentor
  seats per slot, what a mentor does, and what is required (a license at the event's preferred
  class; the club's agreements once admitted). It is labelled with the club's name, shows no
  person's name or contact detail and no room number until the viewer is a Member, and has one
  action: the join form of the link that led there.

- **FR-8 [Must]** The profile holds the following fields. Editability follows section 2.5.

  | Field | Required | Editable by member | Notes |
  |---|---|---|---|
  | First name | yes | only if no callsign | With a callsign, this is the ULS licensee name, filled by lookup (FR-4), refreshed by sync and on callsign change (FR-102), and read-only to the member; a sysadmin can override it with a reason (FR-15). Without a callsign, entered and edited by the member. The three name fields are **shown as text where they cannot be typed**, with one line beside them saying which callsign the name comes from and that Preferred name is how to be known by another name in the club; the licensee's name is also printed in the License card, which is what an officer checks a callsign against (2026-09-19) |
  | Middle name | no | only if no callsign | As first name |
  | Last name | yes | only if no callsign | As first name |
  | Preferred name | no | yes | Always the member's to set. Used in the short name (FR-67) and in salutations where set; people are addressed by the name they use |
  | Callsign | no | yes | Uppercase, validated as a plausible callsign. A change triggers FR-102 |
  | License class | no | no | From FCC lookup (FR-14) or sysadmin override |
  | License expiration | no | no | From FCC lookup or sysadmin override |
  | License status | no | no | **(added)** Active / expired / canceled / not found, from FCC lookup; the health check needs status, not only class |
  | Addresses | at least one, except for a member under 18 | yes | One row per address, each marked institution or personal, each either confirmed or not, each with its own club-mail switch. Any confirmed address signs the member in; an unconfirmed one still receives club mail (§2.6) |
  | Notification preferences | yes | yes | Per category and channel (FR-71); browser notification subscriptions per device (FR-112) |
  | Cell phone | no for adults; no for minors | yes | Guardian phone is required for a minor instead |
  | Under 18 | yes | no | A flag set at invitation; drives the guardian rules. No date of birth is stored (NAF, 2026-09-13); conversion at 18 is by hand (FR-109) |
  | Member category | yes | no | Faculty / Staff / Student / Community Member; set at invitation, changed by officer or sysadmin |
  | Anticipated graduation | for Students | yes | Semester (Spring, Summer, or Fall; Spring is the default) and four-digit year. Students only; blank for other categories. NAF, 2026-09-13 |
  | Student level | for Students | yes | Undergraduate or graduate. Students only. NAF, 2026-09-13 |
  | Club positions | no | no | Any number from the configured list, and any number of members may hold the same one (§2.3); set by anyone who may set another member's club positions, which the Faculty Advisor group holds |
  | Access groups | no | no | Section 2.1; the groups the account is in, set by anyone who may decide which groups an account is in. An account in no group can do nothing |
  | Guardian(s) | required if under 18; more than one allowed | guardian edits own | Section 2.4 |
  | Responsible adults previously named | for minors | guardian | Section 2.4; picked from when signing up for a slot (FR-64) |

- **FR-9 [Must]** Members can edit their own non-privilege fields. Privilege fields (category,
  license data, access approvals, club position, access groups) are read-only to the member and
  show where the value came from and when.
- **FR-10 [Must]** A guardian account can do everything on behalf of a linked minor that the
  minor could do if self-managed, except sign access agreements (FR-22). The minor's own
  account signs in read-only (section 2.4).

  > Yes, read only — NAF, 2026-09-13, Q6
- **FR-11 [Should]** A member can ask for their account to be closed. Closure takes the account
  out of every access group, so it can do nothing and sign-in is refused, and it removes the
  person from future slots with a notice to the captains. Nothing of theirs ages out: a member's
  own record is kept, and a member who has left is archived (FR-125). A closed account stays on
  the members list reading **Closed**, and **an officer may let them back in** (FR-91): if an
  officer may invite a member, they may readmit one who asked to leave. A **faculty advisor may
  close an account for somebody** who has left without asking; the page says which of the two it
  was, and who did it.

  > if they can invite members, why can't they re-enable an account that has been voluntarily
  > closed? — NAF, 2026-09-19
- **FR-12 [Should] (portability)** Member categories and club positions are configurable lists.
  W3USR ships with the values in FR-8.
- **FR-13a [Must] Status.** Every account has one **status**: **Provisional** (joined through a
  community link, awaiting review), **Active**, **Closed** (they asked to leave, or an advisor
  closed it for them, FR-11), or **Suspended** (somebody took their access away, FR-91). All
  four are on the members list, and the status is a column and a filter for officers and above,
  sorted in that order rather than alphabetically. **Archived is a flag beside the status, not a
  value of it** (FR-125): an archived record keeps the status it had, leaves the default list,
  and is read by narrowing the list to it, through a filter of its own beside the status, and
  only by whoever may read the archive. **One roster, not two**: no separate archive page and no
  second menu entry, with an **Archived** column carrying the date for that same reader, because
  they can ask for archived and live rows together and the column is what tells them apart. An
  officer gets neither the column nor the filter.

  > I think I want it to be a unified roster page. Faculty advisors and above can see the
  > archived column. Officers cannot. No separate sidebar navigation entry for Archived Members.
  > — NAF, 2026-09-19 A **deleted** row (FR-118) is a sysadmin's alone.
  **Status and access cannot disagree**: giving an account a level clears the closure or the
  suspension on it.

  **Every filter on that list takes a set**: each is a panel of checkboxes rather than a
  drop-down holding one answer, so "the officers and the advisors" is a question the page can
  take. A panel starts empty, because an empty panel is a filter that is off; the status panel
  is no exception, and the unnarrowed list is every live account with a deleted row left out
  until Deleted is ticked. (2026-09-20, superseding "the status panel starts with everything
  ticked but Deleted" of 2026-09-19, which asked for the same list and drew it the other way
  round.) **The Archive panel is the one that opens with a tick**, on **Not archived**, because
  leaving the archive out is what the unnarrowed list actually does; the tick describes the page
  rather than repeating "everything".

  > I think the convention we are using is that the filter is turned off if everything is
  > unchecked. The status filter seems to be the opposite right now. Fix it. — NAF, 2026-09-20

  > Provisional, Active, Closed, and Suspended should by default be visible to Officers and
  > Above. Once an account is archived, it is not visible in the default membership list.
  > Perhaps Archive carries its own flag. Once an account is closed or suspended, it can be
  > archived. — NAF, 2026-09-19

  > Is it possible to have checkboxes in the drop-down so you can select more than one to filter
  > on? — NAF, 2026-09-19
- **FR-13 [Must]** A member directory, visible to members, showing each member's short name
  (FR-67), callsign, license class, and club position, searchable by name and callsign. **Who is
  on it**: everybody the club counts as a member, which is everybody who may read the directory,
  a sysadmin included — that capability comes to them through the account flag rather than
  through a group, and asking the groups alone left the club's own sysadmins off its roster
  (2026-09-20). Somebody still waiting for review (FR-121) is not on it yet. No contact
  details; officers and sysadmins reach those through the member roster (FR-87).

  > Yes, I want this. — NAF, 2026-09-13, Q10

  **One table for everyone** (2026-09-19). What a member may see is fewer columns, not a different
  shape of page, and the **Name** column is the first column at every level: the name the club
  calls the person, which is their preferred name where they have set one. It carried the
  surname's initial as well until 2026-09-20, when the surname gained a column of its own and
  repeating it read as clutter. **The surname has a column of its own at every level**: in
  full for an officer, as the initial for a member, so that a roster sorts by surname the way a
  roster is read, and so that a member has something to sort by at all (2026-09-20, testing T7:
  *"Last initials are going to need their own column to sort by last name by default."*). The
  table opens sorted on it. Officers also see first, last, and preferred name in full,
  category, permission level, email, and phone; the **permission level** column is
  officers-only. Every column sorts, by last name
  unless asked otherwise, with a total order so that reversing a column reverses the page. The
  directory narrows by category, position, license class, status, the archive, and permission
  level, and
  the class column carries the letter rather than the word (FR-67) because the club reads letters
  on every roster. The class filter offers the operator ladder and **No license**: the three
  station types (FR-67) keep their letters in the column and their keys in the address, and are
  left out of the list of things to tick, because a member account belongs to a person.

  > Aside from testing, I can't think of any non-individuals having member accounts. So, to
  > clean up the UI, let's remove Club, RACES, and Mil Rec from the filter list. Leave all the
  > other functionality in place. — NAF, 2026-09-20

  A phone number is shown the way its own country writes it, from the licensed libphonenumber
  data rather than a pattern of our own, and is stored exactly as it was typed. The table takes
  the width of the window; 72 rem is a measure for reading prose.

  > Let's do a little work on the Members directory table [...] All columns should be sortable,
  > with default by last name [...] Should be able to filter on Category, Position, Access [...]
  > make sure the name column the officers sees is the same one the members see [...] so the
  > officers can quickly see what is on public view. — NAF, 2026-09-19

### 3.2 Licenses and credentials

Verbatim:

> License Class and Expiration Date (Do by FCC lookup at time of account creation; cronjob to
> batch-check this information on a daily basis. Allow for sysadmin overrides.)

- **FR-14 [Must]** When an account with a callsign is admitted, when a callsign is entered or
  changed (FR-102), and daily thereafter for every account with a callsign, the system
  retrieves license class, expiration date, status, the licensee name, and the **applicant
  type** (what kind of licensee holds the callsign: a person, a club, a RACES station, or a
  military recreation station) and the **middle initial** from FCC ULS data and records the
  result with its source and retrieval time. The applicant type is what a station's letter comes from (FR-67), because the
  FCC issues an operator class to a person only. **The daily import is what keeps a license
  current**: an upgrade or a renewal reaches the account the night after the FCC publishes it,
  with no action by anybody. Looking a callsign up by hand, for when somebody cannot wait for
  the night's run, is a sysadmin's (the capability that governs the license record, FR-15); the
  member's page says that the overnight refresh is what ordinarily does it.

  > we automatically refresh call signs overnight? So new license upgrades will automatically
  > refresh each night? I think that is how it should work. Then, only sysadmins should be able
  > to force a call-sign relook up. — NAF, 2026-09-19 The mechanism is decided
  (TR-13, 2026-09-13): the FCC's own bulk ULS files imported daily into a local table, so every
  lookup is local and instant; the requirement is that the data are FCC data and are no more
  than a day stale.
- **FR-15 [Must]** A sysadmin can override class, expiration, status, or the ULS name (where
  ULS is out of date or wrong), with a required reason.
  An override is shown as such wherever the value appears and is never silently replaced by the
  next sync. A sysadmin can lift the override.
- **FR-16 [Should]** When a callsign is added to an account that already has a name (a member
  without a callsign gets licensed, or a callsign change under FR-102), and the ULS name differs
  from the name on file beyond a middle name or initial, the system shows the member both names
  and asks them to confirm that the ULS name is theirs; on confirmation it replaces the name on
  file. If the member says it is not theirs, the callsign is rejected as mistyped or someone
  else's. No sysadmin is involved; the replacement is written to the audit log (FR-92) like any
  other name change, and that is the whole record.

  **(added 2026-09-20) The question follows the member until it is answered**, on every page,
  because until then the callsign counts for nothing: it does not appear on a roster and it does
  not meet a slot's license requirement. It is shaped and placed as a message rather than a
  banner — a consequence that serious should be noticed, and a question that standing should not
  take the screen. It says what saying yes does, and points at **Preferred name** for somebody
  who answers honestly and is called something else.

  > FR-16: The user can also approve the ULS name to replace their input name.
  > — NAF, 2026-09-13

  > We want to keep the sysadmin out of this if we can. — NAF, 2026-09-13

- **FR-17 [Should]** Notify a member (and guardian) when their license is within 90 and 30 days
  of expiration, and when it has expired. **(added)**: cheap once FR-14 exists, and a lapsed
  license silently breaks slot viability.
- **FR-18 [Must] (added; portability)** Credentials are a general mechanism. A credential type
  has a name, a way of being established (external lookup, signed agreement plus approval, or
  sysadmin assertion), and an optional expiry. W3USR ships with three: *amateur license* (FCC
  lookup, class-graded), *station access* (agreement plus approval, FR-25), and *IT access*
  (agreement plus approval, FR-25). Slot eligibility (FR-53) and slot viability (FR-61) are
  expressed in terms of credential types, so another club can add its own (a tower-climbing
  sign-off, a club-specific safety briefing) without code changes.
- **FR-19 [Must] (portability)** The license class ladder is configuration. W3USR ships with
  the US ladder: Novice < Technician < General < Advanced < Extra. "Minimum class" comparisons
  use this order.
- **FR-20 [Should]** A non-US license (a Canadian community member, for example) is recorded by
  sysadmin override with the issuing country and an equivalent class for comparison purposes.
- **FR-102 [Must]** A member can change their own callsign, since a vanity grant or a new
  sequential call on upgrade replaces it. The change runs the FCC lookup immediately; the
  license fields and the ULS name update from the result, a name mismatch goes through the
  member's confirmation per FR-16 before the name is replaced, and a
  callsign that ULS does not know is held as *unverified* until the daily sync finds it. The
  previous callsign is kept in the account's callsign history with the change date, so past
  rosters and participation reports still read correctly, and the change is written to the
  audit log. A sysadmin override on the license fields (FR-15) survives a callsign change only
  if the sysadmin re-confirms it.

### 3.3 Access agreements and the shared computer password

Verbatim:

> This website is also the system where club members can apply for station swipe card access and
> station computer password access. We need a way of presenting and having members digitally
> sign access agreements, and then have those access agreements be reviewed and approved by a
> faculty advisor. […] Note that there are separate station access agreements for students vs
> community members. Everyone signs the same IT access agreement. Agreement approval should have
> the ability to have an expiration date, typically a year. Those who have approved and current IT
> access agreements should have a way to view the current w3usr computer account password, which
> is rotated on a yearly basis. We should also have the ability to generate reports/rosters of who
> has current station and computer access.

The source agreements are the three documents in the private repository's
`docs/w3usr_access_agreements/`: the Computer Account Usage Agreement (2024-02-10), the
Community Member Station Access Agreement (2024-08-19), and the Student Station Access
Agreement (2025-09-08). The paper forms collect printed name, R number, email, phone, signature
and date, and the faculty advisor's signature and date. The Community Member agreement also
requires a University Non-Employee Affiliate Application, which carries a background check
administered by University Human Resources; the club does not run or see the check. (The
2024-08-19 agreement text names a specific check; the advisor does not vouch for that detail,
and the next revision of the agreement should say only what HR actually does.)

- **FR-21 [Must]** The system stores agreement **templates**, each with a type (station access
  or IT access for W3USR), an audience rule (which member categories see it: the Student
  station agreement to Students; the Community Member agreement to Community Members; and,
  for Faculty and Staff, the Community Member agreement's text with its affiliate-application
  clause removed, kept as its own template so the signed record shows exactly what was signed;
  NAF, Q4), the full text, a version identifier, and an effective date. Publishing a
  new version never alters or deletes an earlier one, because signed records point at the
  version signed.
- **FR-22 [Must]** A member signs their access agreements in **one workflow**: the system
  presents every agreement applicable to them (the station access agreement for their category
  and the IT access agreement) in one sitting, and each is read and signed in turn. Each
  agreement remains its own record with its own approval and expiry (FR-25, FR-26), so the
  workflow is a single visit, and the records stay per document. A signature consists of: the
  signer's typed full name, an explicit affirmation checkbox, the timestamp, the signer's account
  identity, the IP address, and the agreement version's content hash. **Minors do not sign
  access agreements, and guardians do not sign them on a minor's behalf.** A minor therefore
  never holds station access or IT access, and is never the person satisfying those parts of a
  slot's viability rule (FR-61) or eligible to view the computer password (FR-33). A guardian
  who holds their own member account signs the agreements for themselves, as any member does.

  > Yes, everyone should sign station access and IT agreements as a single workflow. Minors
  > should not sign these, and their guardians should not sign them for minors. Instead,
  > guardians who have their own accounts may sign them for themselves. — NAF, 2026-09-13

  **One signature awaits approval at a time** (2026-09-22). A member holds at most one signature
  in the awaiting-approval state per agreement version, enforced by the store and not only by
  the page: signing is a single request, and a double-click sends two. A second submission
  changes nothing and says where the first one stands. The states that follow a decision are
  untouched — a declined signature may be signed again, an expired or revoked one re-signed, and
  a new version signed while the old approval stands.

  Nothing about the *act* is lost when a duplicate is refused or collapsed: the audit log keeps
  an `agreement.signed` row per submission, which is the record of what arrived and when.

  > I also got 2 separate notifications for one agreement. — NAF, 2026-09-21, having signed for
  > a member he had just added and found two cards in the queue and two messages about them

  **The queue holds only signatures somebody could act on** (2026-09-23). An account is ended
  four ways — **closed**, **suspended**, **archived**, **deleted** — and a signature belonging to
  an account ended any of them is out of the approvals queue and out of the badge that counts
  it. Approving one from a held URL is refused. The test is whether the account can be used at
  all: in an access group, and able to sign in. Granting access to an account that holds none
  would be granting it to nobody.

  Note that the four do not look alike in the record, which is why the test is the account's
  access and not one flag: closing and suspending empty the groups and leave the account able to
  sign in, archiving takes the sign-in away as well, and deletion does both and empties the
  record besides.

  The signature itself is **kept, not withdrawn**. Three of the four are reversible, so it
  returns to the queue when the member does — though not on restoring alone, because coming out
  of the archive leaves the status as it was and access is given back as a separate, deliberate
  act (FR-125). **Deletion is the one that cannot be undone**, and what the page says of a
  deleted account promises nothing.

  > Note the different mechanisms for ending accounts: there is closing, suspending, archiving,
  > and deleting. Of those, deleting is not reversable. — NAF, 2026-09-23

  It was found on the live site: two agreements awaiting approval for an account ended after
  signing, which the FR-27 check then refused to approve and nothing else would clear.
- **FR-23 [Must]** The system renders each signed agreement to a PDF that reproduces the text as
  signed plus the signature block, stores it immutably, and lets the signer and approvers
  download it.

  **(added 2026-09-20) The document says where it stands and how it got there.** It carries its
  standing three ways: a band in the page margin, repeated on every page; a line under the
  heading in words; and **the record of decisions** (FR-128) as a table — when, what, by whom,
  why. An agreement nobody has decided yet carries no watermark, because there is no standing to
  mark. The club's own mark sits behind the standing as a watermark, drawn as **outlines and an
  image**: this renderer lays rotated text into the text layer glyph by glyph, which threaded
  the word through the signature block for anyone extracting or narrating the file.

  The stored file records **which rendering made it**, not only when: a decision is not the only
  thing that dates a document, and comparing timestamps alone left agreements decided before a
  change carrying the old rendering for ever. It is rebuilt on download rather than on every
  decision, so the nightly expiry job does not render a document per lapsed agreement.

  **It is named for who signed what and when** — surname, first name, callsign, the expiry it
  carries, the agreement — so a folder of them sorts by surname, which is how a roster reads.
- **FR-24 [Must] (added; confirmed by NAF 2026-09-13)** The digital agreement does **not**
  collect or store the University R number. The paper forms do, and the swipe-card request to
  University facilities needs it, but this repository's rules forbid storing rosters tied to
  student IDs. The advisor obtains the R number from University systems at the moment of
  requesting access, outside this application.
- **FR-25 [Must]** A signed agreement enters an approval queue visible to everyone who may approve a signed access agreement, which the Faculty Advisor group holds and a sysadmin holds by being a superuser (§2.1)
  (section 2.3). The approver can approve, setting an expiration date, or decline with a reason
  that is sent to the signer. The default expiration is **the next 1 September**, except that
  an approval dated in August is set to the 1 September of the following year, so no one signs
  in August and expires within weeks. Examples: approved 15 October 2026 or 1 March 2027,
  expires 1 September 2027; approved 20 August 2027, expires 1 September 2028. Configurable per
  agreement type. The shared date means the whole club renews together at the start of each
  academic year. Approval is itself recorded with the approver's identity and timestamp.

  **(added 2026-09-20) The queue is a page an approver can work.** **Approvals** in the sidebar
  carries a badge with the number waiting, the same badge the unread-message count uses.
  **Approve** and **Decline** sit on one row, with the reason box beside Decline, and each card
  links the signed text as a PDF so the approver can read what they are approving without
  finding the member first.

  **A decision can be reversed, and the reversal says why.** Declining is one press from
  approving and there was no way back, so a slip meant asking the member to sign again.
  A decline is turned round from **its own row in the record** (FR-128) while it is still what
  stands and still recent — thirty days, after which a decision nobody corrected was a decision
  — and **a reason is required**. That is what makes it safe: one control was doing two jobs,
  "I pressed the wrong button" and "I have considered this and refuse", and a log that cannot
  tell them apart is what made the reversal feel unsafe. Approving clears the reason it was
  declined for, because that reason no longer describes it, and declining an already-declined
  signature says so rather than recording it twice.

  > we need some way to approve after an accidental decline … "What I would do: keep the
  > reversal, and require a reason for it": Do this, but improve the UI. — NAF, 2026-09-20

  > Let's change it from a default of 1 year to a default of expires Sept 1 of the following
  > year. This will help use to renew everyone at the same time. — NAF, 2026-09-13

  > Anything signed in August should be set for Sept 1 of the next year. I don't want someone
  > signing something in August and only having it be good for less than 30 days.
  > — NAF, 2026-09-13
- **FR-26 [Must]** A signed agreement has the states *signed* (awaiting review), *approved*,
  *declined*, *expired*, and *revoked*. **The viability check (FR-61) uses *approved*.** An
  approval that has reached its expiry date is *expired*, so "approved" already means current;
  the same test serves the reports (FR-31, FR-84) and the computer-password view (FR-33). The system does not track
  whether the University has physically enabled a swipe card; that step is the advisor's, and
  the approval is taken as the record that it was requested.

  > FR-26: Let's not keep track of active, just signed, approved, expired, revoked, declined.
  > It's going to be too much trouble to correctly keep track of active here.
  > — NAF, 2026-09-13

  > The viability check of FR-26 should therefore use "approved" — NAF, 2026-09-13
- **FR-27 [Must]** The Community Member agreement cannot be approved unless the member has a
  `@scranton.edu` email address on file. The University issues that address when the
  Non-Employee Affiliate Application, including HR's background check, has gone through, so
  its existence is the evidence that HR is done, and the system needs no separate checklist
  and records nothing about the check itself. If no `@scranton.edu` address is on file when
  the approver reaches the agreement, the approval form lets the approver enter one there, and
  it is saved to the member's profile as their Scranton email (FR-8) as part of the approval.
  The address is not verified by sending mail to it; the approver is vouching for it.

  **(superseded 2026-09-20, twice in one evening.)** First, the rule now covers **station and
  computer access for everybody**, not a community member's station access alone: the advisor
  approved a member holding no institution address and found that he could. Which credentials
  ask for one is configuration (`credentials_needing_institution_email`).

  Second, and the reason the first was not enough: the address must be one the member has
  **proved**, and the approval page is no longer where an address is vouched for. Typing an
  address at approval added it *unconfirmed*, which walked around the check that refuses an
  address already confirmed to somebody else — so one member's address became evidence about
  another. See §2.6 for what counts as proof. The override is unchanged in substance and is now
  the only door: an officer confirms the address on the member's own page (FR-126).

  > Maybe we should require a *confirmed* scranton.edu address for access agreement approvals.
  > … sysadmin can manually confirm an email address if needed as an override. — NAF, 2026-09-20

  > We will know the HR's confirmation is active once the community member gets a
  > scranton.edu email address. So, require a scranton.edu address for community member
  > agreement approval. If one is not already on file, let the approver add one at the time of
  > approval. — NAF, 2026-09-13

  > This requires a background check that HR takes care of. I do not know exactly what
  > background check is run, so you do not need to specify PA State Criminal Background Check.
  > — NAF, 2026-09-13

  **(superseded again 2026-09-22.)** The proved address is now required **to sign**, not only
  to approve. The agreement page offers no sign form to a member without one and says what is
  missing; the sign POST is refused as well, so the page is a courtesy rather than the control.
  Approval keeps the same check behind it, for a signature that predates the address being
  unproved or removed.

  The rule is unchanged in substance — the same credentials, the same proof (§2.6), the same
  officer override. What changed is when it is asked. Asking at approval let a member sign,
  wait, and then be told of a thing they could have fixed before starting, and it left the
  approver holding a queue of signatures none of which could be acted on.

  > We should require the applicant to confirm their [institution] account before they can even
  > sign any of these agreements. That will make the rest of the process more straightforward.
  > — NAF, 2026-09-22
- **FR-28 [Must]** Approvals expire on their date. Thirty days before, the member (and guardian)
  receives one notice covering every agreement of theirs that is about to expire, encouraging
  them to sign in and re-sign all of their agreements in one visit, with a link to the page
  where they do it; a second notice goes on the expiry date itself. Because the default expiry
  puts the whole club on the same date, the approvers receive a single summary listing everyone
  due, at 30 days and again at expiry, and the re-sign queue is built to be worked through in
  bulk. An expired credential no longer satisfies slot viability.

  > The system should automatically notify people 30 days before their IT and Station Access
  > agreements expire. They should be encouraged to log into the system and re-sign all of the
  > agreements. — NAF, 2026-09-13
- **FR-29 [Should]** An approver can revoke an approval at any time with a reason. The
  system notifies the member and flags every future slot whose viability depended on it.
- **FR-30 [Should]** When a new agreement version is published, the publisher chooses whether
  existing approvals remain valid until their own expiry or all signers must re-sign by a date.
- **FR-31 [Must]** Reports (section 3.9) list who currently holds station access and IT
  access (approved and unexpired), with expiry dates, and who is approaching expiry.
- **FR-32 [Must]** A sysadmin **or a faculty advisor** can set the shared W3USR computer
  account password and its effective date, from **Advisor tools › Set the computer password**.
  The advisor answers to the University for station access, which is the same standing that
  makes them the approver of the agreement the password goes with; before 2026-09-20 it was a
  sysadmin's alone and the page had no way in but a typed address (*"There needs to be a UI
  entry point for the faculty advisor and above to rotate this."* — NAF, 2026-09-20). The system stores it encrypted at rest and shows it in the interface only.
  It is **never** included in an email or other message: the agreement the viewer signed says
  "I will not share the password with others or write the password down on paper," and mail is
  both.
- **FR-33 [Must]** A member whose IT-access agreement is approved and unexpired can view the
  current password after **confirming it is them** (§2.6): a password or a passkey, on the one
  Confirm Access screen the whole site uses, asked for **every single view**. Each view is
  written to the audit log (FR-92) with the viewer and time.

  The page carries its own way in, rather than being reachable only from the rotation notice
  (*"I want that to be straightforward and simple."* — NAF, 2026-09-20): **Computer password**
  in the sidebar for anybody holding the credential today, and **See the computer password**
  beside the approved agreement on Agreements. A member without the credential is offered
  neither, and the page refuses them whatever they type.
- **FR-34 [Should]** On rotation, the system notifies every member with current IT access that
  a new password is in effect and that they must view it in the application. When the previous
  password's holders include people whose IT access has since expired, the rotation notice to
  the sysadmin lists them, since the point of rotating is to cut those people off.
- **FR-35 [Could]** The Computer Account Usage Agreement references a University-approved
  software list "on the back of this agreement". The template supports an appendix, kept
  current by a sysadmin, and the rendered PDF includes it.

### 3.4 Events

Verbatim:

> So, one thing it should be able to do is allow for the scheduling of events, including
> contests. It should have the ability to allow a club officer or site administrator to import
> contest information from https://www.contestcalendar.com/, or to create their own custom event
> or contest. The table of data https://www.contestcalendar.com/ provides for each contest is a
> good starting point for what each event in our database should have. Events should be able to
> be duplicated so that an existing or past event can be used as a template.

- **FR-36 [Must]** Officers and sysadmins can create an event by hand or by import. An event
  has a type (contest, special event, outreach, work party, other; configurable), a title, a
  description, one or more **operating periods** (FR-38), a time zone for display (default the
  club's, `America/New_York`), one or more locations and positions (FR-51), one or more
  captains, an optional link to rules, a **preferred license class** (the class the captain
  wants the control operator to hold; below it a slot is viable with a warning, FR-61; the Mentor
  role's default requirement, FR-122), and the contest fields of FR-37 where relevant. *(Until
  2026-09-15 this was a minimum class that made lower-class slots not viable.)*
- **FR-37 [Should]** Contest events carry the fields the WA7BNM Contest Calendar publishes for
  each contest, verified against the site on 2026-09-12: status, geographic focus,
  participation, awards, mode, bands, classes, max power, exchange, work stations, QSO points,
  multipliers, score calculation, log submission (email, upload URL, postal address), log
  deadline, rules URL, Cabrillo name and aliases, and the calendar's own reference number. All
  are free text except the reference number and the URLs. They inform the know-before-you-go
  text (FR-77) and are otherwise for people to read.
- **FR-38 [Must]** An event has one or more operating periods, each a UTC start and end.
  Contests with an overnight break (the Pennsylvania QSO Party runs 1600Z to 0400Z Saturday
  into Sunday and again 1300Z to 2200Z Sunday) are two periods. Slots are generated within
  periods (FR-46). All times are stored in UTC and displayed in UTC and in the event's display
  zone side by side.
- **FR-39 [Must]** An event can carry **operating-time limits**: a maximum number of on-air
  hours per calendar day (UTC or local, selectable), a maximum total for the event, and a
  minimum break length that counts as off time. School Club Roundup needs all three: the ARRL
  rules say a station "may operate no more than 6 hours out of 24 and may not count more than
  a total of 24 hours of the 107 hour event," and "clearly marked breaks of at least 10 minutes
  may be taken and are not counted towards total operating time." The schedule-health check
  (FR-62) reports when the scheduled slots exceed a limit. Limits are advisory: the system warns
  and never refuses, because the club may schedule setup or listening time that does not count.
- **FR-40 [Must]** **Import from the WA7BNM Contest Calendar.** An officer pastes the URL or
  reference number of a `contestdetails.php?ref=NNN` page. The system retrieves the page,
  populates FR-37, and proposes operating periods from the listed dates, including the
  `A and B` form the calendar uses for split contests (`1600Z, Oct 10 to 0400Z, Oct 11, 2026
  and 1300Z-2200Z, Oct 11, 2026`). The officer reviews and corrects every field before saving;
  the import is a starting point, never authoritative. The record keeps the source URL and
  retrieval time. **Constraint**: retrieval is user-initiated, one page per import, and cached;
  the calendar publishes an iCalendar feed as its machine-readable surface and its detail
  pages are copyrighted. The advisor is writing to WA7BNM (Q11); meanwhile a lightweight
  prototype of the retrieval and parsing may be built ahead of the stack decision, tested
  against the club's 2026–27 events (CQ WW RTTY, CQ WW SSB, ARRL DX SSB, November
  Sweepstakes, CQ WPX RTTY and SSB, ARRL Rookie Roundup), so that FR-37's field list and
  FR-38's period parsing are grounded in real pages before anything is built on them.

  > I will write to him, but you can still prototype a lightweight mechanism of retrieving
  > contest details now. — NAF, 2026-09-13, Q11
- **FR-41 [Should]** Import can also read the calendar's iCalendar feed to offer a pick-list of
  upcoming contests, so the officer does not have to find the reference number by hand.
- **FR-42 [Must]** Any event can be **duplicated**. The copy carries every field and the slot
  structure (roles, capacities, eligibility rules, know-before-you-go text) and none of the
  sign-ups; the officer supplies new dates and the slots shift with them. The copy records
  which event it came from.
- **FR-43 [Should]** For an imported contest, "create next year's" is a one-step duplication
  that re-reads the calendar for the next listed date.
- **FR-44 [Must]** An event has a lifecycle: *draft* (visible to officers and captains only),
  *published* (visible to members; sign-ups open per FR-54), *locked* (visible; no member
  changes to sign-ups), *completed*, *canceled*. Canceling notifies everyone signed up.
  **Locking is optional.** A captain locks an event when they want the roster frozen (the
  night before a contest, say, so that a late cancellation goes through them); an event that
  is never locked goes from *published* to *completed* directly. *Completed* is set by a
  captain or officer, or automatically once the last slot has ended, whichever comes first.
  Publishing is an explicit action by an officer or captain, recorded with who and when, and
  offers an announcement to members at that moment (the FR-80 opening announcements cover each
  role's opening, and this one covers the event becoming visible). Visibility and sign-up are
  separate switches: a published event may have every role still closed, so members can see
  what is coming before anything opens. A published event can return to *draft* only while
  no one has signed up; once anyone has, the only way off the schedule is *canceled*, so no
  member's commitment disappears without notice.
- **FR-45 [Should]** Events can be marked as recurring for display purposes (the club's weekly
  net, monthly meeting) without slots; these appear on the calendar and have no roster.

### 3.5 Time slots

Verbatim:

> Events should have the ability to have time slots that people can sign up for. When an event is
> first created, such as from a contest on https://www.contestcalendar.com/, the app should offer
> to automatically create timeslots that match the contest requirements. For instance, if the
> contest starts at 1800 UTC Friday night and goes until 2200 UTC Sunday night, the app should
> offer to automatically create 1 hour time slots throughout the whole weekend from 1800 UTC
> Friday night and goes until 2200 UTC Sunday night. There should also be the option of having
> pre- and post- event time slots to allow for setup and breakdown. Some contests and events do
> not let you operate through the night... I think the PA QSO party is an example of this. Or,
> they may restrict how many hours the station can be active each day throughout the event...
> School Club Roundup is an example of this. We need to account for this somehow.

- **FR-46 [Must]** On creating an event with operating periods, the system offers to generate
  slots: a slot length (default 60 minutes; 30, 90, 120 selectable), aligned to each period's
  start, filling each period, with a final short slot if the period length is not a multiple.
  The officer can accept, edit, or skip the offer. Slots can be added, removed, split, merged,
  and re-timed by hand afterwards.
- **FR-47 [Must]** An event can carry **non-operating slots** alongside its operating ones:
  setup, breakdown, training, equipment pre-check, post-event analysis, and whatever else the
  club needs, from a configurable list of kinds **(portability)**. They can sit before the
  first operating period, after the last, or in a gap between periods (a training session in
  the overnight break of a two-period contest, for example). The generator offers setup before
  and breakdown after by default, of chosen length and count; a captain adds the others by
  hand. Non-operating slots do not count toward FR-39 operating-time limits, and each kind has
  its own viability rule (FR-61): the default requires one person with station access and
  nothing else, a kind that meets away from the station can require nothing at all, and the
  rule is editable per kind.

  > For FR-47, setup and breakdown are only two types of pre- or post- event slots. There
  > might also be training, equipment pre-checks, post-event analysis, etc.
  > — NAF, 2026-09-13
- **FR-48 [Must]** For events with a per-day operating limit (FR-39), the generator asks the
  officer which hours on each day the club intends to operate (School Club Roundup runs
  Monday 1300Z to Friday 2359Z; the club will pick perhaps 1500Z to 2100Z each weekday) and
  generates slots only in those windows. The club chooses the hours; the system checks them.
- **FR-49 [Must]** Each slot has capacity per **role**. The roles are *operator*, *mentor*, and
  *observer*, each with a maximum count (0 to disable the role for that slot). Event-level
  defaults apply to generated slots and can be overridden slot by slot.

  > For each time slot that people can sign up for, they can sign up as an operator, mentor, or
  > observer. We should be able to limit the number of available operator, mentor, or observer
  > slots on an event-by-event and even slot-by-slot basis.

- **FR-50 [Should] (portability)** The role list is configuration; W3USR ships with the three
  above. Roles carry a flag for whether they count as "on the air" for the viability rule.
- **FR-51 [Must]** An event has one or more **locations**, and each location has one or more
  **positions**; every slot belongs to a position. A location is a place (the club station, a
  field site, a scout camp for JOTA, a member's home station in a distributed multi-operator
  entry) with its own name, directions, and know-before-you-go text (FR-77). A position is an
  operating station at that location (*Run*, *Multiplier*, *Satellite*, *VHF*). The default
  event has one location, the club station, with one position, and a captain adds more.
  Because the credentials a slot needs depend on where it is, **each location carries its own
  viability rule** (FR-61): the club station requires station access and IT access; a field
  site or a member's home requires neither, and may require something of its own (a key
  holder, a site lead) expressed as a credential type (FR-18). The roster (FR-65) groups by
  location and shows positions as parallel columns; reminders (FR-72) name the slot's location.
  A location that is a private residence shows its address only to people signed up there and
  to captains, officers, and sysadmins, per section 4.2.

  > Q12: Yes, we should support multiple positions and even locations. — NAF, 2026-09-13
- **FR-52 [Should]** A captain can mark a slot as *closed* (not bookable, shown grayed) and as
  *canceled* (removed from the schedule with notice to anyone signed up).

### 3.6 Eligibility and sign-ups

Verbatim:

> We should be able to designate when categories of people can sign up for certain slots. For
> instance, we might initially open Operator slots to students, while mentor slots might be
> open to all members with a certain minimum license class.

- **FR-53 [Must]** Each role in each slot has an **eligibility rule**, defaulted at event level
  and overridable per slot, composed of: allowed member categories; a license class requirement
  (or none); required credentials (from FR-18, any combination); whether minors may sign up; and
  an **opening schedule** (FR-54). A member sees only the roles they are eligible for, with the
  reason shown for roles they are not.
- **FR-122 [Must] Role defaults.** Club configuration carries a default eligibility per role, used
  wherever an event has set none: for W3USR, **Mentor** requires a valid amateur license of any
  class (the event's preferred class is advisory and produces the FR-61 warning, so that a
  Technician may still mentor); **Operator** and **Observer** require nothing, so an unlicensed student may take
  Operator and operate under the mentor as control operator (FR-63, §97.115(b)). Station and IT
  access are viability requirements on the slot (FR-61), carried by whoever in it holds them,
  never a condition of any role.

  > only ham radio license should be required for mentor. Operator, mentor, or observer could carry
  > station and IT access. — NAF, 2026-09-15
- **FR-54 [Must]** The opening schedule belongs to a role, so each role in an event opens on
  its own terms: for example, mentor and observer roles open to every member as soon as the
  event is published, while operator roles open to Students first and to everyone on a later
  date the captain sets (or never, if the captain prefers to hand out the remaining operator
  slots by hand). The schedule is a list of (date-time, audience) pairs per role. The system
  sends the announcement of each opening (FR-80) automatically if the captain enables it.
- **FR-55 [Must]** An eligible member signs up for a slot in a role in one action, and can
  select a run of consecutive slots at once. A guardian does the same for a minor.
- **FR-111 [Must]** A member holding a slot can change their role in it (operator to mentor,
  mentor to observer, and back) at any time before the cancellation cutoff (FR-56), provided
  they are eligible for the new role (FR-53) and it has capacity (FR-49); inside the cutoff,
  the change goes through with the captains notified, as a late cancellation does. The change
  is one action, with no gap in which the member holds no place; the roster and the slot's
  viability and control-operator designation (FR-61, FR-63) update at once. **Before the
  change is made**, the system evaluates what it would do to the slot and, if the slot would
  become *not viable* or *at risk* (FR-62), tells the member so in plain terms ("you are the
  only licensed operator in this slot; if you switch to observer it cannot run") and asks them
  to confirm or stay. The same warning applies to canceling a sign-up (FR-56). If they go
  ahead, a captain is told. Captains can change a member's role on their behalf (FR-58). A
  guardian does the same for a minor.

  > People should be able to change from operator to mentor to observer, if they are eligible
  > to do so. — NAF, 2026-09-13

  > If this happens, you could warn the user before they make that switch. Then they might
  > decide to stay as an operator. — NAF, 2026-09-13

- **FR-113 [Must]** **Check-in.** A member checks in when they arrive for a slot, from "my
  schedule" (FR-59) on their phone or any signed-in browser, from 30 minutes before the slot
  starts (configurable per event) until it ends. **Checking in must be very easy**: when a
  member is inside the window for a slot they hold, the first thing they see on signing in, and
  the top of "my schedule", is a single large **Check in** button for that slot; one tap, no
  further page, no confirmation dialog. The same button appears on the browser notification
  (FR-114) where the platform allows an action there. A check-in records the time. The roster shows
  a sign-up's state as *signed up*, *confirmed* (FR-72), or *checked in*, so during the event
  the roster is also the attendance board. Captains can check a member in on their behalf; for
  a minor, a guardian or a captain checks them in, and the check-in records which designated
  responsible adult (FR-64) is present. If a slot has started and a confirmed person has not
  checked in within 15 minutes (configurable), the captains get one notice naming them. Check-in
  times feed the participation report (FR-86), which then distinguishes scheduled from actual
  attendance. There is no check-out; the slot's end is taken as the departure unless the member
  cancels the rest of a run of slots.

  > Members should check in when they arrive at their time slot. They can check-in up to
  > 30 minutes early. — NAF, 2026-09-13

  > The checkin mechanism must be very easy to do. — NAF, 2026-09-13
- **FR-124 [Should] Hours for a course.** Check-in time is recorded (FR-113). A member who
  checked in is credited with the slot's full length by default; a captain can mark a **no-show**,
  which removes the credit. Officers can view and export, per entry-link label (the course, FR-119),
  each member's slots, check-in times, and credited hours, for the instructor who set the
  requirement.

  > let's just record event check-in time and report that to the professor. By default, student
  > will be given full credit for the slot. — NAF, 2026-09-15

- **FR-125 [Must] Archive a former member.** A faculty advisor or a sysadmin archives a member
  who has left, with a short reason kept beside the record. Archiving keeps everything: name,
  callsign, addresses, phone, participation, signed agreements. It ends access (the account is
  set to No access and stops authenticating), takes the person out of the member directory and
  out of every message audience, and puts their record in the **archive**, a page only a faculty
  advisor or a sysadmin can read by narrowing the members list to it. Reading those rows is
  written to the audit log, because they hold contact details for people who are no longer
  around to be asked. **An archived account is never one somebody can still use**, so archiving
  an account that is still open **closes it in the same act**: filing a member who has left
  involves no suspension, which is a decision about conduct rather than a departure.

  **The control is offered only once the account is closed or suspended** (2026-09-20), so the
  page asks for the two steps in order even though the service behind it can do both:

  > The option to Archive should only appear for accounts that are already Closed or Suspended.
  > — NAF, 2026-09-20

  Archiving is a flag beside the status rather than a status of its own (FR-13a), so
  taking a record out of the archive returns it untouched, **still closed**, and letting the
  person back in is a separate, deliberate act (FR-91). Archiving is refused for a guardian with
  a minor still linked, for the last account that can run the site, and for the archiver's own.

  > Faculty Advisors and above should be able to Close and archive accounts without suspending.
  > Only sysadmins should be able to delete. — NAF, 2026-09-19 This is what the club does instead of deleting
  people; FR-118's deliberate deletion remains for the case where a record must actually go.

  > I don't really like the automatic deletion. Instead, can we have a method to archive
  > members? Only faculty advisors and above can view the archive. — NAF, 2026-09-17

- **FR-114 [Could]** A browser notification (FR-112) 30 minutes before each slot the member
  holds, opening the check-in.
- **FR-110 [Must]** A sign-up carries an optional free-text **note to the captains** ("I will
  be running 10 minutes late", "I need to leave 15 minutes early", "first time on CW"),
  entered at sign-up and editable by the member afterwards. Notes are visible to the event's
  captains, officers, and sysadmins, on the roster beside the sign-up and in the slot's
  detail; other members do not see them. A slot with a note shows a marker on the roster so
  captains notice without opening each one, and a note added or changed inside the 48 hours
  before the slot is included in the captains' at-risk digest (FR-73) so a late arrival is
  known before it happens.

  > People should be able to add notes visible to team captains when they sign up for slots,
  > so they can say things like "I will be running 10 minutes late" or "I need to leave 15
  > minutes early", etc. — NAF, 2026-09-13
- **FR-56 [Must]** A member can cancel their own sign-up up to a configurable cutoff before the
  slot (default 24 hours). Inside the cutoff, cancellation still works but is flagged *late*
  and the captains are notified immediately. Cancellation always tells the captains.
- **FR-57 [Should]** When a role in a slot is full, an eligible member can join a **waitlist**.
  If a place opens, the first waitlisted person is offered it by message and has a configurable
  window to accept before it passes to the next.
- **FR-58 [Must]** Captains, officers, and sysadmins can add, move, or remove any sign-up, with
  a notice to the person affected. Removing somebody else's sign-up is confirmed on its own page
  first, which names the slot, warns where the slot stops being viable without them, and
  **requires a reason**: the notice tells the member why, rather than only that it happened.
- **FR-59 [Should]** A member sees "my schedule": every slot they hold across all events, with
  an iCalendar feed URL they can subscribe to from a phone or desktop calendar **(added)**: the
  cheapest possible reminder channel, and it works offline.

  **The address is a key on the account**, generated once and shown unchanged every time. It was
  a signed string, and a signature carries a timestamp, so the address differed on every page
  view: a member could not tell a fresh address from one that had leaked, and every view left
  another live credential behind. A key can also be **replaced**, which the page offers behind a
  confirmation: the old address stops working at once, and anything subscribed to it stops
  receiving. Addresses handed out before the key existed are still accepted, so no subscription
  made earlier quietly stops.

  > Is this calendar address supposed to change every time I reload the page? It does, but I
  > feel like it shouldn't. — NAF, 2026-09-19
- **FR-60 [Could]** A member can record a **preference** without committing to a slot ("I could do any
  two hours Saturday afternoon"), which captains see as they fill gaps. Deferred unless captains
  ask for it.

### 3.7 Roster and coverage

Verbatim:

> When we look at the roster page for an event, we should quickly be able to see who is signed
> up for when, and where there are missing slots. In order for a time slot to run, it must have
> at least one person with a valid ham radio license, one person with swipe card access to the
> station, and one person with a currently approved IT agreement. This can be held by one person,
> or it can be two separate people (i.e. one license amateur working with a faculty member who is
> unlicensed but has swipe card access.) On an event by event basis, we shoud be able to specify
> the minimum license class required.

- **FR-61 [Must]** A slot is **viable** when, among the people signed up in it, the event's
  viability rule is satisfied. W3USR's default rule: at least one person in an on-air role holds a
  valid amateur license of **any class**; at least one person holds an *approved* station access
  agreement; at least one person holds an *approved* IT access agreement (FR-26). One person may
  satisfy all three, or three people one each. When no licensee in the slot meets the event's
  **preferred** class (FR-36) the slot is viable **with a warning** that names the class present
  (*Covered · below preferred class (T)*). *(Amended 2026-09-15; the class had been a minimum.)*

  > I think a slot that has any license class is viable. But, those below the preferred class
  > would carry a warning. — NAF, 2026-09-15 The rule is expressed over credential types (FR-18), is set per location (FR-51)
  with the club station's rule as the default, and is editable per event
  **(portability)**.
- **FR-62 [Must]** Each slot displays one of: *Open* (no one signed up; the word invites), *Needs
  …* (people signed up but the rule fails, naming the missing credential as what the slot needs),
  *Covered*, *Covered · below preferred class (X)* (FR-61), and *Covered* with a note when it
  depends on one person (if they cancel, it fails). *(Reworded 2026-09-13 from empty / not viable
  / viable / at risk so that a newcomer reads an invitation, not a verdict.)* A slot also shows
  *over limit* when it would push the event past an FR-39 operating-time limit. Status is
  conveyed by icon and text as well as color, in a color-blind-safe palette. The same holds
  everywhere else color would otherwise carry a meaning on its own: each of the four levels of
  feedback carries its word (**Done**, **Note**, **Careful**, **Problem**) as well as its tint,
  and a destructive link is underlined rather than left to be recognized by being red.
- **FR-63 [Must] (added; FCC Part 97)** For each viable slot, the roster names the **control
  operator**: the licensed person whose license class governs what the station may do during
  that slot. Part 97 requires a control operator for every transmission and limits the station
  to the control operator's privileges (§97.7, §97.105(b)); unlicensed participants may speak
  under the control operator's supervision as third parties (§97.115(b)(1)). (Citations
  verified against the current CFR text on 2026-09-13.) The default is the
  highest-class licensee signed up in an on-air role; a captain can change it; the person
  named is told in their reminder. This makes the dictation's "minimum license class" concrete:
  it is the class the control operator needs for the bands and modes the event uses.
- **FR-64 [Must]** When a guardian signs a minor up for a slot, they designate one or more
  **responsible adults** who will accompany the minor for that slot: name, email, and phone,
  picked from adults the guardian has named before or entered fresh; a member can be picked by
  name. A responsible adult occupies no place in the slot and is not counted toward its
  capacity or its viability rule. A minor's sign-up with no responsible adult designated makes
  the slot *not viable*, and the status text names the minor. Captains can edit the
  designation on the guardian's behalf.

  > I don't think the responsible adult accompanying the minor needs to take up a "slot".
  > Instead, […] the guardian should be able to designate responsible adult(s) that will be
  > accompanying the minor for each slot. — NAF, 2026-09-13

- **FR-109 [Must]** Converting a minor's account to an adult's is a manual action by anyone who
  may convert a member's account at 18, which the Faculty Advisor group holds (§2.1), taken when the member or a guardian reports that
  the member has turned 18. It clears the under-18 flag, ends the guardian links (kept in
  history), makes the account self-managed, and issues a one-time temporary password (FR-7) or
  a reset link so the member sets their own credentials. Guardians are notified. Audited.

  **The flag is never typed on a member's page.** It is set on the invitation (§2.4) and cleared
  here, and the conversion is a one-way door: an adult account is not turned back into a minor's.

  > once an account has been converted to adult, it cannot go back to Under 18. Removing this
  > will avoid us having to debug a workflow to convert an account backwards. — NAF, 2026-09-20

  > We are not storing any DOBs in this system. So, when the minor turns 18, they need to talk
  > to a faculty advisor who can then manually convert the minor account into an adult
  > account. — NAF, 2026-09-13
- **FR-65 [Must]** The **roster page** for an event shows every slot in time order, grouped by
  day and, where an event has more than one location, by location, with position columns
  (FR-51), each person's name (in the form FR-67
  allows the viewer to see), role, and compact credential badges (license class, station
  access, IT access, control operator), the slot's status, and a filter for "problems only".
  Times show in UTC and the event's display zone. The page works at phone width and has a
  print layout.
- **FR-66 [Must]** An **event coverage summary** at the top of the roster and on the event list:
  slots total, viable, at risk, not viable, empty; hours scheduled against each FR-39 limit;
  and the number of unconfirmed sign-ups in the next 48 hours. On the page it is headed
  **Coverage**, and the cross-event page is **Upcoming coverage**: the word matches **Covered**,
  which is what a slot with enough people already says on every roster.

  > "Upcoming health" sounds too medical. Is there a better term than "health"? — NAF, 2026-09-20

  The dictation's own phrase was "schedule health", and it is kept as he said it where his words
  are quoted; the pages use the club's word for the thing they show.
- **FR-67 [Must]** On rosters, members see each person's **short name**: first name (the
  preferred name where one is set) and callsign, or first name and last initial for a person
  with no callsign; then the **license class in parentheses**: N, T, G, A, E for a person; C, R,
  or M for a club, a RACES station, or a military recreation station, which the FCC gives no
  operator class because it issues one to a person only; U for none. `Nathaniel W2NAF (E)`,
  `Nathaniel F. (U)`, `W3USR Club (C)`; and their role. Which of the three a station is comes
  from the applicant type on the FCC record (EN24 in its file, FR-14). Captains and officers see the full
  name with the same suffix. A Provisional member (FR-121) sees no names but their own, and a
  count by class per slot.

  > just do Nathaniel W2NAF (E) — NAF, 2026-09-15; earlier the same day: "This will let us quickly
  > assess what the license class of the slot is. I think it could also provide incentive for
  > people to upgrade to see their designation increase."
 Full names, phone numbers, and email addresses are visible
  to captains of that event, officers, and sysadmins only. The short name is the form used
  wherever a member sees another member: the roster, the control operator's name (FR-63),
  the list of slot-mates in a reminder (FR-72), and any directory (FR-13). For a
  minor on the roster, those same people can open the minor's name to see the responsible
  adult(s) designated for that slot with their email and phone, and the minor's guardian(s)
  with name and contact details. Members signed up in the same slot as the minor see the
  responsible adults' names and phone numbers too, so the people on site know who is
  accompanying the minor; guardian details stay with captains, officers, and sysadmins
  (NAF, Q17).

  > On Rosters, only event captains, officers, and above can see full names and contact
  > details. Members can only see First Name and Call Sign (Or last initial if no call sign).
  > — NAF, 2026-09-13

  > On the roster, we should be able to click the minors name and see who is accompanying,
  > along with their email and telephone number. That display should also show the guardians
  > name and contact info. — NAF, 2026-09-13

- **FR-68 [Should]** A cross-event view for officers: every event in the next N weeks with its
  health summary, so that a quiet Tuesday-evening problem is seen on Tuesday.

### 3.8 Communications

Verbatim:

> People who sign up for slots should get reminder emails 24 hours before their slot takes place
> and ask them to confirm. The reminder email should provide all of the important
> know-before-you-go information, as well as who to contact (the event captains(s)) in the event
> of an issue. Event captains and people who sign up for slots should receive a warning email and
> notification in the event their time slot is in danger of being canceled because we do not
> have the correct combination of licensed people and people with station access.

> There should be a way for event captains, club officers, and sysadmins to quickly evaluate the
> schedule health of an event, as well as contact all (or a subset of) people signed up for the
> event. Announcement emails can come from ops@w3usr.org. Replies can go to the event captains,
> person sending the message, and w3usr@scranton.edu.

> The server must be able to send email notifications from ops@w3usr.org. Possibly also text
> messages and push notifications. Push notifications definintely when we develop a mobile app.

#### 3.8.1 Email independence

Added 2026-09-13 at the advisor's direction, after the decision to self-host outbound mail
made it likely that reliable delivery would take time to establish:

> Let's add to the requirements some route that the system is still useful even if email
> breaks. I can see getting the outbound email going could possibly take some time if I have
> to deal with waiting for domains to get white listed or otherwise figuring out how to make
> sure things don't show up as spam.
>
> So, no action should absolutely require email. For instance, For the invite process, the
> system can show the officer creating the invite an invite link and text that could be
> manually mailed to a person.
>
> Also, there should be a "forgot username or password" link on the front page. That will of
> course require email to work.

- **FR-103 [Must]** No action in the system requires an email to be delivered. Every flow that
  sends a message also has a path inside the application that reaches the same end, and a new
  feature that sends a message adds its own row to this table before it ships.

  | Flow | The message | The email-free path |
  |---|---|---|
  | Invitation | Invitation link | Issuer sees the link and a ready-to-send text (FR-104) |
  | Application completed | Welcome to the member; notice to inviter and officers | The member is simply in; officers see new members on the member roster (FR-87) |
  | Forgotten password | Reset link (FR-107) | Sysadmin issues a temporary password in the interface (FR-7) |
  | Slot reminder and confirmation | Reminder with confirm link (FR-72) | "My schedule" shows the slot, its details, and confirm / cannot-make-it buttons (FR-59) |
  | At-risk warning | Warning (FR-73) | Roster status and health summary (FR-62, FR-66); in-application notifications (FR-108) |
  | Announcement | Bulk message (FR-75) | Visible in each recipient's "my messages" (FR-82); officer can export the recipients and body to send from their own mail client (FR-106) |
  | Agreement submitted, approved, declined, expiring | Notices (FR-76) | Approver queue and the member's agreements page show the state; expiry countdown on the profile |
  | Computer password rotated | Notice (FR-34) | Banner for eligible members on sign-in |
  | License expiring | Notice (FR-17) | Banner on the member's profile |
  | Cancellation of a slot, event, or sign-up | Notice (FR-74) | "My schedule" and the roster reflect it immediately; notification (FR-108) |
  | Check-in (FR-113) | none; it is an in-application action | "My schedule", or a captain on the member's behalf |

- **FR-104 [Must]** When an invitation is created, the issuer is shown the invitation link and
  a ready-to-send text (who is inviting, to what, the link, its expiry, and the club contact),
  each with a copy button, so the issuer can deliver it by their own email, a message, or in
  person. The link is the same single-use, expiring token whether the system or the issuer
  delivers it. The invitation record shows whether the system's own email went out, so the
  issuer knows when delivery is theirs to do.
- **FR-127 [Must]** Every message the site sends carries a **`Date:` header in the club's own
  time zone**. The library's default writes `-0000`, which RFC 5322 defines as "no information
  about the local time zone", and a mail client is then free to show the time in whatever zone
  it chooses: the same message read in two mailboxes was stamped four hours apart.

  > The emails that got sent to my scranton.edu account are showing up timestamped in UTC, while
  > gmail is in local. — NAF, 2026-09-20

  A client still displays in whatever zone its reader has configured, which is as it should be;
  what changes is that the club now says when it sent, rather than declining to.
- **FR-128 [Must] The record of what has been decided about access.** Every act that changed
  whether somebody holds a credential is kept in the order it happened: approved, approved after
  a decline, declined, revoked, expired, and superseded by a new version. Each carries who did
  it — frozen as a label, so a decision outlives the account that made it, and a scheduled job
  reads as *system* — when, the reason given, and the expiry an approval set.

  > I think we need a searchable, filterable, sortable log on this page of what approval actions
  > have been taken. — NAF, 2026-09-20

  **It is its own record rather than a view of something else.** The signed agreement carries
  only the latest decision, so approving after a decline overwrites the decline and the pair
  that matters most reads as one approval. The audit log (FR-92) names its subject by identifier
  with no key to join on, holds no per-agreement row for an expiry, and is a sysadmin's to read,
  while the person who works the approvals page is the faculty advisor.

  **It is shown on the approvals page**, to whoever may approve: searchable by member, callsign
  or agreement, filterable by action and by credential, sortable on every column, paginated, and
  exportable as CSV that carries the search, the filters and the sort. Rows written before the
  record existed are seeded from the state each agreement was in, and say so; the steps before
  that are not recoverable.
- **FR-105 [Must]** A sysadmin setting, **email delivery: on / off**, audited. When off, the
  application composes and records every message exactly as it otherwise would, marks it
  *not sent (email off)*, and shows it in the recipient's "my messages" and in an officer-visible
  outbox. Nothing is held for later sending: a reminder delivered a day late is worse than
  none, and the in-application copy is already there. When on, each message's state (sent,
  failed) is recorded and failures appear in the outbox. The current mode is visible to
  officers on the dashboard, so they know when delivery is theirs to do.
- **FR-106 [Must]** When composing an announcement, an officer or captain can, before sending or
  without sending it, copy the resolved recipient list as a comma-separated address list
  (for the BCC field of their own mail client) and the message body. The announcement is still
  recorded per FR-75, marked *sent outside the system*. This shows addresses to people who may
  already see them (section 2.5) and to no one else.
- **FR-126 [Must] Somebody else's addresses.** An officer may **add** an address to another
  account and **confirm** one (the waiver that keeps signing in from depending on mail arriving,
  FR-120). Taking an address off an account, taking its confirmation away, or turning its club
  mail off is a **sysadmin's**: those are the member's own settings, and an officer who needs to
  shut an account out suspends it (FR-91).

  > They should not be able to stop an email address from signing them in, or turn off a users
  > club email... Users can adjust email settings in their own accounts. — NAF, 2026-09-19
- **FR-107 [Must]** The sign-in page carries a **"Forgot your password?"** link, reaching a page
  headed **Password reset**. It does not offer to recover a username, because an account has
  none: the account is its own key and any confirmed address signs it in (section 2.6). The
  member enters an address they have confirmed on their account. If it matches, reset
  instructions go to that address; an address merely typed into a profile moves nobody's
  password, which is the same rule that governs signing in (section 2.6). The page's response
  is the same whether or not a match exists, so the form cannot be used to discover who has an
  account. This path needs working email; when email delivery is off (FR-105), the link leads
  to a page saying that resets are done by a club officer, with the club contact, and the
  sysadmin uses FR-7.
- **FR-108 [Should]** In-application notifications: an unread-messages indicator and a dashboard
  banner for anything that would otherwise be a warning email (a slot at risk, an agreement
  expiring, a rotated computer password). The in-application half of FR-73 and FR-76.

  The banner **summarizes and does not recite** (2026-09-22). It carries the counts the sidebar
  badges carry — what is waiting for this reader's approval, and how many messages are unread —
  and no subject lines. It listed every unread notice in one sentence and counted only the five
  it had room for, so a reader with eight unread was told there were five, and neither number
  matched either badge.

  > "5 unread notices" is the wrong number. … The Notices box on the Hello page should just
  > correctly summarize the number of messages/approvals that need review, and should not list
  > all of them in a single sentence as it currently does. — NAF, 2026-09-22

#### 3.8.2 Sending

- **FR-69 [Must]** All system mail is sent from `ops@w3usr.org` (configurable, **portability**)
  with a display name naming the club. Transactional mail (invitations, resets, reminders,
  warnings) has `Reply-To` set to the club address; announcements have `Reply-To` set to the
  sender, the event's captains, and the club address.
- **FR-70 [Must]** Every message to a member is delivered to every address on the account whose club-mail switch
  is on, confirmed or not. Every message to a minor is delivered to the guardian's address(es), with the
  minor's own address included only if one is on file. There is no path by which a minor is
  messaged without the guardian.
- **FR-71 [Must]** **Notification preferences** belong to the member's own account: the profile
  page shows what reaches them as plain text, and the switches, one row per message category with
  email and, where enabled (FR-112), browser notifications, are on its edit page with everything
  else that changes something (FR-6). The in-application copy (FR-82) is always kept. Categories a member controls:
  automated slot reminders (FR-72); at-risk warnings for slots they hold (FR-73); role-opening
  announcements (FR-80); general announcements (FR-75); **notices that a new event has been
  published**, which is its own switch since 2026-09-20 so that turning off an officer's
  announcements does not silently turn off the club's calendar with them; the weekly digest
  (FR-79); license expiry notices (FR-17). Every message the site sends carries **one shared link
  to these switches** (FR-81). Categories that **go out no matter what**, because they change
  something the member is relying on or protect their account: cancellation of a slot, event,
  or sign-up they hold (FR-74); a sign-up moved, removed, or re-timed by someone else (FR-58);
  account security messages (password reset, temporary password, sign-in lockout); and
  agreement decisions and expiry (FR-25, FR-28), since losing access silently is worse than an
  unwanted message. For a minor, the guardian sets the preferences and the mandatory messages
  always reach every guardian (FR-70). A member who turns reminders off is shown on the roster
  as *reminders off*, distinct from *unconfirmed*, so captains read the confirmation column
  correctly; they can still confirm from "my schedule" (FR-59).

  > Members should be able to control on their profile page what notifications they get,
  > particularly automated reminders. Some emails, such as cancellations, should go out no
  > matter what. — NAF, 2026-09-13
- **FR-72 [Must]** **Reminder**: 24 hours before each slot (configurable per event), each
  person signed up receives a message with the slot time in UTC and local, the location and
  position, their role, the
  control operator's name, the other people in the slot (short names, FR-67), the
  know-before-you-go text, the
  captains' names and contact details with the faculty advisor's as a second line after them
  (NAF, Q15), and a one-click **confirm** link that works without
  signing in (a signed, single-use token) plus a **cannot make it** link that opens the
  cancellation flow. The same confirm and cannot-make-it actions are on the member's "my
  schedule" page (FR-59), so confirming never depends on the message arriving. Confirmation
  state shows on the roster.
- **FR-73 [Must]** **At-risk warning**: when a slot inside a configurable horizon (default
  72 hours) is *not viable*, *at risk*, or has an unconfirmed sign-up within 24 hours, the
  captains receive a warning, and the people signed up receive a message saying what is
  missing and asking them to help fill it. Warnings for one slot are rate-limited (at most one
  per state change per 12 hours) so a problem generates one clear signal.
- **FR-74 [Must]** **Cancellation notices**: when a slot, an event, or a sign-up is canceled
  by someone other than the member, everyone affected is told, with the reason if one was given.
- **FR-75 [Must]** **Announcements**: captains (for their events), officers, and sysadmins can
  compose a message to a chosen audience: everyone signed up for an event, a subset filtered by
  day, role, slot status, confirmation state, or member category, or all members. The sender
  sees the recipient count before sending. Every announcement is recorded (sender, audience
  definition, resolved recipient list, body, time) and is visible to officers afterwards.
  "All members" means the **active** ones: an account that is closed, suspended, archived or
  deleted is not somebody the club is writing to (2026-09-19).
- **FR-76 [Must]** Account and credential messages: invitation, application received,
  completed (to inviter and officers), welcome, password reset, agreement submitted (to approvers), agreement
  approved, declined, expiring, expired, revoked (to signer), computer password
  rotated (FR-34), license expiring (FR-17).
- **FR-77 [Must]** Each event has a **know-before-you-go** text, edited by captains, included
  in every reminder: where the station is and how to get in, parking, what to bring, the
  exchange, the logging setup, the rules link. Where an event has more than one location, each
  location has its own section (how to get in differs by place) and the reminder includes the
  one for the recipient's slot. A duplicated event carries it forward, so it becomes a living
  document per contest. It is rich text (FR-115), and a new event's text starts from a
  template with the headings already in place (Getting in, Parking, What to bring, Exchange,
  Logging, Who to contact), so the structure is there before the first word is written.
- **FR-115 [Must]** **Rich text.** Every long text a person authors in the application is HTML,
  edited in a WYSIWYG editor: the know-before-you-go text and its per-location sections
  (FR-77), event descriptions (FR-36), location directions (FR-51), announcement bodies (FR-75),
  message templates (FR-78), agreement templates (FR-21), and the privacy notice (FR-101). The
  editor offers headings at three levels, paragraphs, bold and italic, bulleted and numbered
  lists, links, and simple tables, and it **encourages structure**: headings are prominent in
  the toolbar, the templates that seed new texts carry a heading outline, and the editor warns
  when heading levels are skipped. Because each text is rendered inside a page that already has
  its own title, the editor's first heading level renders as the page's next level down, so the
  rendered page keeps one H1 and an unbroken heading order (WCAG, section 5.3). Saved HTML is
  sanitised on the way in and on the way out to the allowed elements only: no scripts, frames,
  forms, or inline styles. When a rich text goes out by email it is sent as HTML with a
  generated plain-text alternative, so it reads in any client and passes spam filters that
  penalise HTML-only mail.

  > This and other text should be HTML rich text editable with a WYSIWYG editor. Good
  > structure using appropriate H1, H2, H3, headers, etc should be encouraged.
  > — NAF, 2026-09-13, on FR-77
- **FR-78 [Must]** All messages are rendered from templates that a sysadmin can edit in the
  interface, with the variables each template may use documented beside it **(portability)**.

  **Every message goes out in one layout**: a band in the club's color carrying the
  installation's short name, the body at a readable measure, and the club's name and contact
  address beneath. It is built from tables with inline styles, because the mail clients members
  use ignore much of a stylesheet. **The one thing a message asks the reader to do is drawn as a
  filled block** in the club's color, and the rest of its links stay links. Which one that is
  comes from the shape of the message, a paragraph holding nothing but a single link, so a
  sysadmin who rewrites a template keeps the button by writing the link on a line of its own;
  the editor's sanitiser would strip any marker of ours (2026-09-20). A message with two choices
  offers two links rather than two blocks, as a page has one solid button per form.

  > Can we make the Join and Confirm Email emails a bit more attractive like the Reset my
  > password button/email? — NAF, 2026-09-20

  The block belongs to the mail. The same message read in the application (FR-82) keeps its
  link as a link, because the page it sits on already styles one.
- **FR-79 [Should]** A weekly digest to members: upcoming events, slots still needing people,
  and the member's own commitments. Opt-out per FR-71.
- **FR-80 [Should]** When an opening in a slot's schedule (FR-54) fires, an announcement to
  the newly eligible audience, if the captain enabled it.
- **FR-81 [Must]** Outbound mail carries proper authentication for the sending domain so it is
  delivered to the inbox; the private orchestration repository owns the DNS records this
  requires.

  **Two links sit under every message, and neither can do the other's job** (2026-09-20).

  *Your notification settings* is **one address, the same in every message to every member**,
  and it leads behind sign-in to that account's own switches, where a category is turned off and
  can be turned back on:

  > For all emails, there should be a link to set user email and notification preferences. This
  > can take them to their user profile settings page. You should have one link that works for
  > every account, so you don't need to send individual links in the footers of the email. — NAF,
  > 2026-09-20

  *Unsubscribe* is a **signed link for one recipient and one category**, and it goes on **bulk
  mail** alone: announcements, new-event notices, the weekly digest, and the openings blast. It
  answers without a session, because a mail client's own Unsubscribe button posts to it with no
  cookie, and because the FTC's guide says an opt-out may not "make the recipient take any step
  other than sending a reply email or visiting a single page on an Internet website". A sign-in
  page is a step beyond that, so the settings link cannot serve as the opt-out. The same mail
  carries `List-Unsubscribe` and `List-Unsubscribe-Post` (RFC 8058), which large receivers expect
  of list mail. Everything else the site sends is transactional: a member cannot opt out of being
  told their own slot moved, and offering it would be a false promise.

  Bulk mail also carries **the club's postal address** (FR-89), because the same guide asks a
  sender to say where it is located. The club's mail to its own members is *likely* a
  "transactional or relationship" message in the FTC's own words, and so largely exempt; likely
  is not certainly, the test turns on how a subject line reads, and a blast about a hamfest can
  read as commercial. The club complies anyway, because it costs one setting and one footer. **[Should]** The application records delivery failures (bounces) against the
  address and shows them to officers, since an unread reminder is the same as no reminder; in
  v1 bounces are readable in the club mailbox (section 6).
- **FR-82 [Must]** Every message the system sends, or would have sent, to a person is visible
  to that person in the application ("my messages"), so a lost or undelivered email is
  recoverable and a guardian can see what a minor was sent. (Promoted from Should on
  2026-09-13; it is the in-application half of FR-103.)
- **FR-83 [Later]** SMS notifications. The notification layer is designed so that a channel is
  an implementation of one interface and a member preference; v1 implements email and browser
  notifications (FR-112). SMS waits on a budget for per-message cost.
- **FR-112 [Should]** **Browser notifications.** The application's browser-notification
  (web push) setting is **on by default**. A browser will only deliver notifications once the
  person has granted permission on that device, so at first sign-in on each device the site
  asks for it; granting activates the subscription, declining leaves the setting shown as
  *blocked by this browser* with how to allow it. One subscription per device, each revocable
  from the profile page, where the member can also turn the setting off entirely. The page can
  **send a test notification** and says what happened, because a notification depends on a
  permission granted per device, a service worker, and a push service that may be asleep, and
  sending one is the only honest way to know they arrive (2026-09-19). When on,
  every message the member would receive by email under their preferences (FR-71) is also
  delivered as a browser notification, with the mandatory categories included, and tapping it
  opens the relevant page. Browser notifications never carry the computer password or
  contact details. Push works from the ordinary browser on desktop and Android; on iOS it works
  only when the application has been installed to the home screen as a PWA (FR-96), and the
  profile page says so. Delivery is best effort: a failed push is not retried and never blocks
  the email or the in-application copy.

  > Can we also have this site show notifications through the browser? So if an email
  > notification goes out, a browser notification is also enabled? This should be an optional
  > setting. — NAF, 2026-09-13

  > Make on by default — NAF, 2026-09-13

### 3.9 Reports and exports

- **FR-84 [Must]** **Access rosters**: who holds station access and IT access, with the name in
  three columns (first, last, callsign), category, the member's institution and personal
  addresses and phone, approval date, approver, expiry, and whether the credential is active or
  expired. Officers and sysadmins; downloadable as CSV.

  **(amended 2026-09-20)** Every column sorts and every column narrows, in the words the members
  directory uses, because a reader who has learned one table has learned the other: filter panels
  for credential, category, approver, expiry and status, beside a search box. **Status opens with
  *Active* ticked**, which makes it the second panel in the application to start with a tick,
  after the members list's Archive and for the same reason: a roster nobody has narrowed should
  answer "who holds access" rather than quietly leaving the lapsed ones out. The download is what
  is on the screen — the search, every filter and the sort — and its audit row records that it
  carried contact details (FR-87).
- **FR-85 [Must]** **Event roster export**: the FR-65 roster as CSV and as a printable page.
- **FR-86 [Should]** **Participation report** per event and per period: hours scheduled, hours
  covered, hours viable, people scheduled and people who checked in (FR-113), first-time
  participants. This is what the
  club reports to the University and puts in a grant application, so it should be right.
- **FR-87 [Should]** **Member roster** for officers: name, callsign, category, position,
  student level and anticipated graduation (semester and year), license class and expiry,
  access credentials and their expiry, access groups, last sign-in. A filter for Students
  whose anticipated graduation semester has passed gives officers the list, three times a
  year, of accounts to review for category change or No access (section 4.3).
  Contact details are a separate, deliberately clicked export.
- **FR-88 [Could]** Per-member participation history, visible to the member.

### 3.10 Administration and audit

- **FR-89 [Must]** Sysadmins edit club configuration in the interface: club identity, **the
  club's postal address** for the foot of bulk mail (FR-81), sending and reply-to addresses, member categories, club positions, access groups and what each may do, roles,
  credential types, license ladder, default slot length, default cutoffs and horizons, message
  templates **(portability)**. Each value is named in words with one line saying what it does;
  its dotted key is shown quietly beside that, for whoever edits the configuration file. A
  submission with any value the application refuses **saves nothing**, and comes back with
  everything that was typed and the reason against the field that carries it: saving the good
  half of a form and discarding the rest leaves the sysadmin unable to tell which half took.
- **FR-90 [Must]** Sysadmins manage agreement templates (FR-21) and the computer password
  (FR-32).
- **FR-91 [Must]** An account can be taken out of every access group with a reason, and restored.
  Doing so removes the person from future slots and notifies the captains of those events.

  Taking access away is a **suspension**: the reason, the date and who imposed it are kept on the
  account, where the person deciding whether to lift it will read them. **An officer may suspend
  an account below them; only a faculty advisor may lift one**, because lifting overturns another
  officer's decision, while suspending may have to happen on a Tuesday night. A **closed**
  account (FR-11) is readmitted by an officer instead. Either way the account comes back as a
  **member**: whoever held an officer's place is re-appointed deliberately.

  > officer can suspend but only advisor can lift — NAF, 2026-09-19

  **One level at a time.** Access is a single choice from a list, not a set of tick boxes: an
  account is in one group or in none, and "No access" is one of the answers for somebody who may
  lower a level.

  **An officer promotes; taking access away is the suspension.** Somebody who cannot lift a
  suspension is offered only the levels **at or above** the account's own, and no "No access":
  shutting an account out is an act with a name, a reason, and somebody answerable for lifting
  it.

  > club officers should only be able to promote Provisional to Member. They should never have a
  > reason to demote to provisional... If a club officer needs to deny an account, they need to
  > do so through the suspend mechanism. — NAF, 2026-09-19

  > Access should be a drop-down. You should only be able to pick one. — NAF, 2026-09-19

  **Who may, and over whom** (the advisor's rule, 2026-09-19, amended 2026-09-20): a group is
  yours to grant when everything it grants is something you already hold, and an account is yours
  to change when what it holds is no more than what you hold. Whether **your own level** counts
  is a capability of its own, **appoint a peer**: without it the subset is proper, so an officer
  appoints members and provisionals and no second officer. Against the club's configuration that
  means a faculty advisor appoints advisors, officers, members and provisionals, and may set
  their own access, since nothing they could set is above what they already hold; an officer
  appoints members and provisionals; nobody appoints above themselves; and **only a sysadmin
  makes a sysadmin**, because that is a checkbox rather than a group and the form offers it to a
  sysadmin at the top level alone.

  > Faculty Advisors need to be able to set Category, Club Position, and Access. — NAF,
  > 2026-09-20, choosing "up to Faculty Advisor" for the top of that ladder when asked where it
  > should stop

  The second half matters as much as the first: without it an officer could edit the advisor's
  account and drop them to Member, taking the club over by demotion. Restoring puts an account
  back **as a member**; a level above that is granted deliberately by somebody who holds it.

  **No access is not one of the answers in the Access menu, for anybody** (2026-09-20, extending
  to every level what an officer met on 2026-09-19). Taking access away is closing or suspending
  the account, and each of those carries a reason, a date and a name, so the page can always say
  why an account can do nothing. Once an account is shut out the menu is not there at all: the
  way back is **Let them back in as a member**, which is one act with a record, rather than a
  drop-down that quietly readmits somebody while a name is being corrected.

  > I think there should not be a No Access option through the Access menu. That should be set
  > through Close Account or Suspend Account, both of which require explanations. — NAF,
  > 2026-09-20

  > Once the account is closed, the Access menu should disappear or be disabled. It should only
  > be granted again through "Let them back in as a member". — NAF, 2026-09-20

  > Faculty advisors should be able to appoint officers, members, and below. Officers should be
  > able to appoint members, and below. — NAF, 2026-09-19

  > if they can invite members, why can't they re-enable an account that has been voluntarily
  > closed? — NAF, 2026-09-19

  An account with no access says **why** on its page: closed at their own request with the date,
  or removed by a named person on a date with their reason, so whoever restores it knows which of
  the two they are undoing. Restoring an account that asked to be closed clears that request.
  The **last account that can run the site** can be neither archived nor deleted, and since the
  appointing capability above cannot make a sysadmin, the last sysadmin still counts as the last
  one however many officers hold it.
- **FR-118 [Must]** A sysadmin can **delete a user account**, with a required reason and a
  confirmation that names what will happen, since the action is irreversible. Deletion is
  distinct from setting No access (FR-91), which keeps everything, and from member-requested
  closure (FR-11), which keeps everything and archives the record (FR-125). On deletion the system: cancels the
  person's future sign-ups and tells the captains of those events (FR-74); removes name,
  callsign, emails, phone, preferences, browser-notification subscriptions, guardian links, and
  responsible-adult designations; and replaces the person on past rosters and in participation
  history with an anonymous marker ("deleted member"), so counts and hours stay right while
  nothing identifies them. Signed agreements and their PDFs are kept indefinitely (section 4.3),
  because who was cleared for the station, and when, is the club's answer to the University
  years later; the audit log (FR-92) keeps its entries, with
  the deleted account's identifier and the deletion itself recorded. **The row itself stays**,
  emptied: the audit log names a subject by identifier rather than by a foreign key, so deleting
  the row would orphan its own record of the deletion. What the row keeps is the last sign-in,
  which an investigation may need, and what it loses includes the browser-notification switch,
  because nothing should ever be sent to it again. A deleted account is in no list of people: not
  the directory, not the archive, not an audience.

  > last_login may still be good for audit or investigation purposes. I think we can clear
  > push_enabled. — NAF, 2026-09-19 A sysadmin cannot delete
  the last remaining sysadmin account. Deleting a minor's account also deletes the
  responsible-adult records attached to their sign-ups; a guardian account is deleted only
  after every linked minor has been converted (FR-109), re-linked to another guardian, or
  deleted.

  > There needs to be a mechanism for a sysadmin to delete a user account. — NAF, 2026-09-13
- **FR-92 [Must]** An **audit log**, append-only and readable in the Django admin at the
  sysadmin level, records: changes to the groups an account is in and to what a group may do,
  club position and category changes, license overrides, agreement approvals, revocations and
  declines, computer password sets and every view, invitations issued, applications completed,
  accounts taken out of every group, members archived and restored, the level a session acts at
  raised or lowered, announcements sent, sign-ups moved or removed by someone other than the
  member, configuration changes, and every opening of the archive. Each entry
  carries actor, subject, action, timestamp, and the before and after values where they exist.
- **FR-93 [Should]** Scheduled jobs (FCC sync, reminders, warnings, expiry notices, digest)
  report their last run and outcome on a status page for sysadmins, and a job that has not run
  on schedule raises an alert. A reminder system that silently stops is worse than none. The
  same page shows email delivery health: the delivery mode (FR-105), messages sent and failed
  in the last 24 hours, and the last successful delivery time.
- **FR-94 [Must]** An account that may view the site as another member, read-only, can do so to
  reproduce what the member reports seeing. No configured group holds that capability, so it is a
  sysadmin's, and a sysadmin acting at a lower level cannot until they raise it (§2.1). Another
  sysadmin's account cannot be viewed this way. Impersonation is audited and never permits
  actions.

### 3.11 Deferred candidates (from the requirements skeleton; not in v1 unless promoted)

Recorded so a later session does not re-derive them.

- **Logging.** Does the application log QSOs itself, or ingest logs (ADIF, Cabrillo, N1MM+
  UDP broadcast) from the station computers? A live "who is on the air now and what is the
  score" panel during a contest would be a natural extension of the roster page. Relationship
  to LoTW, Club Log, QRZ.
- **Station and equipment.** Inventory, antenna and band availability, known faults, a
  "report a problem" form that the agreements already require members to use ("I will
  immediately report any issues regarding station equipment to the W3USR faculty advisor").
  The report form is the cheapest and most useful piece and could be promoted to v1.1.
- **Integrations.** QRZ XML, HamQTH, space-weather indices, PSKReporter, HamSCI products. None
  is needed for the v1 purpose.
- **Public content.** Anything a visitor sees beyond a sign-in page (FR-98).

---

## 4. Data

### 4.1 What the application stores

Entities implied by section 3: club configuration; users (with guardian links and the
responsible adults a guardian has named); invitations; applications; credentials (license records with sync history and
overrides; agreement templates and versions; signed agreements with rendered PDFs; approvals
with state history); the computer password (encrypted) and its rotation history; events;
operating periods; operating-time limits; positions; slots; role capacities and eligibility
rules; opening schedules; sign-ups with confirmation state; waitlist entries; messages sent
(with recipient resolution and delivery state); message templates; announcements; audit log;
scheduled-job status.

### 4.2 Personal data and minimisation

The application will hold information about identifiable students and about minors. The
following are binding:

- Callsigns and names are public in the FCC ULS database and may be shown to signed-in members.
  **A roster that joins a callsign to a time and a place is exactly the aggregation the club's
  rules forbid publishing**, so rosters are never visible without sign-in (FR-98) and never
  exported to anywhere public.
- Student records covered by FERPA never enter this system: no grades, no R numbers (FR-24), no
  class schedules, no advising or disciplinary information.
- The only personal data collected are the FR-8 fields, each of which a named requirement uses.
  Adding a field requires naming the requirement that needs it.
- Phone numbers and email addresses are shown to captains, officers, and sysadmins only
  (FR-67), and are exported only by a deliberate action that is audited (FR-87).
- Data about minors and their guardians are the most sensitive the system holds. They are
  visible on the same terms as adult contact data and no wider. Responsible adults named for a
  slot (FR-64) may be people with no account; their name, email, and phone are held only for
  the slots they were named for and are visible on the same terms.
- No date of birth is stored for anyone. Under-18 is a flag (section 2.4).
- The IP address recorded with a signature (FR-22) exists to make the signature evidentially
  useful and is shown only on the rendered agreement.

### 4.3 Retention

Members are **archived, not deleted** (FR-125). The advisor, 2026-09-17: *"I don't really like
the automatic deletion. Instead, can we have a method to archive members? Only faculty advisors
and above can view the archive."* A former member's record is kept whole and indefinitely, and it
is read in the archive by a faculty advisor or a sysadmin. This replaces the rule that stripped a
former member's contact details two years after the account lost access, and the rule that purged
signed agreements three years after they expired: who was cleared for the station, and when, is
the club's answer to the University years later.

What still ages out is what is not a member's own record:

| Data | Retain | Then |
|---|---|---|
| A member's profile, addresses, phone, callsign, and participation | Indefinitely | Archived when they leave; deleted only by a sysadmin's deliberate act (FR-118) |
| Signed agreements and approval history | Indefinitely | Nothing |
| Audit log | Indefinitely | Nothing; it is small and it is the record |
| Relationship note on an ended guardian link | Until the minor's account is converted (FR-109) or closed | Delete the note; keep the link in history |
| Responsible adults named for a slot | 1 year after the event | Delete. They are often people with no account here |
| Messages sent | 1 year | Delete bodies; keep the fact and recipient count |
| Invitations never completed | 90 days after expiry | Delete |

A member may still ask for their account to be closed (FR-11) and a sysadmin may still delete one
outright (FR-118); neither is automatic. The legal-hold flag (TR-28) stays: it exempts an account
from the sweeps above, which now matter only for the four rows that still run.

### 4.4 Storage, backup, and recovery

Storage: SQLite in WAL mode, proposed 2026-09-13 (TR-2 in `TECHNICAL_REQUIREMENTS.md`), with
the schema sketched per domain in TR-26. Backup: a nightly copy of the datastore and the
signed-agreement PDFs to a location other than the server, encrypted, with a restore rehearsed
and dated before the first live event; the proposed mechanism is TR-22, an `age`-encrypted
nightly archive pulled off the box by a campus machine, at no cost.

---

## 5. Non-functional requirements

**5.1 Hosting.** Deployed to `ops.w3usr.org`, a Linode Nanode (1 vCPU, 1 GB RAM, 25 GB disk,
US-Newark), fronted by Cloudflare. Provisioning and deployment are orchestrated from the club's
private `w3usr.org-PRIVATE` repository, which also owns the DNS records that outbound mail
requires (FR-81).

**5.2 Resource budget.** 1 GB of RAM is the binding constraint on the stack choice. The
application also needs a scheduler for daily and hourly jobs (FR-14, FR-72, FR-73, FR-28) and
an outbound mail path; both must fit in the same box or be delegated to a service the club can
afford.

**5.3 Accessibility.**

> The system must be accessible, especially for visually impaired people who use screen
> readers. — NAF, 2026-09-13

- **FR-116 [Must]** The application meets **WCAG 2.1 AA**, and is built and tested for screen
  reader users as a primary audience. Concretely:
  - Semantic HTML throughout: landmarks, one H1 per page and an unbroken heading order
    (FR-115), real buttons and links, every form field labelled, every image with meaningful
    alternative text or marked decorative.
  - The roster (FR-65) is a real table with row and column headers, so a screen reader announces
    the slot, position, and person for each cell; slot status (FR-62) has a text name read out
    alongside its icon and color; a change of status while the page is open is announced
    through a live region.
  - Everything works by keyboard alone, with a visible focus indicator, and the most important
    action on each page (the check-in button when inside its window, FR-113; the confirm action
    on a reminder) is first in the tab order.
  - The WYSIWYG editor (FR-115) is itself operable by keyboard and screen reader, which
    constrains the choice of editor component in section 6.
  - Rendered agreement PDFs (FR-23) are tagged, so the document a member signed is readable to
    them afterwards.
  - Email and browser notifications (FR-69, FR-112) use plain, well-structured HTML with a
    plain-text alternative.
  - Color is never the only carrier of information (FR-62), and text contrast meets AA.
- **FR-117 [Must]** Accessibility is verified: automated checks (an axe-core class
  of tool) run on every page in the build pipeline and a failure blocks the deploy; and before
  each release the core member flows (sign in, find an event, sign up, confirm, check in, read
  the roster, sign an agreement, view the computer password) are walked with a screen reader
  (NVDA or VoiceOver) by a person, and the result recorded. v1 is not released until that walk
  passes. If a club member who uses a screen reader is willing, their testing is sought and
  weighted above the automated results.

See also `.claude/rules/web-development.md`.

**5.4 Responsive design and the mobile path.** Verbatim:

> The web app must display and work well on desktop and mobile browsers. We should have a path
> for making a W3USR Ops mobile app for Android and iOS, too.

- **FR-95 [Must]** Every member-facing page (sign-in, my schedule, event list, roster, sign-up,
  agreements, computer password, messages) is designed for phone width first and works
  without horizontal scrolling. Officer and sysadmin pages work on a phone and are laid out
  for a desktop. A table stacks at phone width, and every cell carries its column heading with
  it: a stacked cell without one has lost what it means. Letting a wide table keep its shape and
  scroll inside a wrapper was tried and pushed the whole page sideways, which this forbids.
- **FR-96 [Should]** The application is an installable **progressive web app**: a manifest,
  an icon, and a service worker that caches the shell and the member's own schedule for
  offline reading. This gives a home-screen icon on Android and iOS today, and is the
  prerequisite for web push (FR-83), with no app-store dependency.

  The manifest carries **this installation's** name and the club's own icons, each declared at
  its real pixel size, read from the file rather than trusted from its name: a browser decides
  whether a site can be installed, and which icon belongs on a home screen, from those sizes,
  and "any" means scalable, which is true of an SVG and not of a PNG. An installed copy is drawn
  **edge to edge**, with no browser chrome between the page and the system's own status and
  navigation bars, so every edge of the page that meets one pays for it through the safe-area
  insets; in a browser those insets are zero and nothing moves. Without that, the footer of a
  page shorter than the screen sits under the navigation bar (2026-09-19).

  The insets alone did not settle it. A phone that draws its navigation bar over the page can
  report those insets as zero, so a page measured against the tallest viewport the phone could
  show, with the bars hidden, still ends underneath them. The page is measured against the
  viewport the phone is actually showing at that moment (2026-09-19).

  A phone also crops the home-screen icon to a shape of its own choosing. An icon that does not
  say it may be cropped is treated as artwork of unknown shape: the launcher shrinks it and sets
  it on a tile it draws itself, which is where the margin around the club's seal came from.

  > Can we have less whitespace on the app icon? — NAF, 2026-09-20

  The manifest therefore also offers an icon declared **maskable**: drawn to the edge of the
  tile, with the mark inside the middle eight tenths, the area every mask is guaranteed to keep.
  It is a branding setting of its own (FR-89), so each club supplies its own artwork for it and
  the generic configuration ships a placeholder of the same shape.
- **FR-97 [Later]** A native app, if the club still wants one after the PWA is in use, talks
  to the same API the web front end shares its logic with. **Design consequence for section
  6**: the server exposes its functionality through a documented API from the start, and both
  the web interface and the API are thin clients of one service layer, so that a second client
  is an addition. (Amended 2026-09-13 with the advisor's agreement, TR-4 and TR-8; the first
  draft had made the web interface a client of the API, which would have forced a single-page
  front end.)

**5.5 Visitors.**

- **FR-98 [Must]** A visitor who is not signed in sees a sign-in page with the club's name and
  a link to the University club page, and nothing else. No event details, no names, no rosters
  (NAF, Q13).

**5.6 Availability.** The application is a coordination tool. If it is down during a contest,
the contest continues from the last printed or emailed roster; FR-72's reminders and FR-59's
calendar feed exist partly for this reason. Target: available whenever anyone would reasonably
look at it, restored within a working day from backup after a total loss. No offline path
beyond the calendar feed and the cached PWA schedule is required.

**5.7 Security.** Threat model at minimum: an attacker with a member's password (motivates
FR-33's re-authentication and section 2.6's second factor for privileged accounts); an attacker
reading the database backup (motivates encryption of the computer password and of backups);
a member trying to see other members' contact details (motivates FR-67); phishing that imitates
the club's mail (motivates FR-81 and a consistent, plain message design). All input validated
and escaped; dependencies kept current; no secrets in this public repository.

**FR-99 [Must]** Rate-limit sign-in and password-reset attempts; lock an account after repeated
failures and tell the owner.

**FR-100 [Must]** Signed single-use tokens (confirm links, reset links, invitations) expire and
are bound to one action; a used or expired token shows a clear message and a route to sign in.

**FR-101 [Must]** A privacy notice, presented at application and reachable from every page,
states what is collected, who sees it, how long it is kept (section 4.3), and how to ask for
closure (FR-11). The advisor approves its text.

**5.8 Continuity.** Club members graduate. The stack must be one an undergraduate who has never
seen the code can run locally in an afternoon from the onboarding document, and every
club-specific fact must be in configuration (section 1.5) so that a new officer can change an
address or an agreement text without a developer.

**5.9 Time.** All times are stored in UTC. Displays show UTC and the event's zone together
wherever a time is shown, because amateur radio runs on UTC and people live in local time, and
because the autumn contest season straddles the end of daylight saving time (the ARRL November
Sweepstakes weekends can include the change). Slot boundaries never move when the clocks do.

---

## 6. Technology

**Decided 2026-09-13; formal adoption pending the advisor's read.** The technical requirements are a separate document,
[`TECHNICAL_REQUIREMENTS.md`](TECHNICAL_REQUIREMENTS.md) (TR-1 to TR-39), with the reasoning
for each choice; the advisor took its eight decisions on 2026-09-13 (its section 10). The headline proposals,
for the reader who needs only the shape:

- **Language and framework**: Python 3.12+ and Django 5.2 LTS (TR-1); decided 2026-09-13
- **Datastore**: SQLite in WAL mode, one file, nightly encrypted backup pulled off the box by
  a campus machine (TR-2, TR-22); decided 2026-09-13
- **Front end**: server-rendered Django templates with htmx, a small semantic CSS base, a
  hand-written service worker for the PWA, TinyMCE under GPL for rich text (TR-4 to TR-9);
  decided 2026-09-13
- **Outbound mail**: **decided 2026-09-13 by the faculty advisor**: a Postfix instance on the
  origin server, listening on the loopback interface only, DKIM-signing and delivering
  directly. The application sends over plain SMTP to `localhost` with no credential. Reason:
  the club has no budget for a transactional provider. Consequences: the SMTP endpoint is a
  configuration value, so a provider can be substituted by changing the server's relay with
  no application change; and in v1 bounces arrive in the club mailbox via the domain's inbound
  routing, so FR-81's in-application bounce record waits on an inbound hook.
- **Scheduler**: systemd timers running management commands, with a job-run table and
  healthchecks.io pings (TR-11, TR-33); decided 2026-09-13
- **FCC ULS access**: the FCC's bulk ULS files imported daily into a local table (TR-13);
  decided 2026-09-13
- **Build and deploy**: gunicorn as a systemd service behind the existing nginx; the private
  repository's `deploy.sh` runs migrations and restarts it (TR-3, TR-31); decided 2026-09-13
- **Testing**: pytest, Playwright with axe-core for accessibility, ruff, GitHub Actions on the
  public repository (TR-35 to TR-38); decided 2026-09-13

Constraints any candidate stack must satisfy, now including those the functional requirements
impose:

- Runs within a 1 GB Nanode alongside nginx, with the scheduler and mail path accounted for.
- Maintainable by undergraduate club members with turnover every few years.
- GPL-3.0 compatible.
- Exposes a documented API that the web interface consumes (FR-97).
- Installable as a PWA (FR-96).
- Renders PDFs (FR-23).
- Encrypts a secret at rest with a key held outside the database (FR-32).

---

## 7. Licensing and governance

- This repository is licensed **GPL-3.0-or-later**. Dependencies must be compatible with it.
- AI-assisted work here follows `.claude/rules/ai-governance.md`: every substantive session is
  logged in `ai/ai_usage_log.md` before the work is committed.
- The University of Scranton's name, seal, and logos are the University's marks. The W3USR club
  logo in `web/assets/` comes from the club's own asset library. Using a University mark needs
  the advisor's sign-off. The paper agreements carry the University seal; the rendered digital
  agreements (FR-23) may only do so with that sign-off.
- The agreement texts are the club's and the University's documents. They are configuration
  data (FR-21), and the W3USR texts are **not** committed to this public repository; a second
  club supplies its own.

---

## 8. Open questions for the advisor

**All nineteen questions were answered by the advisor on 2026-09-13**, on an answer sheet kept in
the private repository (`notes/2026-09-13_naf-open-questions-answers.md`), and the answers are applied
in the requirements above, quoted where they decide something. The list stays here as the record.
New questions are appended with the next number; a resolved question is never renumbered.

| # | Question | Decision (2026-09-13) | Applied at |
|---|---|---|---|
| 1 | v1 scope: adopt section 1.3's deferrals? | Agree | §1.3 |
| 2 | Accept the Must/Should/Could tags as drafted? | Agree | throughout |
| 3 | Is an application reviewed before access is granted? | "completing the form admits" | §2.7, FR-4, FR-5 |
| 4 | Which station agreement do Faculty and Staff sign? | The Community Member text with the affiliate clause removed | FR-21 |
| 5 | Store R numbers? | No; FR-24 stands | FR-24 |
| 6 | Can a minor sign in? | "Yes, read only" | §2.4, FR-10 |
| 7 | Date of birth or a flag? | Flag only; conversion at 18 is manual | §2.4, FR-109 |
| 8 | Retention table; University period for agreements? | Agree; University period unknown, 3 years after expiry proposed | §4.3 |
| 9 | University SSO? | Not at this time; option open | §2.6 |
| 10 | Member directory? | "Yes, I want this." | FR-13 (Must) |
| 11 | Contest calendar import: permission, feed, or both? | Advisor writes to WA7BNM; prototype retrieval now against the 2026–27 events | FR-40 |
| 12 | Multiple positions? | Yes, and locations | FR-51 |
| 13 | Anything for visitors? | Nothing | FR-98 |
| 14 | University policy on minors on campus? | Exists; satisfied by a guardian-approved responsible adult chaperoning at all times | §2.4, FR-64 |
| 15 | Name the advisor in reminders as a fallback? | Yes | FR-72 |
| 16 | Messages composed while email is off: drop or queue? | Accept as drafted (drop) | FR-105 |
| 17 | Who sees a minor's responsible adults? | Widen to slot-mates (names and phones); guardians stay with captains | FR-67 |
| 18 | Mail-confirm an approver-entered `@scranton.edu` address? | Accept as drafted (no) | FR-27 |
| 19 | `Reply-To` exposing captains' addresses? | Accept as drafted | FR-69 |

**Follow-ups that are not questions for the advisor:**

- Q8: find out whether the University sets a retention period for signed access agreements. Since
  2026-09-17 the club keeps them indefinitely (§4.3), so the question is whether the University
  requires anything to be destroyed rather than how long to keep it.
- Q11: the letter to WA7BNM (advisor); the retrieval prototype (assistant), in the application
  repository, ahead of the stack decision and without committing to one.
- ~~FR-63: the Part 97 section numbers cited (§97.7, §97.105, §97.115) are from memory and must be
  checked against eCFR before adoption.~~ **Verified 2026-09-13** against 47 CFR as published
  (Cornell LII mirror of eCFR; eCFR itself refused automated access): §97.7 "Control operator
  required"; §97.105(b) "A station may only be operated in the manner and to the extent
  permitted by the privileges authorized for the class of operator license held by the control
  operator"; §97.115(b)(1) third-party participation where "the control operator is present at
  the control point and is continuously monitoring and supervising". All three cited correctly.

---

## 9. Source and decision record

**Source.** The dictation is `notes/2026-09-12_naf-dictation-ops-site-requirements.md` in the private
`w3usr.org-PRIVATE` repository, written by N. A. Frissell on 2026-09-12. Its substantive
paragraphs are quoted verbatim in the sections they drive. This draft was prepared the same day
by the assistant from that file, the three agreement documents, the WA7BNM Contest Calendar
(field list and the split-period notation, read 2026-09-12), the ARRL School Club Roundup rules
page (read 2026-09-12), and the Pennsylvania QSO Party 2026 rules (`paqso.org`, §2.a, read
2026-09-12).

**Where the draft went beyond the dictation, and why.** Each is a proposal for the advisor to
accept, amend, or strike.

| Addition | Why |
|---|---|
| Credentials as a general mechanism (FR-18) with the viability rule expressed over them (FR-61) | The dictation's three requirements (license, swipe access, IT agreement) are three instances of one pattern. Naming the pattern is what makes the application usable by another club, which the dictation asks for. |
| ~~Approved versus active station access (FR-26)~~ | Withdrawn 2026-09-13 at NAF's direction: tracking whether the University has enabled the card is more bookkeeping than it is worth. *Approved and unexpired* is the tested fact. |
| Control operator named per slot (FR-63) | Part 97 makes one licensed person responsible for every transmission and limits the station to that person's privileges. "At least one licensed person" is necessary but does not say who, and "minimum license class" is a statement about the control operator. |
| Responsible-adult designation in slot viability (FR-64) | The dictation states the chaperone rule as a policy; requiring a designation at sign-up is how the roster enforces it. First drafted as "a chaperone must hold a place in the slot"; NAF corrected this on 2026-09-13 to a designation that takes no place. |
| No R number (FR-24) | The paper forms collect it; the repository's rules forbid storing student IDs. The two conflicted and one had to yield. |
| Password never emailed (FR-32) | The agreement being signed forbids writing the password down or sharing it. Emailing it does both. |
| Invitation expiry and application review (FR-3, FR-5) | Standard hygiene for an invitation-only system; the dictation is silent. |
| Self-service password reset (section 2.6) | Removes routine work from the sysadmin; the sysadmin path the dictation asked for remains. |
| Confirming an address before it signs a member in (section 2.6, 2026-09-17) | The dictation asks for sign-in by either address on file. Anyone can type any address into a profile, so an address only carries the weight of a credential once the member has followed a link sent to it or an officer has vouched for it; an officer's waiver keeps it independent of mail delivery. |
| Audit log (FR-92) | The system approves access to a room and displays a shared password; who did what and when has to be recoverable. |
| Waitlist (FR-57), calendar feed (FR-59), digest (FR-79), messages page (FR-82) | Cheap once the core exists; each closes a way a slot goes uncovered or a message goes unread. |
| Positions and locations (FR-51) | Proposed as Should pending Q12; NAF confirmed both positions and locations on 2026-09-13, and FR-51 became Must with a per-location viability rule. |
| PWA and an API-first server (FR-96, FR-97) | The dictation asks for a path to native apps; this is the path that costs least and keeps the option open. |
| Operating-time limits are advisory, never enforced (FR-39) | The club may schedule non-counting time (setup, listening). A system that refuses to schedule is wrong more often than one that warns. |

**Decisions taken after the first draft.**

- 2026-09-12, NAF: *"members should be able to change their call sign. this might happen if
  they get a vanity call or request a new sequential call on upgrade"*. Applied as FR-102 and
  the callsign row of FR-8; the first draft had made the callsign sysadmin-only alongside the
  license fields, which remain so because they come from the FCC.
- 2026-09-13, NAF: the system must stay useful if email breaks (quoted in full in section
  3.8.1). Applied as FR-103 to FR-108, with FR-82 promoted to Must, in-application confirmation
  added to FR-72, mail health added to FR-93, and the invitation flow in section 2.7 and FR-3
  showing the link to the issuer.
- 2026-09-13, NAF: *"Sysadmins should be able to reset passwords for accounts and set a
  temporary, one-time use password. This would enable password reset without email."* Already
  FR-7 from the dictation; its text now says one-time use and unused-expiry explicitly.
- 2026-09-13, NAF, on the definition of done's "opens sign-ups to students first and then to
  everyone": *"I may offer operator sign-ups to students first, but anyone available can sign
  up for a mentor slot or observer slot. Later, I may allow anyone to sign up for an open
  operator slot."* Openings are per role (FR-53, FR-54 already modelled them so); §1.4 and
  the FR-54 example now say it the same way.
- 2026-09-13, NAF, asked whether events can be drafted hidden from members and published
  later; FR-44 already provided the lifecycle. On his *"do it"*, FR-44 gained an explicit,
  recorded publish action with an optional announcement, and the rule that unpublishing is
  allowed only before the first sign-up.
- 2026-09-13, NAF, on minors (quoted at FR-64, FR-67, FR-109): responsible adults are
  designated per slot by the guardian and take no place in the slot; the roster exposes them
  and the guardians, with contact details, behind the minor's name; more than one guardian may
  be linked; no dates of birth are stored, so conversion at 18 is manual by a faculty advisor.
  Replaced the first draft's "authorized chaperones must sign up for the slot" and its
  automatic 18th-birthday handling. Resolves Q7.
- 2026-09-13, NAF (quoted at FR-67): members see first name and callsign (or last initial)
  on rosters; full names and contact details are for captains, officers, and sysadmins. The
  first draft had shown full names to all members. Applied to FR-65, FR-67, and by reference
  to FR-63, FR-72, and FR-13.
- 2026-09-13, NAF: *"For students, I also want to keep track of anticipated graduation year,
  and undergrad or grad student."* Then: *"It should be graduation semester and year, really.
  Summer, Fall, or Spring. Spring is the default."* Two Student-only fields added to FR-8,
  member-editable since neither grants a privilege; both shown on the officers' member roster
  (FR-87), with a past-graduation filter added there as the natural use.
- 2026-09-13, NAF (quoted at FR-4): registration is callsign-first with an immediate ULS
  lookup filling name and license; the ULS name is read-only to the member, the preferred
  name is theirs; a no-callsign path enters a name by hand. Applied to §2.7, FR-4, FR-8's name
  rows, FR-15 (name override), FR-16 (repurposed to the add-or-change-callsign case), FR-102.
  Then, on FR-16: the member confirms the ULS name themselves, with no sysadmin flag; the
  audit log is the record. The assistant had proposed a sysadmin second look and NAF removed it.
- 2026-09-13, NAF (quoted at FR-27): the background check is HR's and its type is not known to
  the club. §3.3 and FR-27 no longer name a specific check; they record only HR's confirmation.
  The specific name had been taken from clause 1 of the 2024-08-19 agreement, which is noted
  as a candidate correction for the agreement's next revision.
- 2026-09-13, NAF: *"It is fine that the digital system does not store R numbers."* FR-24
  confirmed as written. Resolves Q5.
- 2026-09-13, NAF (quoted at FR-25 and FR-28): agreement approvals default to expiring on the
  next 1 September, with August approvals carried to the September after, so the club renews
  together and nobody gets a term of weeks; the two agreements are signed in one workflow, and
  minors do not sign them (nor guardians for them), so a minor never holds station or IT
  access; 30-day notices ask
  members to re-sign every agreement in one visit. The assistant added the single summary to
  approvers and the bulk re-sign queue, since a shared date means everyone comes due at once.
- 2026-09-13, NAF: *"We will not be pursuing University SSO at this time. We leave the option
  open for a future version."* Section 2.6 updated. Resolves Q9.

- 2026-09-13, NAF (quoted at FR-26): no *active* state; agreements are signed, approved,
  declined, expired, or revoked, and "holds access" means approved and unexpired. Applied to
  FR-26, FR-27, FR-29, FR-31, FR-33, FR-34, FR-61, FR-76, FR-84, FR-92, and the FR-103 table;
  the section 9 row proposing the state is struck.
- 2026-09-13, NAF: *"For FR-44, is the locked step optional? I think it should be optional."*
  The text had not said; it now does. The automatic completion after the last slot is the
  assistant's addition so that events do not linger as published.
- 2026-09-13, NAF, technical decisions (asked one at a time in session; recorded in
  `TECHNICAL_REQUIREMENTS.md` §10): Django/SQLite/gunicorn; server-rendered with htmx, with
  FR-97 amended; TinyMCE; **FCC bulk files as the primary license source** (the draft had
  proposed callook.info); campus-machine backup pull; *"Implement totp and passkey now, but make
  optional. Add the ability to turn on required for certain permission levels. Also allow for
  password less login using passkeys."* (§2.6 rewritten to Must); *"Use healthchecks.io. I
  already use it for hamsci.org"*; origin ports restricted to Cloudflare at go-live.
- 2026-09-13, NAF, answer sheet (`notes/2026-09-13_naf-open-questions-answers.md`, private
  repository): all nineteen section 8 questions answered. The five that changed the draft:
  Q3 (no application review; completing the form admits, with the inviter told who joined),
  Q6 (minors sign in read-only), Q10 (member directory wanted, FR-13 to Must), Q14 (the
  University's minors policy is met by the responsible-adult rule), Q17 (slot-mates see a
  minor's responsible adults). Q4, Q8, Q11, Q15 accepted the recommendation with a refinement;
  the rest accepted it as drafted. Section 8 is now a table of decisions.
- 2026-09-13, NAF (quoted at FR-118): sysadmins can delete accounts. New FR-118; the
  anonymise-and-retain behavior (history kept without identity, agreements purged at the end
  of retention, audit log intact), the last-sysadmin guard, and the guardian ordering rule are
  the assistant's.
- 2026-09-13, NAF (quoted at §5.3): the system must be accessible, especially to screen reader
  users. §5.3 promoted from a paragraph to FR-116 (specific commitments) and FR-117
  (verification as a release gate); the itemised commitments are the assistant's reading of
  what that requires of this particular application.
- 2026-09-17, NAF (quoted at §2.1, §2.3, §4.3, FR-125, and the advisor's issue 87 of the private
  repository): a Faculty Advisor level above Club Officer, holding the approval of access
  agreements that an elected officer does not; then, the same day, the levels themselves give way
  to item-by-item capabilities held by groups the club configures, with the sysadmin as a
  superuser; and members are archived rather than deleted, with the archive readable only at
  advisor level. The capability list, the decision to keep account state and per-record rules
  outside the model, the guard that stops a club removing the last account able to assign groups,
  and the audit row on every group change are the assistant's. The privacy notice was rewritten
  to match, because it had promised members the deletions that no longer happen.
- 2026-09-15, NAF (two use cases quoted at §2.7; decisions quoted at FR-119 to FR-124, FR-61,
  FR-67): entry links replace "invitation only" (FR-1 rewritten); a Provisional access level;
  Mentor needs a license only, station and IT access sit with anyone in the slot; the event's
  minimum class becomes a preferred class with a warning below it; license letters after names;
  check-in credits the slot for a course report. The link mechanism (label, domain, expiry, cap,
  pause), the seven-day verification with an officer's waiver, the identical-response rule on
  the form, and the mentor-needs page's contents are the assistant's; the "Provisional" name and
  every visibility rule are NAF's. Plan: private repository, `notes/2026-09-15_entry-links-plan.md`.
- 2026-09-13, NAF (quoted at FR-115): long texts are HTML edited in a WYSIWYG editor with
  good heading structure encouraged. New FR-115 listing the fields; the sanitisation rule, the
  heading-level offset that keeps one H1 per page, the plain-text alternative for email, and
  the seeded heading outline in FR-77 are the assistant's.
- 2026-09-13, NAF (quoted at FR-113): members check in on arrival, up to 30 minutes early.
  New FR-113; the roster's checked-in state, the late-arrival notice to captains, the minor's
  check-in recording the responsible adult present, and the feed into the participation report
  are the assistant's; FR-114 (a check-in nudge) is a Could. NAF added that check-in must be
  very easy: one tap from the sign-in landing or the top of "my schedule".
- 2026-09-13, NAF (quoted at FR-112 and FR-71): browser notifications as an optional per-device
  setting mirroring email, on by default (the browser's own permission prompt still governs
  each device); notification preferences on the profile page, with cancellations
  always sent. FR-71 rewritten as a category-by-channel preference model with a named
  mandatory set; new FR-112; FR-83 narrowed to SMS. The assistant's additions: the mandatory
  set beyond cancellations (moves by others, account security, agreement decisions and
  expiry), the *reminders off* roster state, and the iOS home-screen constraint.
- 2026-09-13, NAF (quoted at FR-111): a member may change role within a slot when eligible.
  New FR-111; the cutoff behavior and the no-gap guarantee are the assistant's. On the
  assistant's question of what to do when a role change breaks viability, NAF chose to warn
  the member before the change and let them decide; applied to FR-111 and, by the same logic,
  to cancellation (FR-56).
- 2026-09-13, NAF (quoted at FR-110): sign-ups carry a note to the captains. New FR-110; the
  roster marker and the inclusion of late notes in the captains' digest are the assistant's.
- 2026-09-13, NAF (quoted at FR-51): multiple positions and multiple locations are supported.
  FR-51 to Must, modeling location → position → slot; viability rule per location (FR-61);
  roster grouped by location (FR-65); location in reminders (FR-72); know-before-you-go per
  location (FR-77); FR-36 updated. Resolves Q12.
- 2026-09-13, NAF (quoted at FR-47): setup and breakdown are two kinds of non-operating slot
  among several. FR-47 generalised to a configurable list of kinds, placeable before, after,
  or between operating periods, each with its own viability rule.
- 2026-09-13, NAF (quoted at FR-27): a Community Member agreement needs a `@scranton.edu`
  address on file to be approved, since the University issues one only after HR's process;
  the approver may add the address at approval. Replaces the two-item checklist.

**Where the draft chose a reading of the dictation.** "Club officers can only send invitations"
was read as *relative to sysadmins' account powers*: officers cannot create or edit accounts
or reset passwords, and they can still do the event, announcement, and reporting work the rest
of the dictation gives them. If the advisor meant officers to have no account powers beyond
inviting, section 2.5's officer column changes and nothing else does.

---

<sub>Drafted by Claude (Anthropic), `claude-fable-5-1`, under W2NAF's direction, from his dictated
requirements of 2026-09-12 and the sources named in section 9. Every requirement is a proposal
until adopted; the decisions are the club's.<br>Co-Authored-By: Claude Fable 5.1
&lt;noreply@anthropic.com&gt;</sub>

---

## Addendum: decisions since adoption

**Read this first.** Everything above this addendum is the requirements text as written; none of
it is edited after the fact. This addendum is the living history of the decisions taken since:
where building or testing found the text silent, ambiguous, or overtaken, the decision is
recorded here, dated, beside the requirement it touches. Each entry quotes the original, states
the decision, and says who took it, when, and why. The application follows the latest entry on a
point; where an entry and the text above disagree, the entry is the more recent word.

**How it grows.** Entries are appended and never deleted or renumbered; an entry found wrong in fact
is corrected where it stands. A decision
that changes an earlier one is a new entry naming the one it supersedes. When the advisor (W2NAF)
confirms, revises, or rejects an entry, that is a dated line added under it, and a rejection that
changes the code says so.

Decision records, with the reasoning and the files changed, are in the private
`w3usr.org-PRIVATE` repository's `notes/`, named under each entry.

### A1. §2.2: who may cancel an event

**Original (§2.2).** "Within that event, and only there, a captain has officer-equivalent powers:
edit the event and its slots, adjust capacities and eligibility, move or remove sign-ups, send
messages to the event's participants, and see participants' contact details." FR-44 lists
*canceled* among an event's states and does not say who may cancel.

**Decision.** Cancelling an event is not among a captain's powers. Only an officer or sysadmin
(anyone holding the `manage_events` capability) cancels an event; a member who is a captain sees
"An officer can cancel this event." in its place.

**Decided by** Serhii Kuzmin (SK), 2026-10-15: "We will assume a member captain does not have the
ability to cancel the event. Only an officer can, since the officer has the privileges." Read as
consistent with §2.2's list, which does not name cancelling; "officer-equivalent powers" alone
would include it. Cancelling cannot be undone, and nobody above the captain is told.
*Record:* `notes/2026-10-15_decision-only-officers-cancel-events.md`, which also lists how to
reverse it.

### A2. FR-63: whom a captain may name as control operator

**Original (FR-63).** "The default is the highest-class licensee signed up in an on-air role; a
captain can change it."

**Decision.** A captain's choice is held to the default's own test: the person named must be
signed up for the slot, in an on-air role, with a valid amateur license on the slot's date. The
list offers only such people, and the server refuses anyone else. If the person named stops
qualifying, the control operator falls back to the default rule.

**Decided by** SK, 2026-10-15, on acceptance test T15: Part 97 requires a licensed control
operator, and the code had let a captain name an unlicensed member. *Record:*
`notes/2026-10-15_reconciliation-the-six-fixes.md` and `notes/2026-10-15_draft-message-to-naf.md`.

### A3. FR-49: fewer seats than the people holding a role

**Original (FR-49).** "The roles are *operator*, *mentor*, and *observer*, each with a maximum
count (0 to disable the role for that slot)." Silent on the people already holding the role.

**Decision.** A slot's count for a role cannot be set below the number of people holding that
role there. Such a change is refused and nothing is saved, with a message naming how many hold the
role ("1 person holds Observer here; remove them first, or keep at least 1 seat."). To shrink a
role, its people are removed first (FR-58).

**Decided by** SK, 2026-10-16, on acceptance test T16, which found that a lower count was accepted
and left a member holding a seat that no longer existed. *Record:*
`notes/2026-10-16_t16-two-gaps-and-two-decisions.md`.

### A4. FR-58: captains sign people up only on a published or locked event

**Original (FR-58).** "Captains, officers, and sysadmins can add, move, or remove any sign-up,
with a notice to the person affected."

**Decision.** Adding a sign-up for somebody else (Sign someone up) works only while the event is
published or locked. On a draft the control is not shown, and a request made anyway is refused.
Moving and removing are unchanged.

**Decided by** SK, 2026-10-16, on acceptance test T16, which found that a captain could sign a
member up on a draft (and on a canceled slot), and the member was told of a slot in an event they
could not yet see. *Record:* `notes/2026-10-16_t16-two-gaps-and-two-decisions.md`.

### A5. §2.4 and §2.5: who links and unlinks a minor's guardians

**Original.** §2.4 defines a guardian as "an account that is linked to one or more minor member
accounts", and the permission matrix of §2.5 has no row for making or ending that link. FR-109
gives converting a minor's account at 18 to "anyone who may convert a member's account at 18,
which the Faculty Advisor group holds (§2.1)".

**Decision.** Faculty advisors (and sysadmins) link and unlink a minor's guardians, as well as
converting the account at 18. A club officer holds none of these controls, though an officer sees
the minor's Guardians card. Unlinking a minor's last guardian is refused.

**Decided by** SK, 2026-10-21, on acceptance test T48. The controls were sysadmin-only as first
built (2026-09-15), were put behind the `edit_member_privileges` capability on 2026-09-17, and came
to the faculty advisor level with the advisor's request of 2026-09-20 ("Faculty Advisors need to
be able to set Category, Club Position, and Access"), which did not mention guardians; SK kept the
result. Officers seeing the card follows the advisor's answer to Q17 (2026-09-13: "keeping
guardian details to captains and officers"). *Record:*
`notes/2026-10-21_t48-conversion-and-guardian-links.md`.

### A6. FR-5 and FR-120: an invitation or entry link opened while signed in

**Original (FR-5).** "Completing an invitation's application admits the applicant as a Member
with the category set on the invitation; there is no review queue." FR-120 joins through an
entry link the same way. Neither says what happens when the browser is already signed in.

**Decision.** An invitation or entry link makes a new account only when nobody is signed in on the
browser. Opened from somebody's own session, it shows *Sign out first*, naming who is signed in,
with **Sign out and continue**, which signs out and comes straight back to the same form; nothing
is created until then. (Completing the form used to sign the browser into the new account and
replace the session it was opened from.) An existing guardian accepting a minor's invitation while
signed in as themselves is unchanged.

**Decided by** SK, 2026-10-22, having opened an invitation while signed in as a sysadmin and found
its form inside that session, and approved the fix the same day ("go ahead and implement fixes 1
through 5 in one batch"). *Record:* `notes/2026-10-22_end-of-day-start-here-tomorrow.md` and the
reconciliation note of the same date.

### A7. FR-101: the privacy notice states no retention period

**Original (FR-101).** "A privacy notice, presented at application and reachable from every page,
states what is collected, who sees it, how long it is kept (section 4.3), and how to ask for
closure (FR-11)."

**Decision.** The notice names no retention period. It says that a former member's record is
archived and what deletion leaves behind, and gives no number of days.

**Decided by** the advisor (W2NAF), 2026-09-19, taking the retention paragraph out of the notice:
"I don't want to put out a retention policy that has not been fully vetted." The test plan has
followed this since; this entry records it against FR-101. *Record:*
`notes/2026-09-19_reconciliation-after-the-profile-work.md`.

### A8. FR-117: the automated checks run in three browser engines

**Original (FR-117).** "Accessibility is verified: automated checks (an axe-core class of tool)
run on every page in the build pipeline and a failure blocks the deploy."

**Decision.** Every automated accessibility and layout check runs in each of the three browser
engines people use: Chromium (Chrome, Edge), Firefox, and WebKit (Safari). A page can pass in one
and fail in another; a skip link that left focus behind was found with VoiceOver in Firefox.

**Decided by** SK, 2026-10-22: "Use these two browsers to test against these accessibility
requirements because everyone uses different browsers, and it's important that it works across
all of them." *Record:* the reconciliation note of 2026-10-22.

### A9. FR-38 and §5.9: an event shown in UTC shows each time once

**Original (FR-38).** "All times are stored in UTC and displayed in UTC and in the event's display
zone side by side." **(§5.9)** "Displays show UTC and the event's zone together wherever a time
is shown."

**Decision.** Where an event's display zone is UTC, the two zones are one and each time is shown
once: on every roster row, in the event's span, and in the slot's heading. The roster then offers
no switch between zones, since there is nothing to switch to. An event in any other zone shows
both, as written.

**Decided by** SK, 2026-10-26, approving the fix for a contest roster that printed
"00:00–01:00 UTC" above "Mon 00:00–01:00 UTC" on every row and offered "Lead with UTC": "You can
go ahead and implement". *Record:* `notes/2026-10-26_bug-batch.md` and the reconciliation note of
2026-10-26.

### A10. FR-73 and FR-62: a slot's state reaches every reader as what it needs

**Original (FR-73).** "**At-risk warning**: when a slot inside a configurable horizon (default
72 hours) is *not viable*, *at risk*, or has an unconfirmed sign-up within 24 hours, the captains
receive a warning, and the people signed up receive a message saying what is missing and asking
them to help fill it." **(FR-62)** The
roster's words were changed on 2026-09-13 from *empty / not viable / viable / at risk* "so that a
newcomer reads an invitation, not a verdict."

**Decision.** *Not viable* and *at risk* name states, in the code and in these requirements. A
reader never sees them: every page that warns before a change, every message about a slot, the
captains' at-risk digest, and the roster export say what the slot needs, in the roster's words
(*needs someone with station access*, *needs one more person alongside …*). Captains read the
same words as members.

**Decided by** SK, 2026-10-26, choosing, of two options put to him, the roster's words for every
reader over keeping the state names in what captains read. *Record:*
`notes/2026-10-26_bug-batch.md` and the reconciliation note of 2026-10-26.

### A11. FR-27 and FR-126: the address is confirmed on the row that waits for it

**Original (FR-27, as superseded on 2026-09-20).** "The override is unchanged in substance and is
now the only door: an officer confirms the address on the member's own page (FR-126)."

**Decision.** The same override is also on the Approvals row that FR-27 holds up. Whoever may
confirm another member's address (FR-126) sees there each institution address on the account with
a button to confirm it, or, when there is none, a box to add one. Adding sends the member the
confirmation link, as adding on the member's own page does, and an address already confirmed to
another account is refused there as everywhere, so typing an address at approval still vouches
for nothing. Approving stays a separate act on the same evidence: a proved institution address
(§2.6). The same people can list the members still without one (Members, *Institution address*,
*Not proved*), and the audit row for a confirmation records which proof the address now holds.

**Decided by** SK, 2026-10-27, building it from a beta user's report of 2026-10-26: "Sysadmin need
to be able to manually approve the users email proofs." *Record:* the reconciliation note of
2026-10-27.

### A12. FR-38, FR-65 and §5.9: UTC leads, and the event's zone is beside it

**Original (FR-38).** "All times are stored in UTC and displayed in UTC and in the event's display
zone side by side." **(§5.9)** "Displays show UTC and the event's zone together wherever a time
is shown, because amateur radio runs on UTC and people live in local time."

**Decision.** On every page, UTC leads and the event's zone follows it. On the roster UTC is the
axis: the time column's header names the zone once, the rows carry no zone of their own, and
where the event's zone differs from UTC it is a column of its own, headed with its zone. A row
names its zone only where the clocks have changed during the event and it differs from the
header's. Elsewhere on a page (Home, Events, My Sked, the slot, the mentors page) a time reads
UTC first with the event's zone beside or beneath it. The member's switch to lead with the other
zone is gone. Mail is not yet changed: a reminder or notice still reads in the event's zone
first, as before. Both zones are still shown together, as the
original requires; only their order is now fixed. An event shown in UTC still shows each time
once (A9).

**Decided by** SK, 2026-10-30, asked whether the roster should lead with UTC and drop the switch
or keep the event's own zone first: "follow thru with your recommendation". *Record:* issue #161
in the private repository and the private repository's notes of 2026-10-30.

**Amended 2026-10-31: mail too.** Mail now follows the pages, and the sentence above that kept it
as before no longer holds. A slot or an event in a notice, the digest or an announcement reads UTC
first with the event's zone beside it in brackets, where the two differ; the reminder's subject
gives UTC and its body UTC on the first line, the event's zone on the second. Before this, most
notices gave a slot in the event's zone alone, short of FR-38's "side by side". **Decided by**
SK, 2026-10-31, asked whether mail should lead with UTC: "q2 - also yes". *Record:* issue #161 in
the private repository.

### A13. FR-65 and FR-95: a run of open hours is one row, and a strip shows the whole event

**Original (FR-65).** "The **roster page** for an event shows every slot in time order, grouped
by day […] with position columns (FR-51), each person's name […], role, and compact credential
badges […], the slot's status, and a filter for "problems only". […] The page works at phone
width and has a print layout."

**Decision.** Three or more consecutive hours in which every slot is open read as one row, its
hours and "<n> open hours", which opens in place to the hours themselves, each with its box and
link; without JavaScript the same link reloads the roster with the run open. A run breaks at a
slot with someone in it, a change of kind, a gap, and the day's end, and folds whole rows, so
the position columns stay aligned. Every slot is still on the page in time order, the folded
ones hidden until opened, and the print layout shows them all. A coverage strip above the roster
draws the whole event, a line a day and a mark per time span, its state a symbol as well as a
color (FR-62), each mark leading to its hour; it is hidden from screen readers and takes no tab
stops, since the roster says every slot's state in words (FR-116). The compact badges are marks
(S, I, CO, confirmed, checked in), each with its word for a screen reader and in the key.

**Decided by** SK: the roster as a log sheet filed under his direction on 2026-10-27 from a
design review of the application; the staged design, checked against these requirements,
approved on 2026-10-30: "follow thru with your recommendation". *Record:* issue #161 in the private repository and the private repository's
reconciliation note of 2026-10-31.

### A14. FR-46 and FR-48: the generator adds to the empty hours and keeps the grid

**Original (FR-46).** "On creating an event with operating periods, the system offers to generate
slots […] filling each period […]. Slots can be added, removed, split, merged, and re-timed by
hand afterwards." **(FR-48)** "[…] the generator asks the officer which hours on each day the
club intends to operate […] and generates slots only in those windows."

**Decision.** Once an event has slots, the generator's first action is **Add slots to the empty
hours**: in every position it fills only the time of the operating periods, or of the hours
given for each day, that no slot covers, cut from the start of each gap in the chosen length. It
keeps every existing slot, seat count and sign-up, so it works after members have signed up and
needs no confirmation. A range or a period added later, or a new position, gets its slots this
way. It makes operating slots only; setup, breakdown and the other kinds are added one at a time.
A canceled slot's time stays empty: a cancellation is a decision a bulk fill does not undo (a
slot added by hand may still use it). Replacing the whole grid stays, as before, only while
nobody has signed up and through its confirmation page.

**Decided by** SK, 2026-11-03, from beta users' report of 2026-10-26 ("Add a way to have to add
multiple time ranges for generating slots"): of the two readings put to him, adding to a grid
without replacing it, not different hours on different days; then, of three points put to him,
a canceled slot's time is not refilled, the fill makes operating slots only, and it asks for no
confirmation. *Record:* issue #153 in the private repository and the private repository's
session note of 2026-11-03.

### A15. FR-38, FR-46 and FR-48: the club's on-air hours inside the operating periods

**Original (FR-38).** "An event has one or more operating periods, each a UTC start and end.
[…] Slots are generated within periods (FR-46)." **(FR-48)** "[…] the generator asks the officer
which hours on each day the club intends to operate […] and generates slots only in those
windows."

**Decision.** The operating periods are the contest's span: when the event runs, as published,
and the dates the event shows everywhere. Inside them the club chooses its **on-air hours**,
when it means to be on the air; with none chosen, it is on the air for the whole of the periods.
They are chosen on the event's Slots step, before the generator, three ways: a grid of hour boxes
(a row per UTC day, a box per hour inside a period), a range typed to the minute, and the same
hours on every day (what FR-48 asked of the generator, now a shortcut that ticks the grid). They
are stored on the event. The generator, Regenerate and Add slots to the empty hours (A14) fill
only the on-air hours, slots starting from the start of each stretch; setup and breakdown go
before the first on-air hour and after the last. Changing the on-air hours never touches a slot:
the step says how many fall outside them. Add a slot keeps its rule that an operating slot fits
inside a period, and may sit outside the on-air hours, a captain's deliberate choice. Duplicate
copies them. One set of hours, one slot length and one set of seats for every position, as
before. This takes up the second reading A14 set aside, different hours on different days.

**Decided by** SK, 2026-11-05: "we're going to generate slots by just specifying what ranges we
actually want to operate in. So for example, we start off by saying, by default, let's say, it's
going to be the entirety of the event, but then the option is going to be to choose actual custom
time slots or operating periods at the at the generation stage", then, of the questions put to
him, the periods as the contest's span, the hours remembered, both a grid and typed ranges,
nothing else varying, boxes of one hour, slots from each stretch's start, setup and breakdown
around the first and last hour, and the daily hours as a shortcut. *Record:* issue #247 in the
private repository.

### A16. A15 and FR-48: the on-air hours are ranges typed to the minute

**Original (A15).** "They are chosen on the event's Slots step, before the generator, three ways:
a grid of hour boxes (a row per UTC day, a box per hour inside a period), a range typed to the
minute, and the same hours on every day (what FR-48 asked of the generator, now a shortcut that
ticks the grid)."

**Decision.** The on-air hours are chosen one way: a range typed to the minute, a start and an
end in UTC. The first range replaces the whole event; each one after it is added to the hours
chosen, joining a stretch it overlaps or touches, and the part of a range outside the operating
periods is cut off. Each stretch can be removed, and **Use the whole event** goes back to none
chosen. There is no grid of hour boxes and no shortcut for the same hours on every day. FR-48's
hours on each day are a range for each day: School Club Roundup's five weekdays are five ranges.
The rest of A15 stands.

**Decided by** SK, 2026-11-06, at the advisor's request: "the ticks for putting in the ranges is
not really needed. I think the range to a minute is fine and this is gonna be the default. NAF
actually requested it to be this. […] Also, same hours every day is not needed". *Record:* issue
#248 in the private repository.

### A17. FR-44: publishing waits for the required steps and for an event not yet over

**Original (FR-44).** "Publishing is an explicit action by an officer or captain, recorded with
who and when, and offers an announcement to members at that moment".

**Decision.** A roster event is published only once its required steps are done (Details,
Operating periods, Locations, Slots) and while its last operating period has not yet ended. Until
then the Publish button stays in its place, greyed, with the reason beside it ("Not ready to
publish: Slots is not done yet.", "Not ready to publish: it ended on <date> UTC."), on the Publish
step and on the event page's Draft banner, and the server refuses a publish sent anyway. A
display-only event (FR-45) needs none of these. A period that has already ended may still be
added, with a warning that names its end and asks to check the year, the likeliest cause. This
replaces "Publishing stays allowed, as it is today" in the Publish step's check (#175, confirmed
by SK on 2026-11-04).

**Decided by** SK, 2026-11-10, after a reproduction showed an event with only a title published,
listed for every member and announceable to all of them: "refuse but the publish button is greayd
out with an explanation and whatever you suggested with line what's missing"; and for dates in the
past, of the options put to him, "Warn + no publish". *Record:*
`notes/2026-11-10_event-creation-gaps.md` in the private repository.

**Amended** by SK, 2026-11-10, after trying it on a phone: "instead of the greyed outpublish button
there should be a line". Until the event can be published, the line saying why ("Not ready to
publish: …") stands in place of the Publish form, on the Publish step and on the Draft banner;
there is no greyed button. The rest of this entry stands.

### A18. FR-38 and FR-102: removing an operating period

**Original (FR-38).** "An event has one or more operating periods, each a UTC start and end.
[…] Slots are generated within periods (FR-46)."

**Decision.** Removing a period confirms first, saying what goes with it. The live operating
slots that period alone holds are canceled with it, as every slot is canceled and never deleted
(FR-102); setup and breakdown slots, which sit outside the periods by design (FR-47), stay, and so
does any slot another period still covers. While anybody is signed up in one of those slots,
nothing is removed, as with the bulk cancel: their captain removes them, or cancels the slot and
tells them, first. Before, Remove deleted the period at once and left its slots, and the people in
them, outside the event.

**Recommended** to SK on 2026-11-10 after reading the creation flow, and built at his word that
day: "let's tackle each of the gaps sequentially - reproduce first, research the fix and
implement". *Record:* `notes/2026-11-10_event-creation-gaps.md` in the private repository.

### A19. FR-38: an operating period is edited, and two periods do not overlap

**Original (FR-38).** "An event has one or more operating periods, each a UTC start and end.
[…] Slots are generated within periods (FR-46)."

**Decision.** A period has an Edit beside its Remove. Made longer, every slot stays and the new
time is empty until Add slots to the empty hours fills it. Made shorter, the live operating slots
left outside every period are canceled, as when a period is removed (A18); while anybody is signed
up in one, nothing changes. The on-air hours (A15) are cut to the periods as they now stand.
A period that shares time with another of the same event is refused, added or edited, naming the
one it overlaps; one that starts as another ends is a second period, as a split contest has.
Before, a wrong end time meant removing the period and adding it again, and the hours of the
slots canceled with it could not be filled again in bulk (a canceled slot keeps its hour, A14): a
three-hour period added back got one slot. Two overlapping periods were accepted without a word.

**Decided** by SK on 2026-11-11, of the gaps put to him that day: "Yeah, i'd fix all 6".
*Record:* `notes/2026-11-11_event-management-gaps.md` in the private repository.

### A20. FR-49: slots are not made with no seat at all

**Original (FR-49).** "Each slot has capacity per **role** […] each with a maximum count (0 to
disable the role for that slot)."

**Decision.** The generator and Add a slot refuse a form in which every role's count is 0: "Give
at least one seat: a slot with none cannot be signed up for." One role at 0 is still how a role
is turned off. Before, such a grid was made and the event published, and members saw a roster
nobody could sign up for. A slot's seats can still all be set to 0 afterwards on its own page,
where A3 governs.

**Decided** by SK on 2026-11-11, as A19. *Record:* the same note.

### A21. FR-51: removing a position

**Original (FR-51).** "An event has one or more **locations**, and each location has one or more
**positions**; every slot belongs to a position."

**Decision.** Remove on a position opens a confirmation saying how many slots go with it. While
anybody is signed up in one of them it is refused, and the dialog offers only Keep the position.
The last position of a location takes the location with it, and the dialog says so, since a
location is its positions. An event that is no longer a draft keeps at least one position. The
removal is in the audit log. Before, Remove deleted the position and its slots on one click.
The slots are deleted with their position, not canceled: a slot belongs to a position and cannot
outlive it. That corrects A18, which said "every slot is canceled and never deleted (FR-102)":
FR-102 is the callsign change and no requirement says it; FR-52 is the one that cancels a slot,
and regenerating a grid nobody has signed up in (A14) deletes slots too.

**Decided** by SK on 2026-11-11, as A19. *Record:* the same note.

### A22. FR-44: completing asks first, and a draft never published is deleted

**Original (FR-44).** "An event has a lifecycle: *draft* […], *published* […], *locked* […],
*completed*, *canceled*. […] *Completed* is set by a captain or officer, or automatically once
the last slot has ended, whichever comes first."

**Decision.** Mark completed opens a confirmation, because it cannot be taken back: "confirmaton
only" (SK), so a completed event is not reopened. A draft that was never published can be deleted
outright by an officer from the Publish step, behind a confirmation with a tick box: no member
ever saw it, so nobody is told, and the audit log keeps the line. "yes, truly delete it" (SK).
An event that has ever been published, even one taken back to draft, is canceled and never
deleted. Before, a draft made by mistake, or a copy not wanted, could only be canceled and stayed
in the record.

**Decided** by SK on 2026-11-11, as A19. *Record:* the same note.

### A23. FR-46: re-timing, splitting and merging a slot that has people in it

**Original (FR-46).** "Slots can be added, removed, split, merged, and re-timed by hand
afterwards."

**Decision.** The text does not say what becomes of the people in the slot. On a slot's page a
captain finds **Change the time, split or merge**:

- **Moved**, the people stay in it. Each is told the old time and the new, and is asked to
  confirm again, because the confirmation and the reminder were for the old time (FR-72). The
  slot must still fit: an operating slot inside an operating period (FR-38), and not on another
  slot's time in its position.
- **Split**, each person is in both parts, since they signed up for the whole of it, with their
  role, note and confirmation; both parts have the same seats, sign-up rules and waitlist. Nobody
  is told, since nobody's hours change. Each part is at least 15 minutes.
- **Merged**, only with the slot that follows straight on in the same position, of the same kind.
  Everyone from both is in the one slot; someone in both becomes one sign-up, in the role held in
  the earlier slot; each role keeps the larger seat count, raised to hold everyone (A3). People
  whose hours grew are told and confirm again; someone who held both keeps a confirmation only if
  both were confirmed. The later slot is canceled, as a slot taken off the roster is.
- **None of it** once the slot has started, once anybody in it has been checked in or marked a
  no-show (FR-113, FR-124), or once the event is completed or canceled: attendance stays true.

**Decided** by SK on 2026-11-11, each from options put to him: "Stay, told, confirm again";
"Both halves"; "Back-to-back only"; "Refuse". *Record:*
`notes/2026-11-11_event-management-gaps.md` in the private repository.

### A24. FR-7: a faculty advisor may issue a temporary password, below their own level

**Original (FR-7).** "Sysadmins can reset any account's password to a generated temporary,
one-time password. [...] it is shown once to the sysadmin, who passes it to the member by whatever
means they choose."

**Decision.** The capability (*Issue a one-time password for someone who cannot get in*) may be
given to a permission level below sysadmin, as any capability is (TR-42); W3USR gives it to its
faculty advisors. Whoever holds it below sysadmin issues one only for an account strictly below
their own level: an advisor may help a member or an officer, never another advisor or a sysadmin.
A temporary password signs in as the account, so from a level no higher than the account's own it
would be a way up, as `may_set_access` already guards the groups. A sysadmin still issues one for
anyone but themselves. Everything else in FR-7 stands: shown once, never emailed, expiring unused.

**Decided** by SK on 2026-11-12: "give this capability to a faculty advisor". The bound below the
holder's own level was added with it, since without it an advisor could take over a peer's or a
sysadmin's account.

### A25. FR-82: mail the sign-in library sends is filed without its link

**Original (FR-82).** "Every message the system sends, or would have sent, to a person is visible
to that person in the application ("my messages"), so a lost or undelivered email is recoverable
and a guardian can see what a minor was sent."

**Decision.** The password reset and the address confirmation are sent by the sign-in library,
not through the club's own messages, and until 2026-11-12 they were filed nowhere, carried no
Reply-To (FR-69), and reached a minor without the guardians (FR-70). They now take all three. The
copy filed in the person's messages says what was sent, when and to which addresses, and **leaves
the link out**: officers read the outbox (FR-82's own officer view), and a live reset link there
would open the account. Nothing that matters is lost, since a person reading their messages is
already signed in. A minor's reset goes to the guardians as well as to the address typed in:
FR-70 says there is no path by which a minor is messaged without the guardian, and it outranks
FR-107's "to that address" for a minor. An adult's reset still goes only to the address typed in.

**Decided** by SK on 2026-11-12, from the choice between this and keeping the whole mail hidden
from officers: "include the addenda and commit the fixes". *Record:* this addendum.

### A26. Section 2.6: an address is confirmed for someone else only below one's own level

**Original (section 2.6).** "Any address the member has **confirmed** signs them in, by following
a link sent to that address or by an officer saying it is theirs (the same waiver as FR-120)."

**Decision.** An officer, or anyone holding *Add an address to another account, and confirm one*,
adds and confirms an address only on an account strictly below their own level; the same holds
for taking an address, its confirmation or its club mail off another account. A confirmed address
receives the password reset (FR-107), so on a peer's or a sysadmin's account the officer's word
was a way into it: the 2026-11-12 audit found an officer and an advisor could take over a
sysadmin's account that way. The bound is A24's, shared by the code. An officer still confirms a
member's address, which is the help section 2.6 meant; an advisor's or a sysadmin's address is
confirmed by its owner or by a sysadmin. The page draws only the controls the reader may use.

**Decided** by SK on 2026-11-12, with this entry approved the same evening.
*Record:* this addendum.

### A27. FR-44 and FR-74: completing an event early tells the people with slots still to come

**Original (FR-44).** "*Completed* is set by a captain or officer, or automatically once the last
slot has ended, whichever comes first." **(FR-74)** "when a slot, an event, or a sign-up is
canceled by someone other than the member, everyone affected is told".

**Decision.** Completing an event by hand while people hold slots that have not started is, for
them, a cancellation of those slots by someone else, though the event is not canceled. Each of
them is told once that their slots will not run (*Event finished early*, in the cancellation
category, which nobody can switch off). The confirmation (A22) says how many people that is before
anyone confirms, and the page after says how many were told. Completion once the last slot has
ended tells nobody, since nobody has a slot ahead.

**Decided** by SK on 2026-11-12: "let's go with your recommendation" (tell them, and say how many
in the dialog), from the choice between that and a warning in the dialog alone. *Record:* this
addendum.

### A28. FR-62 and FR-73: a slot that can run is Covered, with no note about one person

**Original (FR-62).** "*Covered* with a note when it depends on one person (if they cancel, it
fails)". **(FR-73)** "when a slot inside a configurable horizon … is *not viable*, *at risk*, or has
an unconfirmed sign-up within 24 hours, the captains receive a warning".

**Decision.** A slot that can run reads **Covered**, whoever it depends on. There is no "depends
on one person" state anywhere a person sees it: no note on the roster or in the slot, no choice in
Announce's filter, no count, no confirmation when changing role, and no warning email. FR-73's
warning goes when a slot cannot run or has an unconfirmed sign-up within 24 hours. *Below preferred
class* (FR-61) stays.

**Decided** by NAF on 2026-11-12: "just simplify it to 'Covered'. Don't worry about backups", and
the scope confirmed the same day: "remove it everywhere, including the captains' and slot-mates'
warning emails". *Record:* this addendum.

### A29. FR-51: a new event starts at the club station, described in Settings

**Original (FR-51).** "The default event has one location, the club station, with one position,
and a captain adds more." A new event had no location at all.

**Decision.** Every new event that is not display-only is created with one location, the club
station, named by the club setting **What the station is called**, marked as the club station,
with one position, **Station**. The station's address, directions and know-before-you-go text are
club settings beside its name, and the new location carries them. A captain renames, removes or
adds locations as before; events made earlier are left as they are; a display-only event has none.

**Decided** by NAF on 2026-11-12 (the club station as the default location) and by SK on
2026-11-16: created with the event, with the station's details as club settings. *Record:* this
addendum.

### A30. FR-49: changing seats on many slots at once

**Original (FR-49).** "Event-level defaults apply to generated slots and can be overridden slot by
slot." Once people had signed up, seats could be changed one slot at a time only.

**Decision.** A captain ticks slots on the roster (or **Select every slot**) and uses **Change
seats**: for each role, leave as is, set to N, add N or remove N. A review says what changes, on
how many slots, and which slots are left alone because people hold more seats than they would
have; nothing changes until it is confirmed. Everyone signed up keeps their seat, a seat added is
offered to the waitlist (FR-57), and each slot changed is in the audit log.

**Decided** by NAF on 2026-11-12 ("a way to make global changes to all slots, even after people
have signed up") and by SK on 2026-11-16: set, add or remove. *Record:* this addendum.

### A31. FR-58 and FR-64: a member is chosen by typing, not from a list of everyone

**Original (FR-58).** "Captains, officers, and sysadmins can add … any sign-up". The forms that
name a member (sign someone up, appoint a captain, a responsible adult who is a member) listed the
whole membership in one drop-down.

**Decision.** Each of them asks for part of a name or callsign and offers the few members who
match. In **Sign someone up** the role comes first, and the matches leave out whoever is in the
slot already and whoever the role's rule would refuse. Members are listed without regard to case.

**Decided** by NAF on 2026-11-12 ("I don't think this is sustainable as a drop-down in the
long-term") and by SK on 2026-11-16: the role first. *Record:* this addendum.

### A32. FR-38: one start and end per event; a split contest's break is on-air hours

**Original (FR-38).** "An event has one or more operating periods, each a UTC start and end.
Contests with an overnight break (the Pennsylvania QSO Party runs 1600Z to 0400Z Saturday into
Sunday and again 1300Z to 2200Z Sunday) are two periods."

**Decision.** An event has one **start and end**, its whole span. A split contest's break is
expressed as **on-air hours** (A15, A16) inside that span, not as a second period. One word per
idea: *Event start and end* is the event's span; *on-air hours* are when the club is on the air
inside it; *slots* are what people sign up for. No page says "operating period"; "operating"
stays only as the kind of slot. Events made with more than one period are merged into one span,
from the first start to the last end, and their breaks become time outside the on-air hours, so
nothing that was off the air comes on. Once set, the start and end are edited and never removed,
and an operating slot has to fit inside the on-air hours, so none is placed in a split contest's
break (SK, 2026-11-16, after the findings).

**Decided** by SK on 2026-11-16, from the choice NAF's report set out ("Operating periods" read
as what a slot is; option (b), one span per event, over (a), words only). *Record:* this
addendum.

### A33. FR-45: a regular meeting or net says when it meets in fields

**Original (FR-45).** "Events can be marked as recurring for display purposes (the club's weekly
net, monthly meeting) without slots". When it met was free text ("When it recurs, in words"), on
every event's form, with the time zone typed inside the text.

**Decision.** A display-only event says when it meets in fields, asked only of a display-only
event: how often (every week; every month on a weekday, first to fourth or last; every month on a
date), the day, a start time and an optional end, in the event's own time zone chosen from the
list. The site writes the line members read ("Tuesdays, 8:00 PM EST") and shows the next date on
the event's page. An optional note says what the fields cannot ("not during finals week"). The
free text already saved was read into the fields where it could be, and kept as the note where it
could not; nothing was guessed.

**Decided** by NAF on 2026-11-12 (structured times, shown only when Display only is ticked) and by
SK on 2026-11-16: the three patterns, the note, reading the old text, and the next date. *Record:*
this addendum.

### A34. FR-38 and A12: one form for every date and time; UTC typed as numbers

**Original (FR-38).** "All times are stored in UTC and displayed in UTC and in the event's display
zone side by side." A12 kept UTC first. Neither said how a date reads: about a dozen forms were
in use ("21 November 2026", "Sat 21 Nov 21:00Z", "21 Nov 2026 21:00 UTC"), and UTC was typed in
the browser's own box, which follows the computer's locale (11/21/2026 09:00 PM on a US machine).

**Decision.**
- Every UTC date and time reads `Sat 21 Nov 2026 21:00 UTC`, on pages, in mail, the PDF and the
  outbox. In rows and lists, where the event gives the year, `Sat 21 Nov 21:00 UTC`.
- A plain date that is not an instant (a license's expiry, a join date): `21 Nov 2026`.
- A local time beside UTC follows the US convention: `Sat, Nov 21, 4:00 PM EST`. UTC still leads
  (A12).
- Output for machines (CSV, the calendar feed) stays ISO 8601.
- UTC is typed as numbers in a plain box: `2026-11-21 21:00`, or `2100` with no colon as contest
  rules write it, whatever the browser's language. A plain date is typed `2026-11-21`.

**Decided** by NAF on 2026-11-12 ("make sure all UTC datetimes throughout the system are
displayed in [this] 24 hour format, not just the pickers"; "Keep the weekday"; the month as a
word) and by SK on 2026-11-16: the year dropped in rows and lists, plain dates as `21 Nov 2026`,
ISO kept for machines, and `2100` accepted. *Record:* this addendum.

### A35. A34: the browser's own date and time picker, in UTC or the event's own clock

**Original (A34).** "UTC is typed as numbers in a plain box: `2026-11-21 21:00`, or `2100` with no
colon as contest rules write it, whatever the browser's language. A plain date is typed
`2026-11-21`."

**Decision.**
- Every box that takes a UTC date and time is the browser's own date and time picker
  (`datetime-local`): Event start and end, the on-air hours, Add a slot, a slot's Move and Split,
  The copy starts, and an opening's Opens at.
- Each form with such a box has a **Times in** switch: **UTC**, or the event's own zone (its
  display zone, else the club's), named as the browser names it, *Eastern Time (ET)*. Flipping it
  converts the boxes, the labels follow (*Starts (UTC)*, *Starts (ET)*), and a line under each
  box gives the same moment in the other clock (*= Sat, Nov 21, 4:00 PM EST*, or *= Sat 21 Nov
  2026 21:00 UTC*). It starts in UTC, or on the clock the person last chose in that browser.
  Whatever the clock, the time is stored and shown in UTC as A34 says.
- Without JavaScript there is no switch and every box is UTC. Where the event's zone is UTC there
  is nothing to switch to, and no switch.
- Every box that takes a plain date is the browser's own date picker: an entry link's Expires on,
  a license override's Expires, and the computer password's Effective date.
- The picker shows the date and time the way the computer's language writes them (on a US
  machine, `11/21/2026, 09:00 PM`). What it sends is ISO 8601; a typed `2026-11-21 21:00` or
  `2100` still reads where a box is filled some other way.
- On the event's clock, a time the clocks skip (the hour they go forward) or repeat (the hour they
  go back) is refused, not guessed: "1:30 AM on 1 Nov happens twice in the event's time zone, as
  the clocks go back. Enter it in UTC instead." The line under the box says the same before the
  form is sent. (SK, 2026-11-16, after research found a guess there put the line under the box
  and the stored time an hour apart.)
- Everything A34 says about how a date and time reads on a page, in mail, the PDF, the outbox
  and for machines is unchanged.

**Decided** by SK on 2026-11-16: "we need date and time picker rather [than] free form" for
events, slots and the rest, choosing the browser's own picker over a calendar with a separate
24-hour time box and over a picker built for ARCOps; then "two modes, either UTC or local time",
because, as NAF raised, some people know only US time while contests run in UTC. SK chose a
switch on each form over a profile setting and over both clocks side by side, starting in UTC.
*Record:* this addendum.

### A36. FR-86: Covered means one thing, the roster's

**Original (FR-86).** "Participation report per event and per period: hours scheduled, hours
covered, hours viable, people scheduled and people who checked in (FR-113), first-time
participants."

**Decision.**
- On the roster a slot that can run is **Covered** (A28). The report says the
  same: **Hours covered** is the hours of slots that can run, which FR-86 called *hours viable*.
- What FR-86 called *hours covered*, the hours of slots with anyone signed up, is **Hours with
  someone signed up**.
- The spreadsheet's columns follow: `hours_signed_up`, then `hours_covered` (slots that can run).
  A sheet downloaded before 2026-11-17 has `hours_covered` meaning signed up, and `hours_viable`.

**Decided** by SK on 2026-11-17, approving the fixes from that day's code audit, whose finding 7
was that the report's *Hours covered* counted slots the roster marks as needing someone.
*Record:* this addendum.

### A37. §2.4: a member under 18 holds at most the Member level

**Original (§2.4).** The section says how a guardian acts for a minor and resets their password
(FR-7), and says nothing about which level a minor's account may hold.

**Decision.**
- An account under 18 holds the Provisional or the Member level and nothing above it, and is
  never a sysadmin. The permission level list offers nothing higher for one, and nothing gives
  one a higher level.
- A guardian's password reset for their ward therefore never hands out more than Member; for an
  account that holds more from before this, the reset is refused.
- Converting a minor's account at 18 (FR-109) issues a temporary password, so it is refused, in
  the same way, for an account that holds more than Member from before this.

**Decided** by SK on 2026-11-17: "under-18 account only up to
member". *Record:* this addendum.

### A38. §5.9, FR-38, A12, A34 and A35: for now, pages show the viewer's own time, never UTC

**Original (§5.9).** "Displays show UTC and the event's zone together wherever a time is shown,
because amateur radio runs on UTC and people live in local time." A12 put UTC first on every page
and made it the roster's axis; A34 gave UTC its one form; A35 made each time box start in UTC
with a switch to the event's own clock.

**Decision.** A temporary departure, until a better design is chosen:
- **Every page shows times in the viewer's own time zone only, never UTC**, in the US convention
  local times already followed (`Sat, Nov 21, 4:00 PM EST`). The zone is the browser's: the page
  names it in a cookie, and the server draws each page in it. Before the browser has named one
  (the first page a browser opens) the club's zone stands in. The zone's short name is still
  printed, so a time is never ambiguous.
- **The roster has one time column**, the viewer's, named once in its header, with day headings
  in that zone and rows in 12-hour time (`8:00–9:00 PM`, `11:00 PM–midnight`). A row names its
  zone only where the clocks have changed during the event.
- **Time boxes are on the viewer's clock**, with no UTC switch. The page sends each as ISO 8601
  with the browser's offset (`2026-11-21T16:00-05:00`); without JavaScript the box is read on the
  clock the page was drawn in. A time the clocks skip or repeat is still refused, not guessed:
  "Choose a time outside that hour."
- **The UTC clock at the top of every page is removed.**
- **Unchanged:** everything is stored and worked out in UTC (TR-14); slot boundaries never move
  when the clocks do. Mail is unchanged, and so is its copy on My messages; the signed
  agreement's PDF keeps UTC; and output for machines (CSV, the calendar feed, the audit record)
  stays ISO 8601 in UTC. An hour limit's *UTC day* or *Local day* (FR-39) is a rule, not a
  display, and is unchanged.

**Decided** by NAF, who set user convenience above the requirements as written, as SK relayed on
2026-11-18 ("The priority is the user convenience over reqs - noted by NAF. People using the
website can be confused"), and by SK the same day: "remove the UTC from the frontend all together
for now and use local zone only (we will temporarily violate the change until a better [one])
and the backend side of things will stay in UTC." SK chose the browser naming its zone to the
server over the browser rewriting each time on the page. *Record:* this addendum and the session
note of 2026-11-18.

### A39. FR-118: what deleting an account clears, and what it keeps

**Original (FR-118).** Deletion "removes name, callsign, emails, phone, preferences,
browser-notification subscriptions, guardian links, and responsible-adult designations" and
replaces the person on past rosters with "deleted member", "so counts and hours stay right while
nothing identifies them". It keeps signed agreements and their PDFs, and the audit log keeps its
entries "with the deleted account's identifier and the deletion itself recorded". It says nothing
of the person's messages, invitations, notes on sign-ups, or two-step verification.

**Decision.**
- **A responsible-adult row** that named the deleted member stays, so the minor's slot reads as it
  did, but reads "Deleted member" with no email or phone.
- **Their two-step verification** (authenticator apps, passkeys, recovery codes) is deleted.
- **Messages sent to them** keep their date, kind and subject, so the outbox's history and counts
  hold (FR-82), but lose their recipient addresses and their text. **Messages about them sent to
  others**, such as a captain's notice, are the recipient's and stay.
- **Invitations** to any of their addresses, or the one they accepted, keep who invited, when and
  as what, but lose the address.
- **Their notes to captains** (FR-110) on the sign-ups that stay for counts and hours are cleared.
- **The deletion's own audit entry** names the account by its identifier and counts what went and
  what stayed; it does not copy the name, callsign or addresses it removed. Earlier audit entries
  that mention the person stay as written, because the log is append-only (TR-21).
- **The confirmation** says all of this, and its count of future sign-ups is the number actually
  withdrawn: a sign-up kept for attendance in a slot under way is neither counted nor withdrawn.

**Decided** by SK on 2026-11-19 (the outbox, invitations, notes and
the audit entry each chosen as recommended). *Record:* this addendum.

### A40. FR-64: a guardian on the same slot is the minor's responsible adult

**Original (FR-64).** "When a guardian signs a minor up for a slot, they designate one or more
**responsible adults** … A minor's sign-up with no responsible adult designated makes the slot
*not viable*." A guardian who signed up for the same slot as their ward was not counted until
someone named them by hand, so the slot read *Needs a responsible adult* with the guardian in it.

**Decision.**
- **A guardian on the slot is named automatically.** When a minor and one of their active, adult
  guardians both hold a sign-up on the same slot, whichever signed up second, the guardian is
  named the minor's responsible adult for that sign-up, as if the guardian had picked themselves
  by name. This holds however the sign-up was made: on the slot, several slots at once, a captain
  signing someone up, a waitlist place taken, or two slots merged. Pairs already signed up for a
  slot ahead were named when this change was deployed.
- **It reads as any other designation.** The roster, the slot's *who accompanies* list, check-in
  and its *present* tick read it as they read an adult named by hand, and the audit log records
  it as `responsible_adult.named` with *guardian on the slot*.
- **It goes when the guardian leaves.** When the guardian gives the slot up, is removed by a
  captain, or loses access, the automatic designation goes with them (`responsible_adult.removed`,
  *left the slot*), and the slot reads *Needs a responsible adult* again unless someone else is
  named. The cancel's warning counts it already gone. An adult named by hand stays, as before.
- An automatic designation still counts if the guardian link ends while both remain on the slot;
  the captain or guardian edits the designation then, as for any other.

**Decided** by SK on 2026-11-23, answering a guardian's report of 2026-11-21 (they had
signed up for the same slot as their ward and were still told a responsible adult was needed): the
ordinary designation written automatically, rather than counted without one or offered as a
question at sign-up, and removed when the guardian leaves. *Record:* this addendum.

### A41. FR-70: a minor's message says whose it is

**Original (FR-70).** "Every message to a minor is delivered to the guardian's address(es), with the
minor's own address included only if one is on file." Every message is written to its member in
the second person, so a guardian who is also a member could not tell a message about their ward's
slot from one about their own.

**Decision.**
- **The subject starts with whose it is:** `[For Quinn V.]` before the usual subject, the
  minor's name as members see each other (FR-67).
- **The first line names the minor in full:** *This message is for Quinn Vale (under 18) and goes
  to Quinn's guardians as well.* It reads true in the guardians' copy and in the minor's
  own, so it does not say "you receive this as a guardian".
- **It applies to every message** to a minor who has an active guardian, whatever its template,
  including one a club edits or adds, and the outbox, My messages and the browser notification
  carry the same subject and line as the email. The sign-in library's own mail (a password reset,
  for example) is sent as that library writes it, and its copy under My messages is unchanged.
- A message to anyone else is unchanged.

**Decided** by SK on 2026-11-23, taking up a guardian's report of 2026-11-21 (that
a guardian should "actually see it is for [the minor] and not for me") as proposed there, with
the first line reworded to read true for the minor as well. *Record:* this addendum.

### A42. FR-113: one tap checks in the whole run of back-to-back slots

**Original (FR-113).** "A member checks in when they arrive for a slot … a single large **Check
in** button for that slot; one tap, no further page, no confirmation dialog." A member holding
back-to-back slots had to tap again for each one, each only inside its own window, and was
reported as not checked in 15 minutes into every slot after the first.

**Decision.**
- **The run** is the sign-up checked in plus the same member's later sign-ups in the same event
  whose slot starts exactly when the one before it ends, whatever the position. A canceled slot
  is not in it, and the first gap ends it.
- **One tap checks in the run.** The button stays one large button, no dialog; when the run is
  longer than one slot it names the span, *Check in, 5:00–7:00 PM (2 slots)*, and so does the
  message after it. Each sign-up gets the time of the tap and who checked it in; one audit row
  (`signup.checked_in`) lists the run. Only the tapped slot's check-in window applies. A later
  slot already checked in keeps its own time, and the later slots are not offered a button of
  their own.
- **No-show notices** stop for the later slots, since they are checked in. The participation
  report and hours read them as attended, as any check-in.
- **Accepted consequence.** The later slots are credited (FR-124) and, for a minor, the adult is
  recorded as present (FR-64) without anyone being there to check again. A member who leaves
  without cancelling the rest of the run is no longer flagged; a captain's no-show mark is the
  only correction (SK, 2026-11-23).
- **Leaving early** stays as FR-113 has it: the member cancels the rest of the run. A sign-up
  checked in for a slot that has not started can be given up; once its slot starts, the
  attendance stays in the record (#251).
- **Captains** checking someone in from a slot check in the run the same way.
- **A minor's run** records the chosen responsible adults as present on each slot where one of
  them is designated (FR-64), matched by member or by name. The run stops at the first slot
  with none of them named; that slot is checked in on its own, and the message says so.

**Decided** by NAF on 2026-11-21 ("if you check in for a shift, it should
check you in for all consecutive shifts"), one tap rather than a second *Check in through …*
button; built by SK on 2026-11-23. *Record:* this addendum.

### A43. FR-96: signing out takes the offline copies with it

**Original (FR-96).** "A service worker that caches the shell and the member's own schedule for
offline reading." It said nothing of what happens to that copy when the member signs out, and the
copy outlived the session: on a shared computer, My schedule and My messages, with the member's
name and callsign, were still readable offline by whoever used the browser next.

**Decision.** A signed-out page asks the service worker to drop the offline pages (My schedule and
My messages, whatever their query string), and a page reached by a redirect, which is the sign-in
page, is never kept as a member's own. The shell's static files stay cached; they carry nobody's
details.

**Decided** by SK on 2026-11-24. *Record:* this addendum.

### A44. FR-39: on-air time is the station's

**Original (FR-39).** "A maximum number of on-air hours per calendar day … a maximum total for the
event, and a minimum break length that counts as off time." The limits were counted by adding up
every operating slot, so two positions on the air at once counted twice, and the minimum break was
shown and never used.

**Decision.** On-air time is the station's: the clock time any operating slot covers, so positions
on the air together count once, and a gap shorter than the minimum break is on-air time, not a
break. A day's hours, the event's total, the Coverage card's operating hours, and the slots
marked *over limit* (FR-62) all follow from it. The report that raised it read the limit as each
person's; FR-39's words and its School Club Roundup example are the station's, and that reading
stands.

**Decided** by SK on 2026-11-24. *Record:* this addendum.

### A45. FR-67, §2.1: a captain sees the contacts of the people on their own event

**Original (§2.1, FR-67).** The matrix's *View participants' phone and email* is held by the
sysadmin, faculty advisor and officer levels and by a per-event captain (**E**). Nothing in the
application showed them: a member-level captain saw neither phone nor email, and the
`view_participant_contacts` capability was declared and consulted nowhere, so ticking it on a level
changed nothing.

**Decision.** As the matrix says. On a slot's page and dialog, each person's email and phone, as
links, sit beneath their name for anyone whose level holds `view_participant_contacts` and for a
captain of that event, at any level; a captain of another event, and every other member, see
neither. A minor's guardians and responsible adults stay as FR-64 has them.

**Decided** by SK on 2026-11-24 ("yes captains see the
participant's contact details"). *Record:* this addendum.

### A46. FR-34: the rotation summary to whoever rotated and to every sysadmin

**Original (FR-34).** "When the previous password's holders include people whose IT access has
since expired, the rotation notice to the sysadmin lists them." Since FR-32's change of 2026-09-20
an advisor rotates the password, and the summary went to whoever rotated it, so a sysadmin rarely
saw it.

**Decision.** The summary goes to whoever rotated the password and to every sysadmin, once each:
the advisor sees what their rotation did, and the sysadmins, who act on it on the computers, see
whom it cut off.

**Decided** by SK on 2026-11-25. *Record:* this addendum.

### A47. §7: every installation credits NASA's award, and links to the full acknowledgment

**Original (§7).** The licensing and governance section names the license, the AI rules and the
marks; it says nothing about funding. The footer's credit is the software's attribution alone
(`docs/NAME.md`).

**Decision.** ARCOps's development is supported by NASA under award No. 80NSSC25K7026, whose
terms ask for an acknowledgment wherever results are disseminated. The footer of every page, on
every club's installation, adds "Development supported by NASA award 80NSSC25K7026" to the
product credit, linking to an Acknowledgments page at `/acknowledgments/`. That page, open
signed in or not, carries the award's sentence ("This material is based upon work supported by
NASA under award No. 80NSSC25K7026.") and NASA's disclaimer. The README, `NOTICE` and the
onboarding page carry the same text.

**Decided** by SK on 2026-11-26, on W2NAF's request in this repository's issue #21. *Record:*
this addendum.

### A48. FR-8: a plausible callsign, and no portable suffix

**Original (FR-8).** Callsign: "Uppercase, validated as a plausible callsign." The shape was not
defined, and the fields only uppercased what was typed, so `HELLO!!` was accepted.

**Decision.** A plausible callsign is 3 to 7 letters and digits, with at least one of each. A
portable or mobile suffix (`/P`, `/M`) is refused rather than stripped: the stored callsign is
the one the FCC record is looked up by, and quietly dropping part of what a member typed would
leave them unaware of it. Every field that takes a callsign checks it the same way and says, in
plain words, "Type the callsign as licensed: 3 to 7 letters and digits, such as K1ABC, without a
suffix like /P."

**Decided** by SK on 2026-11-26. *Record:* this addendum.

### A49. FR-72: one reminder per member, event and club-local day

**Original (FR-72).** "Reminder: 24 hours before each slot (configurable per event), each person
signed up receives a message with the slot time in UTC and local, the location and position,
their role, …" One message per slot, so a member with fourteen slots in a contest got fourteen,
each repeating the same know-before-you-go text and contacts.

> Also, I think we should combine reminder notifications for a contest to be one per day
> covering multiple slots, or something like that. If I'm signed up for 14 slots in November
> Sweepstakes, I'd prefer one reminder showing my schedule for the whole event, rather than 14
> individual emails. — NAF, 2026-11-21

**Decision.** A member gets **one reminder per event per club-local day**, sent the event's
reminder time before their first slot that day. It lists each slot of theirs that day with its
own time (UTC and local), role, location and position, control operator and slot-mates, and its
own **cannot make it** link; the know-before-you-go text and the contacts appear once; one
**confirm** link confirms them all. A slot moved since the reminder was sent is left out of that
confirmation and asks again. A sign-up made after the day's reminder went out gets a reminder of
its own. A day with one slot reads as the single reminder always has. Warnings (FR-73) and
cancellation notices (FR-74) stay one per slot, since each reports a problem with that slot.
One per day rather than one per event, so that a multi-day event does not ask for confirmation
days ahead, and each confirmation lands near the slots it covers.

**Decided** by SK on 2026-11-27, of the two options NAF asked to have weighed (one per event, or
one per day). *Record:* this addendum.

### A50. FR-55, FR-57, FR-58: a slot that has ended takes nobody; an offer holds its seat

**Original (FR-55).** "An eligible member signs up for a slot in a role in one action, and can
select a run of consecutive slots at once." **(FR-57)** "If a place opens, the first waitlisted
person is offered it by message and has a configurable window to accept before it passes to the
next." **(FR-58)** "Captains, officers, and sysadmins can add, move, or remove any sign-up, with a
notice to the person affected."

**Decision.**
- **A slot that has ended takes no sign-up**, by a member, a guardian, a bulk sign-up, a
  waitlist offer or a captain. Such a sign-up could never be attended, and it counted as
  scheduled in the participation report (FR-86) sent to the University and the funder. A slot
  still under way takes sign-ups as before. The member reads **That slot has ended.**; a captain
  **No seat open in that role.**
- **An offer holds its seat for its window.** While the first waitlisted person has the offer,
  nobody else can take that seat directly; it is theirs to accept until the window lapses, when it
  passes on as before. Before this, the slot still read open and a direct sign-up took the seat,
  so the first-come waitlist could always be jumped.

**Decided by** SK on 2026-11-30, asking for the audit's findings on them to be fixed as filed.

### A51. Help pages: one page per task, at `/help/`, in the club's own words

**Original.** The requirements are silent on help. The only guidance is `docs/INTERFACE.md`'s
"One sentence of help, under the field it helps", which explains a field but not a task that
spans pages and emails: getting from an invitation to the station password, or taking an event
through Manage's steps. A new member, a new officer a year later, or a new club has nothing to
read.

**Decision.** The application carries its own help.
- **One index at `/help/`**, its topics grouped by task: *Using ARCOps* (every member),
  *Running an event* and *Running the club*. **Everyone sees every topic**, signed in or not, so
  that someone holding an invitation can read how to accept it.
- **One page per task**: a short numbered list of steps naming the buttons and links as they
  read on the page, each linking to the page it describes. **Text only**, no screenshots, so
  that a changed page does not leave a stale picture behind.
- **A Help link in the footer** of every page.
- **The club's own words.** The club's name, callsign and configured labels come from its
  configuration, never written into the text, so the pages read right on every installation.
  Because a club names and invents its own groups (§2.1), a topic says what you must be able to
  do ("if you can send mail to members"), never which group does it.
- **The help follows the application.** A change that renames a button, link or step a help
  page names updates that page in the same change. Links are drawn from the routes, so a
  removed page fails the build rather than leaving a dead link.
- **Not covered:** running the server. Installation and operation belong to whoever hosts the
  installation, not to the club's members.

**Decided** by SK on 2026-11-27 (the defaults: one index, every topic for everyone, grouped by
task, text only) and 2026-11-30. *Record:* this addendum.

### A52. FR-90, FR-21, FR-30: agreements are added and edited in the interface

**Original.** FR-90 has sysadmins manage the agreement templates, but the only way in was a file:
the configuration's import created every version, on every deploy. A corrected agreement or a
re-sign date meant editing a file and deploying.

**Decision.** A sysadmin manages them on **Sysadmin tools › Agreement text**, under the
capability that edits the club's configuration.
- **Add an agreement:** what signing it gives (one of the credential types established by an
  agreement), its title, which member categories sign it, and its text.
- **Edit one:** its title, who signs it, and its text. Changed text **publishes a new version**,
  exactly as a changed file did: versions go by content hash, and signed records keep the version
  they signed (FR-21). Text the editor only re-spaced is not a change.
- **Re-sign by (FR-30)** is given with the new version: a date from today on, because a past date
  would end every earlier approval at the next nightly run. Left empty, approvals stand until
  their own expiry.
- **The page's text stands over the file's.** An agreement published or edited on the page is
  left alone by the configuration's import, as a setting changed in the interface is (FR-89),
  unless the import is told to reset. An agreement never touched on the page still follows its
  file.
- Each publication and each change is written to the audit log.

**Decided** by SK on 2026-12-08, starting ARCOps #38 (a club is set up in the app) with its
first part. *Record:* this addendum.

*Amended* on 2026-12-08 by technical addendum A36: the import now runs only to create a club,
so what it does after that no longer arises.

### A53. FR-90, A52: an agreement's text can wait as a draft

**Original.** A52 publishes on save: every change to the text a sysadmin saves is at once a new
version members are asked to sign.

**Decision.** Text can be saved as a **draft** first.
- **One draft per agreement.** **Save draft** keeps the title, who signs it, the text and the
  re-sign date without publishing anything; members never see a draft. The page opens on the
  draft, saying whose it is and which version members still see, until it is published or
  discarded.
- **Publish** makes it a version, as A52 describes, and the draft goes.
- **Discard the draft** asks first, and loses only the draft. A new agreement can be drafted
  before its first version; discarding that leaves nothing.
- Saving, publishing and discarding a draft are written to the audit log.
- **Not decided yet:** retiring an agreement, so that nobody is asked to sign it any more.
  Deferred by SK on 2026-12-08.

**Decided** by SK on 2026-12-08 ("drafts as an intermediate step"). *Record:* this addendum.

### A54. FR-18, FR-89: a credential added on the settings page exists at once

**Original.** The settings page edits the list of credentials, but the credentials themselves
were made only by the configuration's import, from the file's list. One added on the page could
not be chosen for an agreement until the next deploy, and a label changed there was put back by
the file at that deploy.

**Decision.** Saving the list on the settings page makes or updates each credential at once, and
the import makes them from the list as it stands, the page's edits included. An entry whose key
is not lowercase letters, digits and `_`, or whose `established_by` or `default_expiry` the
application does not know, is refused with the reason, and nothing on the page is saved. An entry
taken off the list keeps its credential, because agreements and signatures point at it.

**Decided** by SK on 2026-12-08, as the next part of ARCOps #38. *Record:* this addendum.

*Amended* on 2026-12-08 by technical addendum A36: the import now runs only to create a club,
so what it does after that no longer arises.

*Amended* on 2026-12-08 by A56: the credentials are no longer a list on the settings page but a
page of their own, and saving there makes or updates each credential at once, as this addendum
asked. The refusal described above went with the settings page's text box: on the credentials
page a key is made by the application, and how a credential is held and how long an approval
lasts are chosen from what the application knows.

### A55. FR-89, FR-105: a first-run checklist, and no mail until the club is set up

**Original.** A new installation starts with the shipped example values (a club called "Example
Amateur Radio Club", the callsign N0CALL, addresses at example.org, the placeholder logo, the
example agreements and privacy notice) and nothing points them out. Mail could be switched on
while they were still in place, so a member's first message could arrive from the example club.

**Decision.** Until a sysadmin marks the club as set up, **Settings opens with a checklist**, one
line per part of the club, each linking to where it is set and naming what in it still holds the
shipped value:
- **Club identity:** the club's name, short name, callsign, public page and contact address.
- **Branding:** the logo and the icons.
- **Agreements:** every agreement whose key still ends in `.example`.
- **Privacy notice:** the shipped text.
- **Mail:** the sending address and the name shown as the sender.
- **The club's own lists** and **who may do what** are named as shipped "for review", not as
  unfinished: a club often keeps them.

**Mark the club as set up** is the sysadmin's own call: it is offered whatever the checklist
still names, is recorded in the audit log, and takes the checklist away. **Until then, Settings
will not switch the club's mail on.** An installation already sending mail when this arrived is
marked set up by its migration, on the day it runs.

**Decided** by SK on 2026-12-08, as part 2 of ARCOps #38. *Record:* this addendum.

### A56. FR-89: the club's own lists, each on a page of its own

**Original.** FR-89 has a sysadmin edit the club's configuration in the interface. The lists
in it (member categories, club positions, slot roles, credentials and the rest) were shown on
the settings page as JSON in a text box: one missing comma refused the save, and the keys the
rest of the application stores were open to being renamed by accident.

**Decision.** Each list moves to a page of its own, reached from its line on the settings
page, which shows its names. One list at a time; member categories first.
- An item has a **name**, which can be changed at any time, and a **key**, made from its first
  name when it is added and never shown or changed: members and records hold the key, so a
  renamed category keeps its members.
- An item **in use cannot be removed**, and its page says where it is used (for a category:
  members in it, agreements shown to it, event rules and openings limited to it). One not in
  use is removed through a confirmation, and can be added again. The last item cannot be
  removed.
- Fields of an item the page does not edit (a category's legacy `email_domain`) are kept as
  they are.

**Decided** by SK on 2026-12-08 ("start building part 4 one piece at a time"), as part 4 of
ARCOps #38, after the settings page's JSON boxes became the only place the lists are edited
(technical addendum A36). *Record:* this addendum.

*Amended* on 2026-12-08: club positions follow, on the same terms, except that the last one can
be removed, since a club may have none; a position is in use while a member holds it.

*Amended* on 2026-12-08: slot roles follow, with their two ticks on the same page, **Operates
the station** (`on_air`) and **Needs an amateur license** (`requires_license`). A role is in use
while an event names it (seats, who may take it, when it opens, sign-ups, the waitlist), and
the club keeps at least one.

*Amended* on 2026-12-08: the other kinds of slot follow, each with **What a slot of this kind
needs**, ticked from the credentials; none ticked means anybody covers it. A kind is in use while
a slot is of it, and the club may have none. `operating` is the code's own kind and is never
made for a new one.

*Amended* on 2026-12-08: credentials follow. How a member comes to hold one (a signed agreement
and an approval, or a sysadmin's say-so) is chosen once, when it is added; how long an approval
lasts is offered for one given by an agreement. A credential is in use while an agreement gives
it, a signature was made for it, or a rule asks for it (the club's default, a location's, an
event's, a kind of slot's). The three the application itself relies on, the amateur license,
station access and computer access, are never removed. Saving updates the credentials agreements
choose from at once (A54). Building it found that the club's default rule for an operating slot
(FR-61) was read under the wrong key and never applied: every club got a fixed rule asking for a
license, station access and computer access. It is the club's setting now; W3USR's asks for the
same three, so its slots read as before.

*Amended* on 2026-12-08: the plain lists stay on Settings, without JSON. License classes and
trusted address domains are typed one to a line: a domain is checked as one, and a class a member
or an event holds is not dropped from the ladder, since a class off it would rank below every
other. What an operating slot needs, and which permission levels must use two-step verification,
are tick boxes. No setting on the page is edited as JSON any more.

*Amended* on 2026-12-08: what may be asked for is the club's list of credentials. A removed
credential keeps its record, because signatures point at it, but it is no longer offered on the
settings page, a location's page, an event's sign-up rules, a slot's own rule, or a new
agreement. Saving the settings page with its tick boxes left as they were is not a change.

### A57. FR-78: a message template reads only what a message shows

**Original.** FR-78 has a sysadmin edit every message's text in the interface, with the values each
template may use listed beside it. The template was given whole records: a member, an event, a
slot. A template could therefore print anything reachable from them, a member's password hash,
every address on file, whether they are a sysadmin, though no message ever shows those.

**Decision.** A template is given **only the fields a message shows**:
- of a member: first name, last name, the name a message uses (`display_first`), the short and
  full names, and the callsign;
- of an event: its title, start and end;
- of a slot: its start and end.

Anything else a template asks for reads as empty, in the preview and in what is sent. A record
printed whole, `{{ person }}`, still reads as its name does. The values listed beside each
template are unchanged.

**Decided** by SK on 2026-12-09, choosing to apply the rule where every message is rendered
rather than at each place a message is sent. *Record:* this addendum.

### A58. FR-59: a calendar address from before the key stops working

**Original (FR-59).** "Addresses handed out before the key existed are still accepted, so no
subscription made earlier quietly stops." Those addresses were signed strings with no expiry, and
replacing the key did not touch them: a member who pressed **Replace** after sharing one by
accident was told the old address stops, and it went on serving their slots.

**Decision.** Only the key on the account opens a calendar feed. An address from before the key
existed (September 2026) no longer works; anyone still subscribed to one subscribes again once,
from My schedule.

**Decided** by SK on 2026-12-09. *Record:* this addendum.

### A59. FR-72: the confirm link opens a page; the button on it confirms

**Original (FR-72).** "… a one-click **confirm** link that works without signing in …". Opening
the link was the confirmation. A mail filter that opens the links in a message to check them
confirmed the slot before the member had read it, and captains saw a confirmation nobody made.

**Decision.** The confirm link, and the day's confirm-all link (A49), open a page naming the slots
with one **Confirm** button; pressing it confirms. Opening the link changes nothing. It still works
without signing in, and is still two steps at most, as **cannot make it** and unsubscribing
already are.

**Decided** by SK on 2026-12-09. *Record:* this addendum.

### A60. §2.6, FR-33: a confirmation counts only for the act that asked for it

**Original (§2.6).** "A confirmation is spent by the act it was given for. … Two conditions are
added: the proof must be a reauthentication, so arriving from the sign-in page never counts, and
it is consumed, so the next guarded act asks again." Nothing tied a confirmation to the act that
asked for it. One given to add a passkey, still fresh and unspent, raised the level to Sysadmin,
or opened the computer password, a moment later without asking; and Confirm Access opened for
one of them and backed out of was completed, hours later, by a confirmation given for something
else.

**Decision.** The two guarded acts, raising the level and viewing the computer password (FR-33),
each keep their own ask. A confirmation counts for one of them only when it was given **after
that act asked for it** and **within five minutes of the ask**, the same five minutes a pending
raise waits. Spending it clears that act's ask, so the next time either act asks again. A
confirmation given to add a second factor, or for the other act, counts for neither. Adding a
second factor keeps the library's own rule (technical addendum A27).

**Decided** by SK on 2026-12-10. *Record:* this addendum; technical addendum A38 says how.

### A61. A leaderboard of hours and QSOs; §3.11's log import promoted in part

**Original.** The requirements had no leaderboard. Hours were recorded (FR-113, FR-124) but read
only by officers, per event (FR-86) or per course (FR-124). QSOs were not recorded at all: §3.11
"Logging" deferred ingesting the station's logs, and §1.3 kept QSO logging out of v1.

**Decision.** Members see a **Leaderboard** ranking them by hours and by QSOs.
- **Hours** are credited exactly as course hours are (FR-124): the full length of every slot of
  any kind a member checked in to, a no-show and a canceled slot counting nothing. The board and
  a course's hours can never disagree.
- **QSOs** come from each event's log. A captain of the event, or anyone who can manage events,
  uploads it as **ADIF** exported from N1MM Logger+ (Cabrillo names no operator per QSO). Each QSO
  is credited by its OPERATOR field to the member holding that callsign. A repeat contact with the
  same callsign on the same band and mode counts once. A callsign matching no member, and QSOs
  naming no operator, are listed for the captain to credit to a member or leave off. Only the
  counts per operator are kept: no QSO, no worked callsign, no copy of the file. A new upload
  replaces the last and keeps the choices made for its callsigns.
- **The period** is the academic year, from 1 August to 31 July on the club's clock; earlier years
  can be chosen.
- **Who sees it:** members, the people who see each other's names (FR-67), shown as they see each
  other everywhere else. A Provisional account and a visitor do not see it.
- **Who is on it:** every member, unless they untick it on their profile. An archived member and a
  deleted one are left off.
- **Not promoted:** a live "on the air now" panel from N1MM+'s broadcast, and LoTW, Club Log and
  QRZ, stay in §3.11.

**Decided** by SK on 2026-12-11. *Record:* this addendum.

*Amended* on 2026-12-11, after two reviews of the build, at SK's direction: a callsign two
accounts hold credits nobody until the captain chooses; operator text longer than a callsign
is kept to its first 20 characters and left for the captain; each choice a captain makes is
written to the audit log; a log is taken only once its event has a start, by which the year
is found; deleting an account (FR-118) removes its rows from every imported log.

### A62. FR-65: every hour of the roster is its own row again

**Original (A13).** "Three or more consecutive hours in which every slot is open read as one row,
its hours and "<n> open hours", which opens in place to the hours themselves […]."

**Decision.** The roster no longer folds a run of open hours into one row. Every slot shows in
its own row, in time order (FR-65), with its own box and link, and no link opens a run. The rest
of A13 stands: the coverage strip above the roster, its marks each leading to its hour, and the
compact badges.

**Decided** by SK on 2026-12-15. *Record:* this addendum.

### A63. FR-120, FR-121, FR-125: only a proved address finds, brings back or waives an account

**Original (FR-121, FR-125).** A member who left comes back to the record they had, found by the
address on it. The lookup matched an address the account had only typed in, never proved, so an
account that listed somebody else's address and closed was handed to that person when they were
invited or joined. A copied invitation link, which every inviting officer can see, set the
password on a record that came back. A Provisional account that closed itself came back through a
join link as a Member, never reviewed. The class-link waiver confirmed every address on the
joiner's account.

**Decision.** An address finds a closed account only when that account confirmed it, and the
come-back link goes only to the account's confirmed addresses. A member who left comes back
through an invitation only from the mailed link: the copied link mails that link to the address
and changes nothing. An account that left while Provisional comes back Provisional, and the
officers are told again. The waiver, one at a time or for everyone on a link, confirms only the
address the person joined with, and only on accounts the officer may edit. An address added to an
account must be a bare email address, with no name or comment in it.

**Decided** by SK on 2026-12-16. *Record:* this addendum.

### A64. §2.3: an advisor changes nothing on another advisor's account

**Original (§2.3, "Who may, and over whom").** "[…] an account is yours to change when what it
holds is no more than what you hold. Whether **your own level** counts is a capability of its
own, **appoint a peer** […] a faculty advisor appoints advisors, officers, members and
provisionals, and may set their own access […]."

**Decision.** *Appoint a peer* still lets an advisor make a second advisor and set their own
access. From then on that account is not theirs to change: not its names, category, student
details, club positions, legal hold or access, and not closing, archiving or restoring it. Only an
account strictly below the advisor's level is theirs to change, the bound A24 and A26 already set
for the temporary password and for addresses. A sysadmin changes an advisor's account, or its
owner does.

**Decided** by SK on 2026-12-18, after a review found an advisor could edit another advisor's
names, category and legal hold: "advisors should not [edit] other advisors, so block".
*Record:* this addendum.

### A65. §2.4, §2.6: a guardian approves an address on a minor's account

**Original (§2.6).** "Any address the member has **confirmed** signs them in, by following a link
sent to that address or by an officer saying it is theirs (the same waiver as FR-120)."

**Decision.** On the account of a member under 18 with an active guardian, an address is the
guardians' to approve. An officer may add one: it is added with club mail off, signs nobody in,
is sent nothing, and each guardian is sent a message saying so. A guardian approves it by sending
it the confirmation link while acting for the member, and it signs the member in once that link
is opened. An officer's word, one address at a time or through the FR-120 waiver, no longer
confirms an address on such an account. An address the guardian types when accepting the
member's invitation is the guardian's own approval, and is sent its link at once.

**Decided** by SK on 2026-12-18, after a review found an officer could add an address to a
minor's account and have it sign the minor in without the guardians knowing: "guardian should
approve the email address". *Record:* this addendum.

### A66. FR-89: the club's name, short name and sending address cannot be emptied

**Original (FR-89).** The settings page edits the club's settings.

**Decision.** The settings page refuses to empty the club's name, its short name and the address
mail comes from, and says so beside the box; nothing else on the form is saved until it is
corrected. Emptied, the name read "the club" on every page and the mail went out from an example
address, likely to spam. A value that is empty some other way, such as an imported file, keeps the
setup checklist's line for it open.

**Decided** by SK on 2026-12-18. *Record:* this addendum.

### A67. FR-120, FR-121: a second join through the same link waits beside the first

**Original (FR-120, FR-121).** Responses to the join form never reveal whether an address is
in use, and a community joiner becomes an account only once their address is confirmed.

**Decision.** A join through a community link with an address that another join through the same
link holds unconfirmed is no longer refused. Both wait, each sent its own confirmation link, and
the first address confirmed from its mailbox takes it; the other link then says the address is
taken. Only the same form sent twice, with the same password, makes no second account. Before, a
person who typed someone else's address kept its owner out of that link. This follows the
sign-in library's documented approach (several sign-ups may share an unconfirmed address, and
only one can ever confirm it) and the published guidance on accounts claimed before their owner
arrives (an account is usable only once the mailbox proves it).

**Decided** by SK on 2026-12-19. *Record:* this addendum.

### A68. §2.6: a grace period's start is set only by the club's requirement

**Original (§2.6).** A level the club requires two-step verification of is told first, and sent
to enroll once the club's grace period has passed.

**Decision.** The grace period counts from the first time the requirement meets the account, never
from when the member chose to turn the step on. Turning it on no longer dates the account, and a
date left from that is cleared once, so a member who chose it long ago and later lost their key is
given the full grace period when the club starts requiring it.

**Decided** by SK on 2026-12-19. *Record:* this addendum.

<sub>Addendum drafted by Claude (Anthropic), `claude-opus-5-5`, at SK's direction on 2026-10-19
(A1 to A4), 2026-10-22 (A5 to A8), 2026-10-26 (A9, A10), 2026-10-27 (A11), 2026-10-30 (A12), 2026-10-31 (A13, A12's amendment), 2026-11-03 (A14), 2026-11-05 (A15), 2026-11-06 (A16) and 2026-11-10 (A17, A18), and with `claude-fable-5-2` on 2026-11-11 (A19 to A23), and with `claude-opus-5-5` on 2026-11-12 (A24 to A27), 2026-11-16 (A28 to A35) and 2026-11-17 (A36, A37), 2026-11-18 (A38), 2026-11-19 (A39), 2026-11-23 (A40 to A42) 2026-11-24 (A43 to A45), 2026-11-25 (A46), 2026-11-26 (A47, A48), 2026-11-27 (A49), 2026-11-30 (A50, A51), 2026-12-08 (A52 to A56), 2026-12-09 (A57 to A59), 2026-12-10 (A60), 2026-12-11 (A61), 2026-12-15 (A62), 2026-12-16 (A63) 2026-12-18 (A64 to A66) and 2026-12-19 (A67, A68), from the dated decision records named
in each entry; the requirements above are unchanged.
<br>Co-Authored-By: Claude Opus 5.5 &lt;noreply@anthropic.com&gt;</sub>
