"""Buttons that look like buttons: every button in the page content is at least
24 px each way (WCAG 2.5.8), and a neutral outline reads at 3:1 against what it stands on
(WCAG 1.4.11), measured in a real browser in each engine on the pages that carry the most."""

from playwright.sync_api import sync_playwright
from test_axe import ACCOUNTS, sign_in  # the sweep lives beside this file

PAGES = (
    "/events/{ev}/",
    "/events/{ev}/manage/slots/",
    "/events/{ev}/manage/locations/",
    "/events/{ev}/manage/publish/",
    "/members/",
    "/me/",
)

# A button in a line of text (.linklike) is exempt from the size, as 2.5.8 allows for inline
# targets; everything else is measured. The outline's contrast is against the first ancestor
# with a background of its own.
MEASURE = """() => {
  // Any CSS color (an oklab() from color-mix included) to [r, g, b, alpha] through one pixel.
  const px = document.createElement('canvas').getContext('2d', {willReadFrequently: true});
  const rgb = s => { px.clearRect(0, 0, 1, 1); px.fillStyle = s; px.fillRect(0, 0, 1, 1);
                     const d = px.getImageData(0, 0, 1, 1).data; return [d[0], d[1], d[2], d[3] / 255]; };
  const lum = ([r, g, b]) => [r, g, b].map(v => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; })
                                     .reduce((t, v, i) => t + v * [.2126, .7152, .0722][i], 0);
  const ratio = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p); return (x + .05) / (y + .05); };
  const ground = el => { for (let e = el.parentElement; e; e = e.parentElement) {
      const c = rgb(getComputedStyle(e).backgroundColor); if (c[3] > 0) return c; }
    return [255, 255, 255]; };
  const bad = [];
  for (const b of document.querySelectorAll('main a.button, main button:not(.linklike)')) {
    if (b.offsetParent === null) continue;
    const r = b.getBoundingClientRect(), name = b.textContent.trim().replace(/\\s+/g, ' ') || b.getAttribute('aria-label');
    if (r.width < 24 || r.height < 24) bad.push(`${name}: ${Math.round(r.width)}x${Math.round(r.height)}`);
    const s = getComputedStyle(b);
    if (b.matches('.secondary, .danger-outline') && parseFloat(s.borderTopWidth) > 0) {
      const k = ratio(rgb(s.borderTopColor), ground(b));
      if (k < 3) bad.push(`${name}: outline ${k.toFixed(2)}:1`);
    }
  }
  return bad;
}"""


def test_buttons_are_big_enough_and_their_outlines_read(live_server, engine):
    from apps.events.models import Event

    ev = Event.objects.order_by("pk").values_list("pk", flat=True).first()
    with sync_playwright() as p:
        browser = getattr(p, engine).launch()
        found = {}
        for scheme in ("light", "dark"):
            page = browser.new_page(viewport={"width": 1280, "height": 900}, color_scheme=scheme)
            sign_in(page, live_server.url, ACCOUNTS["officer"])
            for path in (u.format(ev=ev) for u in PAGES):
                r = page.goto(live_server.url + path)
                assert r is not None and r.status == 200, f"{path} is not the page to measure"
                if bad := page.evaluate(MEASURE):
                    found[f"{scheme} {path}"] = bad
            page.close()
        browser.close()
    assert not found, found


STACKED = """() => {
  const boxes = [...document.querySelectorAll('main a.button, main button:not(.linklike)')]
    .filter(b => b.offsetParent !== null)
    .map(b => [b.textContent.trim().replace(/\\s+/g, ' ') || b.getAttribute('aria-label'), b.getBoundingClientRect()]);
  const bad = [];
  for (const [n1, a] of boxes) for (const [n2, b] of boxes) {
    if (a === b || b.top < a.top) continue;
    const across = Math.min(a.right, b.right) - Math.max(a.left, b.left);
    const gap = b.top - a.bottom;
    if (across > 1 && gap > -a.height / 2 && gap < 4) bad.push(`${n1} / ${n2}: ${gap.toFixed(1)}px`);
  }
  return bad;
}"""


def test_buttons_stacked_on_a_phone_keep_a_gap(live_server, engine):
    """Buttons that wrap onto a second line on a phone do not touch: a row of them is .actions,
    which spaces it both ways."""
    from test_axe import pages_for

    urls = pages_for("officer")
    with sync_playwright() as p:
        browser = getattr(p, engine).launch()
        page = browser.new_page(viewport={"width": 390, "height": 844})
        sign_in(page, live_server.url, ACCOUNTS["officer"])
        found = {}
        for path in urls:
            page.goto(live_server.url + path)
            if bad := page.evaluate(STACKED):
                found[path] = bad
        browser.close()
    assert not found, found
