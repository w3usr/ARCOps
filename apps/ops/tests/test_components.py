"""The parts in templates/components/ (docs/INTERFACE.md, "Components"): each draws the markup the
stylesheets expect, a misspelled button variant is refused, and a component reads nothing of the
page around it but what it is handed."""

import re
from pathlib import Path
from typing import cast

import pytest
from django.template import Context, Engine, TemplateSyntaxError, engines
from django.template.backends.django import DjangoTemplates
from django_cotton.compiler_regex import CottonCompiler

from apps.ops.templatetags.components import VARIANTS

TEMPLATES = Path(__file__).resolve().parents[3] / "templates"


def render(source: str, **context) -> str:
    """A page fragment written with <c-...> tags, compiled as the loader compiles a template."""
    engine: Engine = cast(DjangoTemplates, engines["django"]).engine
    return engine.from_string(CottonCompiler().process(source)).render(Context(context))


def no_icons(html: str) -> str:
    return re.sub(r"<svg\b.*?</svg>", "[icon]", html, flags=re.S)


def test_a_button_draws_its_variant_size_and_icon():
    html = no_icons(
        render('<c-button variant="ghost-danger" size="small" icon="trash">\n  Remove\n</c-button>')
    )
    assert '<button type="button" class="ghost danger small"' in html
    assert ">[icon]Remove</button>" in html  # djLint's line breaks around the word are gone


def test_the_primary_is_a_plain_button_and_a_submit_says_so():
    html = render(
        '<c-button type="submit" name="decision" value="approve" form="ap{{ pk }}">Approve</c-button>',
        pk=7,
    )
    assert '<button type="submit" class=""' in html
    assert 'name="decision" value="approve" form="ap7"' in html


def test_a_link_drawn_as_a_button():
    html = render('<c-button href="/x/" variant="secondary">CSV</c-button>')
    assert '<a href="/x/" class="button secondary"' in html and "CSV</a>" in html


def test_an_icon_only_button_keeps_its_name():
    html = render(
        '<c-button variant="ghost" size="small" icon="more" icon_only aria-label="More actions for {{ n }}" />',
        n="Mult",
    )
    assert 'class="ghost small icon-only"' in html and 'aria-label="More actions for Mult"' in html


def test_a_misspelled_variant_is_refused():
    with pytest.raises(TemplateSyntaxError, match="use one of"):
        render('<c-button variant="seconday">Add</c-button>')
    with pytest.raises(TemplateSyntaxError, match="small"):
        render('<c-button size="large">Add</c-button>')


def test_every_variant_a_template_names_exists():
    named = {
        m
        for path in TEMPLATES.rglob("*.html")
        for m in re.findall(r'<c-button\b[^>]*\svariant="([^"{]+)"', path.read_text())
    }
    assert named and not named - set(VARIANTS), sorted(named - set(VARIANTS))


def test_a_field_reads_label_input_help_error_in_that_order():
    html = render(
        '<c-field label="Reason" for="r1" required error="Say why." tag="edited here"><input id="r1" required>'
        '<c-slot name="help">For the <code>record</code></c-slot></c-field>'
    )
    assert (
        html.index("<label")
        < html.index("<input")
        < html.index("helptext")
        < html.index("fielderror")
    )
    assert 'class="field haserror"' in html
    assert (
        '<span class="req" aria-hidden="true">*</span>' in html
        and '<span class="tag">edited here</span>' in html
    )
    assert "For the <code>record</code>" in html


def test_a_field_showing_its_default_carries_the_tag_the_script_hides():
    html = render(
        '<c-field label="Access expires" for="ex1" default_tag="Club default"><input id="ex1"></c-field>'
    )
    assert '<span class="tag" data-default-tag-for="ex1">Club default</span>' in html


def test_a_panel_is_named_by_its_heading_or_by_a_label():
    html = render(
        '<c-panel heading="Decisions taken" id="log" help="Newest first."><c-slot name="actions">A</c-slot>'
        '<table></table><c-slot name="foot"><p>Page 1</p></c-slot></c-panel>'
    )
    assert (
        '<section class="panel" aria-labelledby="log">' in html
        and '<h2 id="log">Decisions taken</h2>' in html
    )
    assert "<p>Newest first.</p>" in html and '<div class="actions">A</div>' in html
    assert '<footer class="panel-foot"><p>Page 1</p></footer>' in html
    bare = render('<c-panel label="Members"><table></table></c-panel>')
    assert '<section class="panel" aria-label="Members"><table></table></section>' in bare


def test_a_confirmation_offers_the_safe_choice_first():
    html = render(
        '<c-confirm id="d1" heading="Remove Mult?"><c-confirm.actions dialog="d1" keep="Keep Mult">'
        '<c-button variant="danger">Remove Mult</c-button></c-confirm.actions></c-confirm>'
    )
    assert '<dialog id="d1" class="slot-dialog confirm-dialog" aria-labelledby="d1-h">' in html
    assert html.index("Keep Mult") < html.index("Remove Mult</button>")
    assert 'commandfor="d1" command="close"' in html


def test_a_component_does_not_read_the_page_around_it():
    # An id, a label or a help text left over from the page must not land in a part that was not
    # given one (COTTON_ISOLATE_BY_DEFAULT).
    html = render(
        '<c-search label="Search" /><c-panel label="P">x</c-panel>',
        id="leak",
        help="leak",
        heading="leak",
    )
    assert "leak" not in html


def test_a_page_class_sits_beside_the_variant():
    assert '<button type="submit" class="wide"' in render(
        '<c-button type="submit" class="wide">Go</c-button>'
    )
    assert 'class="button secondary onward"' in render(
        '<c-button href="/n/" variant="secondary" class="onward">Next</c-button>'
    )
