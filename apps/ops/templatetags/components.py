"""What the components in templates/components/ need that a template cannot say plainly.

A button's look is one of six variants (docs/INTERFACE.md, "Controls"), named for the classes they
draw with. An unknown one raises rather than drawing a plain button, so a misspelled variant fails
the tests instead of putting the club's color on a second button of a form.
"""

from django import template

register = template.Library()

# variant name -> the classes it draws with; "primary" is a plain button (docs/INTERFACE.md).
VARIANTS = {
    "primary": "",
    "secondary": "secondary",
    "ghost": "ghost",
    "ghost-danger": "ghost danger",
    "danger-outline": "danger-outline",
    "danger": "danger",
}
SIZES = {"": "", "small": "small"}


@register.simple_tag
def button_class(
    variant: str = "primary",
    size: str = "",
    icon_only: object = False,
    link: object = False,
    extra: str = "",
) -> str:
    """The class attribute's value for one button or a link drawn as one; extra is the page's own."""
    if variant not in VARIANTS:
        raise template.TemplateSyntaxError(
            f"<c-button variant={variant!r}>: use one of {', '.join(VARIANTS)} (docs/INTERFACE.md, Controls)"
        )
    if size not in SIZES:
        raise template.TemplateSyntaxError(f"<c-button size={size!r}>: leave it out, or use small")
    parts = [
        "button" if link else "",
        VARIANTS[variant],
        SIZES[size],
        "icon-only" if icon_only else "",
        extra,
    ]
    return " ".join(p for p in parts if p)


@register.filter(is_safe=True)
def trim(value: str) -> str:
    """A slot without the line breaks djLint puts around it: djLint lays a <c-...> tag out as a
    block, its words on a line of their own, and those breaks would otherwise reach the page."""
    return str(value).strip()
