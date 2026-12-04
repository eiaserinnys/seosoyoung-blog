import unittest

from verify_article_ui import peek_ops_markdown


def peek_ops(source_has_dollar, katex):
    step = {"hidden": False, "expanded": "true", "docOverflow": 0, "katex": katex, "scrollY": 120}
    return {
        "slug": "sample",
        "sourceHasDollar": source_has_dollar,
        "focus": {"afterOpen": {"isButton": True}, "tabIn": {"inPanel": True, "cls": "go"},
                  "tabBack": {"isButton": True}, "afterClose": {"isButton": True},
                  "collapsedHidden": True, "tabClosed": {"inPanel": False}},
        "narrow360": {"docOverflow": 0, "panelOverflow": 0, "katexCount": katex, "katexOutside": 0},
        "loading": {"busy": True, "text": "불러오는 중", "hasDollar": False, "katexAfter": katex},
        "cssHold": {"busy": True, "katexCount": 0, "after": {"katexCount": katex, "visibleMathml": 0}},
        "peekFetchFail": {"hasLink": True, "inSummary": True, "busy": False, "linkText": "전문 읽기",
                          "noteText": "요약을 불러오지 못했습니다", "retryLoaded": True},
        "katexLoadFail": {"katexCount": 0, "visibleMathml": 0, "textLength": 200, "hasGo": True},
        "resize": {"wide": dict(step), "narrow": dict(step), "wideAgain": dict(step)},
    }


def judge(source_has_dollar, katex):
    text, ok = peek_ops_markdown(peek_ops(source_has_dollar, katex), "command", "out", "true")
    rows = {cells[1].strip(): cells[2].strip()
            for cells in (line.split("|") for line in text.splitlines() if line.startswith("| 1"))}
    return ok, [rows[number] for number in ("13", "16", "18")]


class PeekOpsMarkdownTest(unittest.TestCase):
    def test_summary_without_math_passes_without_katex(self):
        self.assertEqual(judge(False, 0), (True, ["통과", "통과", "통과"]))

    def test_summary_with_math_fails_without_katex(self):
        self.assertEqual(judge(True, 0), (False, ["실패", "실패", "실패"]))

    def test_summary_with_math_passes_with_katex(self):
        self.assertEqual(judge(True, 2), (True, ["통과", "통과", "통과"]))


if __name__ == "__main__":
    unittest.main()
