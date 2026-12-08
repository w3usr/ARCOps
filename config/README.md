# Club configuration and generic defaults

This directory is what makes the application **usable by any club out of the box**. The code
never names a club; a club's own values live in its database, created from here once and
changed in the interface afterwards (TR-40, and technical addendum A36 in
[`../docs/TECHNICAL_REQUIREMENTS.md`](../docs/TECHNICAL_REQUIREMENTS.md)).

```
config/
|-- README.md
|-- club.example.yaml         <- every configuration key, with generic values; the seed
|-- assets/                   <- a neutral logo and icons that work on day one
|   `-- club-logo.svg
`-- agreements/               <- EXAMPLE agreement templates, to be reviewed before use
    |-- station-access.example.html
    `-- it-access.example.html
```

## Making it yours

1. **Create the club, once:** `manage.py club_import` in an empty database, from these generic
   defaults. Or name a directory laid out the same way (`club.yaml`, `agreements/…`) to start
   from your own values: its `club.yaml` is laid over this one, so a key it leaves out takes the
   value here; the images its `branding` names are copied to where Settings keeps uploads. Run
   on a database that already holds a club, the import changes nothing.
2. **Make it the club's own, in the browser.** Settings opens with a checklist of what still
   holds the example values here: identity, branding (upload the logo and icons there), the
   club's lists, the permission levels, the agreements (Agreement text), the privacy notice and
   mail. Mark the club as set up when it is done; its mail can be switched on after that.

From then on nothing in this directory changes the club. A release that adds a setting gives it
the default written here until the club changes it; a release that adds a capability or a
message grants or seeds it when the deploy runs `migrate`.

## About the example agreements

`agreements/*.example.html` are **illustrations of the form** a station-access or computer-use
agreement takes, written so that the application demonstrates the signing, approval, and
expiry flow (FR-21 to FR-30) with realistic content. They are not legal advice and were not
reviewed by any institution's counsel. A club adopting the application replaces them with
agreements its own advisor or institution has approved. The application shows a banner on any
agreement whose template key still ends in `.example` so this cannot be forgotten.

## The rule the build enforces

CI greps `apps/`, `templates/`, and `static/` for the string `w3usr` (case-insensitive) and
fails if it finds one. A club-specific string in code is a portability bug; it belongs in the
club's settings. (`web/`, the pre-application holding page, is exempt and is
retired when the application serves the root.)
