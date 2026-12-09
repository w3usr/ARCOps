"""Every form that posts asks the browser not to restore its fields.

Firefox puts a field's last value back after a reload. On the Settings page that stored a value
nobody typed; on a form with a box ticked to confirm a deletion or to announce an event, it would
act on a choice nobody made. Many forms draw their fields through Django or <c-field>, so what a
form holds cannot be read from its template: every one that posts carries autocomplete="off". An
input with a purpose of its own (an email address, a password) keeps it, as an input's own
autocomplete outranks its form's.
"""

import re
from pathlib import Path

from django.conf import settings

POST_FORM = re.compile(r'<form\b[^>]*method="post"[^>]*>', re.I)


def test_every_form_that_posts_asks_the_browser_not_to_restore_it():
    missing = []
    for path in sorted(Path(settings.BASE_DIR, "templates").rglob("*.html")):
        text = path.read_text()
        for m in POST_FORM.finditer(text):
            if 'autocomplete="off"' not in m.group(0):
                line = text[: m.start()].count("\n") + 1
                missing.append(f"{path.relative_to(settings.BASE_DIR)}:{line}")
    assert not missing, 'add autocomplete="off" to the <form> at:\n' + "\n".join(missing)
