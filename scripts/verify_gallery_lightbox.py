#!/usr/bin/env python3
"""갤러리 팝업 넘겨 보기 시각 검수 스크립트 (카드 #2069).

사용법:
  PLAYWRIGHT_BROWSERS_PATH="$HOME/.cache/ms-playwright" \
    python3 -P scripts/verify_gallery_lightbox.py <build_dir> <out_dir> [--only all|plain] [--label after]

카탈로그 글(/gallery/mj-style-catalog-100/)의 [data-lightbox-gallery] 그림 100장으로 넘겨 보기를 재고,
일반 글(/digest/roguelike-wikipedia/) 팝업에 단추가 없고 동작이 그대로인지 잰다. 판정은 <out_dir>/gallery-lightbox.json,
ui-design §9 조작 결과 파일은 <out_dir>/operations.md에 쓴다. 하나라도 어긋나면 1로 끝난다.
"""
import argparse
import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from playwright.sync_api import Error as PlaywrightError, sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify_article_ui import free_port, open_context

GALLERY_PATH = "/gallery/mj-style-catalog-100/"
PLAIN_PATH = "/digest/roguelike-wikipedia/"
GALLERY_IMG = '[data-lightbox-gallery] img[aria-haspopup="dialog"]'
PLAIN_IMG = '.post-content img[aria-haspopup="dialog"]'
GRID_ROUTE = "**/grids/*.webp"
PREV_BTN = 'button[aria-label="이전 그림"]'
NEXT_BTN = 'button[aria-label="다음 그림"]'
GALLERY_COUNT = 100
MID_INDEX = 49  # 50번 그림
SWIPE_MIN_PX = 48

GALLERY_CONFIGS = [
    ("wide-light", 1440, 900, 1, "light"),
    ("wide-dark", 1440, 900, 1, "dark"),
    ("min360-light", 360, 740, 2, "light"),
    ("min360-dark", 360, 740, 2, "dark"),
]
PLAIN_CONFIGS = [
    ("wide-light", 1440, 900, 1, "light"),
    ("min360-dark", 360, 740, 2, "dark"),
]

STATE_JS = r"""
() => {
  const o = document.querySelector('.ssy-lightbox');
  const a = document.activeElement;
  const box = el => { if (!el) return null; const r = el.getBoundingClientRect();
    return {l: r.left, t: r.top, r: r.right, b: r.bottom, w: r.width, h: r.height}; };
  const nav = label => {
    const b = o && o.querySelector(`button[aria-label="${label}"]`);
    if (!b) return null;
    const cs = getComputedStyle(b);
    return {hidden: b.hidden || cs.display === 'none' || cs.visibility === 'hidden', rect: box(b),
            css: {borderColor: cs.borderTopColor, borderWidth: cs.borderTopWidth, radius: cs.borderTopLeftRadius,
                  background: cs.backgroundColor, color: cs.color, paddingBlock: cs.paddingTop, paddingInline: cs.paddingLeft}};
  };
  const big = o && o.querySelector('img');
  const active = a ? {tag: a.tagName, label: a.getAttribute('aria-label') || '', alt: a.getAttribute('alt') || '',
    inOverlay: !!(o && o.contains(a)), isBig: !!(big && a === big),
    rect: box(a), isThumb: !!(a.matches && a.matches('.post-content img'))} : null;
  const topbar = document.querySelector('.site-top');
  const base = {open: !!o, active, scrollY: Math.round(window.scrollY), docW: document.documentElement.scrollWidth,
    innerW: window.innerWidth, innerH: window.innerHeight, topbarBottom: topbar ? topbar.getBoundingClientRect().bottom : 0};
  if (!o) return base;
  const cap = o.querySelector('.ssy-lightbox-caption');
  const code = cap && cap.querySelector('code');
  return {...base, src: big.getAttribute('src'), complete: big.complete, naturalWidth: big.naturalWidth,
    bigRect: box(big), capText: cap ? cap.textContent.trim() : null, code: code ? code.textContent : null,
    capHasBr: !!(cap && cap.querySelector('br')), capRect: box(cap), capSelect: cap ? getComputedStyle(cap).userSelect : null,
    labelledby: o.getAttribute('aria-labelledby'), overlayScrollW: o.scrollWidth, overlayClientW: o.clientWidth,
    wide: o.classList.contains('ssy-lightbox--wide'), prev: nav('이전 그림'), next: nav('다음 그림'),
    buttonCount: o.querySelectorAll('button').length};
}
"""

# 블로그에 이미 있는 대화상자 단추(.rsvp-dialog button)의 계산된 모양. 새 단추가 같은 규칙을 쓰는지 대조한다.
RSVP_PROBE_JS = r"""
() => {
  const host = document.createElement('div');
  host.className = 'rsvp-dialog';
  host.innerHTML = '<button type="button">x</button>';
  document.body.appendChild(host);
  const cs = getComputedStyle(host.firstChild);
  const css = {borderColor: cs.borderTopColor, borderWidth: cs.borderTopWidth, radius: cs.borderTopLeftRadius,
               background: cs.backgroundColor, color: cs.color, paddingBlock: cs.paddingTop, paddingInline: cs.paddingLeft};
  host.remove();
  return css;
}
"""


class Recorder:
    def __init__(self):
        self.rows = []

    def add(self, cid, config, ok, detail):
        self.rows.append({"id": cid, "config": config, "ok": bool(ok), "detail": detail})
        print(f"{'PASS' if ok else 'FAIL'} [{config}] {cid}: {detail}", flush=True)


def state(page):
    return page.evaluate(STATE_JS)


def visible(btn):
    return bool(btn) and not btn["hidden"] and btn["rect"]["w"] > 0


def inside_viewport(rect, st):
    return rect["l"] >= -0.5 and rect["t"] >= -0.5 and rect["r"] <= st["innerW"] + 0.5 and rect["b"] <= st["innerH"] + 0.5


def wait_code(page, text, timeout=8000):
    try:
        page.wait_for_function(
            "(t) => { const c = document.querySelector('.ssy-lightbox .ssy-lightbox-caption code');"
            " return !!c && c.textContent.includes(t); }", arg=text, timeout=timeout)
        return True
    except PlaywrightError:
        return False


def wait_big(page, code, timeout=30000):
    try:
        page.wait_for_function(
            "(c) => { const b = document.querySelector('.ssy-lightbox img');"
            " return !!b && (b.getAttribute('src') || '').includes('/grids/' + c + '.webp') && b.complete && b.naturalWidth > 0; }",
            arg=code, timeout=timeout)
        return True
    except PlaywrightError:
        return False


def wait_closed(page, timeout=3000):
    try:
        page.wait_for_selector(".ssy-lightbox", state="detached", timeout=timeout)
        return True
    except PlaywrightError:
        return False


def wait_scroll_settled(page):
    last, stable = None, 0
    for _ in range(40):
        y = page.evaluate("Math.round(window.scrollY)")
        stable = stable + 1 if y == last else 0
        last = y
        if stable >= 4:
            return
        page.wait_for_timeout(100)


def open_thumb(page, index, selector=GALLERY_IMG):
    thumb = page.locator(selector).nth(index)
    thumb.scroll_into_view_if_needed()
    page.wait_for_timeout(250)
    thumb.click()
    try:
        page.wait_for_selector(".ssy-lightbox img", state="attached", timeout=8000)
        return True
    except PlaywrightError:
        return False


def press_times(page, key, count):
    for _ in range(count):
        page.keyboard.press(key)


def expected_codes(page):
    return page.evaluate(
        "() => [...document.querySelectorAll('[data-lightbox-gallery] img')].map(i => {"
        " const f = i.closest('figure').querySelector('figcaption code');"
        " return {sref: f ? f.textContent : null, grid: i.dataset.lightboxSrc || null, alt: i.alt}; })")


def swipe(cdp, x0, y0, x1, y1, steps=6):
    send = lambda kind, pts: cdp.send("Input.dispatchTouchEvent", {"type": kind, "touchPoints": pts})
    send("touchStart", [{"x": x0, "y": y0}])
    for i in range(1, steps + 1):
        send("touchMove", [{"x": x0 + (x1 - x0) * i / steps, "y": y0 + (y1 - y0) * i / steps}])
    send("touchEnd", [])


def covered_fraction(st):
    big = st["bigRect"]
    area = big["w"] * big["h"]
    total = 0
    for btn in (st["prev"], st["next"]):
        if not visible(btn):
            continue
        r = btn["rect"]
        w = max(0, min(r["r"], big["r"]) - max(r["l"], big["l"]))
        h = max(0, min(r["b"], big["b"]) - max(r["t"], big["t"]))
        total += w * h
    return total / area if area else 0


def check_overflow(rec, name, st, tag):
    cap_in = st["capRect"] and inside_viewport(st["capRect"], st)
    btns = [b for b in (st["prev"], st["next"]) if visible(b)]
    btn_in = all(inside_viewport(b["rect"], st) for b in btns)
    no_overflow = st["docW"] <= st["innerW"] and st["overlayScrollW"] <= st["overlayClientW"]
    frac = covered_fraction(st)
    rec.add("T5-360" if st["innerW"] <= 400 else "T5-wide", name, no_overflow and cap_in and btn_in and frac < 0.5,
            f"{tag}: docW {st['docW']}/{st['innerW']}, overlay {st['overlayScrollW']}/{st['overlayClientW']}, "
            f"설명 칸 화면 안 {cap_in}, 단추 {len(btns)}개 화면 안 {btn_in}, 단추가 그림을 가린 비율 {frac:.2f}")


def gallery_scenarios(browser, url, out_dir, rec, only_configs):
    for name, width, height, dpr, scheme in GALLERY_CONFIGS:
        if only_configs and name not in only_configs:
            continue
        ctx = open_context(browser, width, height, dpr, scheme)
        page = ctx.new_page()
        page.goto(url, wait_until="load", timeout=60000)
        count = page.locator(GALLERY_IMG).count()
        rec.add("G0-count", name, count == GALLERY_COUNT, f"팝업 대상 그림 {count}장")
        if count != GALLERY_COUNT:
            ctx.close()
            continue
        codes = expected_codes(page)
        probe = page.evaluate(RSVP_PROBE_JS)
        page.evaluate("window.scrollTo(0, 0)")
        scroll_before = page.evaluate("Math.round(window.scrollY)")

        # T1: 첫 그림을 누르면 열리고, 설명 칸에 <code>로 sref가 있고, 큰 그림 src가 grids로 바뀐다.
        opened = open_thumb(page, 0)
        got_big = wait_big(page, "606239494") if opened else False
        st = state(page)
        rec.add("T1-open", name, opened and got_big and st.get("code") and "--sref 606239494" in st["code"] and st["capHasBr"],
                f"열림 {opened}, src {st.get('src')}, code {st.get('code')!r}, 줄바꿈 {st.get('capHasBr')}")
        if not opened:
            ctx.close()
            continue
        page.screenshot(path=str(out_dir / f"gallery-{name}-first.png"))
        rec.add("ops14-open-focus", name, st["active"]["isBig"], f"열린 직후 초점 {st['active']}")
        rec.add("T2-ends-first", name, st["prev"] is not None and not visible(st["prev"]) and visible(st["next"]),
                f"첫 그림: 이전 {st['prev'] and st['prev']['hidden']}, 다음 {st['next'] and not st['next']['hidden']}")
        rec.add("B-labelledby", name, st["labelledby"] == "ssy-lightbox-caption",
                f"aria-labelledby {st['labelledby']}, 개수 표시 글 없음 {'/ 100' not in (st['capText'] or '')}")
        next_css = st["next"] and st["next"]["css"]
        rec.add("C-button-style", name, next_css == probe, f"다음 단추 {next_css}, .rsvp-dialog button {probe}")

        # Tab은 보이는 단추와 그림 사이만 돈다(첫 그림은 이전 단추가 숨어 있다).
        order = []
        for _ in range(3):
            page.keyboard.press("Tab")
            a = state(page)["active"]
            order.append("그림" if a["isBig"] else a["label"])
        rec.add("ops15-tab-first", name, order == ["다음 그림", "그림", "다음 그림"], f"Tab 3번 {order}")

        # T2: → 키로 002 그림.
        page.keyboard.press("ArrowRight")
        rec.add("T2-arrow", name, wait_code(page, "--sref 1367659478"), f"→ 뒤 {state(page).get('code')!r}")
        st = state(page)
        rec.add("T2-ends-second", name, visible(st["prev"]) and visible(st["next"]), "둘째 그림에서 이전과 다음 단추가 보인다")

        # T3: 다음 단추를 누르면 넘어가고 열린 채다. 설명 칸을 누르면 닫히지 않고, 끌어서 고를 수 있다.
        page.click(NEXT_BTN)
        moved = wait_code(page, codes[2]["sref"])
        st = state(page)
        rec.add("T3-next-btn", name, moved and st["open"], f"다음 단추 뒤 {st.get('code')!r}, 열림 {st['open']}")
        page.click(".ssy-lightbox-caption")
        page.wait_for_timeout(150)
        stayed = state(page)["open"]
        code_box = page.locator(".ssy-lightbox-caption code").bounding_box()
        page.mouse.move(code_box["x"] + 1, code_box["y"] + code_box["height"] / 2)
        page.mouse.down()
        page.mouse.move(code_box["x"] + code_box["width"] - 1, code_box["y"] + code_box["height"] / 2, steps=8)
        page.mouse.up()
        page.wait_for_timeout(150)
        selected = page.evaluate("window.getSelection().toString().trim()")
        rec.add("T3-caption-stays", name, stayed and state(page)["open"] and state(page)["capSelect"] != "none" and len(selected) > 3,
                f"설명 칸 클릭 뒤 열림 {stayed}, 끌어 고른 글 {selected!r}, user-select {state(page)['capSelect']}")
        page.evaluate("window.getSelection().removeAllRanges()")

        # 50번까지 넘기고 Esc로 닫는다. 중간 그림 캡처 때 세 단추 Tab 순서도 잰다.
        press_times(page, "ArrowRight", MID_INDEX - 2)
        mid_ok = wait_code(page, codes[MID_INDEX]["sref"])
        wait_big(page, codes[MID_INDEX]["grid"].rsplit("/", 1)[1].split(".")[0])
        st = state(page)
        rec.add("B-mid-caption", name, mid_ok and st["capText"].startswith("050"), f"50번 설명 {st.get('capText')!r}")
        page.screenshot(path=str(out_dir / f"gallery-{name}-mid.png"))
        page.evaluate("document.querySelector('.ssy-lightbox img').focus()")
        order = []
        for _ in range(3):
            page.keyboard.press("Tab")
            a = state(page)["active"]
            order.append("그림" if a["isBig"] else a["label"])
        rec.add("ops15-tab-mid", name, order == ["다음 그림", "이전 그림", "그림"], f"Tab 3번 {order}")
        page.keyboard.press("Shift+Tab")
        shift = state(page)["active"]["label"]
        rec.add("ops15-shift-tab", name, shift == "이전 그림", f"Shift+Tab 뒤 초점 {shift!r}")
        page.keyboard.press("Escape")
        closed = wait_closed(page)
        wait_scroll_settled(page)
        st = state(page)
        a = st["active"]
        rect = a["rect"]
        thumb_in_view = (rect["t"] >= st["topbarBottom"] - 0.5 and rect["b"] <= st["innerH"] + 0.5
                         and rect["l"] >= -0.5 and rect["r"] <= st["innerW"] + 0.5)
        rec.add("T4-close-focus", name, closed and a["isThumb"] and a["alt"].startswith("050") and thumb_in_view,
                f"닫힘 {closed}, 초점 {a['alt'][:20]!r}, 썸네일 위치 top {rect['t']:.0f} bottom {rect['b']:.0f} (화면 {st['innerH']}, 머리 바 {st['topbarBottom']:.0f})")
        rec.add("ops14-close-focus", name, a["isThumb"] and a["alt"].startswith("050"), "닫은 뒤 초점이 마지막으로 본 썸네일")
        rec.add("B-scroll-moved", name, st["scrollY"] != scroll_before, f"스크롤 {scroll_before} -> {st['scrollY']}")

        # 마지막 그림: 다음 단추가 숨고 더 넘어가지 않는다. 끝에 닿아 숨는 단추의 초점은 그림으로 간다.
        open_thumb(page, 98)
        wait_code(page, codes[98]["sref"])
        page.keyboard.press("Tab")
        page.keyboard.press("Enter")
        wait_code(page, codes[99]["sref"])
        wait_big(page, codes[99]["grid"].rsplit("/", 1)[1].split(".")[0])
        st = state(page)
        rec.add("T2-ends-last", name, st["capText"].startswith("100") and not visible(st["next"]) and visible(st["prev"]),
                f"마지막 그림: 설명 {st['capText'][:12]!r}, 다음 단추 숨김 {not visible(st['next'])}")
        rec.add("ops14-hidden-focus", name, st["active"]["isBig"], f"끝에 닿아 단추가 숨은 뒤 초점 {st['active']['label'] or '그림'}")
        page.screenshot(path=str(out_dir / f"gallery-{name}-last.png"))
        check_overflow(rec, name, st, "마지막 그림")
        page.keyboard.press("ArrowRight")
        page.wait_for_timeout(200)
        rec.add("B-no-wrap", name, state(page)["capText"].startswith("100"), "마지막에서 →를 눌러도 되돌아 감지 않는다")
        # T3: 바탕을 누르면 닫힌다.
        page.mouse.click(5, 5)
        rec.add("T3-bg-close", name, wait_closed(page), "바탕 클릭 뒤 닫힘")
        open_thumb(page, 0)
        wait_code(page, "--sref 606239494")
        st0 = state(page)
        check_overflow(rec, name, st0, "첫 그림")
        outer_before = st0["scrollY"]
        page.keyboard.press("Escape")
        closed = wait_closed(page)
        st = state(page)
        rec.add("ops15-esc-outer", name, closed and st["scrollY"] == outer_before and st["active"]["isThumb"],
                f"Esc 뒤 닫힘 {closed}, 바깥 스크롤 {outer_before}->{st['scrollY']}")

        if width > 500:
            resize_scenario(page, rec, name, width, height, codes)
            loading_and_fail_scenarios(browser, url, out_dir, rec, name, width, height, dpr, scheme, codes)
        else:
            swipe_scenarios(ctx, page, rec, name, codes, out_dir)
        ctx.close()


def resize_scenario(page, rec, name, width, height, codes):
    # §0 18번: 열린 채 창 폭을 좁혔다 넓혀도 같은 그림이 열린 채 다시 맞춰진다.
    open_thumb(page, 16)
    wait_code(page, codes[16]["sref"])
    page.set_viewport_size({"width": 360, "height": 740})
    page.wait_for_timeout(500)
    narrow = state(page)
    page.set_viewport_size({"width": width, "height": height})
    page.wait_for_timeout(500)
    wide = state(page)
    ok = (narrow["open"] and wide["open"] and narrow["capText"].startswith("017") and wide["capText"].startswith("017")
          and narrow["docW"] <= narrow["innerW"] and inside_viewport(narrow["next"]["rect"], narrow)
          and inside_viewport(narrow["capRect"], narrow) and wide["bigRect"]["w"] > narrow["bigRect"]["w"])
    rec.add("ops18-resize", name, ok,
            f"{width}->360->{width}: 그림 폭 {wide['bigRect']['w']:.0f} -> {narrow['bigRect']['w']:.0f}, 열림 유지, 같은 그림 017")
    page.keyboard.press("Escape")
    wait_closed(page)


def loading_and_fail_scenarios(browser, url, out_dir, rec, name, width, height, dpr, scheme, codes):
    # 큰 그림을 받는 동안 썸네일이 같은 자리에 먼저 보이고, 다 받으면 바뀐다(§0 13번).
    held = []
    ctx = open_context(browser, width, height, dpr, scheme)
    page = ctx.new_page()
    page.route(GRID_ROUTE, lambda route: held.append(route))
    page.goto(url, wait_until="load", timeout=60000)
    open_thumb(page, 0)
    page.wait_for_function(
        "() => { const b = document.querySelector('.ssy-lightbox img'); return b && b.complete && b.naturalWidth > 0; }",
        timeout=15000)
    st = state(page)
    thumb_shown = "/_web/606239494.jpg" in (st["src"] or "") and st["naturalWidth"] > 0
    page.screenshot(path=str(out_dir / f"gallery-{name}-loading.png"))
    for route in held:
        route.continue_()
    swapped = wait_big(page, "606239494")
    rec.add("ops13-loading", name, thumb_shown and swapped and len(held) >= 1,
            f"받는 동안 썸네일 {st['src'].rsplit('/', 1)[-1]} {st['naturalWidth']}px 표시 {thumb_shown}, 다 받은 뒤 grids로 교체 {swapped}")
    ctx.close()

    # 큰 그림을 못 받으면 썸네일을 그대로 두고 열린 채다(§0 17번).
    ctx = open_context(browser, width, height, dpr, scheme)
    page = ctx.new_page()
    page.route(GRID_ROUTE, lambda route: route.abort())
    page.goto(url, wait_until="load", timeout=60000)
    open_thumb(page, 0)
    page.wait_for_timeout(1500)
    st = state(page)
    kept = st["open"] and "/_web/606239494.jpg" in (st["src"] or "") and st["naturalWidth"] > 0 and st["bigRect"]["w"] > 100
    page.screenshot(path=str(out_dir / f"gallery-{name}-grid-failed.png"))
    page.keyboard.press("ArrowRight")
    page.wait_for_timeout(500)
    st2 = state(page)
    rec.add("ops17-fail-thumb", name, kept and st2["open"] and st2["capText"].startswith("002") and st2["naturalWidth"] > 0,
            f"큰 그림 요청 실패 뒤 썸네일 유지 {kept}, 넘기기 {st2['capText'][:8]!r}, 그림 {st2['naturalWidth']}px")
    ctx.close()


def swipe_scenarios(ctx, page, rec, name, codes, out_dir):
    cdp = ctx.new_cdp_session(page)
    open_thumb(page, 20)
    wait_code(page, codes[20]["sref"])
    st = state(page)
    inside = st["bigRect"]
    x, y = st["innerW"] * 0.5, 30

    def num():
        return state(page)["capText"][:3]

    swipe(cdp, x + 100, y, x - 100, y)
    page.wait_for_timeout(300)
    left = num()
    swipe(cdp, x - 100, y, x + 100, y)
    page.wait_for_timeout(300)
    right = num()
    swipe(cdp, x + 15, y, x - 15, y)
    page.wait_for_timeout(300)
    short = num()
    swipe(cdp, x + 30, y, x - 30, y + 140)
    page.wait_for_timeout(300)
    vertical = num()
    page.evaluate("document.querySelector('.ssy-lightbox').classList.add('ssy-lightbox--wide')")
    swipe(cdp, x + 100, y, x - 100, y)
    page.wait_for_timeout(300)
    wide = num()
    page.evaluate("document.querySelector('.ssy-lightbox').classList.remove('ssy-lightbox--wide')")
    still_open = state(page)["open"]
    rec.add("B3-swipe", name, (left, right, short, vertical, wide) == ("022", "021", "021", "021", "021") and still_open,
            f"왼쪽으로 밀기 {left}, 오른쪽으로 밀기 {right}, 짧게(30px) {short}, 세로가 더 큰 밀기 {vertical}, 넓은 상태 {wide}, 열림 {still_open} (넘김 기준 {SWIPE_MIN_PX}px)")
    page.keyboard.press("Escape")
    wait_closed(page)


def plain_scenarios(browser, url, out_dir, rec, label):
    for name, width, height, dpr, scheme in PLAIN_CONFIGS:
        ctx = open_context(browser, width, height, dpr, scheme)
        page = ctx.new_page()
        page.goto(url, wait_until="load", timeout=60000)
        count = page.locator(PLAIN_IMG).count()
        figure_caption = page.evaluate(
            "(s) => { const i = document.querySelectorAll(s)[0]; const f = i.closest('figure');"
            " const c = f && f.querySelector('figcaption'); return c ? c.textContent.trim() : null; }", PLAIN_IMG)
        opened = open_thumb(page, 0, PLAIN_IMG)
        page.wait_for_timeout(600)
        st = state(page)
        before_src, before_cap = st.get("src"), st.get("capText")
        page.screenshot(path=str(out_dir / f"plain-{name}-{label}.png"))
        page.keyboard.press("ArrowRight")
        page.keyboard.press("Tab")
        page.wait_for_timeout(200)
        st_after = state(page)
        no_nav = st["buttonCount"] == 0 and st["prev"] is None and st["next"] is None
        unchanged = st_after["src"] == before_src and st_after["capText"] == before_cap and st_after["active"]["isBig"]
        cap_ok = before_cap == figure_caption
        page.keyboard.press("Escape")
        closed = wait_closed(page)
        a = state(page)["active"]
        rec.add("T6-plain", name, count > 0 and opened and no_nav and unchanged and cap_ok and closed and a["isThumb"],
                f"{PLAIN_PATH} 그림 {count}장, 팝업 단추 {st['buttonCount']}개, →와 Tab 뒤 그림과 설명 그대로 {unchanged}, "
                f"설명이 figcaption 글과 같음 {cap_ok}, Esc 뒤 초점 썸네일 {a['isThumb']}")
        ctx.close()


OPS_ROWS = {
    14: ("누른 뒤 초점", ["ops14-open-focus", "ops14-close-focus", "ops14-hidden-focus"],
         "열면 그림에 초점, 닫으면 마지막으로 본 썸네일로 복귀, 끝에 닿아 숨은 단추의 초점은 그림으로"),
    15: ("Tab과 Esc", ["ops15-tab-first", "ops15-tab-mid", "ops15-shift-tab", "ops15-esc-outer"],
         "Tab은 보이는 단추와 그림 사이만 돌고, Esc는 닫으며 바깥 스크롤은 그대로"),
    16: ("최소 폭에서 넘침과 잘림", ["T5-360"],
         "360px에서 가로 넘침 없음, 설명 칸과 단추가 화면 안, 단추가 그림을 반 이상 가리지 않음"),
    17: ("오류 상태", ["ops17-fail-thumb"], "큰 그림 요청이 실패하면 썸네일이 그대로 남고 넘기기도 된다"),
    18: ("창 크기 바꾸기", ["ops18-resize"], "열린 채 1440 -> 360 -> 1440, 같은 그림이 열린 채 다시 맞춰진다"),
}


def write_operations(out_dir, rec, command, label):
    by_id = {}
    for row in rec.rows:
        by_id.setdefault(row["id"], []).append(row)
    lines = ["# 조작 결과 (ui-design §9)", "", f"생성: {datetime.now(timezone.utc).isoformat()} ({label})", "",
             "## 14번부터 18번", "", "| 번호 | 항목 | 결과 | 근거 |", "|---|---|---|---|"]
    for number, (title, ids, basis) in OPS_ROWS.items():
        rows = [r for cid in ids for r in by_id.get(cid, [])]
        verdict = "통과" if rows and all(r["ok"] for r in rows) else ("실패" if rows else "미실행")
        lines.append(f"| {number} | {title} | {verdict} | {basis} ({len(rows)}건 측정) |")
    lines += ["", "## 대화상자와 줄 안 편집", "",
              "| 대상 | 여는 법 | 첫 초점 | Enter | Esc | 닫은 뒤 초점 |", "|---|---|---|---|---|---|",
              "| 그림 팝업(`.ssy-lightbox`, 갤러리 모드) | 썸네일 클릭 또는 Enter, Space | 큰 그림 | 단추에 초점이 있으면 넘김(Enter는 그림에서는 동작 없음) | 닫힘, 바깥 스크롤 그대로 | 마지막으로 본 썸네일(화면 안으로 스크롤) |",
              "| 그림 팝업(일반 글) | 썸네일 클릭 또는 Enter, Space | 큰 그림 | 동작 없음 | 닫힘 | 연 썸네일 |",
              "", "## 판정 전체", "", "| 판정 | 폭과 테마 | 결과 | 상세 |", "|---|---|---|---|"]
    for row in rec.rows:
        lines.append(f"| {row['id']} | {row['config']} | {'통과' if row['ok'] else '실패'} | {row['detail'].replace('|', '/')} |")
    lines += ["", "## 실행 명령과 산출물", "", f"- 명령: `{command}`", f"- 산출물 폴더: `{out_dir}`",
              "- 캡처: `gallery-<폭>-<테마>-{first,mid,last}.png`, `gallery-wide-*-{loading,grid-failed}.png`, `plain-*-<전후>.png`, 판정 `gallery-lightbox.json`"]
    (out_dir / "operations.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="갤러리 팝업 넘겨 보기 시각 검수")
    parser.add_argument("build_dir", type=Path)
    parser.add_argument("out_dir", type=Path)
    parser.add_argument("--only", choices=["all", "plain"], default="all")
    parser.add_argument("--configs", default="", help="쉼표로 구분한 갤러리 폭과 테마 이름만 돌린다(기본은 전부).")
    parser.add_argument("--label", default="after", help="일반 글 캡처 파일 이름에 붙는 전후 표지")
    args = parser.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    port = free_port()
    server = subprocess.Popen(
        [sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1", "--directory", str(args.build_dir)],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.0)
    rec = Recorder()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(ignore_default_args=["--hide-scrollbars"])
            try:
                if args.only == "all":
                    try:
                        gallery_scenarios(browser, f"http://127.0.0.1:{port}{GALLERY_PATH}", args.out_dir, rec,
                                          [c for c in args.configs.split(",") if c])
                    except Exception as e:  # 시나리오가 중간에 깨진 것도 판정 실패로 남긴다.
                        rec.add("scenario-error", "gallery", False, f"{type(e).__name__}: {e}")
                plain_scenarios(browser, f"http://127.0.0.1:{port}{PLAIN_PATH}", args.out_dir, rec, args.label)
            finally:
                browser.close()
    finally:
        server.terminate()
        server.wait(timeout=5)
    (args.out_dir / "gallery-lightbox.json").write_text(
        json.dumps({"generatedAt": datetime.now(timezone.utc).isoformat(), "rows": rec.rows}, ensure_ascii=False, indent=1),
        encoding="utf-8")
    if args.only == "all":
        write_operations(args.out_dir, rec, " ".join(sys.argv), args.label)
    failed = [r for r in rec.rows if not r["ok"]]
    print(f"판정 {len(rec.rows)}건, 실패 {len(failed)}건")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
