"""Exercise the math layout checks against passing and failing rendered content."""

import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify_article_ui_checks import (
    A10_JS, A11_JS, A15_JS, A16_JS, A31_JS, TYPOGRAPHY_JS, typography_checks, A9_JS, A9_TABLE_WORD_CONFIGS, a3_checks, a24_checks, a11_checks, a12_checks, a13_checks, a14_checks, a15_checks,
    a16_checks, a26_checks, a31_checks, a9_checks, resized_sidenotes_ok, sidenote_presence_ok, strict_lightbox_checks, summarize_checks,
)


def body_word_break_page(body):
    return f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><style>
html {{ word-break: keep-all; overflow-wrap: break-word; }}
body {{ margin: 0; }}
.post-content {{ width: 320px; font: 16px/24px monospace; word-break: keep-all; overflow-wrap: break-word; }}
p {{ margin: 0; }}
code {{ font: 16px/24px monospace; background: #eee; }}
.nobr {{ white-space: nowrap; }}
</style></head><body><article class="post-single"><div class="post-content">{body}</div></article></body></html>"""


def lightbox_row(src="image.png"):
    big = {"y": 27.0, "w": 1200.0, "h": 800.0, "natural": [2400, 1600], "complete": True, "src": src}
    before = {"open": False, "rootOverflow": "", "activeInLightbox": False, "activeSrc": None}
    opened = {"open": True, "rootOverflow": "hidden", "big": big, "vw": 1440, "vh": 900,
              "box": {"w": 1317.6, "h": 831.0},
              "inView": True, "ratioErr": 0.001, "role": "dialog", "label": "이미지 확대",
              "activeInLightbox": True, "activeSrc": src}
    after_esc = {"open": False, "rootOverflow": "", "activeInLightbox": False, "activeSrc": src}
    return {"img": {"src": src, "role": "button", "tabIndex": 0, "haspopup": "dialog"},
            "before": before, "opened": opened, "afterTab": dict(opened),
            "afterEsc": after_esc, "afterOutsideClick": dict(after_esc)}


class ArticleUiChecksTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.playwright = sync_playwright().start()
        cls.browser = cls.playwright.chromium.launch()

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.playwright.stop()

    def setUp(self):
        self.page = self.browser.new_page()

    def tearDown(self):
        self.page.close()

    def test_hangul_and_math_overflow(self):
        self.page.set_content("""<style>
          p { width: 100px; margin: 0; font: 16px/24px monospace; word-break: keep-all }
          .lead { display: inline-block; width: 20px }
          .katex { display: inline-block; width: 80px }
          .math-nowrap { white-space: nowrap }
          .math-nowrap .katex { white-space: normal }
        </style><div class="post-content"><p><span class="lead"></span><span><span class="katex">x</span></span>가</p></div>""")
        before = self.page.evaluate(A10_JS)
        self.assertEqual(before["hangulChecked"], 1)
        self.assertEqual(before["hangulViolations"], 1)

        self.page.evaluate("""() => {
          const p = document.querySelector('p');
          const unit = p.querySelector('.katex').parentElement;
          const wrap = document.createElement('span');
          wrap.className = 'math-nowrap';
          p.insertBefore(wrap, unit);
          wrap.append(unit, unit.nextSibling);
        }""")
        after = self.page.evaluate(A10_JS)
        self.assertEqual(after["hangulChecked"], 1)
        self.assertEqual(after["hangulViolations"], 0)

        self.page.locator('.katex').evaluate("el => el.style.width = '140px'")
        self.assertGreater(self.page.evaluate(A11_JS)["bounds"][0]["over"], 1)
        self.page.locator('.katex').evaluate("el => el.style.width = '80px'")
        self.assertLessEqual(self.page.evaluate(A11_JS)["bounds"][0]["over"], 1)

    def test_sidenote_counts_allow_articles_without_footnotes(self):
        without = {"footnoteMarkers": 0, "sidenotes": []}
        missing = {"footnoteMarkers": 1, "sidenotes": []}
        final = {"sidenoteCount": 0, "numberedSidenotes": 0}
        self.assertTrue(sidenote_presence_ok(without))
        self.assertFalse(sidenote_presence_ok(missing))
        self.assertTrue(resized_sidenotes_ok(final, without))
        self.assertFalse(resized_sidenotes_ok(final, {"sidenotes": [1]}))

    def test_sidenote_math_bounds_and_adjacent_text(self):
        self.page.set_content("""<style>
          aside { width: 100px; font: 16px/24px monospace }
          .lead { display: inline-block; width: 20px }
          .katex { display: inline-block; width: 80px }
          .math-nowrap { white-space: nowrap }
        </style><div class="post-content"></div><aside class="sidenote"><p><span class="lead"></span><span><span class="katex">x</span></span>Cf의</p></aside>""")
        self.assertEqual(self.page.evaluate(A10_JS)["checked"], 0)
        before = self.page.evaluate(A10_JS, True)
        self.assertEqual(before["checked"], 1)
        self.assertEqual(before["violations"], 1)
        self.page.evaluate("""() => {
          const p = document.querySelector('aside p');
          const unit = p.querySelector('.katex').parentElement;
          const wrap = document.createElement('span');
          wrap.className = 'math-nowrap';
          p.insertBefore(wrap, unit);
          wrap.append(unit, unit.nextSibling);
        }""")
        self.assertEqual(self.page.evaluate(A10_JS, True)["violations"], 0)
        self.page.locator('.katex').evaluate("el => el.style.width = '140px'")
        self.assertGreater(self.page.evaluate(A11_JS, True)["bounds"][0]["over"], 1)
        self.page.locator('.katex').evaluate("el => el.style.width = '60px'")
        self.assertLessEqual(self.page.evaluate(A11_JS, True)["bounds"][0]["over"], 1)
        self.page.locator('aside p').evaluate("el => el.innerHTML = '<span><span class=\"katex\">x</span></span> Cf'")
        self.assertEqual(self.page.evaluate(A10_JS, True)["checked"], 0)

    def test_post_image_hairline(self):
        base = {"ruleColor": "rgb(228, 228, 225)"}
        with_line = dict(base, postImages=[{"src": "image06.png",
                                            "boxShadow": "rgb(228, 228, 225) 0px 0px 0px 1px"}])
        without_line = dict(base, postImages=[{"src": "image06.png", "boxShadow": "none"}])
        self.assertTrue(all(entry["ok"] for entry in a12_checks("/digest/x/", {"wide-light": with_line})))
        self.assertFalse(any(entry["ok"] for entry in a12_checks("/digest/x/", {"wide-light": without_line})))

    def test_post_image_checks_na_without_images(self):
        configs = {"wide-light": {"ruleColor": "rgb(228, 228, 225)", "postImages": []}}
        for check in (a12_checks, a13_checks):
            entries = check("/digest/x/", configs)
            self.assertEqual(len(entries), 1)
            self.assertTrue(entries[0]["ok"])
            self.assertTrue(entries[0]["na"])
            summary = summarize_checks(entries)
            self.assertEqual(summary["checked"], 0)
            self.assertEqual(summary["na"], 1)
            self.assertEqual(summary["failed"], 0)
            self.assertTrue(summary["pass"])

    def test_zero_target_checks_are_na(self):
        from verify_article_ui import path_checks

        names = ("min360-light", "narrow-light", "min390-light", "min414-light",
                 "wide-light", "mid-light", "wide-dark", "narrow-dark",
                 "phablet-light", "tablet-light", "tablet820-light")

        def config(width):
            return {"tocGap": 32, "tables": [], "sidenotes": [], "footnoteMarkers": 0,
                    "bodyCodeMetrics": [], "bodyShortCodeCount": 0,
                    "typography": {"fractions": [], "urls": []},
                    "footnotesSection": None, "docScrollWidth": width,
                    "viewport": {"w": width}, "a9": {"codes": []}, "quotes": None,
                    "postImages": [], "diagrams": {"figs": []}}

        configs = {name: config(360 if name == "min360-light" else 1440) for name in names}
        report = {"path": "/digest/x/", "configs": configs, "resize": {}, "heightResize": [],
                  "lightbox": {}}
        summary, checks = path_checks(report)
        for key in ("A2", "A3", "A7", "A8", "A10", "A11", "A20", "A29", "A30"):
            self.assertEqual(len(checks[key]), 1, key)
            self.assertTrue(checks[key][0]["na"], key)
            self.assertTrue(checks[key][0]["ok"], key)
            self.assertEqual(summary[key]["checked"], 0, key)
            self.assertEqual(summary[key]["na"], 1, key)
            self.assertTrue(summary[key]["pass"], key)
        self.assertFalse(summarize_checks([])["pass"])

    def test_post_image_gap_and_row_widths(self):
        rule = "rgb(228, 228, 225)"
        shadow = f"{rule} 0px 0px 0px 1px"
        outline = {"width": 2.0, "style": "solid", "color": "rgb(201, 122, 78)", "offset": -2.0}

        def image(src, **extra):
            record = {"src": src, "w": 100.0, "h": 100.0, "boxShadow": shadow,
                      "borderWidths": [0.0, 0.0, 0.0, 0.0],
                      "borderColors": ["rgb(0, 0, 0)"] * 4,
                      "outline": {"width": 0.0, "style": "none",
                                  "color": "rgb(0, 0, 0)", "offset": 0.0},
                      "rowKey": None}
            record.update(extra)
            return record

        fixed = [
            image("v2-rays-from-gaze.png", rowKey=0, outline=outline),
            image("v1-diagonal-reach.png", rowKey=0),
        ]
        fixed_configs = {"wide-light": {"ruleColor": rule, "postImages": fixed}}
        self.assertTrue(all(entry["ok"] for entry in a13_checks("/gallery/x/", fixed_configs)))

        broken = [
            image("v2-rays-from-gaze.png", rowKey=0, outline=outline),
            image("v1-diagonal-reach.png", rowKey=0,
                  borderWidths=[2.0, 2.0, 2.0, 2.0],
                  borderColors=["rgba(0, 0, 0, 0)"] * 4),
        ]
        broken_configs = {"wide-light": {"ruleColor": rule, "postImages": broken}}
        self.assertTrue(any(not entry["ok"] for entry in a13_checks("/gallery/x/", broken_configs)))


    def test_lightbox_verdicts(self):
        path = "/posts/x/"
        good = {"wide-light": {"applicable": True, "rows": [lightbox_row()]}}
        entries = a14_checks(path, good)
        self.assertEqual(len(entries), 1)
        self.assertTrue(entries[0]["ok"])
        self.assertFalse(entries[0].get("na", False))

        scroll = lightbox_row()
        scroll["opened"].update({"inView": False, "scrollMode": True,
                                 "inViewX": True, "overlayScrollable": True})
        entries = a14_checks(path, {"wide-light": {"applicable": True, "rows": [scroll]}})
        self.assertEqual(len(entries), 1)
        self.assertTrue(entries[0]["ok"])

        bad = lightbox_row()
        bad["afterEsc"]["activeSrc"] = "other.png"
        self.assertFalse(a14_checks(path, {"wide-light": {"applicable": True, "rows": [bad]}})[0]["ok"])

        error = {"img": {"src": "x.png"}, "error": "Timeout 15000ms exceeded"}
        self.assertFalse(a14_checks(path, {"wide-light": {"applicable": True, "rows": [error]}})[0]["ok"])

        entries = a14_checks(path, {"wide-light": {"applicable": False, "reason": "확대할 그림이 없다"}})
        self.assertEqual(len(entries), 1)
        self.assertTrue(entries[0]["ok"])
        self.assertTrue(entries[0]["na"])

    def test_lightbox_no_slight_overflow(self):
        def row(width, whole=False):
            record = lightbox_row()
            record["opened"].update({"vw": 375, "vh": 812, "wideMode": not whole,
                                     "box": {"w": 352.5, "h": 789.5},
                                     "inView": whole, "inViewX": True,
                                     "overlayScrollableX": True})
            record["opened"]["big"] = dict(record["opened"]["big"], w=float(width), x=0.0,
                                           right=float(width))
            return record

        def verdict(record):
            entries = a14_checks("/posts/x/", {"narrow-light": {"applicable": True, "rows": [record]}})
            return entries[0]["ok"], entries[0]["detail"]

        # 375 화면에서 512px로 열면 바탕 안쪽 폭(352.5px)보다 조금 넓은 채 오른쪽이 잘린다.
        ok, detail = verdict(row(512))
        self.assertFalse(ok)
        self.assertIn("noSlightOverflow", detail)
        # 바탕 안쪽 폭의 1.5배 넘게 열고 가로로 밀 수 있으면 통과한다.
        ok, detail = verdict(row(1058))
        self.assertTrue(ok, detail)
        # 바탕 안쪽 폭 안에 통째로 들어오는 폭은 그대로 통과한다.
        ok, detail = verdict(row(352, whole=True))
        self.assertTrue(ok, detail)

    def test_a14_width_rule_uses_overlay_box(self):
        record = lightbox_row("wide-box.png")
        record["img"]["width"] = 720.0
        record["opened"]["big"] = dict(record["opened"]["big"], natural=[1600, 800],
                                       w=1317.6, h=658.8)
        entries = a14_checks("/digest/x/", {"wide-light": {"applicable": True, "rows": [record]}})
        self.assertTrue(entries[0]["ok"], entries[0]["detail"])

        # 예전 96vw 상수(1382.4px)로 연 폭은 바탕 안쪽 폭 규칙과 어긋난다.
        record["opened"]["big"] = dict(record["opened"]["big"], w=1382.4, h=691.2)
        entries = a14_checks("/digest/x/", {"wide-light": {"applicable": True, "rows": [record]}})
        self.assertFalse(entries[0]["ok"])
        self.assertIn("wide.expectedWidth", entries[0]["detail"])

    def test_strict_lightbox_checks(self):
        def strict_row(**overrides):
            overlay = {"clientW": 1404, "clientH": 885, "scrollW": 1404, "scrollH": 885,
                       "leftGap": 55.2, "rightGap": 55.2, "right": 1440}
            before = {"open": False, "scrollY": 1200.0, "bodyFirstX": 16.0}
            closed = {"open": False, "scrollY": 1200.0, "bodyFirstX": 16.0}
            opened = {"open": True, "vw": 1440, "vh": 900, "wideMode": False,
                      "scrollMode": False, "screenLeftGap": 55.2, "screenRightGap": 55.2,
                      "overlay": dict(overlay)}
            opened.update(overrides)
            return {"img": {"src": "x.png"}, "opened": opened, "before": before,
                    "afterEsc": dict(closed), "afterOutsideClick": dict(closed)}

        def verdict(row):
            entries = strict_lightbox_checks("/digest/x/", {"wide-light": {"applicable": True, "rows": [row]}})
            return (all(entry["ok"] for entry in entries),
                    " | ".join(entry["detail"] for entry in entries))

        ok, detail = verdict(strict_row())
        self.assertTrue(ok, detail)

        overflow = strict_row()
        overflow["opened"]["overlay"]["scrollW"] = 1448
        ok, detail = verdict(overflow)
        self.assertFalse(ok)
        self.assertIn("scrollW=1448 clientW=1404", detail)

        off_center = strict_row()
        off_center["opened"]["overlay"]["rightGap"] = 60.2
        ok, detail = verdict(off_center)
        self.assertFalse(ok)
        self.assertIn("gapDiff=5.0", detail)

        wide_tall = strict_row(wideMode=True)
        wide_tall["opened"]["overlay"].update({"scrollW": 2900, "scrollH": 900})
        ok, detail = verdict(wide_tall)
        self.assertFalse(ok)
        self.assertIn("wide", detail)

        wide_ok = strict_row(wideMode=True)
        wide_ok["opened"]["overlay"].update({"scrollW": 2900, "scrollH": 885})
        ok, detail = verdict(wide_ok)
        self.assertTrue(ok, detail)

        resized = strict_row()
        resized["afterResize"] = dict(strict_row()["opened"], vw=1024, overlay=dict(
            strict_row()["opened"]["overlay"], clientW=988, scrollW=1028))
        ok, detail = verdict(resized)
        self.assertFalse(ok)
        self.assertIn("afterResize", detail)

        error = {"img": {"src": "x.png"}, "error": "Timeout 15000ms exceeded"}
        ok, detail = verdict(error)
        self.assertFalse(ok)

        entries = strict_lightbox_checks("/digest/x/", {"wide-light": {"applicable": False,
                                                                       "reason": "확대할 그림이 없다"}})
        self.assertEqual(len(entries), 1)
        self.assertTrue(entries[0]["na"])

    def test_strict_lightbox_window_closed_and_thumb_checks(self):
        def strict_row(**overrides):
            overlay = {"clientW": 1404, "clientH": 885, "scrollW": 1404, "scrollH": 885,
                       "leftGap": 55.2, "rightGap": 55.2, "right": 1440}
            before = {"open": False, "scrollY": 1200.0, "bodyFirstX": 16.0}
            closed = {"open": False, "scrollY": 1200.0, "bodyFirstX": 16.0}
            opened = {"open": True, "vw": 1440, "vh": 900, "wideMode": False,
                      "scrollMode": False, "screenLeftGap": 55.2, "screenRightGap": 55.2,
                      "overlay": dict(overlay)}
            opened.update(overrides)
            return {"img": {"src": "x.png"}, "opened": opened, "before": before,
                    "afterEsc": dict(closed), "afterOutsideClick": dict(closed)}

        def verdict(row, page_thumb=None, thumb_eligible=False):
            data = {"applicable": True, "rows": [row]}
            if page_thumb is not None:
                data["pageThumb"] = page_thumb
            if thumb_eligible:
                data["thumbEligible"] = True
            entries = strict_lightbox_checks("/digest/x/", {"wide-light": data})
            return (all(entry["ok"] for entry in entries),
                    " | ".join(entry["detail"] for entry in entries))

        ok, detail = verdict(strict_row())
        self.assertTrue(ok, detail)

        window = strict_row()
        window["opened"]["screenRightGap"] = 67.2
        ok, detail = verdict(window)
        self.assertFalse(ok)
        self.assertIn("winDiff=12.0", detail)

        strip = strict_row()
        strip["opened"]["overlay"]["right"] = 1428
        ok, detail = verdict(strip)
        self.assertFalse(ok)
        self.assertIn("rightDiff=12", detail)

        moved = strict_row()
        moved["afterEsc"]["scrollY"] = 1210.0
        ok, detail = verdict(moved)
        self.assertFalse(ok)
        self.assertIn("[afterEsc]", detail)
        self.assertIn("diff=10.0", detail)

        shifted = strict_row()
        shifted["afterOutsideClick"]["bodyFirstX"] = 17.5
        ok, detail = verdict(shifted)
        self.assertFalse(ok)
        self.assertIn("[afterOutsideClick]", detail)
        self.assertIn("bodyFirstX=17.5", detail)

        page_thumb = {"normal": 6, "hover": 8, "active": 8}
        wide = strict_row(wideMode=True)
        wide["wideThumb"] = dict(page_thumb)
        ok, detail = verdict(wide, page_thumb=page_thumb, thumb_eligible=True)
        self.assertTrue(ok, detail)

        thin = strict_row(wideMode=True)
        thin["wideThumb"] = {"normal": 6, "hover": 6, "active": 8}
        ok, detail = verdict(thin, page_thumb=page_thumb, thumb_eligible=True)
        self.assertFalse(ok)
        self.assertIn("wideThumb", detail)

        missing = strict_row(wideMode=True)
        ok, detail = verdict(missing, page_thumb=page_thumb, thumb_eligible=True)
        self.assertFalse(ok)
        self.assertIn("썸 두께 측정값 없음", detail)

    def test_straight_quote_detector(self):
        self.page.set_content(
            '<div class="post-content"><p>“봐 줘"라고 <code>"코드"는</code> “맞다”고</p></div>')
        self.assertEqual(self.page.evaluate(A15_JS)["hitCount"], 1)
        self.page.set_content('<div class="post-content"><p>“봐 줘”라고</p></div>')
        self.assertEqual(self.page.evaluate(A15_JS)["hitCount"], 0)

    def test_straight_quote_checks(self):
        path = "/posts/x/"
        passing = {"wide-light": {"quotes": {"blocks": 2, "hitCount": 0, "hits": []}}}
        self.assertTrue(a15_checks(path, passing)[0]["ok"])
        failing = {"wide-light": {"quotes": {"blocks": 2, "hitCount": 1, "hits": ['“a"b']}}}
        self.assertFalse(a15_checks(path, failing)[0]["ok"])
        self.assertTrue(a15_checks(path, {"wide-light": {}})[0]["na"])

    def test_a15_counts_opening_quote_after_closing_paren(self):
        # 닫는 소괄호 뒤 여는 따옴표 + 한글 조사는 뒤집힌 닫는 따옴표다.
        self.page.set_content(
            '<div class="post-content"><p>‘J-커브(J-Curve)‘를 “가(나)“를 만났다</p></div>')
        self.assertEqual(self.page.evaluate(A15_JS)["hitCount"], 2)
        # 올바른 닫는 따옴표는 세지 않는다.
        self.page.set_content(
            '<div class="post-content"><p>‘J-커브(J-Curve)’를 “가(나)”를 만났다</p></div>')
        self.assertEqual(self.page.evaluate(A15_JS)["hitCount"], 0)

    def test_a15_counts_flipped_quote_after_inline_tag(self):
        # **강조**"의가 렌더된 “강조“의는 앞의 여는 따옴표가 아직 닫히지 않았다.
        self.page.set_content('<div class="post-content"><p>“강조“의 말</p></div>')
        self.assertEqual(self.page.evaluate(A15_JS)["hitCount"], 1)
        self.page.set_content('<div class="post-content"><p>‘강조‘의 말</p></div>')
        self.assertEqual(self.page.evaluate(A15_JS)["hitCount"], 1)
        # 닫는 인라인 태그 뒤에 뒤집힌 닫는 따옴표도 센다(태그는 글 추출에서 빠진다).
        self.page.set_content(
            '<div class="post-content"><p>“<strong>언제 효력이 발생하는가</strong>“의</p></div>')
        self.assertEqual(self.page.evaluate(A15_JS)["hitCount"], 1)
        # 앞선 여는 따옴표가 없으면 정당한 여는 따옴표다.
        self.page.set_content(
            '<div class="post-content"><p><strong>말했다</strong>“안녕”이라고</p></div>')
        self.assertEqual(self.page.evaluate(A15_JS)["hitCount"], 0)

    def test_a15_counts_flipped_quote_after_any_character_but_not_doubled_openers(self):
        # 짝 없는 여는 따옴표 뒤 여는 부호+한글은 앞 글자가 무엇이든 센다.
        self.page.set_content('<div class="post-content"><p>“지난주 매출이 얼마였지?“라고</p></div>')
        self.assertEqual(self.page.evaluate(A15_JS)["hitCount"], 1)
        # 곧은 따옴표를 겹쳐 쓴 자리는 둘째 부호가 여는 자리이므로 세지 않는다.
        self.page.set_content('<div class="post-content"><p>““나라면 이렇게””</p></div>')
        self.assertEqual(self.page.evaluate(A15_JS)["hitCount"], 0)

    def test_a11_overflowing_display_math_needs_hint(self):
        self.page.set_viewport_size({"width": 800, "height": 600})
        self.page.set_content("""<style>
          .post-content { width: 300px }
          .katex-display { width: 200px; overflow: hidden }
          .katex-display .katex { display: inline-block; width: 400px }
        </style><div class="post-content"><div class="katex-display"><span class="katex">x</span></div></div>""")
        measured = self.page.evaluate(A11_JS)
        self.assertGreater(measured["displays"][0]["over"], 1)
        config = {"min360-light": {"a11": {"bounds": [{"over": 0}],
                                           "displays": measured["displays"], "tables": []}}}
        entries = [e for e in a11_checks("/posts/x/", config) if "displayMath" in e["detail"]]
        self.assertFalse(entries[0]["ok"], "힌트 없는 넘침 블록 수식은 실패해야 한다")
        # 가로 스크롤과 넘침 그림자 힌트를 갖추면 통과한다.
        self.page.evaluate("""() => {
          const d = document.querySelector('.katex-display');
          d.style.overflowX = 'auto';
          d.style.backgroundImage = 'linear-gradient(to right, #fff, transparent)';
        }""")
        measured = self.page.evaluate(A11_JS)
        config["min360-light"]["a11"]["displays"] = measured["displays"]
        entries = [e for e in a11_checks("/posts/x/", config) if "displayMath" in e["detail"]]
        self.assertTrue(entries[0]["ok"])

    def test_settle_proceeds_when_a_request_never_finishes(self):
        import io
        import time
        from contextlib import redirect_stdout

        from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
        from verify_article_ui import open_context, settle

        context = open_context(self.browser, 375, 400, 1, "light")
        page = context.new_page()
        held = []
        hanging_url = "http://settle.test/hang"
        try:
            page.route("http://settle.test/", lambda route: route.fulfill(
                content_type="text/html", body="<p>ok</p><script>fetch('/hang')</script>"))
            page.route(hanging_url, lambda route: held.append(route))
            page.goto("http://settle.test/", wait_until="load")
            with self.assertRaises(PlaywrightTimeoutError):
                page.wait_for_load_state("networkidle", timeout=2000)
            self.assertEqual(len(held), 1)

            output = io.StringIO()
            started = time.monotonic()
            with redirect_stdout(output):
                settle(page, network_timeout_ms=500)
            self.assertLess(time.monotonic() - started, 10)
            self.assertIn(hanging_url, output.getvalue())
        finally:
            for route in held:
                route.abort()
            context.close()

    def test_settle_waits_only_for_visible_images_and_is_bounded(self):
        import time

        from verify_article_ui import settle

        self.page.set_viewport_size({"width": 375, "height": 400})
        self.page.set_content("""
          <div style="height: 1600px"></div>
          <p><img id="below" loading="lazy" alt=""
                  src="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='40' height='40'%3E%3Crect width='40' height='40'/%3E%3C/svg%3E"
                  style="width: 40px; height: 40px"></p>
          <div style="display: none"><img id="hidden" alt="hidden" src="data:image/gif;base64,R0lGODlhAQABAAAAACw="></div>
        """)
        # display:none 안의 이미지는 화면에 그려지지 않으므로 끝없이 기다리면 안 된다.
        self.page.evaluate("""() => {
          const img = document.getElementById('hidden');
          Object.defineProperty(img, 'complete', { get: () => false });
        }""")
        started = time.monotonic()
        settle(self.page, image_timeout_ms=3000)
        self.assertLess(time.monotonic() - started, 20)
        self.assertTrue(self.page.evaluate("document.getElementById('below').complete"))

        # 화면에 그려지는 이미지가 끝내 로드되지 않아도 한도 안에 돌아온다.
        page = self.browser.new_page(viewport={"width": 375, "height": 400})
        try:
            page.set_content('<p style="margin: 0"><img id="pending" alt="" '
                             'style="width: 40px; height: 40px"></p>')
            page.evaluate("""() => {
              const img = document.getElementById('pending');
              Object.defineProperty(img, 'complete', { get: () => false });
            }""")
            started = time.monotonic()
            settle(page, image_timeout_ms=300)
            self.assertLess(time.monotonic() - started, 10)
        finally:
            page.close()

    def test_diagram_audit_and_header_row_checks(self):
        self.page.set_viewport_size({"width": 800, "height": 600})
        self.page.set_content("""<style>
          .post-content { width: 720px; }
          figure.blog-diagram { margin: 0; }
          svg { display: block; width: 100%; height: auto; font-family: monospace; }
        </style><div class="post-content">
          <figure class="blog-diagram">
            <svg class="diagram-svg-desktop" viewBox="0 0 720 120">
              <rect width="720" height="120" fill="#eee"/>
              <text x="24" y="30" font-size="13">단위: 백만 토큰</text>
              <rect x="560" y="20" width="10" height="10" fill="#333"/>
              <text id="leg1" x="576" y="30" font-size="13">옛</text>
              <rect id="sw2" x="668" y="20" width="10" height="10" fill="#c30"/>
              <text id="leg2" x="696" y="30" text-anchor="end" font-size="13">새</text>
              <line x1="24" y1="42" x2="696" y2="42" stroke="#999"/>
              <rect x="24" y="56" width="200" height="44" fill="#fff" stroke="#333"/>
              <text x="36" y="82" font-size="13">상자 안 텍스트</text>
            </svg>
          </figure>
        </div>""")
        self.page.evaluate("""() => {
          const b2 = document.getElementById('leg2').getBBox();
          document.getElementById('sw2').setAttribute('x', String(+(b2.x - 16).toFixed(1)));
        }""")
        measured = self.page.evaluate(A16_JS)
        self.assertEqual(len(measured["figs"]), 1)
        fig = measured["figs"][0]
        self.assertEqual(fig["outside"], [])
        self.assertEqual(fig["ov"], [])
        self.assertEqual(fig["cross"], [])
        self.assertAlmostEqual(fig["headerRow"]["rightDiff"], 0.0, delta=1.5)

        good_cfg = {"wide-light": {"diagrams": measured}}
        self.assertTrue(all(e["ok"] for e in a16_checks("/digest/x/", good_cfg)))

        # Unaligned header right edge should fail A16
        bad_fig = dict(fig, headerRow=dict(fig["headerRow"], rightDiff=25.8))
        bad_cfg = {"wide-light": {"diagrams": {"figs": [bad_fig]}}}
        self.assertFalse(all(e["ok"] for e in a16_checks("/digest/x/", bad_cfg)))

        # Uneven legend item gaps across multiple charts should fail A16
        fig_a = dict(fig, fig=1, headerRow=dict(fig["headerRow"], swatchGaps=[6.0], itemGaps=[16.0]))
        fig_b = dict(fig, fig=2, headerRow=dict(fig["headerRow"], swatchGaps=[6.0], itemGaps=[32.0]))
        uneven_cfg = {"wide-light": {"diagrams": {"figs": [fig_a, fig_b]}}}
        self.assertFalse(all(e["ok"] for e in a16_checks("/digest/x/", uneven_cfg)))

        # Mobile SVG must not be scaled beyond 1.15x; 1.143x is the largest expected fitting scale
        mobile_too_big = dict(fig, cls="diagram-svg-mobile", scale=1.6)
        mobile_bad_cfg = {"wide-light": {"diagrams": {"figs": [mobile_too_big]}}}
        self.assertFalse(all(e["ok"] for e in a16_checks("/digest/x/", mobile_bad_cfg)))
        mobile_ok = dict(fig, cls="diagram-svg-mobile", scale=1.143)
        mobile_ok_cfg = {"wide-light": {"diagrams": {"figs": [mobile_ok]}}}
        self.assertTrue(all(e["ok"] for e in a16_checks("/digest/x/", mobile_ok_cfg)))

        # Pages without diagrams should return NA
        na_entries = a16_checks("/digest/none/", {"wide-light": {"diagrams": {"figs": []}}})
        self.assertTrue(na_entries[0]["na"])

    def test_six_col_table_must_fit_at_820_and_above(self):
        from verify_article_ui import path_checks

        names = ("min360-light", "narrow-light", "min390-light", "min414-light",
                 "wide-light", "mid-light", "wide-dark", "narrow-dark",
                 "phablet-light", "tablet-light", "tablet820-light")

        def make_configs(wide_max_content, wide_overflowing, wide_lines=2):
            out = {}
            for name in names:
                is_wide = name in ("tablet820-light", "mid-light", "wide-light")
                wrap = 712 if name == "tablet820-light" else (720 if is_wide else 323)
                max_content = wide_max_content if is_wide else 694
                overflowing = wide_overflowing if is_wide else True
                out[name] = {
                    "tocGap": 32,
                    "typography": {"fractions": [], "urls": []},
                    "tables": [{
                        "i": 1, "cols": 6, "overflowing": overflowing,
                        "maxContentWidth": max_content, "wrapClient": wrap, "wrapScroll": wrap,
                        "linesBefore": wide_lines if is_wide else 2, "linesBeforeText": "MoE 35B-A3B",
                        "tableRect": {"w": max(wrap, max_content) if overflowing else wrap, "h": 300},
                    }],
                    "sidenotes": [], "footnoteMarkers": 0, "footnotesSection": None,
                    "docScrollWidth": 1440, "viewport": {"w": 1440},
                    "a9": {"codes": []}, "quotes": None, "postImages": [], "diagrams": {"figs": []},
                }
            return out

        def run(wide_max_content, wide_overflowing, wide_lines=2):
            return path_checks({
                "path": "/digest/x/", "configs": make_configs(wide_max_content, wide_overflowing, wide_lines),
                "resize": {}, "heightResize": [], "lightbox": {},
            })

        bad_summary, bad_checks = run(896, True)
        self.assertFalse(bad_summary["A7"]["pass"])

        good_summary, _ = run(712, False)
        self.assertTrue(good_summary["A7"]["pass"])
        self.assertEqual(good_summary["A29"]["checked"], 1)

        configs = make_configs(712, False)
        configs["wide-light"]["tables"][0]["wrapScroll"] += 20
        comparison, _ = path_checks({"path": "/digest/x/", "configs": configs, "resize": {},
                                     "heightResize": [], "lightbox": {}})
        self.assertFalse(comparison["A29"]["pass"])

        # 눌린 6칸 표: 칸이 2줄 이하로만 꺾이면 통과, 3줄 이상 꺾이면 실패한다.
        squeezed_ok, squeezed_ok_checks = run(896, False, wide_lines=2)
        self.assertTrue(squeezed_ok["A7"]["pass"])
        squeezed_bad, squeezed_bad_checks = run(896, False, wide_lines=3)
        self.assertFalse(squeezed_bad["A7"]["pass"])
        failure = next(e["detail"] for e in squeezed_bad_checks["A7"] if "wide-light" in e["detail"])
        self.assertIn("maxLines=3줄", failure)
        self.assertIn("MoE 35B-A3B", failure)
        passing = next(e["detail"] for e in squeezed_ok_checks["A7"] if "wide-light" in e["detail"])
        self.assertIn("maxLines=2줄", passing)


class NewArticleChecksTest(unittest.TestCase):
    def test_list_peek_paragraph_summary(self):
        from verify_article_ui_checks import list_peek_row
        row = list_peek_row('x', 375, {'expanded': 'true', 'items': [], 'textLength': 40})
        self.assertTrue(row['ok'])
        self.assertEqual(row['summaryKind'], 'paragraph')
        self.assertEqual(row['summaryTextLength'], 40)

    def test_list_peek_empty_summary(self):
        from verify_article_ui_checks import list_peek_row
        row = list_peek_row('x', 375, {'expanded': 'true', 'items': [], 'textLength': 0})
        self.assertFalse(row['ok'])
        self.assertEqual(row['summaryKind'], 'empty')

    def test_list_peek_list_summary(self):
        from verify_article_ui_checks import list_peek_row
        item = {'li': 1, 'display': 'block', 'kids': [
            {'tag': 'code', 'text': 'test', 'w': 30, 'h': 20, 'relLeft': 0, 'tall': False},
        ]}
        info = {'expanded': 'true', 'items': [item], 'textLength': 0}
        row = list_peek_row('x', 1440, info)
        self.assertTrue(row['ok'])
        self.assertEqual(row['summaryKind'], 'list')
        self.assertFalse(list_peek_row('x', 1440, dict(info, items=[dict(item, display='inline')]))['ok'])
        self.assertFalse(list_peek_row('x', 1440, dict(info, expanded='false'))['ok'])

    def test_a22_na_without_eligible_table(self):
        from verify_article_ui_checks import a22_checks
        entries = a22_checks('/x/', [])
        self.assertEqual(len(entries), 1)
        self.assertTrue(entries[0]['ok'])
        self.assertTrue(entries[0]['na'])
        summary = summarize_checks(entries)
        self.assertEqual((summary['pass'], summary['checked'], summary['na']), (True, 0, 1))

    def test_a21_diagram_text_ratio(self):
        from verify_article_ui_checks import a21_checks
        good = {str(w): [100.0, 120.0] for w in (360, 375, 390, 414)}
        present = {str(w): 1 for w in (360, 375, 390, 414)}
        self.assertTrue(all(e['ok'] for e in a21_checks('/x/', good, present)))
        good['390'][0] = 101
        self.assertFalse(all(e['ok'] for e in a21_checks('/x/', good, present)))

    def test_a21_na_without_mobile_diagram(self):
        from verify_article_ui_checks import a21_checks
        widths = (360, 375, 390, 414)
        entries = a21_checks('/x/', {str(w): [] for w in widths}, {str(w): 0 for w in widths})
        self.assertEqual(len(entries), 1)
        self.assertTrue(entries[0]['ok'])
        self.assertTrue(entries[0]['na'])
        summary = summarize_checks(entries)
        self.assertEqual((summary['checked'], summary['na'], summary['pass']), (0, 1, True))

    def test_a21_mobile_diagram_without_text_fails(self):
        from verify_article_ui_checks import a21_checks
        widths = (360, 375, 390, 414)
        entries = a21_checks('/x/', {str(w): [] for w in widths}, {str(w): 1 for w in widths})
        self.assertEqual(len(entries), 1)
        self.assertFalse(entries[0]['ok'])
        self.assertFalse(entries[0].get('na', False))

    def test_require_treats_na_only_check_as_applicable(self):
        from verify_article_ui import required_failures

        def row(checked, na, failed):
            return {'checked': checked, 'na': na, 'failed': failed}

        summary = {'A20': row(0, 1, 0), 'A21': row(0, 1, 0),
                   'A16': row(0, 0, 0), 'A18': row(5, 0, 2)}
        self.assertEqual(required_failures(summary, ['A20', 'A21']), [])
        self.assertEqual(required_failures(summary, ['A16']), ['A16'])
        self.assertEqual(required_failures(summary, ['A18']), ['A18'])

    def test_a22_table_header(self):
        from verify_article_ui_checks import a22_checks
        row = {'kind': 'overflow', 'width': 375, 'topDiff': 0.5, 'edges': [0.5, -0.5],
               'afterScrollEdges': [0.5], 'afterScrollTop': 0, 'afterResizeEdges': [0.5],
               'afterResizeTop': 0, 'hiddenAfter': True,
               'inert': True, 'tabSafe': True}
        self.assertTrue(a22_checks('/x/', [row])[0]['ok'])
        row['afterScrollEdges'] = [2]
        self.assertFalse(a22_checks('/x/', [row])[0]['ok'])

    def test_a23_wrapped_table(self):
        from verify_article_ui_checks import a23_checks
        row = {'table':1,'cols':3,'expanded':True,'overflowing':True,'natural':False,'squeezed':False,
               'scroll':900,'client':720,'maxColumn':500,'visible':600,'linesBefore':8,'lines':4}
        self.assertTrue(a23_checks('/x/', [row])[0]['ok'])
        self.assertFalse(a23_checks('/x/', [dict(row, maxColumn=602)])[0]['ok'])

    def test_a24_image_reservation(self):
        from verify_article_ui_checks import a24_checks
        row = {'width': 600, 'height': 300, 'attrWidth': 1200, 'attrHeight': 600, 'anchorShift': 1, 'loaded': True, 'complete': False}
        self.assertTrue(a24_checks('/x/', [row])[0]['ok'])
        row['anchorShift'] = 3
        self.assertFalse(a24_checks('/x/', [row])[0]['ok'])
        row['anchorShift'] = 0
        row['height'] = 10
        self.assertFalse(a24_checks('/x/', [row])[0]['ok'])

    def test_a26_longest_column_next_to_sticky_first(self):
        not_sticky = {'i': 2, 'cols': 5, 'overflowing': True, 'sticky': False,
                      'visibleWidth': 325, 'colNeedWidths': [245, 198, 63, 52, 65],
                      'colHeaders': ['자아 형태', '주요 과제 및 내용', '레코드', '분석', '좌표']}
        entries = a26_checks('/x/', {'narrow-light': {'tables': [not_sticky]}})
        self.assertEqual(len(entries), 1)
        self.assertFalse(entries[0]['ok'])
        self.assertFalse(entries[0].get('na', False))

        too_wide_col = {'i': 3, 'cols': 3, 'overflowing': True, 'sticky': True,
                        'visibleWidth': 161, 'colNeedWidths': [164, 233, 73],
                        'colHeaders': ['분류기에 제공한 뇌 영역 범위', '비교 기준 및 통계 검정', '균형 정확도']}
        entries = a26_checks('/x/', {'narrow-light': {'tables': [too_wide_col]}})
        self.assertEqual(len(entries), 1)
        self.assertFalse(entries[0]['ok'])
        self.assertFalse(entries[0].get('na', False))

        fitting_cols = {'i': 2, 'cols': 6, 'overflowing': True, 'sticky': True,
                        'visibleWidth': 287, 'colNeedWidths': [38, 224, 236, 63, 52, 65],
                        'colHeaders': ['기호', '자아 형태', '주요 과제 및 내용', '레코드', '분석', '좌표']}
        entries = a26_checks('/x/', {'narrow-light': {'tables': [fitting_cols]}})
        self.assertEqual(len(entries), 1)
        self.assertTrue(entries[0]['ok'])

        no_target = {'i': 1, 'cols': 3, 'overflowing': False, 'sticky': False,
                     'visibleWidth': 325, 'colNeedWidths': [55, 120, 140], 'colHeaders': []}
        entries = a26_checks('/x/', {'narrow-light': {'tables': [no_target]}})
        self.assertEqual(len(entries), 1)
        self.assertTrue(entries[0]['ok'])
        self.assertTrue(entries[0]['na'])

        clipped_360 = {'i': 5, 'cols': 3, 'overflowing': True, 'sticky': True,
                       'visibleWidth': 194, 'colNeedWidths': [110, 138, 202],
                       'colHeaders': ['조직 및 직무', '개방 이전', '도입 이후'],
                       'lastColEndGap': -8.9}
        entries = a26_checks('/x/', {'min360-light': {'tables': [clipped_360]}})
        self.assertEqual(len(entries), 1)
        self.assertFalse(entries[0]['ok'])

        passing_360 = dict(clipped_360, lastColEndGap=6.1)
        entries = a26_checks('/x/', {'min360-light': {'tables': [passing_360]}})
        self.assertEqual(len(entries), 1)
        self.assertTrue(entries[0]['ok'])

        not_sticky_360 = dict(passing_360, sticky=False)
        entries = a26_checks('/x/', {'min360-light': {'tables': [not_sticky_360]}})
        self.assertEqual(len(entries), 1)
        self.assertFalse(entries[0]['ok'])

        mid_break_375 = dict(fitting_cols, firstColMidWordBreaks=['Flash-⏎Lite'])
        entries = a26_checks('/x/', {'narrow-light': {'tables': [mid_break_375]}})
        self.assertTrue(any(not e['ok'] and '첫 열 줄바꿈 위반' in e['detail'] for e in entries))

        orphan_ver_360 = dict(passing_360, firstColOrphanVersions=['Claude Opus 5.5 -> Claude Opus / 5.5'])
        entries = a26_checks('/x/', {'min360-light': {'tables': [orphan_ver_360]}})
        self.assertTrue(any(not e['ok'] and '첫 열 줄바꿈 위반' in e['detail'] for e in entries))

        spill_360 = dict(passing_360, firstColSpills=['Gemini 3.5 Flash-Lite(+20.0px)'])
        entries = a26_checks('/x/', {'min360-light': {'tables': [spill_360]}})
        self.assertTrue(any(not e['ok'] and '고정 첫 열 글이 칸 안쪽 여백을 넘어 넘침' in e['detail'] for e in entries))

        wrap_no_sticky_360 = dict(passing_360, sticky=False, wrapFirst=True)
        entries = a26_checks('/x/', {'min360-light': {'tables': [wrap_no_sticky_360]}})
        self.assertTrue(any(not e['ok'] and 'is-wrap-first가 붙었으나' in e['detail'] for e in entries))

        ordinal_360 = dict(passing_360, tableOrphanOrdinals=['3. 포어풋 로커 -> 3. / 포어풋 / 로커'])
        entries = a26_checks('/x/', {'min360-light': {'tables': [ordinal_360]}})
        self.assertTrue(any(not e['ok'] and '번호만 남은 줄바꿈 위반' in e['detail'] for e in entries))

        paren_1440 = dict(passing_360, firstColParenSplits=['광근군 (허벅지 앞) -> 광근군 (허벅지 / 앞)'])
        entries = a26_checks('/x/', {'wide-light': {'tables': [paren_1440]}})
        self.assertTrue(any(not e['ok'] and '첫 열 괄호 표지 줄바꿈 위반' in e['detail'] for e in entries))

        range_1440 = dict(passing_360, tableRangeBreaks=['4에서 10 -> 4에서 / 10'])
        entries = a26_checks('/x/', {'wide-light': {'tables': [range_1440]}})
        self.assertTrue(any(not e['ok'] and '범위 줄바꿈 위반' in e['detail'] for e in entries))

class RevisedChecksTest(unittest.TestCase):
    def test_run_table_checks_without_tables_are_na(self):
        from verify_article_ui_checks import run_table_checks
        reports = {'/x/': {'configs': {'wide-light': {'sticky': [], 'seams': []}}, 'heightResize': []}}
        checks = run_table_checks(reports)
        details = {
            'A17': 'A17: 전체 실행에서 is-sticky-first가 붙은 표 0건 (A17 해당 없음)',
            'A18': 'A18: 전체 실행에서 검사한 고정 표 0건 (A18 해당 없음)',
            'A19': 'A19: 전체 실행에서 검사한 넘치는 표 0건 (A19 해당 없음)',
        }
        for key, detail in details.items():
            with self.subTest(check=key):
                self.assertEqual(checks[key], [{'ok': True, 'na': True, 'detail': detail}])
                summary = summarize_checks(checks[key])
                self.assertEqual((summary['checked'], summary['na'], summary['failed']), (0, 1, 0))
                self.assertTrue(summary['pass'])

    def test_run_table_checks_with_tables_adds_nothing(self):
        from verify_article_ui_checks import run_table_checks
        reports = {'/x/': {'configs': {'wide-light': {'sticky': [{'sticky': True}], 'seams': [{}]}},
                           'heightResize': [{}]}}
        self.assertEqual(run_table_checks(reports), {'A17': [], 'A18': [], 'A19': []})

    def test_run_table_checks_without_reports_fails(self):
        from verify_article_ui_checks import run_table_checks
        checks = run_table_checks({})
        for key in ('A17', 'A18', 'A19'):
            with self.subTest(check=key):
                self.assertEqual(len(checks[key]), 1)
                self.assertFalse(checks[key][0]['ok'])
                self.assertFalse(checks[key][0]['na'])

    def test_a5_independent_expected_overflow(self):
        from verify_article_ui_checks import a5_overflow_checks
        passing = {'index': 1, 'cols': 5, 'isOverflowing': True, 'natural': False,
                   'squeezed': False, 'longCell': True, 'maxContentWidth': 1200, 'wrapClient': 720,
                   'minimumMaxColumn': 700, 'minimumVisible': 720}
        self.assertTrue(a5_overflow_checks('/x/', passing)[0]['ok'])
        failing = dict(passing, isOverflowing=False)
        self.assertFalse(a5_overflow_checks('/x/', failing)[0]['ok'])
        failing = dict(passing, longCell=False)
        self.assertFalse(a5_overflow_checks('/x/', failing)[0]['ok'])

    def test_a17_vertical_sticky_does_not_hide_body_horizontal_failure(self):
        from verify_article_ui_checks import a17_checks
        row = {'index': 1, 'cols': 3, 'overflowing': False, 'sticky': False,
               'wrapClient': 720, 'firstCellWidth': 100, 'fontSize': 18,
               'firstCellPosition': 'sticky', 'bodyCellPosition': 'static'}
        self.assertTrue(a17_checks('/x/', {'wide-light': {'sticky': [row]}})[0]['ok'])
        row['bodyCellPosition'] = 'sticky'
        self.assertFalse(a17_checks('/x/', {'wide-light': {'sticky': [row]}})[0]['ok'])

    def test_a17_min390_overflowing_3col_table_requires_sticky_first(self):
        from verify_article_ui_checks import a17_checks
        too_wide_first = {'index': 5, 'cols': 6, 'overflowing': True, 'sticky': False,
                          'wrapClient': 338, 'firstCellWidth': 255, 'fontSize': 16,
                          'firstCellPosition': 'sticky', 'bodyCellPosition': 'static'}
        self.assertFalse(a17_checks('/x/', {'min390-light': {'sticky': [too_wide_first]}})[0]['ok'])
        self.assertTrue(a17_checks('/x/', {'min360-light': {'sticky': [too_wide_first]}})[0]['ok'])

    def test_a17_min390_does_not_require_sticky_when_other_columns_do_not_fit(self):
        from verify_article_ui_checks import a17_checks
        row = {'index': 1, 'cols': 5, 'overflowing': True, 'sticky': False,
               'wrapClient': 338, 'firstCellWidth': 255, 'fontSize': 16,
               'bodyCellPosition': 'static', 'colsFit': False}
        self.assertTrue(a17_checks('/x/', {'min390-light': {'sticky': [row]}})[0]['ok'])
        row['colsFit'] = True
        self.assertFalse(a17_checks('/x/', {'min390-light': {'sticky': [row]}})[0]['ok'])

    def test_a9_narrow_lone_non_hangul_char_line_fails(self):
        from verify_article_ui_checks import a9_checks
        lone_cells = [
            {'table': 5, 'text': 'BlueROV2 sin θ', 'lines': ['BlueROV2sin', 'θ'], 'lone': ['θ']},
            {'table': 5, 'text': 'BlueROV2 cos θ', 'lines': ['BlueROV2cos', 'θ'], 'lone': ['θ']},
        ]
        bad_configs = {
            name: {'a9': {'codes': [], 'loneCharCells': lone_cells}}
            for name in ('min360-light', 'narrow-light', 'min390-light')
        }
        failed = [e for e in a9_checks('/x/', bad_configs) if not e['ok']]
        self.assertEqual(len(failed), 2)
        self.assertIn('BlueROV2 sin θ', failed[0]['detail'])
        self.assertIn('BlueROV2 cos θ', failed[1]['detail'])
        ok_configs = {
            name: {'a9': {'codes': [], 'loneCharCells': []}}
            for name in ('min360-light', 'narrow-light', 'min390-light')
        }
        self.assertTrue(all(e['ok'] for e in a9_checks('/x/', ok_configs)))


class RevisedBrowserChecksTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.playwright = sync_playwright().start()
        cls.browser = cls.playwright.chromium.launch()

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.playwright.stop()

    def setUp(self):
        self.page = self.browser.new_page()

    def tearDown(self):
        self.page.close()

    def measure_right_aligned_column(self, text):
        from verify_article_ui import MEASURE_JS
        self.page.set_content(f'''<style>*{{box-sizing:border-box}} .table-scroll{{width:330px;overflow-x:auto}}
          table{{width:max-content;border-collapse:collapse;font:16px/24px monospace}}
          th,td{{padding:0 16px;white-space:nowrap}}
          th:first-child,td:first-child{{position:sticky;left:0;min-width:180px;background:white}}
          th:nth-child(2),td:nth-child(2){{min-width:200px;text-align:right}}
          th:last-child,td:last-child{{min-width:100px}}</style>
          <div class="post-content"><div class="table-scroll is-overflowing is-sticky-first"><table>
          <thead><tr><th>A</th><th>B</th><th>C</th></tr></thead>
          <tbody><tr><td>one</td><td>{text}</td><td>end</td></tr></tbody></table></div></div>''')
        table = self.page.evaluate(MEASURE_JS)['tables'][0]
        self.assertLess(table['visibleWidth'], table['colWidths'][1])
        return table, a26_checks('/x/', {'narrow-light': {'tables': [table]}})

    def test_a26_ignores_blank_space_left_of_right_aligned_text(self):
        _, entries = self.measure_right_aligned_column('104.2')
        self.assertEqual([e['detail'] for e in entries if not e['ok'] or e.get('na')], [])

    def test_a26_keeps_failing_right_aligned_text_wider_than_visible(self):
        table, entries = self.measure_right_aligned_column('abcdefghij' * 3)
        self.assertGreater(table['colNeedWidths'][1], 250)
        self.assertTrue([e for e in entries if not e['ok']])

    def test_a11_ignores_only_hidden_header_clone(self):
        self.page.set_content('''<style>.post-content{width:300px} table{width:200px;table-layout:fixed} th{padding:8px 16px}
          .katex{display:inline-block;width:30px}</style><div class="post-content">
          <table><thead><tr><th><span class="katex">x</span></th></tr></thead></table>
          <div class="table-header-clone" hidden><table><thead><tr><th>
          <span class="katex">x</span></th></tr></thead></table></div></div>''')
        self.assertEqual(len(self.page.evaluate(A11_JS)['bounds']), 1)
        self.page.locator('.table-header-clone').evaluate('e => e.hidden=false')
        self.page.locator('.table-header-clone .katex').evaluate("e => e.style.width='400px'")
        result = self.page.evaluate(A11_JS)['bounds']
        self.assertEqual(len(result), 2)
        self.assertGreater(result[1]['over'], 1)

    def test_a5_measures_long_cell_without_reading_overflow_class(self):
        from verify_article_ui import STATE_JS
        from verify_article_ui_checks import a5_overflow_checks
        self.page.set_content('''<style>.table-scroll{width:260px} table{width:100%;border-collapse:collapse;
          font:16px/24px sans-serif} td,th{padding:4px 8px;vertical-align:top}</style>
          <div class="post-content"><div class="table-scroll"><table><thead><tr><th>A</th><th>B</th><th>C</th></tr></thead>
          <tbody><tr><td>one</td><td>words words words words words words words words words words words words words words words words</td><td>end</td></tr></tbody></table></div></div>''')
        state = self.page.evaluate(STATE_JS)['tables'][0]
        self.assertTrue(state['longCell'])
        self.assertGreater(state['maxContentWidth'], state['wrapClient'])
        self.assertFalse(a5_overflow_checks('/x/', state)[0]['ok'])
        self.page.locator('.table-scroll').evaluate("e => e.classList.add('is-overflowing')")
        state = self.page.evaluate(STATE_JS)['tables'][0]
        self.assertTrue(a5_overflow_checks('/x/', state)[0]['ok'])

    def test_expanded_four_column_table_keeps_short_first_column_readable(self):
        from pathlib import Path
        css = Path('assets/css/30-post.css').read_text(encoding='utf-8')
        js = Path('assets/js/post.js').read_text(encoding='utf-8')
        self.page.set_viewport_size({'width': 1440, 'height': 900})
        self.page.set_content('''<style>*, *::before, *::after{box-sizing:border-box}:root{--space-1:8px;--space-2:16px;--space-3:24px;
          --line:1px;--line-strong:2px;--bg:white;--rule:#ccc;--rule-strong:#333;--ink-2:#333;
          --topbar-height:64px} .post-content{width:720px;font-size:18px}</style>
          <div class="post-content"><table><thead><tr><th>모델</th><th>메모리</th><th>함수</th><th>갱신</th></tr></thead>
          <tbody><tr><td>SWLA</td><td>길고 긴 메모리 설명이 여러 줄로 자주 줄바꿈되도록 충분히 길게 반복합니다 길고 긴 메모리 설명이 여러 줄로 자주 줄바꿈되도록 반복합니다</td><td>목적 함수에 대한 설명</td><td>갱신 규칙을 설명합니다</td></tr>
          <tr><td>Titans (LMM)</td><td>심층 신경망</td><td>회귀 손실</td><td>가중치 감쇠</td></tr></tbody></table></div>''')
        self.page.locator('tbody tr:first-child td:nth-child(2)').evaluate("e => e.textContent = e.textContent.repeat(6)")
        self.page.add_style_tag(content=css)
        self.page.evaluate(js)
        wrapper = self.page.locator('.table-scroll')
        self.assertIn('is-expanded', wrapper.get_attribute('class'))
        width = wrapper.locator('tbody td').first.evaluate('e => e.getBoundingClientRect().width')
        self.assertLessEqual(width, 100)

    def test_adjacent_footnote_separator(self):
        from pathlib import Path
        css = Path('assets/css/30-post.css').read_text(encoding='utf-8')
        self.page.set_viewport_size({'width': 1440, 'height': 900})
        self.page.set_content('''<div class="post-content"><p>연속 각주<sup id="fnref:1"><a href="#fn:1" class="footnote-ref">14</a></sup><sup class="fn-adj" id="fnref:2"><a href="#fn:2" class="footnote-ref">1</a></sup> 그리고 문장 뒤 각주<sup id="fnref:3"><a href="#fn:3" class="footnote-ref">3</a></sup></p></div>''')
        self.page.add_style_tag(content=css)
        measured = self.page.evaluate('''() => {
          const s1 = document.getElementById('fnref:1');
          const s2 = document.getElementById('fnref:2');
          const s3 = document.getElementById('fnref:3');
          const a1 = s1.querySelector('a').getBoundingClientRect();
          const a2 = s2.querySelector('a').getBoundingClientRect();
          return {
            before: getComputedStyle(s2, '::before').content,
            strayBefore: getComputedStyle(s3, '::before').content,
            linkGap: +(a2.left - a1.right).toFixed(1),
            sameLine: Math.abs(a1.top - a2.top) < 2,
          };
        }''')
        self.assertEqual(measured['before'], '","')
        self.assertIn(measured['strayBefore'], ('none', 'normal', '""', ''))
        self.assertGreater(measured['linkGap'], 1.0)
        self.assertTrue(measured['sameLine'])

    def test_wrap_first_column_wraps_without_spilling_and_reverts_when_not_sticky(self):
        from pathlib import Path
        css = Path('assets/css/30-post.css').read_text(encoding='utf-8')
        js = Path('assets/js/post.js').read_text(encoding='utf-8')
        self.page.set_viewport_size({'width': 360, 'height': 740})
        self.page.set_content('''<style>*, *::before, *::after{box-sizing:border-box}:root{--space-1:8px;--space-2:16px;--space-3:24px;
          --line:1px;--line-strong:2px;--bg:white;--rule:#ccc;--rule-strong:#333;--ink-2:#333;--type-meta:13px;
          --topbar-height:64px} .post-content{width:320px;font-size:18px}</style>
          <div class="post-content">
            <table id="t6"><thead><tr><th>모델</th><th>A</th><th>B</th><th>C</th><th>D</th><th>E</th></tr></thead>
            <tbody><tr><td><strong>Gemini 3.5 Flash-Lite Experimental</strong></td><td>68.7%</td><td>52.6%</td><td>98.8%</td><td>18.6%</td><td>80.1%p</td></tr></tbody></table>
            <table id="t2"><thead><tr><th>항목</th><th>값</th></tr></thead>
            <tbody><tr><td>Gemini-3-Flash-Preview</td><td>100%</td></tr></tbody></table>
          </div>''')
        self.page.add_style_tag(content=css)
        self.page.evaluate(js)
        m = self.page.evaluate('''() => {
          const w6 = document.querySelector('#t6').closest('.table-scroll');
          const c6 = document.querySelector('#t6 tbody td');
          const r = document.createRange(); r.selectNodeContents(c6);
          const rects = [...r.getClientRects()].filter(x => x.width > 0);
          const right = Math.max(...rects.map(x => x.right));
          const limit = c6.getBoundingClientRect().right - parseFloat(getComputedStyle(c6).paddingRight);
          const c2 = document.querySelector('#t2 tbody td');
          return {
            cls6: w6.className,
            ws6: getComputedStyle(c6).whiteSpace,
            spill6: +(right - limit).toFixed(1),
            hasAsciiHyphen2: c2.textContent.includes('-'),
          };
        }''')
        self.assertIn('is-sticky-first', m['cls6'])
        self.assertIn('is-wrap-first', m['cls6'])
        self.assertEqual(m['ws6'], 'normal')
        self.assertLessEqual(m['spill6'], 1.0)
        self.assertTrue(m['hasAsciiHyphen2'])

    def test_svg_effective_font_size_at_360px_with_scrollbar_gutter(self):
        from verify_article_ui import INLINE_CODE_SIZE_JS
        ctx = self.browser.new_context(viewport={'width': 360, 'height': 740}, is_mobile=True, has_touch=True)
        page = ctx.new_page()
        try:
            page.set_content('''<style>:root{--scrollbar-size:12px} body{margin:0}
              .post-content{width:320px} figure.blog-diagram{margin:0} .blog-diagram svg{display:block;width:100%;height:auto}</style>
              <div class="post-content"><figure class="blog-diagram">
              <svg class="diagram-svg-mobile" viewBox="0 0 350 100">
                <rect x="10" y="10" width="330" height="44" fill="#fff" stroke="#333"/>
                <text id="t1" x="20" y="38" font-size="14.5">1. 단서 추출</text>
              </svg></figure></div>''')
            m_fail = page.evaluate(A16_JS)
            self.assertEqual(m_fail['figs'][0]['minEff'], 12.76)
            self.assertFalse(a16_checks('/digest/x/', {'min360-light': {'diagrams': m_fail}})[0]['ok'])
            c_fail = page.evaluate(INLINE_CODE_SIZE_JS, True)
            self.assertEqual(c_fail['min'], 12.76)
            self.assertEqual(c_fail['belowCount'], 1)

            page.locator('#t1').evaluate("e => e.setAttribute('font-size', '15')")
            m_ok = page.evaluate(A16_JS)
            self.assertEqual(m_ok['figs'][0]['minEff'], 13.2)
            self.assertTrue(a16_checks('/digest/x/', {'min360-light': {'diagrams': m_ok}})[0]['ok'])
            c_ok = page.evaluate(INLINE_CODE_SIZE_JS, True)
            self.assertEqual(c_ok['min'], 13.2)
            self.assertEqual(c_ok['belowCount'], 0)
        finally:
            ctx.close()

class Card1521SecondReviewTest(unittest.TestCase):
    def test_a22_rule_pixels(self):
        from verify_article_ui_checks import a22_rule_checks
        row = {'scheme':'light', 'width':1440, 'kind':'normal', 'top':True, 'bottom':True,
               'beforeThickness':1, 'afterThickness':1}
        self.assertTrue(a22_rule_checks('/x/', [row])[0]['ok'])
        for change in ({'top':False}, {'bottom':False}, {'afterThickness':3}):
            self.assertFalse(a22_rule_checks('/x/', [dict(row, **change)])[0]['ok'])

    def test_a23_contract(self):
        from verify_article_ui_checks import a23_checks
        row = {'table':1, 'cols':3, 'expanded':True, 'overflowing':True, 'natural':False,
               'squeezed':False, 'scroll':900, 'client':720, 'maxColumn':500, 'visible':600,
               'linesBefore':8, 'lines':4}
        self.assertTrue(a23_checks('/x/', [row])[0]['ok'])
        for change in ({'maxColumn':602}, {'lines':8}, {'natural':True},
                       {'expanded':False, 'overflowing':False, 'scroll':900}):
            self.assertFalse(a23_checks('/x/', [dict(row, **change)])[0]['ok'])

    def test_a5_rejected_candidate_needs_evidence(self):
        from verify_article_ui_checks import a5_overflow_checks
        row = {'index':1,'cols':3,'isOverflowing':False,'natural':False,'squeezed':False,
               'longCell':True,'maxContentWidth':1500,'wrapClient':720,
               'minimumMaxColumn':700,'minimumVisible':720}
        self.assertFalse(a5_overflow_checks('/x/', row)[0]['ok'])
        row['minimumMaxColumn'] = 722
        self.assertTrue(a5_overflow_checks('/x/', row)[0]['ok'])

    def test_a23_synthetic_must_run(self):
        from verify_article_ui_checks import a23_synthetic_coverage
        self.assertFalse(a23_synthetic_coverage({'/x/': {'synthetic': []}}))
        self.assertTrue(a23_synthetic_coverage({'/x/': {'synthetic': [{'synthetic': True}]}}))

    def test_a11_table_katex_max_lines(self):
        configs_fail = {
            'wide-light': {'a11': {'bounds': [], 'tables': [{'i': 1, 'hasMath': True, 'isMathTable': True, 'overflowing': False, 'maxLines': 2}]}},
            'narrow-light': {'a11': {'bounds': [{'over': 0}], 'tables': [{'i': 1, 'hasMath': True, 'isMathTable': True, 'overflowing': True, 'maxLines': 2}]}},
        }
        self.assertTrue(any(not e['ok'] and 'maxLines=2' in e['detail'] for e in a11_checks('/digest/x/', configs_fail)))
        configs_ok = {
            'wide-light': {'a11': {'bounds': [], 'tables': [{'i': 1, 'hasMath': True, 'isMathTable': True, 'overflowing': False, 'maxLines': 1}]}},
            'narrow-light': {'a11': {'bounds': [{'over': 0}], 'tables': [{'i': 1, 'hasMath': True, 'isMathTable': True, 'overflowing': True, 'maxLines': 1}]}},
        }
        self.assertTrue(all(e['ok'] for e in a11_checks('/digest/x/', configs_ok) if 'math table' in e['detail']))
        mixed_ok = {
            'wide-light': {'a11': {'bounds': [], 'tables': [{'i': 1, 'hasMath': True, 'isMathTable': False, 'overflowing': False, 'maxLines': 2}]}},
            'narrow-light': {'a11': {'bounds': [{'over': 0}], 'tables': [{'i': 1, 'hasMath': True, 'isMathTable': False, 'overflowing': True, 'maxLines': 3}]}},
        }
        self.assertTrue(all(e['ok'] for e in a11_checks('/digest/x/', mixed_ok) if 'math table' in e['detail']))

    def test_a9_bracket_linebreaks(self):
        from verify_article_ui_checks import a9_checks
        fail_cfg = {'narrow-light': {'a9': {'codes': [], 'loneCharCells': [], 'bracketBreaks': ['곡 <펜스>(Fences)']}}}
        entries = a9_checks('/digest/x/', fail_cfg)
        self.assertTrue(any(not e['ok'] and '작품명 꺾쇠 줄바꿈' in e['detail'] for e in entries))
        ok_cfg = {'narrow-light': {'a9': {'codes': [], 'loneCharCells': [], 'bracketBreaks': []}}}
        entries_ok = a9_checks('/digest/x/', ok_cfg)
        self.assertTrue(all(e['ok'] for e in entries_ok))

    def test_a9_date_linebreaks(self):
        from verify_article_ui_checks import a9_checks
        fail_cfg = {'wide-light': {'a9': {'codes': [], 'loneCharCells': [], 'dateBreaks': ['자 만들었다」, 2026-11-24.']}}}
        entries = a9_checks('/digest/x/', fail_cfg)
        self.assertTrue(any(not e['ok'] and '날짜 토큰 줄 중간 줄바꿈' in e['detail'] for e in entries))
        ok_cfg = {'wide-light': {'a9': {'codes': [], 'loneCharCells': [], 'dateBreaks': []}}}
        entries_ok = a9_checks('/digest/x/', ok_cfg)
        self.assertTrue(all(e['ok'] for e in entries_ok))

    def test_a9_hash_linebreaks(self):
        from verify_article_ui_checks import a9_checks
        fail_cfg = {'narrow-light': {'a9': {'codes': [], 'loneCharCells': [], 'hashBreaks': ['#제안']}}}
        entries = a9_checks('/digest/x/', fail_cfg)
        self.assertTrue(any(not e['ok'] and '해시태그 토큰 줄 중간 줄바꿈' in e['detail'] for e in entries))
        ok_cfg = {'narrow-light': {'a9': {'codes': [], 'loneCharCells': [], 'hashBreaks': []}}}
        entries_ok = a9_checks('/digest/x/', ok_cfg)
        self.assertTrue(all(e['ok'] for e in entries_ok))

    def test_a9_wide_pre_overflow(self):
        from verify_article_ui_checks import a9_checks
        fail_cfg = {
            'wide-light': {
                'a9': {
                    'codes': [],
                    'pres': [{'i': 2, 'clientWidth': 720, 'scrollWidth': 750, 'over': 30.0, 'text': '[동적 영상 프롬프트]'}],
                }
            }
        }
        entries = a9_checks('/digest/x/', fail_cfg)
        self.assertTrue(any(not e['ok'] and '코드 블록(pre) 가로 넘침' in e['detail'] for e in entries))
        ok_cfg = {
            'wide-light': {
                'a9': {
                    'codes': [],
                    'pres': [{'i': 1, 'clientWidth': 720, 'scrollWidth': 720, 'over': 0.0, 'text': '[정적 인물 템플릿]'}],
                }
            }
        }
        entries_ok = a9_checks('/digest/x/', ok_cfg)
        self.assertTrue(all(e['ok'] for e in entries_ok))

    def test_a9_heading_midword_breaks(self):
        from verify_article_ui_checks import a9_checks
        fail_cfg = {'min360-light': {'a9': {'codes': [], 'loneCharCells': [], 'headingBreaks': ['20개 기초 역량과 4-⏎프롬프트 패밀리']}}}
        entries = a9_checks('/digest/x/', fail_cfg)
        self.assertTrue(any(not e['ok'] and '제목 어절 가운데 줄바꿈' in e['detail'] for e in entries))
        ok_cfg = {'min360-light': {'a9': {'codes': [], 'loneCharCells': [], 'headingBreaks': []}}}
        entries_ok = a9_checks('/digest/x/', ok_cfg)
        self.assertTrue(all(e['ok'] for e in entries_ok))

    def test_a9_tilde_residues_and_body_product_breaks(self):
        from verify_article_ui_checks import a9_checks
        fail_cfg = {
            'wide-light': {
                'a9': {
                    'codes': [],
                    'tildeResidues': [r'$129\~$375'],
                    'productBreaks': ['body:MAGI-2', 'lead:MAGI-2'],
                }
            }
        }
        entries = a9_checks('/digest/x/', fail_cfg)
        self.assertTrue(any(not e['ok'] and r'풀리지 않은 \~ 이스케이프 노출' in e['detail'] for e in entries))
        self.assertTrue(any(not e['ok'] and 'lead:MAGI-2' in e['detail'] for e in entries))
        ok_cfg = {'wide-light': {'a9': {'codes': [], 'tildeResidues': [], 'productBreaks': []}}}
        entries_ok = a9_checks('/digest/x/', ok_cfg)
        self.assertTrue(all(e['ok'] for e in entries_ok))


class ListPeekMathTest(unittest.TestCase):
    def info(self, **kw):
        base = {'expanded': True, 'loaded': True, 'katexCount': 3, 'text': '수치 0.5의 지수'}
        base.update(kw)
        return base

    def row(self, info, **kw):
        from verify_article_ui_checks import list_peek_math_row
        args = {'slug': 'x', 'width': 1440, 'scheme': 'light', 'info': info,
                'page_math': True, 'payload_math': True, 'source_has_dollar': True}
        args.update(kw)
        return list_peek_math_row(**args)

    def test_math_rendered_passes(self):
        self.assertTrue(self.row(self.info())['ok'])
        self.assertTrue(self.row(self.info(katexCount=0), page_math=False, payload_math=False,
                                 source_has_dollar=True)['ok'])

    def test_raw_dollar_left_fails(self):
        self.assertFalse(self.row(self.info(text='수치 $0.5$의 지수'))['ok'])
        self.assertFalse(self.row(self.info(katexCount=0))['ok'])
        self.assertFalse(self.row(self.info(katexCount=2), page_math=False, payload_math=False)['ok'])
        self.assertFalse(self.row(self.info(), payload_math=None)['ok'])

    def test_footnote_marker_fails(self):
        row = self.row(self.info(katexCount=0, text='조 달러 규모[^giga-ipo]'),
                       page_math=False, payload_math=False)
        self.assertFalse(row['ok'])
        self.assertIn('[^', row['reason'])

    def test_missing_row_fails(self):
        self.assertFalse(self.row(None)['ok'])
        self.assertFalse(self.row(self.info(expanded=False))['ok'])


class ListPeekStateTest(unittest.TestCase):
    def info(self, **kw):
        base = {
            'loadedX': 400,
            'loading': {'x': 400, 'rects': 1, 'overflow': 0},
            'error': {'label': {'x': 400, 'rects': 1}, 'go': {'x': 400, 'rects': 1}},
            'retryLoaded': True,
        }
        base.update(kw)
        return base

    def row(self, info):
        from verify_article_ui_checks import list_peek_state_row
        return list_peek_state_row('digest', 1440, info)

    def test_state_passes_in_summary_frame(self):
        self.assertTrue(self.row(self.info())['ok'])

    def test_loading_start_line_mismatch_fails(self):
        row = self.row(self.info(loading={'x': 208, 'rects': 1, 'overflow': 0}))
        self.assertFalse(row['ok'])
        self.assertIn('192', row['reason'])
        shifted = self.info(error={'label': {'x': 400, 'rects': 1}, 'go': {'x': 430, 'rects': 1}})
        self.assertFalse(self.row(shifted)['ok'])

    def test_wrapped_text_fails(self):
        self.assertFalse(self.row(self.info(loading={'x': 400, 'rects': 3, 'overflow': 0}))['ok'])
        wrapped = self.info(error={'label': {'x': 400, 'rects': 2}, 'go': {'x': 400, 'rects': 1}})
        self.assertFalse(self.row(wrapped)['ok'])
        self.assertFalse(self.row(self.info(retryLoaded=False))['ok'])
        self.assertFalse(self.row(None)['ok'])


class ListPeekCssStateTest(unittest.TestCase):
    def row(self, case, held, final):
        from verify_article_ui_checks import list_peek_css_row
        return list_peek_css_row(case, held, final)

    def test_hold_without_summary_math_accepts_no_katex(self):
        from verify_article_ui_checks import list_peek_css_row
        held = {'busy': True, 'katexCount': 0}
        final = {'katexCount': 0, 'visibleMathml': 0}
        row = list_peek_css_row('hold', held, final, summary_has_math=False)
        self.assertTrue(row['ok'])

    def test_hold_with_summary_math_requires_katex(self):
        from verify_article_ui_checks import list_peek_css_row
        held = {'busy': True, 'katexCount': 0}
        final = {'katexCount': 0, 'visibleMathml': 0}
        row = list_peek_css_row('hold', held, final, summary_has_math=True)
        self.assertFalse(row['ok'])
        self.assertIn('.katex가 없음', row['reason'])
        row = list_peek_css_row('hold', held, dict(final, katexCount=1), summary_has_math=True)
        self.assertTrue(row['ok'])

    def test_css_delay_and_failure(self):
        waiting = {'busy': True, 'katexCount': 0}
        self.assertTrue(self.row('hold', waiting, {'katexCount': 5, 'visibleMathml': 0})['ok'])
        self.assertFalse(self.row('hold', {'busy': False, 'katexCount': 5}, {'katexCount': 5, 'visibleMathml': 0})['ok'])
        self.assertFalse(self.row('hold', waiting, {'katexCount': 5, 'visibleMathml': 5})['ok'])
        plain = {'katexCount': 0, 'visibleMathml': 0, 'textLength': 300, 'hasGo': True}
        self.assertTrue(self.row('abort', None, plain)['ok'])
        self.assertFalse(self.row('abort', None, dict(plain, visibleMathml=5))['ok'])
        self.assertFalse(self.row('abort', None, dict(plain, katexCount=5))['ok'])


def table_configs(wrapper, width):
    table = {"i": 1, "cols": 4, "wrapper": wrapper, "firstCellMinWidth": "auto",
             "firstCellWidth": width, "firstCellText": "항목"}
    return {"narrow-light": {"tables": [table]}, "wide-light": {"tables": []}}


class A30ChecksTest(unittest.TestCase):
    def test_body_code(self):
        from verify_article_ui_checks import a30_checks

        for text in ("if-else", "3x + 5 = 20"):
            for value, inline, rects, ok in (
                (text, True, 2, False), (text, True, 1, True), (text, True, 0, False),
                (text, False, 2, True), ("x" * 25, True, 2, True),
            ):
                with self.subTest(value=value, inline=inline, rects=rects):
                    code = dict(text=value, textLength=len(value), inline=inline, rectCount=rects)
                    config = dict(viewport={"w": 360}, tables=[], bodyCodeMetrics=[code])
                    entry = a30_checks("/p/", {"small": config})[0]
                    self.assertEqual(entry["ok"], ok)
                    self.assertEqual(bool(entry.get("na")), not inline or len(value) > 24)

    def test_missing_body_metrics_fail(self):
        from verify_article_ui_checks import a30_checks

        for data in ({}, {"bodyCodeMetrics": None}, {"bodyCodeMetrics": {}},
                     {"bodyCodeMetrics": [], "bodyShortCodeCount": 1}):
            with self.subTest(data=data):
                entry = a30_checks("/p/", {"small": dict(data, tables=[])})[0]
                self.assertFalse(entry["ok"])
                self.assertFalse(entry.get("na"))

    def test_cli_requires_a30(self):
        from unittest.mock import patch
        import verify_article_ui as ui

        with tempfile.TemporaryDirectory() as temp:
            for stage in ("all", "rest"):
                args = ["verify_article_ui.py", temp, temp, "--path", "/absent/", "--stage", stage]
                with self.subTest(stage=stage), patch.object(sys, "argv", args), \
                        patch.object(ui, "run_peek_states", return_value=[]), \
                        patch.object(ui, "run_inline_code_sizes", return_value={}), \
                        patch("builtins.print") as output, self.assertRaises(SystemExit) as caught:
                    ui.main()
                self.assertEqual(caught.exception.code, 1)
                self.assertIn("A30", output.call_args.args[-1])

    def test_rest_rejects_missing_body_metrics(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            page = root / "digest/example/index.html"
            page.parent.mkdir(parents=True)
            page.touch()
            saved = root / "example/configs.json"
            saved.parent.mkdir()
            config = dict(tables=[], a9=dict(bodyWordBreaks=[], tableNumericBreaks=[]))
            saved.write_text(json.dumps(dict.fromkeys(A9_TABLE_WORD_CONFIGS, config)), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(Path(__file__).with_name("verify_article_ui.py")),
                 temp, temp, "--path", "/digest/example/", "--stage", "rest"],
                capture_output=True, text=True, timeout=30)
            self.assertIn("코드 측정값", result.stderr)
            self.assertIn("--stage configs", result.stderr)


    def test_short_code_without_client_rects_fails(self):
        from verify_article_ui_checks import a30_checks

        configs = {"wide-light": {"viewport": {"w": 1440}, "bodyCodeMetrics": [], "tables": [{
            "i": 1, "overflowing": False, "codeMetrics": [
                {"text": "short-code", "textLength": 10, "rectCount": 0, "inline": True},
            ],
        }]}}
        entry = a30_checks("/p/", configs)[0]
        self.assertFalse(entry["ok"])
        self.assertIn("rects=0", entry["detail"])

    def test_rest_rejects_old_configs_with_rerun_instruction(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            page = root / "build" / "digest" / "example" / "index.html"
            page.parent.mkdir(parents=True)
            page.write_text("", encoding="utf-8")
            saved = root / "out" / "example" / "configs.json"
            saved.parent.mkdir(parents=True)
            configs = {"wide-light": {"bodyCodeMetrics": [], "tables": [{"overflowing": False, "codeMetrics": [
                {"text": "short-code", "lines": 1},
            ]}]}}
            saved.write_text(json.dumps(configs), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(Path(__file__).with_name("verify_article_ui.py")),
                 str(root / "build"), str(root / "out"), "--path", "/digest/example/", "--stage", "rest"],
                capture_output=True, text=True, timeout=30,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("--stage configs", result.stderr)
            self.assertNotIn("KeyError", result.stderr)

    def test_short_code_split_in_nonoverflowing_table_fails(self):
        from verify_article_ui_checks import a30_checks

        configs = {"phablet640-light": {"viewport": {"w": 640}, "bodyCodeMetrics": [], "tables": [{
            "i": 1, "overflowing": False, "codeMetrics": [
                {"text": "short-code", "textLength": 10, "rectCount": 2, "inline": True},
            ],
        }]}}
        entry = a30_checks("/p/", configs)[0]
        self.assertFalse(entry["ok"])
        self.assertIn("short-code", entry["detail"])
        self.assertIn("640", entry["detail"])

    def test_single_line_long_code_and_overflowing_table_pass(self):
        from verify_article_ui_checks import a30_checks

        cases = (
            (False, {"text": "short-code", "textLength": 10, "rectCount": 1, "inline": True}),
            (False, {"text": "x" * 25, "textLength": 25, "rectCount": 2, "inline": True}),
            (True, {"text": "short-code", "textLength": 10, "rectCount": 2, "inline": True}),
        )
        for overflowing, code in cases:
            with self.subTest(overflowing=overflowing, code=code):
                configs = {"phablet640-light": {"viewport": {"w": 640}, "bodyCodeMetrics": [], "tables": [{
                    "i": 1, "overflowing": overflowing, "codeMetrics": [code],
                }]}}
                entries = a30_checks("/p/", configs)
                self.assertTrue(entries)
                self.assertTrue(all(entry["ok"] for entry in entries))


class A29ChecksTest(unittest.TestCase):
    def test_wide_hidden_width_greater_than_tablet_fails(self):
        from verify_article_ui_checks import a29_checks

        configs = {
            "wide-light": {"tables": [{"i": 1, "wrapClient": 720, "wrapScroll": 1419}]},
            "tablet-light": {"tables": [{"i": 1, "wrapClient": 672, "wrapScroll": 810}]},
        }
        entry = a29_checks("/p/", configs)[0]
        self.assertFalse(entry["ok"])
        self.assertIn("699", entry["detail"])
        self.assertIn("138", entry["detail"])

    def test_wide_hidden_width_at_most_tablet_passes(self):
        from verify_article_ui_checks import a29_checks

        configs = {
            "wide-light": {"tables": [
                {"i": 1, "wrapClient": 720, "wrapScroll": 720},
                {"i": 2, "wrapClient": 720, "wrapScroll": 720},
            ]},
            "tablet-light": {"tables": [
                {"i": 2, "wrapClient": 672, "wrapScroll": 672},
                {"i": 1, "wrapClient": 672, "wrapScroll": 810},
            ]},
        }
        entries = a29_checks("/p/", configs)
        self.assertEqual(len(entries), 2)
        self.assertTrue(all(entry["ok"] for entry in entries))
        self.assertIn("138", entries[0]["detail"])


class A3A24ChecksTest(unittest.TestCase):
    def test_a3_collapsed_table_skips_width_limit(self):
        entries = a3_checks("/p/", table_configs("table-wrapper", 115.4))
        self.assertFalse([e for e in entries if not e["ok"]])

    def test_a3_expanded_table_keeps_width_limit(self):
        entries = a3_checks("/p/", table_configs("table-wrapper is-expanded", 128.3))
        self.assertEqual(len([e for e in entries if not e["ok"]]), 1)

    def test_a24_without_images_is_not_applicable(self):
        summary = summarize_checks(a24_checks("/p/", []))
        self.assertTrue(summary["pass"])
        self.assertGreaterEqual(summary["na"], 1)
        self.assertEqual(summary["checked"], 0)

    def test_a16_desktop_mobile_leaf_box_and_step_number_parity(self):
        base = {
            "fig": 1, "visibleSvgCount": 1, "pInside": 0, "brInside": 0,
            "cls": "diagram-svg-desktop", "scale": 1.0, "minEff": 13.0, "maxEff": 13.5,
            "small": [], "outside": [], "ov": [], "cross": [], "boxPads": [],
            "badRightPads": [], "badTspanGaps": [], "badMonoAlign": [], "headerRow": None,
            "deskDashedCount": 0, "mobDashedCount": 0,
            "deskLeafBoxCount": 9, "mobLeafBoxCount": 9,
            "deskStepNums": [1, 2, 3, 4, 5, 6], "mobStepNums": [1, 2, 3, 4, 5, 6],
        }
        self.assertTrue(a16_checks("/digest/x/", {"wide-light": {"diagrams": {"figs": [base]}}})[0]["ok"])
        missing_box = dict(base, mobLeafBoxCount=8)
        self.assertFalse(a16_checks("/digest/x/", {"wide-light": {"diagrams": {"figs": [missing_box]}}})[0]["ok"])
        missing_step = dict(base, mobStepNums=[1, 2, 3])
        self.assertFalse(a16_checks("/digest/x/", {"wide-light": {"diagrams": {"figs": [missing_step]}}})[0]["ok"])

    def test_a26_sticky_first_col_adjacent_repeats(self):
        base_table = {
            "i": 2, "cols": 6, "overflowing": True, "sticky": True,
            "wrapClient": 343, "firstCellWidth": 100, "visibleWidth": 243,
            "colHeaders": ["분류", "모델", "Default", "Rewrite", "Delete", "Render"],
            "colNeedWidths": [100, 140, 70, 70, 70, 70],
            "lastColEndGap": 12.0, "firstColAdjacentRepeats": [],
        }
        pass_entries = a26_checks("/digest/x/", {"narrow-light": {"tables": [base_table]}})
        self.assertTrue(all(e["ok"] for e in pass_entries))
        bad_table = dict(base_table, firstColAdjacentRepeats=["이미지 편집", "영상 생성"])
        fail_entries = a26_checks("/digest/x/", {"narrow-light": {"tables": [bad_table]}})
        self.assertTrue(any((not e["ok"]) and "firstColAdjacentRepeats" in e["detail"] for e in fail_entries))
        non_sticky_table = dict(bad_table, overflowing=False, sticky=False)
        non_sticky_entries = a26_checks("/digest/x/", {"narrow-light": {"tables": [non_sticky_table]}})
        self.assertTrue(all(e["ok"] for e in non_sticky_entries))


class TableWordBreakAndCaptionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.playwright = sync_playwright().start()
        cls.browser = cls.playwright.chromium.launch()

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.playwright.stop()

    def setUp(self):
        self.page = self.browser.new_page(viewport={"width": 600, "height": 800})

    def tearDown(self):
        self.page.close()

    def typography(self, html, kind):
        self.page.set_content(f'<div class="post-content">{html}</div>')
        config = {"typography": self.page.evaluate(TYPOGRAPHY_JS)}
        return typography_checks("/", {"test": config}, kind)[0]

    def test_fraction_lines(self):
        for space, expected in ((" ", False), ("&nbsp;", True)):
            row = self.typography(f'<p style="width:1px;word-break:keep-all"><b>9분의</b>{space}1</p>', "fractions")
            self.assertFalse(row["na"])
            self.assertEqual(row["ok"], expected)

    def test_url_ligatures(self):
        for style, expected in (("normal", False), ("none", True)):
            row = self.typography(f'<a style="font-variant-ligatures:{style}"> https://example.org/3x7 </a><a>원문</a>', "urls")
            self.assertFalse(row["na"])
            self.assertEqual(row["ok"], expected)

    def test_body_code_measures_visible_sidenote_instead_of_hidden_footnotes(self):
        from verify_article_ui import MEASURE_JS

        self.page.set_content("""
          <div class="post-content">
            <section class="footnotes" style="display:none"><code>hidden</code></section>
          </div>
          <aside class="sidenote"><code>1.2B</code></aside>""")
        metrics = self.page.evaluate(MEASURE_JS)
        self.assertEqual([code["text"] for code in metrics["bodyCodeMetrics"]], ["1.2B"])
        self.assertEqual(metrics["bodyShortCodeCount"], 1)
        self.assertEqual(metrics["bodyCodeMetrics"][0]["rectCount"], 1)

    def table_word_breaks(self, cell_html, cell_width):
        self.page.set_content(f"""<style>body{{margin:0;font:16px/24px monospace}} table{{table-layout:fixed;width:{cell_width}px;
          border-collapse:collapse}} td,th{{padding:0;overflow:visible;word-break:keep-all}}</style><div class="post-content"><table><tbody><tr>
          <td>{cell_html}</td></tr></tbody></table></div>""")
        return self.page.evaluate(A9_JS)["tableWordBreaks"]

    def test_word_cut_between_percent_and_hangul_is_reported(self):
        hits = self.table_word_breaks("<span style=\"word-break:break-all\">하락 93.10%에서 시작</span>", 80)
        self.assertEqual(len(hits), 1)
        self.assertIn("%|에서", hits[0])

    def test_intentional_br_line_breaks_are_not_reported(self):
        for cell in ("같은 계열<br>같은 세대", "Qwen 3 4B<br>단독", "Llama 3 8B<br>앞 8K만", "벤치마크<br>모델"):
            self.assertEqual(self.table_word_breaks(cell, 600), [], cell)

    def test_unbroken_word_and_whitespace_wrap_pass(self):
        self.assertEqual(self.table_word_breaks("하락 93.10%에서 시작", 600), [])
        self.assertEqual(self.table_word_breaks("하락 하락 하락 하락 하락 하락 하락 하락", 150), [])

    def test_word_joiner_keeps_word_whole(self):
        self.assertEqual(self.table_word_breaks("하락 93.10%\u2060에서 시작", 150), [])

    def test_code_link_and_header_clone_are_skipped(self):
        cell = '하락 <code>93.10%에서</code> <a href="https://example.com/x">93.10%에서</a>'
        self.assertEqual(self.table_word_breaks(cell, 100), [])
        self.page.set_content("""<style>body{margin:0;font:16px/24px monospace} table{table-layout:fixed;width:150px}</style>
          <div class="post-content"><div class="table-header-clone"><table><tr><th>하락 93.10%에서 시작</th></tr></table></div></div>""")
        self.assertEqual(self.page.evaluate(A9_JS)["tableWordBreaks"], [])

    def test_a9_checks_fails_only_for_configured_widths_with_breaks(self):
        broken = {"a9": {"codes": [], "tableWordBreaks": ["절률 3.61%|에서 10."]}}
        entries = [e for e in a9_checks("/p/", {"wide-light": broken}) if not e["ok"]]
        self.assertEqual(len(entries), 1)
        self.assertIn("표 칸 어절 가운데 줄바꿈", entries[0]["detail"])
        self.assertIn("3.61%|에서", entries[0]["detail"])
        clean = {"a9": {"codes": [], "tableWordBreaks": []}}
        self.assertFalse([e for e in a9_checks("/p/", {"wide-light": clean}) if not e["ok"]])

    def caption_html(self, css):
        return f"""<style>body{{margin:0;font:18px/1.8 sans-serif;color:#0f0f0f}} p{{margin:24px 0}} .table-scroll{{margin:24px 0}}
          {css}</style><div class="post-content"><div class="table-scroll"><table><tr><td>x</td></tr></table></div>
          <p class="table-caption">출처: 논문</p><p>뒤따르는 본문 문단입니다.</p></div>"""

    def test_a31_js_flags_unstyled_caption_and_accepts_styled_one(self):
        self.page.set_content(self.caption_html(""))
        raw = self.page.evaluate(A31_JS)
        self.assertEqual(len(raw), 1)
        self.assertEqual((raw[0]["capFont"], raw[0]["bodyFont"], raw[0]["capGapTop"], raw[0]["capGapBottom"]),
                         (18, 18, 24, 24))
        self.assertFalse(a31_checks("/p/", {"wide-light": {"a31": raw}})[0]["ok"])
        self.page.set_content(self.caption_html(""".table-caption{margin-top:0;color:#5c5c5c;font-size:13px}
          .table-scroll:has(+ .table-caption){margin-bottom:8px}"""))
        styled = self.page.evaluate(A31_JS)
        self.assertEqual((styled[0]["capGapTop"], styled[0]["capFont"]), (8, 13))
        entries = a31_checks("/p/", {"wide-light": {"a31": styled}})
        self.assertTrue(entries[0]["ok"], entries[0]["detail"])

    def caption_row(self, **changes):
        row = {"i": 1, "text": "출처", "afterTable": True, "capFont": 13, "bodyFont": 18,
               "capColor": "rgb(92, 92, 92)", "bodyColor": "rgb(15, 15, 15)", "capGapTop": 8, "capGapBottom": 24}
        row.update(changes)
        return row

    def test_a31_each_condition_fails_independently(self):
        cases = {
            "font": self.caption_row(capFont=18),
            "color": self.caption_row(capColor="rgb(15, 15, 15)"),
            "gap-equal": self.caption_row(capGapTop=24, capGapBottom=24),
            "gap-small-diff": self.caption_row(capGapTop=18, capGapBottom=24),
            "not-after-table": self.caption_row(afterTable=False, capGapTop=None),
        }
        for label, row in cases.items():
            with self.subTest(label):
                entries = a31_checks("/p/", {"wide-light": {"a31": [row]}})
                self.assertFalse(entries[0]["ok"], entries[0]["detail"])

    def test_a31_passes_meta_sized_caption_and_is_na_without_caption(self):
        entries = a31_checks("/p/", {name: {"a31": [self.caption_row()]} for name in ("min360-light", "wide-light")})
        self.assertEqual(len(entries), 2)
        self.assertTrue(all(e["ok"] for e in entries))
        relative = self.caption_row(capFont=15.5, bodyFont=18)
        self.assertTrue(a31_checks("/p/", {"wide-light": {"a31": [relative]}})[0]["ok"])
        na = a31_checks("/p/", {"wide-light": {"a31": []}, "min360-light": {}})
        self.assertEqual(len(na), 1)
        self.assertTrue(na[0]["ok"] and na[0]["na"])

    def test_a9_js_catches_korean_table_date_breaks_and_accepts_nbsp(self):
        self.page.set_content("""<style>body{margin:0;font:14px/1.6 sans-serif} td{width:76px;word-break:keep-all}</style>
          <div class="post-content">
            <p style="width:90px">본문은 2026년 12월 18일에 공개됐다.</p>
            <table><tbody>
              <tr><td>정식 출시 (2026년 11월 13일)</td></tr>
              <tr><td>v1.47 (11월 26일)</td></tr>
            </tbody></table>
          </div>""")
        res = self.page.evaluate(A9_JS)
        self.assertEqual(len(res["dateBreaks"]), 2, res["dateBreaks"])
        self.assertTrue(any("2026년 11월 13일" in s for s in res["dateBreaks"]))
        self.assertTrue(any("11월 26일" in s for s in res["dateBreaks"]))
        self.assertFalse(any("12월 18일" in s for s in res["dateBreaks"]))

        self.page.set_content("""<style>body{margin:0;font:14px/1.6 sans-serif} td{width:96px;word-break:keep-all}</style>
          <div class="post-content">
            <table><tbody>
              <tr><td>정식 출시 (11월&nbsp;13일)</td></tr>
              <tr><td>v1.47 (11월&nbsp;26일)</td></tr>
              <tr><td>v1.5 개발판 (12월&nbsp;12일)</td></tr>
            </tbody></table>
          </div>""")
        res_ok = self.page.evaluate(A9_JS)
        self.assertEqual(res_ok["dateBreaks"], [])


class BodyWordBreakMeasurementTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.playwright = sync_playwright().start()
        cls.browser = cls.playwright.chromium.launch()

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.playwright.stop()

    def setUp(self):
        self.page = self.browser.new_page(viewport={"width": 360, "height": 740})

    def tearDown(self):
        self.page.close()

    def test_body_word_breaks_flag_short_word_unit_pair_and_inline_code(self):
        self.page.set_content(body_word_break_page("""
          <p style="width:35px">30%가</p>
          <p style="width:55px">Apple II)</p>
          <p style="width:80px">2026년 12월</p>
          <div style="width:45px"><code>shortId</code></div>
        """))
        res = self.page.evaluate(A9_JS)
        self.assertIn("bodyWordBreaks", res)
        hits = res["bodyWordBreaks"]
        self.assertEqual(len(hits), 4, hits)
        for expected in ("30%|가", "Apple|II)", "2026년|12월", "shor|tId"):
            self.assertTrue(any(expected in hit for hit in hits), (expected, hits))
        configs = {name: {"a9": res} for name in A9_TABLE_WORD_CONFIGS}
        failures = [entry for entry in a9_checks("/p/", configs) if not entry["ok"]]
        self.assertTrue(failures)
        self.assertTrue(any("본문 낱말과 단위 묶음 줄 중간 줄바꿈" in entry["detail"] for entry in failures))

    def test_body_word_breaks_accept_nbsp_nobr_long_url_and_safe_pairs(self):
        self.page.set_content(body_word_break_page("""
          <p style="width:35px"><span class="nobr">30%가</span></p>
          <p style="width:55px"><span class="nobr">Apple II)</span></p>
          <p style="width:140px">가나다라마 2026년&nbsp;12월</p>
          <p style="width:100px">https://example.com/very-long-path-segment-abcdefghijklmnop</p>
          <p style="width:80px">끝났다. 2026년</p>
          <p style="width:35px">여기 In 다음</p>
          <p style="width:35px">여기 CSS 다음</p>
        """))
        res = self.page.evaluate(A9_JS)
        self.assertEqual(res["bodyWordBreaks"], [])
        configs = {name: {"a9": res} for name in A9_TABLE_WORD_CONFIGS}
        self.assertEqual([entry for entry in a9_checks("/p/", configs) if not entry["ok"]], [])

    def test_body_word_breaks_skip_false_positives(self):
        self.page.set_content(body_word_break_page("""
          <p style="width:65px">논문(arXiv</p>
          <p style="width:60px">팀이 2026년</p>
          <p style="width:90px">선보였다.<sup id="fnref:1"><a class="footnote-ref">1</a></sup> 연구자가</p>
          <p style="width:45px">5일 X에</p>
          <p style="width:45px">v1 게시</p>
        """))
        res = self.page.evaluate(A9_JS)
        self.assertEqual(res["bodyWordBreaks"], [])
        configs = {name: {"a9": res} for name in A9_TABLE_WORD_CONFIGS}
        self.assertEqual([entry for entry in a9_checks("/p/", configs) if not entry["ok"]], [])

    def test_body_word_breaks_flag_long_numbers_and_hangul_bracket_cuts(self):
        cases = (
            ('<p style="width:120px">벤치마크는 9만 2,000줄짜리</p>', "9만|2,000"),
            ('<p style="width:180px">조사 임상시험(Phase IV)이</p>', "Phase|IV)이"),
            ('<p style="width:130px">쓴 모델(Opus 4.7,</p>', "모델(Opus|4.7"),
            ('<p style="width:120px">2026년&nbsp;12월 16일(한국</p>', "12월|16일"),
            ('<p style="width:335px"><code>av4_diet6700_heart9k_R1_sink_k24</code>(0.6781, 2.987B)</p>', "0|.6781"),
            ('<p style="width:340px"><code>av4_diet6700_heart9k_R1_sink_k24</code>(2,000)</p>', "2,|000"),
        )
        for html, expected in cases:
            with self.subTest(expected=expected):
                self.page.set_content(body_word_break_page(html))
                res = self.page.evaluate(A9_JS)
                self.assertTrue(any(expected in hit for hit in res["bodyWordBreaks"]), (expected, res["bodyWordBreaks"]))

    def test_body_word_breaks_ignore_nbsp_joined_and_excluded_cuts(self):
        cases = (
            '<p style="width:150px">벤치마크는 9만&nbsp;2,000줄짜리</p>',
            '<p style="width:80px">2026년 1,847개</p>',
            '<p style="width:200px">https://arxiv.org/abs/2601.12345</p>',
            '<p style="width:150px"><code>[0.1234, 0.5678, 0.9012, 0.3456]</code></p>',
            '<p style="width:335px"><code>av4_diet6700_heart9k_R1_sink_k24</code><wbr>(0.6781, 2.987B)</p>',
            '<p style="width:110px">mem0(LoCoMo 68.5%)</p>',
        )
        for html in cases:
            with self.subTest(html=html):
                self.page.set_content(body_word_break_page(html))
                res = self.page.evaluate(A9_JS)
                self.assertEqual(res["bodyWordBreaks"], [])


class BodyWordBreakGateTest(unittest.TestCase):
    def run_only_peek(self, body):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            page = root / "build" / "digest" / "example" / "index.html"
            page.parent.mkdir(parents=True)
            page.write_text(body_word_break_page(body), encoding="utf-8")
            return subprocess.run(
                [sys.executable, str(Path(__file__).with_name("verify_article_ui.py")),
                 str(root / "build"), str(root / "out"), "--path", "/digest/example/", "--only-peek"],
                capture_output=True, text=True, timeout=180,
            )

    def test_only_peek_fails_body_word_break_page_and_passes_fixed_page(self):
        bad = self.run_only_peek("""
          <p style="width:35px">30%가</p>
          <p style="width:55px">Apple II)</p>
          <p style="width:80px">2026년 12월</p>
          <div style="width:45px"><code>shortId</code></div>
        """)
        self.assertEqual(bad.returncode, 1, bad.stdout + bad.stderr)
        self.assertIn("본문 낱말", bad.stdout)
        good = self.run_only_peek("""
          <p style="width:35px"><span class="nobr">30%가</span></p>
          <p style="width:140px">가나다라마 2026년&nbsp;12월</p>
          <p style="width:80px">끝났다. 2026년</p>
        """)
        self.assertEqual(good.returncode, 0, good.stdout + good.stderr)

    def test_rest_rejects_configs_missing_body_word_break_measurements(self):
        cases = {
            "missing-config": {
                name: {"a9": {"codes": [], "bodyWordBreaks": []}}
                for name in A9_TABLE_WORD_CONFIGS if name != "narrow-light"
            },
            "missing-key": {
                name: {"a9": {"codes": []}} for name in A9_TABLE_WORD_CONFIGS
            },
        }
        for label, configs in cases.items():
            with self.subTest(label):
                with tempfile.TemporaryDirectory() as temp:
                    root = Path(temp)
                    page = root / "build" / "digest" / "example" / "index.html"
                    page.parent.mkdir(parents=True)
                    page.write_text("", encoding="utf-8")
                    saved = root / "out" / "example" / "configs.json"
                    saved.parent.mkdir(parents=True)
                    saved.write_text(json.dumps(configs), encoding="utf-8")
                    result = subprocess.run(
                        [sys.executable, str(Path(__file__).with_name("verify_article_ui.py")),
                         str(root / "build"), str(root / "out"), "--path", "/digest/example/", "--stage", "rest"],
                        capture_output=True, text=True, timeout=30,
                    )
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn("--stage configs", result.stderr)
                    self.assertNotIn("KeyError", result.stderr)


class HugoNowrapUnitsIntegrationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hugo = shutil.which("hugo")
        if not cls.hugo:
            raise unittest.SkipTest("hugo executable not found")
        cls.repo = Path(__file__).resolve().parents[1]
        cls.playwright = sync_playwright().start()
        cls.browser = cls.playwright.chromium.launch()
        cls.temp = tempfile.TemporaryDirectory()
        root = Path(cls.temp.name)
        page = root / "content" / "digest" / "nowrap-test.md"
        page.parent.mkdir(parents=True)
        page.write_text("""---
title: "nowrap test"
date: 2026-01-01
math: true
---

<p style="width:35px">30%가</p>

<p style="width:55px">Apple II)</p>

<p style="width:140px">2026년 12월</p>

<pre>30%가
2026년 12월</pre>

`30%가`

`if-else` `3x + 5 = 20` `+-+-+` `abcdefghijklmnopqrstuvwxyz`

<pre><code>block</code></pre>

<code class="math-nowrap">math</code>

60-30-10 1-1-1 2026-12-28 010-1234-5678 v1-2-3 /1-2-3/ 0.003 nats

<a href="https://example.com/a?x=1&amp;y=2">링크 30%가</a>

수식 $a 30%가 2026년 12월$ 끝

<img alt="각 단계의 <em>조직 논리</em>" height="825" src="https://img.example.com/a.png">

절반만 건설 시 \\$875B/년) ... Bloomberg의 "$3T" 표기

<p>벤치마크는 9만 2,000줄짜리</p>

<p><strong>9만</strong> 2,000줄짜리</p>

<p>9만 <strong>2,000줄짜리</strong></p>

<p><strong>9만</strong> <strong>2,000줄짜리</strong></p>

<p>2026년 12월 16일</p>

<p>모델(Opus 4.7, 12월 16일(한국</p>

<p>임상시험(Phase IV)이</p>

<p><code>av4_diet6700_heart9k_R1_sink_k24</code>(0.6781, 2.987B)</p>

<p>mem0(LoCoMo 68.5%)</p>

| 항목 | 값 |
| --- | --- |
| 짧음 | `cell` |
| 코드 | <code>av4_diet6700_heart9k_R1_sink_k24</code>(0.6781, 2.987B) |
| 모델 | mem0(LoCoMo 68.5%) |
""", encoding="utf-8")
        result = subprocess.run(
            [cls.hugo, "--source", str(cls.repo), "--contentDir", str(root / "content"),
             "--destination", str(root / "public"), "--cacheDir", str(root / "cache"),
             "--disableKinds=home,section,taxonomy,term,RSS,sitemap,404"],
            capture_output=True, text=True, timeout=120, cwd=str(cls.repo),
        )
        if result.returncode != 0:
            cls.temp.cleanup()
            cls.browser.close()
            cls.playwright.stop()
            raise AssertionError(f"hugo build failed: {result.stdout}\n{result.stderr}")
        cls.page_path = root / "public" / "digest" / "nowrap-test" / "index.html"

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.playwright.stop()
        cls.temp.cleanup()

    def setUp(self):
        self.page = self.browser.new_page(viewport={"width": 360, "height": 740})

    def tearDown(self):
        self.page.close()

    def test_hugo_nowrap_units_preserves_quoted_attribute_markup(self):
        built = self.page_path.read_text(encoding="utf-8")
        start = built.index('<div class="post-content">') + len('<div class="post-content">')
        end = built.index('</div>', start)
        content = built[start:end]
        img = '<img alt="각 단계의 <em>조직 논리</em>" height="825" src="https://img.example.com/a.png">'
        self.assertIn(img, content)
        self.assertNotIn('&lt;img', content)
        self.assertNotIn('nobr', img)

    def test_hugo_nowrap_units_does_not_double_escape_currency_quotes(self):
        built = self.page_path.read_text(encoding="utf-8")
        start = built.index('<div class="post-content">') + len('<div class="post-content">')
        end = built.index('</div>', start)
        content = built[start:end]
        self.assertIn('$875B/년)', content)
        self.assertIn('&ldquo;$3T&rdquo;', content)
        self.assertNotIn('&amp;ldquo;', content)
        self.assertNotIn('&amp;rdquo;', content)

    def test_hugo_nowrap_units_preserves_protected_markup_and_clears_body_breaks(self):
        built = self.page_path.read_text(encoding="utf-8")
        start = built.index('<div class="post-content">') + len('<div class="post-content">')
        end = built.index('</div>', start)
        content = built[start:end]
        self.assertIn('<span class="nobr">30%가</span>', content)
        self.assertIn('Apple&nbsp;II)', content)
        self.assertIn('2026년&nbsp;12월', content)

        pre = re.search(r'<pre\b[^>]*>([\s\S]*?)</pre>', content)
        self.assertIsNotNone(pre)
        self.assertIn('30%가', pre.group(1))
        self.assertIn('2026년 12월', pre.group(1))
        self.assertNotIn('nobr', pre.group(1))
        self.assertNotIn('&nbsp;', pre.group(1))

        code = re.search(r'<code\b[^>]*>([\s\S]*?)</code>', content)
        self.assertIsNotNone(code)
        self.assertEqual(code.group(1), '30%가')
        self.assertNotIn('nobr', code.group(1))
        self.assertNotIn('&nbsp;', code.group(1))

        self.assertIn('href="https://example.com/a?x=1&amp;y=2"', content)
        self.assertIn('$a 30%가 2026년 12월$', content)
        math = content[content.index('$a 30%가 2026년 12월$'):content.index('$a 30%가 2026년 12월$') + len('$a 30%가 2026년 12월$')]
        self.assertNotIn('nobr', math)
        self.assertNotIn('&nbsp;', math)

        self.page.set_content(body_word_break_page(content))
        res = self.page.evaluate(A9_JS)
        self.assertEqual(res["bodyWordBreaks"], [])

    def test_hugo_nowrap_units_joins_big_numbers_dates_bracket_words_and_wbr_after_long_code(self):
        built = self.page_path.read_text(encoding="utf-8")
        start = built.index('<div class="post-content">') + len('<div class="post-content">')
        end = built.index('</div>', start)
        content = built[start:end]
        for expected in (
            "9만&nbsp;2,000줄짜리",
            "<strong>9만</strong>&nbsp;2,000줄짜리",
            "9만&nbsp;<strong>2,000줄짜리</strong>",
            "<strong>9만</strong>&nbsp;<strong>2,000줄짜리</strong>",
            "2026년&nbsp;12월&nbsp;16일",
            "모델(Opus&nbsp;4.7,",
            "12월&nbsp;16일(한국",
            "임상시험(Phase&nbsp;IV<span class=\"nobr\">)이</span>",
            "<code>av4_diet6700_heart9k_R1_sink_k24</code><wbr>(0.6781, 2.987B)",
        ):
            self.assertIn(expected, content)
        self.assertIn("mem0(LoCoMo 68.5%)", content)
        self.assertNotIn("mem0(&nbsp;", content)
        self.assertNotIn("LoCoMo&nbsp;", content)

    def test_body_nowrap(self):
        html = self.page_path.read_text(encoding="utf-8")
        for value in ("if-else", "3x + 5 = 20", "+-+-+"):
            self.assertIn(f'<code class="nobr">{value}</code>', html)
        for fragment in ('<code>abcdefghijklmnopqrstuvwxyz</code>', '<pre><code>block</code></pre>',
                         '<code>cell</code>', '<code class="math-nowrap">math</code>',
                         '<span class="nobr">60-30-10</span> <span class="nobr">1-1-1</span>',
                         '2026-12-28 010-1234-5678 v1-2-3 /1-2-3/', '0.003&nbsp;nats'):
            self.assertIn(fragment, html)

    def test_hugo_nowrap_units_leaves_table_long_code_and_english_bracket_unchanged(self):
        built = self.page_path.read_text(encoding="utf-8")
        start = built.index('<div class="post-content">') + len('<div class="post-content">')
        end = built.index('</div>', start)
        content = built[start:end]
        table_start = content.index("<table")
        table_end = content.index("</table>", table_start)
        table = content[table_start:table_end]
        self.assertIn("<code>av4_diet6700_heart9k_R1_sink_k24</code>(0.6781, 2.987B)", table)
        self.assertNotIn("</code><wbr>", table)
        self.assertIn("mem0(LoCoMo 68.5%)", table)
        self.assertNotIn("mem0(&nbsp;", table)
        self.assertNotIn("LoCoMo&nbsp;", table)


GNM_195A45F_TABLE_1 = """
<table class="t1"><thead><tr><th>모델</th><th>백본과 입력</th><th>형식과 용량</th><th>출력</th></tr></thead><tbody>
<tr><td><strong>GLR Large</strong></td><td>ViT-L(TIPSv2), 448×448 ROI</td><td>TFLite fp32, 1.59 GB</td><td>729개 2D 좌표와 분산</td></tr>
<tr><td><strong>GLR Edge</strong></td><td>ViT Edge XXS, 448×448 ROI</td><td>TFLite fp32, 33 MB</td><td>729개 2D 좌표와 분산</td></tr>
<tr><td><strong>GMR Head</strong></td><td>ViT-L + 교차 어텐션, 252×252 ROI</td><td>TFLite fp32, 1.87 GB</td><td>정체성 253, 표정 383, 회전과 이동</td></tr>
<tr><td><strong>OpenXR Mapper</strong></td><td>경량 MLP, 383차원 표정 벡터</td><td>TFLite fp32, 2.58 MiB</td><td>68개 OpenXR 블렌드셰이프</td></tr>
</tbody></table>
"""
GNM_195A45F_TABLE_3 = """
<table class="t3"><thead><tr><th>모델</th><th>성별(여/남)</th><th>인종×성별</th><th>연령×성별</th><th>피부톤</th></tr></thead><tbody>
<tr><td><strong>GLR Edge</strong></td><td>평균 2.36 / 2.40 px</td><td>평균 2.16–2.78 px</td><td>평균 2.26–2.66 px</td><td>평균 2.25–2.87 px</td></tr>
<tr><td><strong>GLR Large</strong></td><td>평균 1.79 / 1.81 px</td><td>평균 1.64–2.05 px</td><td>평균 1.73–2.08 px</td><td>평균 1.74–2.19 px</td></tr>
<tr><td><strong>GMR Head</strong></td><td>평균 6.72 / 6.81 px</td><td>중앙 5.91–7.03 px</td><td>중앙 6.32–7.61 px</td><td>중앙 6.07–7.24 px</td></tr>
<tr><td><strong>OpenXR Mapper</strong></td><td>평균 1.38 / 1.47 mm</td><td>중앙 0.96–1.35 mm</td><td>중앙 1.06–1.31 mm</td><td>중앙 1.00–1.34 mm</td></tr>
</tbody></table>
"""
GNM_FIXED_TABLE_1 = """
<table class="t1"><thead><tr><th>모델</th><th>백본과 입력</th><th>용량</th><th>출력</th></tr></thead><tbody>
<tr><td><strong>GLR Large</strong></td><td>ViT-L(TIPSv2), 448×448&nbsp;ROI</td><td>1.59&nbsp;GB</td><td>729개 2D 좌표와 분산</td></tr>
<tr><td><strong>GLR Edge</strong></td><td>ViT Edge XXS, 448×448&nbsp;ROI</td><td>33&nbsp;MB</td><td>729개 2D 좌표와 분산</td></tr>
<tr><td><strong>GMR Head</strong></td><td>ViT-L + 교차 어텐션, 252×252&nbsp;ROI</td><td>1.87&nbsp;GB</td><td>정체성 253, 표정 383, 회전과 이동</td></tr>
<tr><td><strong>OpenXR Mapper</strong></td><td>경량 MLP, 383차원 표정 벡터</td><td>2.58&nbsp;MiB</td><td>68개 OpenXR 블렌드셰이프</td></tr>
</tbody></table>
"""
GNM_FIXED_TABLE_3 = """
<table class="t3"><thead><tr><th>모델</th><th>성별(여/남)</th><th>인종×성별</th><th>연령×성별</th><th>피부톤</th></tr></thead><tbody>
<tr><td><strong>GLR Edge</strong></td><td>2.36 / 2.40</td><td>2.16–2.78</td><td>2.26–2.66</td><td>2.25–2.87</td></tr>
<tr><td><strong>GLR Large</strong></td><td>1.79 / 1.81</td><td>1.64–2.05</td><td>1.73–2.08</td><td>1.74–2.19</td></tr>
<tr><td><strong>GMR Head</strong></td><td>6.72 / 6.81</td><td>5.91–7.03</td><td>6.32–7.61</td><td>6.07–7.24</td></tr>
<tr><td><strong>OpenXR Mapper</strong></td><td>1.38 / 1.47</td><td>0.96–1.35</td><td>1.06–1.31</td><td>1.00–1.34</td></tr>
</tbody></table>
"""


CARD2789_TABLE_CONTENT = r"""---
title: "card2789 table nowrap test"
date: 2026-01-01
math: true
---

| 항목 | 값 | 비고 |
| --- | --- | --- |
| 추가 단위 | 1,048.576 μs | 4.44 GFLOPs |
| 추가 단위 2 | 2.58 MiB | 0.24 FLOPs |
| 추가 단위 3 | 3~20 nm | 448×448 ROI |
| 날짜 | 2026-03-21~2026-05-02 | Valve GDC 2026-03 |
| 하이픈 | 1961-1997 | (shuf 1-100) |
| 하이픈 2 | Tiers 1-3 | (128-64-16) |
| 엔대시 | 2027년 7월–9월 | 2024년 3월–2025년 10월 |
| 엔대시 2 | ~1–2 GB | 약 3.1–5.0배 |
| 엔대시 3 | May 3–7 | Mar 21 – May 2 |
| 엔대시 4 | KS1–2 | Platform 1–3 |
| 곱셈 | 2,456 × 2,058 | 16GB × 8 |
| 곱셈 2 | 2,200개 스캔 × 50시점 | 1,000개 × 1,000배 |
| 비율 | $20/월 | $174B/년 |
| 비율 2 | 1명/참여자 | 약 10크레딧/회 |
| 슬래시 | 0.00% / 0.00% | 1.00× / 1.00× |
| 슬래시 2 | 21.25 / 0.799 / 0.222 | 0.117 ~ 0.705 / 0.243 ~ 0.832 |
| 슬래시 3 | 16~19 GB / 23~26 GB / 31 GB / 56 GB | +669억 / +308억 / +977억 달러 |
| 슬래시 4 | 4비트 / 6비트 / 8비트 / BF16 | 4K / 8K / 16K |
| 슬래시 5 | 1990 / 2000 / 2010 | 74.2% / 70.0% / 78.5% |
| 강조 슬래시 | <strong>48.30%</strong> / <strong>60.20%</strong> | 1턴 / 5턴 |
| 보호 코드 | `2026-05-29 $20/월 3-5` | [2026-05-29](https://example.com/2026-05-29/a-b?x=1&y=2 "2026-05-29 3-5") |
| 수식 | $37 \times (50 - 2)$ | $1-2$ |
"""


class Card2789TableNowrapIntegrationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hugo = shutil.which("hugo")
        if not cls.hugo:
            raise unittest.SkipTest("hugo executable not found")
        cls.repo = Path(__file__).resolve().parents[1]
        cls.playwright = sync_playwright().start()
        cls.browser = cls.playwright.chromium.launch()
        cls.temp = tempfile.TemporaryDirectory()
        root = Path(cls.temp.name)
        page = root / "content" / "digest" / "card2789-table-test.md"
        page.parent.mkdir(parents=True)
        page.write_text(CARD2789_TABLE_CONTENT, encoding="utf-8")
        result = subprocess.run(
            [cls.hugo, "--source", str(cls.repo), "--contentDir", str(root / "content"),
             "--destination", str(root / "public"), "--cacheDir", str(root / "cache"),
             "--disableKinds=home,section,taxonomy,term,RSS,sitemap,404"],
            capture_output=True, text=True, timeout=120, cwd=str(cls.repo),
        )
        if result.returncode != 0:
            cls.temp.cleanup()
            cls.browser.close()
            cls.playwright.stop()
            raise AssertionError(f"hugo build failed: {result.stdout}\n{result.stderr}")
        built = (root / "public" / "digest" / "card2789-table-test" / "index.html").read_text(encoding="utf-8")
        start = built.index('<div class="post-content">') + len('<div class="post-content">')
        end = built.index('</div>', start)
        cls.content = built[start:end]

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.playwright.stop()
        cls.temp.cleanup()

    def setUp(self):
        self.page = self.browser.new_page(viewport={"width": 360, "height": 740})

    def tearDown(self):
        self.page.close()

    def render_table_page(self):
        self.page.set_content(f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><style>
          body {{ margin: 0; }}
          .post-content {{ width: 320px; overflow-x: auto; font: 17px/1.6 sans-serif; word-break: keep-all; overflow-wrap: break-word; }}
          .post-content table {{ table-layout: fixed; width: 240px; border-collapse: collapse; }}
          .post-content td, .post-content th {{ padding: 0; vertical-align: top; overflow-wrap: normal; word-break: keep-all; }}
          .nobr {{ white-space: nowrap; }}
        </style></head><body><article class="post-single"><div class="post-content">{self.content}</div></article></body></html>""")

    def test_hugo_nowrap_units_clears_table_numeric_breaks(self):
        self.render_table_page()
        for width in (360, 1280):
            with self.subTest(width=width):
                self.page.set_viewport_size({"width": width, "height": 900})
                self.page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
                res = self.page.evaluate(A9_JS)
                self.assertEqual(res["tableNumericBreaks"], [])
                ov = self.page.evaluate("() => ({sw: document.documentElement.scrollWidth, iw: window.innerWidth})")
                self.assertEqual(max(0, ov["sw"] - ov["iw"]), 0)

    def test_hugo_nowrap_units_table_preserves_protected_markup(self):
        content = self.content
        code = re.search(r'<code\b[^>]*>([\s\S]*?)</code>', content)
        self.assertIsNotNone(code)
        self.assertEqual(code.group(1), '2026-05-29 $20/월 3-5')
        self.assertNotIn('nobr', code.group(1))
        self.assertIn('<a href="https://example.com/2026-05-29/a-b?x=1&amp;y=2" title="2026-05-29 3-5">', content)
        self.assertFalse(re.search(r'<[A-Za-z][^>]*<span class="nobr">', content))
        self.assertIn(r'$37 \times (50 - 2)$', content)
        self.assertIn('$1-2$', content)
        self.assertNotIn('<span class="nobr">$37', content)
        self.assertNotIn('<span class="nobr">1-2', content)
        self.assertIn('<span class="nobr"><strong>48.30%</strong> / <strong>60.20%</strong></span>', content)
        self.assertNotIn('&lt;strong&gt;', content)
        self.assertEqual(content.count('<strong>'), content.count('</strong>'))
        self.assertNotIn('@@KEEP', content)
        self.assertFalse(re.search(r'&amp;(?:nbsp|#8288|lt|gt|quot|ldquo|rdquo);', content))


def table_numeric_fixture_page(body):
    return f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><style>
      body {{ margin: 0; }}
      .post-content {{ width: 600px; font: 16px/24px sans-serif; word-break: keep-all; overflow-wrap: break-word; }}
      table {{ table-layout: fixed; border-collapse: collapse; width: max-content; }}
      td, th {{ padding: 0; vertical-align: top; }}
      .t1 td, .t1 th {{ width: 110px; }}
      .t3 td, .t3 th {{ width: 110px; }}
    </style></head><body><article class="post-single"><div class="post-content">{body}</div></article></body></html>"""


def run_only_peek_html(html):
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        page = root / "build" / "digest" / "example" / "index.html"
        page.parent.mkdir(parents=True)
        page.write_text(html, encoding="utf-8")
        return subprocess.run(
            [sys.executable, str(Path(__file__).with_name("verify_article_ui.py")),
             str(root / "build"), str(root / "out"), "--path", "/digest/example/", "--only-peek"],
            capture_output=True, text=True, timeout=180,
        )


class TableNumericBreakTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.playwright = sync_playwright().start()
        cls.browser = cls.playwright.chromium.launch()

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.playwright.stop()

    def setUp(self):
        self.page = self.browser.new_page(viewport={"width": 800, "height": 900})

    def tearDown(self):
        self.page.close()

    def render_breaks(self, inner_html, width=140, extra_css=""):
        table_css = (f"table {{ table-layout: fixed; width: {width}px; border-collapse: collapse; }}"
                     if width is not None else "table { border-collapse: collapse; }")
        self.page.set_content(f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><style>
          body {{ margin: 0; }}
          .post-content {{ font: 14px/22px monospace; word-break: keep-all; }}
          {table_css}
          td, th {{ padding: 0; vertical-align: top; }}
          span.b {{ display: inline-block; width: 100%; }}
          .nobr {{ white-space: nowrap; }}
          {extra_css}
        </style></head><body><div class="post-content">{inner_html}</div></body></html>""")
        res = self.page.evaluate(A9_JS)
        self.assertIn("tableNumericBreaks", res)
        return res["tableNumericBreaks"]

    def cell_breaks(self, cell_html, width=140, extra_css=""):
        return self.render_breaks(
            f"<table><tbody><tr><td>{cell_html}</td></tr></tbody></table>", width, extra_css)

    def parts_breaks(self, *parts):
        cell = "".join(f'<span class="b">{part}</span>' for part in parts)
        return self.cell_breaks(cell)

    def cut_breaks(self, text, width):
        extra = ".post-content{font:16px/24px monospace;word-break:normal} td{word-break:break-all;overflow-wrap:normal}"
        return self.cell_breaks(text, width, extra)

    def test_reports_numeric_separator_and_isolated_unit_line_breaks(self):
        cases = {
            "slash-after": (("평균 2.36 /", "2.40 px"), "평균 2.36 /|2.40 px"),
            "slash-unit": (("평균 100 px /", "200 px"), "평균 100 px /|200 px"),
            "slash-before": (("평균 2.36", "/ 2.40 px"), "평균 2.36|/ 2.40 px"),
            "endash-after": (("평균 2.26–", "2.66 px"), "평균 2.26–|2.66 px"),
            "endash-before": (("평균 2.26", "–2.66 px"), "평균 2.26|–2.66 px"),
            "times-after": (("448×", "448"), "448×|448"),
            "times-before": (("448", "×448"), "448|×448"),
            "hyphen-range-after": (("2.16-", "2.78 px"), "2.16-|2.78 px"),
            "hyphen-range-before": (("2.16", "-2.78 px"), "2.16|-2.78 px"),
            "unit-px": (("평균 2.16–2.78", "px"), "평균 2.16–2.78|px"),
            "unit-mm": (("평균 1.38 / 1.47", "mm"), "평균 1.38 / 1.47|mm"),
            "unit-ms": (("12", "ms"), "12|ms"),
            "unit-GB": (("1.59", "GB"), "1.59|GB"),
            "unit-MB": (("500", "MB"), "500|MB"),
            "unit-MiB": (("2.58", "MiB"), "2.58|MiB"),
            "unit-ROI": (("448×448", "ROI"), "448×448|ROI"),
        }
        for label, (parts, expected) in cases.items():
            with self.subTest(label):
                hits = self.parts_breaks(*parts)
                self.assertTrue(hits, label)
                self.assertTrue(any(expected in hit for hit in hits), (label, expected, hits))

    def test_reports_numeric_half_cuts(self):
        cases = {
            "2.36-width30": ("2.36", 30, "2.3|6"),
            "2.36-width20": ("2.36", 20, "2.|36"),
            "1,000-width30": ("1,000", 30, "1,0|00"),
            "1,000-width20": ("1,000", 20, "1,|000"),
        }
        for label, (text, width, expected) in cases.items():
            with self.subTest(label):
                hits = self.cut_breaks(text, width)
                self.assertTrue(hits, label)
                self.assertTrue(any(expected in hit for hit in hits), (label, expected, hits))

    def test_a9_checks_fails_on_table_numeric_breaks(self):
        hits = self.parts_breaks("평균 2.36 /", "2.40 px")
        self.assertTrue(hits)
        configs = {
            name: {"a9": {"codes": [], "tableNumericBreaks": hits, "bodyWordBreaks": []}}
            for name in A9_TABLE_WORD_CONFIGS
        }
        failures = [entry for entry in a9_checks("/p/", configs) if not entry["ok"]]
        self.assertEqual(len(failures), len(A9_TABLE_WORD_CONFIGS))
        for entry in failures:
            self.assertIn("표 칸 수치와 단위 줄바꿈", entry["detail"])
            self.assertIn(hits[0], entry["detail"])

    def test_false_positive_boundaries_pass(self):
        cases = {
            "parallel": ("설계 /", "구현"),
            "slash-parallel": ("읽기/", "쓰기"),
            "dash-parallel": ("항목 –", "설명"),
            "english-hyphen": ("real-", "time"),
            "non-numeric-unit": ("모델 입력", "ROI 추출"),
            "non-numeric-unit-short": ("단위", "px"),
            "unit-prefix-msg": ("3", "msg"),
            "unit-prefix-model": ("2", "model"),
            "unit-prefix-roi": ("2.5", "ROI분석"),
            "model-hyphen": ("Qwen3.5-", "4B"),
            "model-slash": ("Qwen3-30B /", "Mixtral"),
            "hash-slash": ("6c8b7a1 /", "9304cc5"),
            "product-slash": ("Forza 6 /", "RE Requiem"),
            "quantized-slash": ("Qwen3 0.6B /", "Llama 3 1B"),
            "period-word": ("(Next Fest)2", "기간에 데모 화제,"),
            "slash-korean-prose": ("1.0초에 교차 /", "다음"),
            "long-prose-slash": ("IT 지원 등 채용 확대 10곳 /", "전체의 3분의 2"),
            "long-formula-times": ("기술 인력 500명 ×", "총보상 17만"),
            "long-label-slash": ("+29.5% 전년 동기 /", "+57.5% 2024 대비"),
            "formula-start-times": ("성공률 33%", "× 매출 기여 0.5%"),
            "spaced-en-dash-date": ("Baseline (Mar 21 –", "May 2)"),
        }
        for label, parts in cases.items():
            with self.subTest(label):
                self.assertEqual(self.parts_breaks(*parts), [], label)
        for cell in ("1.59<br>GB", "2.36 /<br>2.40", "평균 2.16–2.78<br>px"):
            with self.subTest("br", cell=cell):
                self.assertEqual(self.cell_breaks(cell), [], cell)
        self.assertEqual(self.cell_breaks("1차 2024 2차 2025", width=80), [])

    def test_skips_excluded_elements_hidden_cells_and_fixed_cells(self):
        inner = """
          <table><tbody>
            <tr><td><code><span class="b">2.36 /</span><span class="b">2.40 px</span></code></td></tr>
            <tr><td><a href="https://example.com/x"><span class="b">2.36 /</span><span class="b">2.40 px</span></a></td></tr>
            <tr><td><span class="katex"><span class="b">2.36 /</span><span class="b">2.40 px</span></span></td></tr>
            <tr><td style="display:none"><span class="b">2.36 /</span><span class="b">2.40 px</span></td></tr>
          </tbody></table>
          <div class="table-header-clone"><table><tbody>
            <tr><td><span class="b">2.36 /</span><span class="b">2.40 px</span></td></tr>
          </tbody></table></div>
          <table><tbody><tr>
            <td style="width:110px">448×448&nbsp;ROI</td>
            <td style="width:80px">1.59&nbsp;GB</td>
            <td style="width:90px"><span class="nobr">2.36 / 2.40 px</span></td>
            <td style="width:90px"><span class="nobr">2.16–2.78 mm</span></td>
          </tr></tbody></table>
        """
        self.assertEqual(self.render_breaks(inner, width=None), [])

    def test_table_numeric_breaks_ignores_footnote_sup(self):
        extra_css = ".post-content { font: 17px/1.6 sans-serif; }"
        cases = [
            '계를 완성한다<sup id="fnref:1"><a href="#fn:1" class="footnote-ref" role="doc-noteref">1</a></sup>.',
            '30.6ms<sup id="fnref1:14"><a href="#fn:14" class="footnote-ref" role="doc-noteref">14</a></sup>, 원본 1',
        ]
        for cell in cases:
            with self.subTest(cell=cell[:24]):
                self.assertEqual(self.cell_breaks(cell, width=400, extra_css=extra_css), [])


class TableNumericBreakGateTest(unittest.TestCase):
    def test_only_peek_fails_gnm_195a45f_fixture_and_passes_fixed_fixture(self):
        bad = run_only_peek_html(table_numeric_fixture_page(GNM_195A45F_TABLE_1 + GNM_195A45F_TABLE_3))
        self.assertEqual(bad.returncode, 1, bad.stdout + bad.stderr)
        self.assertIn("표 칸 수치와 단위 줄바꿈", bad.stdout)
        good = run_only_peek_html(table_numeric_fixture_page(GNM_FIXED_TABLE_1 + GNM_FIXED_TABLE_3))
        self.assertEqual(good.returncode, 0, good.stdout + good.stderr)

    def test_rest_rejects_configs_missing_table_numeric_breaks(self):
        configs = {
            name: {"a9": {"codes": [], "bodyWordBreaks": []}}
            for name in A9_TABLE_WORD_CONFIGS
        }
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            page = root / "build" / "digest" / "example" / "index.html"
            page.parent.mkdir(parents=True)
            page.write_text("", encoding="utf-8")
            saved = root / "out" / "example" / "configs.json"
            saved.parent.mkdir(parents=True)
            saved.write_text(json.dumps(configs), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(Path(__file__).with_name("verify_article_ui.py")),
                 str(root / "build"), str(root / "out"), "--path", "/digest/example/", "--stage", "rest"],
                capture_output=True, text=True, timeout=30,
            )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--stage configs", result.stderr)
        self.assertNotIn("KeyError", result.stderr)


class GnmPredictionCommitRegressionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hugo = shutil.which("hugo")
        cls.repo = Path(__file__).resolve().parents[1]

    def build_and_peek(self, commit, temp, legacy_layout=False):
        root = Path(temp)
        shown = subprocess.run(
            ["git", "-C", str(self.repo), "show", f"{commit}:content/digest/gnm-prediction.md"],
            capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(shown.returncode, 0, shown.stderr)
        content = root / "content" / "digest" / "gnm-prediction.md"
        content.parent.mkdir(parents=True)
        content.write_text(shown.stdout, encoding="utf-8")
        cmd = [self.hugo, "--source", str(self.repo), "--contentDir", str(root / "content"),
               "--destination", str(root / "public"), "--cacheDir", str(root / "cache"),
               "--disableKinds=home,RSS,sitemap,404"]
        if legacy_layout:
            layout = root / "layouts"
            shutil.copytree(self.repo / "layouts", layout)
            (layout / "partials" / "typography" / "nowrap-units.html").write_text("{{- return . -}}", encoding="utf-8")
            cmd += ["--layoutDir", str(layout)]
        built = subprocess.run(cmd, capture_output=True, text=True, timeout=120, cwd=str(self.repo))
        self.assertEqual(built.returncode, 0, built.stdout + built.stderr)
        return subprocess.run(
            [sys.executable, str(Path(__file__).with_name("verify_article_ui.py")),
             str(root / "public"), str(root / "out"), "--path", "/digest/gnm-prediction/", "--only-peek"],
            capture_output=True, text=True, timeout=180,
        )

    def test_195a45f_gnm_fails_and_head_passes(self):
        if not self.hugo:
            self.skipTest("hugo executable not found")
        exists = subprocess.run(
            ["git", "-C", str(self.repo), "cat-file", "-e", "195a45f:content/digest/gnm-prediction.md"],
            capture_output=True,
        )
        if exists.returncode != 0:
            self.skipTest("195a45f gnm-prediction.md unavailable")
        with tempfile.TemporaryDirectory() as temp:
            old = self.build_and_peek("195a45f", temp, legacy_layout=True)
        with tempfile.TemporaryDirectory() as temp:
            head = self.build_and_peek("HEAD", temp)
        old_a9 = [line for line in old.stdout.splitlines() if line.startswith("A9 FAIL ")]
        head_a9 = [line for line in head.stdout.splitlines() if line.startswith("A9 FAIL ")]
        self.assertTrue(
            any("표 칸 수치와 단위 줄바꿈" in line for line in old_a9),
            old.stdout + old.stderr,
        )
        self.assertEqual(head_a9, [], head.stdout + head.stderr)


if __name__ == '__main__':
    unittest.main()
