"""Capture clean screenshots of each page for the README (run against a local
server). Not part of the app; a dev utility."""
import pathlib
import time

from playwright.sync_api import sync_playwright

BASE = "http://localhost:8535"
OUT = pathlib.Path("docs")
OUT.mkdir(exist_ok=True)

PAGES = [
    ("", "home.png"),
    ("player_cards", "player_cards.png"),
    ("field_heatmaps", "field_heatmaps.png"),
    ("similarity", "similarity.png"),
]

# Hide Streamlit's dev chrome (toolbar/header/footer) for a product-looking shot.
HIDE_CSS = """
header[data-testid='stHeader'], [data-testid='stToolbar'],
[data-testid='stDecoration'], [data-testid='stStatusWidget'],
.stAppDeployButton, footer { display: none !important; }
[data-testid='stAppViewContainer'] { top: 0 !important; }
"""

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1440, "height": 950},
                            device_scale_factor=2,
                            color_scheme="dark")
    for path, fname in PAGES:
        page.goto(f"{BASE}/{path}", wait_until="networkidle", timeout=90000)
        # Wait for either a Plotly chart or the markdown table (home) to appear.
        try:
            page.wait_for_selector(".js-plotly-plot, table", timeout=60000)
        except Exception:
            pass
        time.sleep(4)  # let Plotly finish drawing / fonts settle
        page.add_style_tag(content=HIDE_CSS)
        time.sleep(1)
        page.screenshot(path=str(OUT / fname))
        print("shot", fname)
    browser.close()
print("done")
