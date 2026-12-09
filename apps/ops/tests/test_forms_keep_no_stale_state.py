"""A form that posts a box, a choice or a list asks the browser not to restore it.

Firefox puts a field's last value back after a reload. On the Settings page that stored a value
nobody typed; on a form with a box ticked to confirm a deletion or to announce an event, it would
act on a choice nobody made. Every such form carries autocomplete="off", and a new one must too.
"""

import re
from pathlib import Path

from django.conf import settings

FORM = re.compile(r'<form\b[^>]*method="post"[^>]*>(.*?)</form>', re.S)
CHOICE = re.compile(r'type="checkbox"|type="radio"|<select')


def test_every_form_with_a_box_or_a_choice_asks_the_browser_not_to_restore_it():
    missing = []
    for path in sorted(Path(settings.BASE_DIR, "templates").rglob("*.html")):
        text = path.read_text()
        for m in FORM.finditer(text):
            tag = m.group(0)[: m.group(0).index(">") + 1]
            if CHOICE.search(m.group(1)) and 'autocomplete="off"' not in tag:
                line = text[: m.start()].count("\n") + 1
                missing.append(f"{path.relative_to(settings.BASE_DIR)}:{line}")
    assert not missing, 'add autocomplete="off" to the <form> at:\n' + "\n".join(missing)
