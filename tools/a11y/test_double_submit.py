"""A form is sent once per press (static/js/app.js). Found on the development server: a sign-in
pressed again while its page loaded posted twice; the first signed in and rotated the token, so
the second answered 403 and hid that the person was signed in."""

from playwright.sync_api import sync_playwright
from test_axe import ACCOUNTS, PASSWORD  # the sweep lives beside this file


def test_sign_in_pressed_again_while_loading_posts_once(live_server, engine):
    login = live_server.url + "/accounts/login/"
    with sync_playwright() as p:
        browser = getattr(p, engine).launch()
        page = browser.new_page()
        posts, held = [], []

        def on_login(route):
            if route.request.method != "POST":
                return route.continue_()
            posts.append(route.request.url)
            if held:
                return route.continue_()
            # The first post waits, so the sign-in page stays up while it loads: the moment the
            # second press landed on dev, where it carried a token the first had replaced.
            held.append(route)

        page.route(lambda url: url == login, on_login)
        page.goto(login)
        page.fill("input[name=login]", ACCOUNTS["member"])
        page.fill("input[name=password]", PASSWORD)
        # Both presses from the page itself, the second 300 ms on while the first is held:
        # Playwright's own click, and a script run then, would wait for the pending navigation.
        page.evaluate("""() => {
            const b = document.querySelector('form button[type=submit]');
            b.click();
            setTimeout(() => b.click(), 300);
        }""")
        for _ in range(100):  # up to 5 s
            if held:
                break
            page.wait_for_timeout(50)
        assert held, "the first post never arrived"
        page.wait_for_timeout(800)
        held[0].continue_()
        assert len(posts) == 1, posts
        page.wait_for_url(lambda url: "/accounts/login" not in url, timeout=15_000)
        browser.close()
