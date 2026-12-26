# /// script
# requires-python = ">=3.12"
# dependencies = ["playwright==1.66.1"]
# ///
"""Opens the pictures of the built example in Chromium and WebKit, in a wide and a narrow window.

Run after building docs-site/example (README, "Documentation websites"):
uv run docs-site/test_image_zoom.py install   (once: the browsers; on Linux also their packages)
uv run docs-site/test_image_zoom.py
"""

from __future__ import annotations

import subprocess
import sys
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import Page, expect, sync_playwright

SITE = Path(__file__).parent / "example" / "site"
SCRIPT = "**/assets/image-zoom.js"


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *args: object) -> None:
        pass


def boxes(page: Page) -> list[dict]:
    return page.locator("article img").evaluate_all(
        "all => all.map(i => { const b = i.getBoundingClientRect(); return { x: b.x, y: b.y + scrollY, w: b.width, h: b.height } })"
    )


def check(page: Page, url: str) -> None:
    errors: list[str] = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    dialog = page.locator("dialog.image-zoom")
    big = dialog.locator("img")

    # the script moves and resizes no picture
    page.route(SCRIPT, lambda route: route.abort())
    page.goto(url)
    before = boxes(page)
    page.unroute(SCRIPT)
    page.goto(url)
    expect(page.locator("img.image-zoom")).to_have_count(4)
    assert boxes(page) == before, f"the layout changed: {before} -> {boxes(page)}"

    # by keyboard: Enter opens, Escape closes, the focus returns
    light = page.get_by_role("button", name="A blue area")
    light.focus()
    page.keyboard.press("Enter")
    expect(dialog.get_by_role("button", name="Close")).to_be_focused()
    expect(big).to_have_attribute("src", f"{url}assets/wide.svg")
    assert big.bounding_box()["width"] > 250
    page.keyboard.press("Escape")
    expect(dialog).to_be_hidden()
    expect(light).to_be_focused()

    # the browser's back, the Close button and a click beside the picture; the page stays
    page.evaluate("document.querySelector('h1').dataset.kept = 'yes'")
    light.click()
    expect(dialog).to_be_visible()
    page.go_back()
    expect(dialog).to_be_hidden()
    light.click()
    dialog.get_by_role("button", name="Close").click()
    expect(dialog).to_be_hidden()
    light.click()
    page.mouse.click(5, 5)
    expect(dialog).to_be_hidden()
    assert page.evaluate("document.querySelector('h1').dataset.kept") == "yes"

    # a link to an image file opens that file, and nothing of the picture before while it loads
    big.evaluate("i => { i.dataset.before = 'yes' }")
    page.get_by_role("link", name="Small").click()
    assert big.get_attribute("data-before") is None
    expect(big).to_have_attribute("src", f"{url}assets/wide.svg")
    page.keyboard.press("Escape")
    expect(dialog).to_be_hidden()

    # the dark theme shows and opens the dark picture; the hidden one is no button
    page.locator("[data-md-component=palette] label:visible").first.click()
    expect(light).to_have_count(0)
    page.get_by_role("button", name="A dark blue area").click()
    expect(big).to_have_attribute("src", f"{url}assets/wide-dark.svg")
    page.keyboard.press("Escape")
    expect(dialog).to_be_hidden()
    page.locator("[data-md-component=palette] label:visible").first.click()

    # after a switch inside the site, which swaps the content without a reload
    page.evaluate("window.kept = 'yes'")
    page.evaluate("document.querySelector('.md-footer__link--next, .md-nav a[href*=second]').click()")
    text = page.get_by_role("button", name="Dark text")
    expect(text).to_be_visible()
    expect(page.locator("img.image-zoom")).to_have_count(1)
    second = page.url
    page.get_by_alt_text("Not enlarged").click()
    page.get_by_alt_text("Section").click()
    expect(page.get_by_text("More text")).to_be_visible()
    with page.expect_download():
        page.get_by_role("link", name="Download").click()
    expect(dialog).to_be_hidden()
    page.evaluate("document.querySelector('h1').dataset.kept = 'yes'")
    text.click()
    assert big.evaluate("i => getComputedStyle(i).backgroundColor") == "rgb(255, 255, 255)"
    page.keyboard.press("p")  # the site's shortcut for the previous page
    page.go_back()
    expect(dialog).to_be_hidden()
    page.set_viewport_size({"width": page.viewport_size["width"], "height": 300})
    text.scroll_into_view_if_needed()
    page.mouse.wheel(0, 40)
    page.wait_for_timeout(600)  # until the browser has kept the position in its history
    top = page.evaluate("scrollY")
    assert top > 0
    text.click()
    page.keyboard.press("Escape")
    expect(dialog).to_be_hidden()
    page.wait_for_timeout(600)
    assert page.evaluate("scrollY") == top, f"closing scrolled the page from {top} to {page.evaluate('scrollY')}"
    assert page.url == second
    assert page.evaluate("document.querySelector('h1').dataset.kept") == "yes", "closing loaded the page again"

    # a jump past the page closes the picture and shows the page of the address
    text.click()
    page.evaluate("history.go(-2)")
    expect(dialog).to_be_hidden()
    expect(page.locator("h1")).to_contain_text("example")
    assert page.url.split("#")[0] == url
    assert page.evaluate("window.kept") == "yes"
    assert not errors, errors


def main() -> None:
    if sys.argv[1:] == ["install"]:
        packages = ["--with-deps"] if sys.platform == "linux" else []
        subprocess.run([sys.executable, "-m", "playwright", "install", *packages, "chromium", "webkit"], check=True)
        return
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Handler, directory=str(SITE)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{server.server_port}/"
    with sync_playwright() as p:
        for engine in (p.chromium, p.webkit):
            browser = engine.launch()
            for width, height in ((1280, 800), (390, 844)):
                page = browser.new_page(viewport={"width": width, "height": height}, color_scheme="light")
                check(page, url)
                page.close()
                print(f"{engine.name} {width}x{height}: ok")
            browser.close()
    server.shutdown()


if __name__ == "__main__":
    main()
