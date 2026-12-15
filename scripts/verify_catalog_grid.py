"""카탈로그 글 본문 썸네일 그리드 검사 (카드 #2069 보완 D).

[data-lightbox-gallery] 안 101칸의 설명과 sref 코드가 토큰을 쓰고, 읽을 수 있는 대비이며,
인자 묶음이 줄 중간에서 끊기지 않는지 잰다. 대비는 계산된 색이 아니라 캡처 화소로 잰다.
verify_gallery_lightbox.py가 부른다.
"""
import io
import re
from collections import Counter

from PIL import Image

from verify_article_ui import open_context

GRID_CONFIGS = [
    ("wide-light", 1440, 900, "light"),
    ("wide-dark", 1440, 900, "dark"),
    ("tablet768-light", 768, 1024, "light"),
    ("min360-light", 360, 740, "light"),
    ("min360-dark", 360, 740, "dark"),
]
MIN_CONTRAST = 4.5
EXPECTED_FIGURES = 101
SREF_LINE = re.compile(
    r"^--sref \d+(?:::\d+(?:\.\d+)?)?(?: \d+(?:::\d+(?:\.\d+)?)?)*"
    r"(?: --[a-z]+(?: [A-Za-z0-9][A-Za-z0-9.]*(?:::\d+(?:\.\d+)?)?)?)*$")

GRID_PROBE_JS = r"""
(index) => {
  const grid = document.querySelectorAll('[data-lightbox-gallery]')[index];
  const g = grid.getBoundingClientRect();
  const rel = r => ({l: r.left - g.left, t: r.top - g.top, r: r.right - g.left, b: r.bottom - g.top});
  const sel = window.getSelection();
  return [...grid.querySelectorAll('figure')].map(fig => {
    const cap = fig.querySelector('figcaption');
    const code = cap.querySelector('code');
    const range = document.createRange();
    range.selectNodeContents(code);
    sel.removeAllRanges();
    sel.addRange(range);
    const selected = sel.toString();
    sel.removeAllRanges();
    return {
      cap: rel(cap.getBoundingClientRect()), code: rel(code.getBoundingClientRect()),
      tokenLines: Math.max(0, ...[...code.querySelectorAll('.sref-tok')].map(t => t.getClientRects().length)),
      codeOverflow: code.getBoundingClientRect().right > fig.getBoundingClientRect().right + 0.5,
      radius: getComputedStyle(fig.querySelector('img')).borderTopLeftRadius,
      selected,
    };
  });
}
"""


def _channel(c):
    c /= 255.0
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4


def _luminance(px):
    return 0.2126 * _channel(px[0]) + 0.7152 * _channel(px[1]) + 0.0722 * _channel(px[2])


def _contrast(image, box):
    left, top, right, bottom = (int(round(v)) for v in (box["l"], box["t"], box["r"], box["b"]))
    pixels = list(image.crop((max(0, left), max(0, top), min(image.width, right), min(image.height, bottom))).getdata())
    background = Counter(pixels).most_common(1)[0][0]
    ink = max(pixels, key=lambda p: abs(_luminance(p) - _luminance(background)))
    hi, lo = sorted((_luminance(background), _luminance(ink)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def catalog_grid_scenarios(browser, url, out_dir, rec, only_configs):
    for name, width, height, scheme in GRID_CONFIGS:
        if only_configs and name not in only_configs:
            continue
        ctx = open_context(browser, width, height, 1, scheme)
        page = ctx.new_page()
        page.goto(url, wait_until="load", timeout=60000)
        # 고정 머리 바가 요소 캡처 위에 겹쳐 그려지지 않게 한다. 배치는 그대로다.
        page.add_style_tag(content=".site-top { visibility: hidden !important; }")
        grid_count = page.locator("[data-lightbox-gallery]").count()
        inline_styles = page.evaluate(
            "document.querySelectorAll('[data-lightbox-gallery] [style], [data-lightbox-gallery][style]').length")
        figures, caption_contrast, code_contrast = 0, [], []
        multi_line = overflow = rounded = bad_selection = 0
        for index in range(grid_count):
            rows = page.evaluate(GRID_PROBE_JS, index)
            shot = Image.open(io.BytesIO(page.locator("[data-lightbox-gallery]").nth(index).screenshot())).convert("RGB")
            if index == 0:
                shot.save(out_dir / f"catalog-grid-{name}.png")
            for row in rows:
                figures += 1
                caption_contrast.append(_contrast(shot, row["cap"]))
                code_contrast.append(_contrast(shot, row["code"]))
                multi_line += row["tokenLines"] != 1
                overflow += row["codeOverflow"]
                rounded += row["radius"] != "0px"
                bad_selection += not SREF_LINE.match(row["selected"])
        ok = (figures == EXPECTED_FIGURES and inline_styles == 0 and min(caption_contrast) >= MIN_CONTRAST
              and min(code_contrast) >= MIN_CONTRAST and multi_line == 0 and overflow == 0 and rounded == 0
              and bad_selection == 0)
        rec.add("D-grid", name, ok,
                f"{figures}칸, 인라인 style {inline_styles}개, 설명 대비 최소 {min(caption_contrast):.2f}, "
                f"코드 대비 최소 {min(code_contrast):.2f}, 끊긴 인자 묶음 {multi_line}, 칸 넘침 {overflow}, "
                f"모서리가 둥근 썸네일 {rounded}, 선택 문자열이 한 줄이 아닌 코드 {bad_selection}")
        ctx.close()
