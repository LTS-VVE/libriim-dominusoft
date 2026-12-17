"""
4 & 21, Browser check

Checks are located in the same directory.

Browsers tested:
  - Chromium: the engine behind Chrome, Edge, Opera and Brave
  - Firefox (Gecko engine)

Not tested:
  - WebKit (Safari, and every browser on iPhone and iPad): Playwright's
    WebKit build needs specific system configurations. Please test at your own
    expense of time.
  - Ladybird: not yet released.
"""
import argparse
import csv
import sys
from pathlib import Path
from urllib.request import urlopen

from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import sync_playwright

PAGES = [
    "/", "/rreth-nesh/", "/librat/", "/kategorite/", "/shporta/",
    "/porosia/gjurmo/", "/porosia/anulo/", "/kontakt/",
    "/llogaria/hyr/", "/llogaria/regjistrohu/", "/nuk-ekziston/",
]
WIDTHS = {"phone": 390, "tablet": 768, "desktop": 1280}
BROWSERS = ["chromium", "firefox", "webkit"]
DEFAULT_BROWSERS = ["chromium", "firefox"]  # webkit: see "Not tested" above
OUT_DIR = Path(__file__).resolve().parent
SHOTS = OUT_DIR / "screenshots"
HEAVY = {"image", "font", "media"}


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default="http://127.0.0.1:8000")
    parser.add_argument("--browsers", nargs="+", choices=BROWSERS, default=DEFAULT_BROWSERS)
    parser.add_argument("--full", action="store_true",
                        help="screenshot the whole page, not just what fits on screen")
    parser.add_argument("--no-shots", action="store_true")
    parser.add_argument("--light", action="store_true")
    return parser.parse_args()


def server_is_up(base):
    try:
        urlopen(base, timeout=3)
        return True
    except OSError as e:
        # a 404 or 500 still means the server answered
        return hasattr(e, "code")


def check_page(page):
    """Return a list of layout or accessibility problems on the page."""
    problems = []
    width = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
    if width > 1:
        problems.append(f"Scrolls sideways by {width}px")
    no_alt = page.evaluate("[...document.images].filter(i => !i.alt).length")
    if no_alt:
        problems.append(f"{no_alt} image(s) without alt text")
    if not page.locator("h1").count():
        problems.append("No h1 heading")
    return problems


def check_browser(p, name, args, writer, out):
    """Check every page in one browser. Returns (checked, failed)."""
    try:
        browser = getattr(p, name).launch(args=["--disable-gpu"] if name == "chromium" else [])
    except PlaywrightError as e:
        writer.writerow(["-", name, "-", "SKIPPED", f"Could not start: {e}"[:200], ""])
        out.flush()
        print(f"SKIP  {name}: could not start")
        return 0, 0

    checked = failed = 0
    page = browser.new_page()
    if args.light:
        page.route("**/*", lambda r: r.abort() if r.request.resource_type in HEAVY else r.continue_())
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    try:
        for label, width in WIDTHS.items():
            page.set_viewport_size({"width": width, "height": 900})
            for path in PAGES:
                errors.clear()
                try:
                    response = page.goto(args.base + path, wait_until="domcontentloaded", timeout=20000)
                    problems = check_page(page)
                    status = response.status if response else None
                except PlaywrightError as e:
                    problems, status = [f"Did not load: {e}"[:200]], None
                expected = 404 if path == "/nuk-ekziston/" else 200
                if status != expected:
                    problems.insert(0, f"Status {status}, expected {expected}")
                problems += [f"Script error: {e}" for e in errors]

                shot = ""
                if not args.no_shots:
                    name_part = path.strip("/").replace("/", "_") or "home"
                    file = SHOTS / f"{name}-{label}-{name_part}.jpg"
                    page.screenshot(path=file, type="jpeg", quality=60, full_page=args.full)
                    shot = str(file.relative_to(OUT_DIR))

                result = "FAIL" if problems else "OK"
                writer.writerow([path, name, f"{label} ({width}px)", result,
                                 "; ".join(problems), shot])
                out.flush()  # on disk now, not only in memory
                checked += 1
                failed += result == "FAIL"
                print(f"{result:4}  {name:8} {label:7} {path}  {'; '.join(problems)}")
    finally:
        browser.close()
    return checked, failed


def main():
    args = parse_args()
    if not server_is_up(args.base):
        sys.exit(f"Nothing answers at {args.base}. Start it first: python3 manage.py runserver")
    if not args.no_shots:
        SHOTS.mkdir(exist_ok=True)

    checks_path = OUT_DIR / "Bug_Report_checks.csv"
    bugs_path = OUT_DIR / "Bug_Report_bugs.csv"
    if not bugs_path.exists():  # never overwrite bugs you wrote by hand
        with bugs_path.open("w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(["ID", "Page", "Browser", "Steps to reproduce",
                                    "Expected", "Actual", "Fix", "Status", "Screenshot"])

    total = fails = 0
    with checks_path.open("w", newline="", encoding="utf-8") as out:
        writer = csv.writer(out)
        writer.writerow(["Page", "Browser", "Width", "Result", "Problems", "Screenshot"])
        with sync_playwright() as p:
            for name in args.browsers:
                checked, failed = check_browser(p, name, args, writer, out)
                total += checked
                fails += failed

    print(f"\n{total} checks, {fails} failed.")
    print(f"Saved: {checks_path}")
    print(f"Bugs sheet: {bugs_path}")
    if not args.no_shots:
        print(f"Screenshots: {SHOTS}")


if __name__ == "__main__":
    main()