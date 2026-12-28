"""A9/A10/A11 measurements for verify_article_ui.py (card #1177).

A9: table inline code mid-word breaks, measured per character with Range rects.
A10: inline math punctuation orphan, measured with Range rect tops.
A11: math bounds and wide table overflow.

Both measurements run identically on the 9b8f1de build and the new build.
A10 does not depend on `.math-nowrap`; it reads the rendered math box that
KaTeX auto-render leaves in place.
"""
import re

A9_JS = r"""
() => {
  const wrappers = [...document.querySelectorAll('.post-content .table-scroll')];
  const codes = [...document.querySelectorAll('.post-content table :not(pre) > code')].filter(c => !c.closest('.table-header-clone')).map((c, i) => {
    const wrap = c.closest('.table-scroll');
    const cs = getComputedStyle(c);
    const cell = c.closest('td,th');
    const breaks = [];
    let lastTop = null;
    let prevChar = '';
    let skippedSpace = false;
    const walker = document.createTreeWalker(c, NodeFilter.SHOW_TEXT);
    let node;
    while ((node = walker.nextNode())) {
      for (let k = 0; k < node.data.length; k++) {
        const ch = node.data[k];
        const range = document.createRange();
        range.setStart(node, k);
        range.setEnd(node, k + 1);
        const rects = range.getClientRects();
        if (!rects.length) continue;
        const top = Math.round(rects[0].top);
        if (!ch.trim()) {
          if (lastTop !== null) skippedSpace = true;
          continue;
        }
        if (lastTop !== null && top > lastTop + 4) {
          breaks.push({
            prev: prevChar,
            ch: ch,
            skippedSpace: skippedSpace,
            midWord: /[A-Za-z0-9_]/.test(prevChar) && /[A-Za-z0-9_]/.test(ch) && !skippedSpace,
          });
        }
        lastTop = top;
        prevChar = ch;
        skippedSpace = false;
      }
    }
    return {
      i: i,
      table: wrap ? wrappers.indexOf(wrap) + 1 : null,
      overflowing: wrap ? wrap.classList.contains('is-overflowing') : null,
      text: c.textContent.slice(0, 120),
      lines: c.getClientRects().length,
      overflowWrap: cs.overflowWrap,
      wordBreak: cs.wordBreak,
      cellWhiteSpace: cell ? getComputedStyle(cell).whiteSpace : null,
      breaks: breaks,
      midWord: breaks.filter((b) => b.midWord).length,
    };
  });
  const loneCharCells = [];
  const durationBreaks = [];
  wrappers.forEach((wrap, ti) => {
    const table = wrap.querySelector(':scope > table');
    if (!table) return;
    [...table.querySelectorAll('th, td')].forEach((cell) => {
      const items = [];
      const walker = document.createTreeWalker(cell, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT);
      let node;
      while ((node = walker.nextNode())) {
        if (node.nodeType === Node.ELEMENT_NODE) {
          if (node.classList.contains('katex')) {
            const html = node.querySelector('.katex-html');
            const text = (html ? html.textContent : node.textContent).replace(/\s+/g, '');
            const rect = node.getBoundingClientRect();
            if (text && rect.width > 0 && rect.height > 0) {
              items.push({top: rect.top, bottom: rect.bottom, text});
            }
          }
          continue;
        }
        const parent = node.parentElement;
        if (!parent || parent.closest('.katex, script, style, svg')) continue;
        for (let k = 0; k < node.data.length; k++) {
          const ch = node.data[k];
          if (!ch.trim()) continue;
          const range = document.createRange();
          range.setStart(node, k);
          range.setEnd(node, k + 1);
          const rects = range.getClientRects();
          if (!rects.length) continue;
          items.push({top: rects[0].top, bottom: rects[0].bottom, text: ch});
        }
      }
      const lines = [];
      for (const item of items) {
        const mid = (item.top + item.bottom) / 2;
        const line = lines.find((l) => Math.abs(mid - l.mid) <= 9);
        if (line) {
          line.text += item.text;
        } else {
          lines.push({mid, text: item.text});
        }
      }
      if (lines.length > 1) {
        const lone = lines
          .filter((l) => l.text.length === 1 && !/[가-힣ㄱ-ㅎㅏ-ㅣ.,:;!?()\[\]]/.test(l.text))
          .map((l) => l.text);
        if (lone.length) {
          loneCharCells.push({
            table: ti + 1,
            text: cell.textContent.trim().slice(0, 48),
            lines: lines.map((l) => l.text),
            lone,
          });
        }
        const splitDuration = lines.some((l, idx) => idx + 1 < lines.length && (
          (/\d+시간$/.test(l.text) && /^\d+분/.test(lines[idx + 1].text))
          || (/약$/.test(l.text) && /^\d+시간/.test(lines[idx + 1].text))
        ));
        if (splitDuration) {
          durationBreaks.push({
            table: ti + 1,
            text: cell.textContent.trim().slice(0, 48),
            lines: lines.map((l) => l.text),
          });
        }
      }
    });
  });
  const bracketBreaks = [];
  const root = document.querySelector('.post-content');
  if (root) {
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode(n) {
        if (!n.parentElement || n.parentElement.closest('pre, svg, code, script, style, .katex-mathml, .table-header-clone')) {
          return NodeFilter.FILTER_REJECT;
        }
        return /[<>〈〉]/.test(n.nodeValue) ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT;
      }
    });
    let n;
    while ((n = walker.nextNode())) {
      const t = n.nodeValue;
      for (let i = 0; i < t.length; i++) {
        const ch = t[i];
        if (!'<>〈〉'.includes(ch)) continue;
        const r = document.createRange();
        r.setStart(n, i);
        r.setEnd(n, i + 1);
        const a = r.getClientRects()[0];
        if (!a) continue;
        const j = (ch === '<' || ch === '〈') ? i + 1 : i - 1;
        if (j < 0 || j >= t.length || /\s/.test(t[j])) continue;
        const r2 = document.createRange();
        r2.setStart(n, j);
        r2.setEnd(n, j + 1);
        const b = r2.getClientRects()[0];
        if (!b) continue;
        if (Math.abs(a.top - b.top) > 4) {
          bracketBreaks.push(t.slice(Math.max(0, i - 8), i + 8));
        }
      }
    }
  }
  const dateBreaks = [];
  if (root) {
    const isoDateRe = /\d{4}[-‑]\d{2}[-‑]\d{2}/g;
    const koTableDateRe = /(?:\d{4}년[ \u00a0]+)?\d{1,2}월[ \u00a0]+\d{1,2}일/g;
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode(n) {
        if (!n.parentElement || n.parentElement.closest('pre, svg, code, script, style, .katex-mathml, .table-header-clone')) {
          return NodeFilter.FILTER_REJECT;
        }
        if (/\d{4}[-‑]\d{2}[-‑]\d{2}/.test(n.nodeValue)) {
          return NodeFilter.FILTER_ACCEPT;
        }
        if (n.parentElement.closest('td, th') && /(?:\d{4}년[ \u00a0]+)?\d{1,2}월[ \u00a0]+\d{1,2}일/.test(n.nodeValue)) {
          return NodeFilter.FILTER_ACCEPT;
        }
        return NodeFilter.FILTER_REJECT;
      }
    });
    let n;
    const checkDateRe = (node, re) => {
      re.lastIndex = 0;
      let m;
      while ((m = re.exec(node.nodeValue))) {
        const r = document.createRange();
        r.setStart(node, m.index);
        r.setEnd(node, m.index + m[0].length);
        const rects = [...r.getClientRects()].filter(x => x.width > 0);
        const tops = new Set(rects.map(x => Math.round(x.top)));
        if (tops.size > 1) {
          dateBreaks.push(node.nodeValue.slice(Math.max(0, m.index - 15), m.index + m[0].length + 5));
        }
      }
    };
    while ((n = walker.nextNode())) {
      checkDateRe(n, isoDateRe);
      if (n.parentElement.closest('td, th')) {
        checkDateRe(n, koTableDateRe);
      }
    }
  }
  const hashBreaks = [];
  if (root) {
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode(n) {
        if (!n.parentElement || n.parentElement.closest('pre, svg, script, style, .katex-mathml, .table-header-clone')) {
          return NodeFilter.FILTER_REJECT;
        }
        return /#[\u2060]?[\uAC00-\uD7A3A-Za-z]+/.test(n.nodeValue) ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT;
      }
    });
    let n;
    const hashRe = /#[\u2060]?[\uAC00-\uD7A3A-Za-z]+/g;
    while ((n = walker.nextNode())) {
      hashRe.lastIndex = 0;
      let m;
      while ((m = hashRe.exec(n.nodeValue))) {
        const r = document.createRange();
        r.setStart(n, m.index);
        r.setEnd(n, m.index + m[0].length);
        const rects = [...r.getClientRects()].filter(x => x.width > 0);
        const tops = new Set(rects.map(x => Math.round(x.top)));
        if (tops.size > 1) {
          hashBreaks.push(m[0].replace('\u2060', ''));
        }
      }
    }
  }
  const pres = [...document.querySelectorAll('.post-content pre')].map((p, i) => ({
    i: i + 1,
    clientWidth: p.clientWidth,
    scrollWidth: p.scrollWidth,
    over: +(p.scrollWidth - p.clientWidth).toFixed(1),
    text: p.textContent.trim().slice(0, 60),
  }));
  const headingBreaks = [];
  for (const el of document.querySelectorAll('article h1, .post-content h2, .post-content h3')) {
    if (el.closest('.katex')) continue;
    const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    const chars = [];
    let n;
    while ((n = walker.nextNode())) {
      if (n.parentElement && n.parentElement.closest('.katex, script, style')) continue;
      for (let i = 0; i < n.data.length; i++) {
        const r = document.createRange();
        r.setStart(n, i);
        r.setEnd(n, i + 1);
        const rects = r.getClientRects();
        if (!rects.length) continue;
        chars.push({c: n.data[i], top: Math.round(rects[0].top)});
      }
    }
    for (let i = 1; i < chars.length; i++) {
      if (chars[i].top > chars[i - 1].top + 4) {
        const prev = chars[i - 1].c, next = chars[i].c;
        if (/\s/.test(prev) || /\s/.test(next)) continue;
        const ctx = chars.slice(Math.max(0, i - 12), i).map(x => x.c).join('') + '⏎' + chars.slice(i, i + 10).map(x => x.c).join('');
        headingBreaks.push(ctx);
      }
    }
  }
  const productBreaks = [];
  const prodRoots = [...new Set(document.querySelectorAll('h1.post-title, .post-lead, .post-content, aside.sidenote, .post-content .footnotes, .footnotes'))];
  const prodRe = /\b[A-Za-z][A-Za-z0-9.]*(?:[-‑][A-Za-z0-9./]+)+\b/g;
  for (const r of prodRoots) {
    if (r.closest('.table-header-clone')) continue;
    const vis = r.getBoundingClientRect();
    if (vis.width === 0 && vis.height === 0) continue;
    const walker = document.createTreeWalker(r, NodeFilter.SHOW_TEXT, {
      acceptNode(n) {
        if (!n.parentElement || n.parentElement.closest('pre, svg, code, script, style, a[href^="http"], .katex-mathml, .table-header-clone')) {
          return NodeFilter.FILTER_REJECT;
        }
        return prodRe.test(n.nodeValue) ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT;
      }
    });
    let n;
    while ((n = walker.nextNode())) {
      prodRe.lastIndex = 0;
      let m;
      while ((m = prodRe.exec(n.nodeValue))) {
        if (!/\d/.test(m[0]) || m[0].length > 24) continue;
        const rg = document.createRange();
        rg.setStart(n, m.index);
        rg.setEnd(n, m.index + m[0].length);
        const rects = [...rg.getClientRects()].filter(x => x.width > 0);
        const tops = new Set(rects.map(x => Math.round(x.top)));
        if (tops.size > 1) {
          const where = n.parentElement.closest('h1.post-title') ? 'title' : (n.parentElement.closest('.post-lead') ? 'lead' : (n.parentElement.closest('table') ? 'table' : (n.parentElement.closest('.footnotes') ? 'footnote' : (n.parentElement.closest('aside.sidenote') ? 'sidenote' : 'body'))));
          productBreaks.push(`${where}:${m[0]}`);
        }
      }
    }
  }
  const tildeResidues = [];
  if (root) {
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode(n) {
        if (!n.parentElement || n.parentElement.closest('pre, svg, code, script, style, .katex-mathml, .table-header-clone')) {
          return NodeFilter.FILTER_REJECT;
        }
        return n.nodeValue.includes('\\~') ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT;
      }
    });
    let n;
    while ((n = walker.nextNode())) {
      tildeResidues.push(n.nodeValue.trim().slice(0, 60));
    }
  }
  const affixBreaks = [];
  wrappers.forEach((wrap, ti) => {
    const table = wrap.querySelector(':scope > table');
    if (!table) return;
    const walker = document.createTreeWalker(table, NodeFilter.SHOW_TEXT, {
      acceptNode(n) {
        if (!n.parentElement || n.parentElement.closest('pre, svg, code, script, style, .katex, .table-header-clone')) {
          return NodeFilter.FILTER_REJECT;
        }
        return /(?:^|[\s(,\[])[-‑][A-Za-z]{2,}/.test(n.nodeValue) ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT;
      }
    });
    let n;
    const affixRe = /(^|[\s(,\[])([-‑])([A-Za-z]{2,})/g;
    while ((n = walker.nextNode())) {
      affixRe.lastIndex = 0;
      let m;
      while ((m = affixRe.exec(n.nodeValue))) {
        const dashIdx = m.index + m[1].length;
        const rDash = document.createRange();
        rDash.setStart(n, dashIdx);
        rDash.setEnd(n, dashIdx + 1);
        const rChar = document.createRange();
        rChar.setStart(n, dashIdx + 1);
        rChar.setEnd(n, dashIdx + 2);
        const bDash = rDash.getClientRects()[0];
        const bChar = rChar.getClientRects()[0];
        if (!bDash || !bChar) continue;
        if (Math.abs(bDash.top - bChar.top) > 4) {
          affixBreaks.push({
            table: ti + 1,
            token: m[2] + m[3],
            snippet: n.nodeValue.slice(Math.max(0, dashIdx - 6), dashIdx + m[2].length + m[3].length + 6),
          });
        }
      }
    }
  });
  const commonUnitCore = '시간|년|월|일|시|분|초|%|원|억|만|조|천|백|배|차|호|기|판|개|명|건|편|회|장|절|쪽|대|종|곳|층|점|위|등|단계|세대|표준편차|이상|미만|이하|초과|남짓|가량|쯤|mm|cm|m|km|mg|g|kg|ms|s|Hz|kHz|MHz|GHz|KB|MB|GB|TB|PB|B|K|M|T|px|pt|em|rem|fps|W|kW|MW|V|mV|A|mA|dB|USD|KRW|EUR|GBP|JPY|bit|bits|tok|tokens|x';
  const unitSuffix = '에서|에는|에도|으로|부터|까지|처럼|보다|만큼|이나|라도|에|의|은|는|이|가|을|를|과|와|로|도|만|나|다|까|서|요|씩|째|대|간|안|밖|당|쯤|[()\\[\\]{}.,!?:;…」』”’]';
  const tableUnitCore = commonUnitCore + '|KiB|MiB|GiB|TiB|ROI|ns|µs|μs|us|nm|µm|μm|bps|Kbps|Mbps|Gbps|FLOPs|GFLOPs|TFLOPs|TOPS';
  const tableUnitToken = new RegExp('^(?:' + tableUnitCore + ')(?:' + unitSuffix + ')*$');
  const tableNumericPattern = /^[±+\-−~$]*(?:\d(?:[\d.,]*\d)?|\.\d+)%?(?:(?:[~–\-×→])(?:\d(?:[\d.,]*\d)?|\.\d+)%?)*(?:[A-Za-zµμ]+|[가-힣]+)?×?$/;
  const tableNumericBody = /^(?:\d(?:[\d.,]*\d)?|\.\d+)%?(?:(?:[~–\-×→])(?:\d(?:[\d.,]*\d)?|\.\d+)%?)*([A-Za-zµμ]+|[가-힣]+)?$/;
  const tableTrimToken = (raw) => raw.replace(/^[(\[{「『“‘]+/, '').replace(/[)\]},.;:!?…」』”’]+$/, '');
  const tableNumericToken = (raw) => {
    const matchToken = (value) => {
      const token = tableTrimToken(value);
      if (!token || !tableNumericPattern.test(token)) return false;
      const base = token.endsWith('×') ? token.slice(0, -1) : token;
      const body = base.replace(/^[±+\-−~$]*/, '');
      const match = body.match(tableNumericBody);
      if (!match) return false;
      const suffix = match[1] || '';
      return !suffix || /^[가-힣]+$/.test(suffix) || tableUnitToken.test(suffix)
        || (suffix === 'p' && body.includes('%'));
    };
    if (matchToken(raw)) return true;
    const paren = raw.match(/[(\[{「『“‘]([^(\[{「『“‘]*)$/);
    return Boolean(paren) && matchToken(paren[1]);
  };
  const tableLineNumericBefore = (line, allowWord) => {
    const words = line.slice(0, -1).trimEnd().split(/\s+/);
    if (!words[0]) return false;
    if (tableNumericToken(words[words.length - 1])) return true;
    if (words.length < 2) return false;
    const last = tableTrimToken(words[words.length - 1]);
    return tableNumericToken(words[words.length - 2])
      && (tableUnitToken.test(last) || (allowWord && /^[가-힣]+$/.test(last)));
  };
  const tableLineStartsLatin = (line) => {
    const first = tableTrimToken((line.trim().split(/\s+/)[0]) || '');
    return /^[A-Za-z]/.test(first) && !tableUnitToken.test(first);
  };
  const tableWordBreaks = [];
  for (const cell of document.querySelectorAll('.post-content td, .post-content th')) {
    if (cell.closest('.table-header-clone')) continue;
    const chars = [];
    const cellWalker = document.createTreeWalker(cell, NodeFilter.SHOW_TEXT | NodeFilter.SHOW_ELEMENT);
    let textNode;
    while ((textNode = cellWalker.nextNode())) {
      if (textNode.nodeType === 1) {
        if (textNode.tagName === 'BR') chars.push({c: '\n', top: null});
        continue;
      }
      const skipped = textNode.parentElement.closest('code, pre, a[href^="http"], .katex, script, style, svg');
      for (let k = 0; k < textNode.length; k++) {
        if (skipped) { chars.push({c: ' ', top: null}); continue; }
        const range = document.createRange();
        range.setStart(textNode, k);
        range.setEnd(textNode, k + 1);
        const rect = range.getClientRects()[0];
        chars.push({c: textNode.data[k], top: rect ? rect.top : null});
      }
    }
    for (let k = 1; k < chars.length; k++) {
      const prev = chars[k - 1], next = chars[k];
      if (prev.top === null || next.top === null || next.top - prev.top <= 4) continue;
      if (/\s/.test(prev.c) || /\s/.test(next.c)) continue;
      if (!/[가-힣]/.test(next.c) || !/[0-9%)a-zA-Z.가-힣]/.test(prev.c)) continue;
      const before = chars.slice(Math.max(0, k - 8), k).map((x) => x.c).join('');
      const after = chars.slice(k, k + 6).map((x) => x.c).join('');
      tableWordBreaks.push(before + '|' + after);
    }
  }
  const tableNumericBreaks = [];
  const tableNumericSkip = 'code, pre, a[href^="http"], .katex, .katex-mathml, script, style, svg, sup[id^="fnref"], a.footnote-ref, a.footnote-backref, sup.sn-marker';
  for (const cell of document.querySelectorAll('.post-content td, .post-content th')) {
    if (cell.closest('.table-header-clone')) continue;
    const cs = getComputedStyle(cell);
    if (cs.display === 'none' || cs.visibility === 'hidden' || cs.visibility === 'collapse') continue;
    const cr = cell.getBoundingClientRect();
    if (cr.width === 0 || cr.height === 0) continue;
    const segments = [];
    let seg = [];
    const cut = () => {
      if (seg.length) {
        segments.push(seg);
        seg = [];
      }
    };
    const addText = (node) => {
      const parent = node.parentElement;
      if (!parent || parent.closest(tableNumericSkip)) return;
      for (let k = 0; k < node.data.length; k++) {
        const ch = node.data[k];
        if (ch === '\u2060') continue;
        const range = document.createRange();
        range.setStart(node, k);
        range.setEnd(node, k + 1);
        const rects = range.getClientRects();
        if (!rects.length) continue;
        seg.push({c: ch, top: rects[0].top});
      }
    };
    const walk = (node) => {
      if (node.nodeType === Node.TEXT_NODE) {
        addText(node);
        return;
      }
      if (node.nodeType !== Node.ELEMENT_NODE) return;
      const el = node;
      if (el !== cell) {
        if (el.tagName === 'BR' || el.matches(tableNumericSkip)) {
          cut();
          return;
        }
        const st = getComputedStyle(el);
        if (st.display === 'none') return;
        if (st.visibility === 'hidden' || st.visibility === 'collapse') {
          cut();
          return;
        }
        const block = st.display !== 'contents' && !st.display.startsWith('inline');
        if (block) cut();
        for (const child of el.childNodes) walk(child);
        if (block) cut();
        return;
      }
      for (const child of el.childNodes) walk(child);
    };
    walk(cell);
    cut();
    for (const chars of segments) {
      for (let k = 1; k < chars.length; k++) {
        const prev = chars[k - 1], next = chars[k];
        if (next.top - prev.top <= 4) continue;
        if (/\s/.test(prev.c) || /\s/.test(next.c)) continue;
        let hit = false;
        if (/\d/.test(prev.c) && /[0-9.,%]/.test(next.c)) hit = true;
        else if (/[.,]/.test(prev.c) && k >= 2 && /\d/.test(chars[k - 2].c) && /\d/.test(next.c)) hit = true;
        else if (/\d/.test(prev.c) && next.c === '×') hit = true;
        else if (prev.c === '×' && /\d/.test(next.c)) hit = true;
        if (hit) {
          const ctx = chars.slice(Math.max(0, k - 8), k).map((x) => x.c).join('') + '|' + chars.slice(k, k + 6).map((x) => x.c).join('');
          tableNumericBreaks.push(ctx);
        }
      }
      const lines = [];
      for (const item of chars) {
        const line = lines.find((l) => Math.abs(item.top - l.top) <= 4);
        if (line) line.text += item.c;
        else lines.push({top: item.top, text: item.c});
      }
      const nonEmpty = lines
        .map((l) => ({top: l.top, text: l.text.replace(/\u00a0/g, ' ').trim()}))
        .filter((l) => l.text.length > 0);
      for (let i = 0; i + 1 < nonEmpty.length; i++) {
        const a = nonEmpty[i].text, b = nonEmpty[i + 1].text;
        let hit = false;
        if (a.endsWith('/')) {
          const first = (b.trim().split(/\s+/)[0]) || '';
          if (/\s\/$/.test(a)) {
            if (tableLineNumericBefore(a)
              && (tableNumericToken(first) || tableUnitToken.test(first))) hit = true;
          } else if (tableLineNumericBefore(a) && !tableLineStartsLatin(b)) {
            hit = true;
          }
        } else if (a.endsWith('×')) {
          const first = (b.trim().split(/\s+/)[0]) || '';
          if (/\s×$/.test(a)) {
            if (tableLineNumericBefore(a, true)
              && (tableNumericToken(first) || /^x\d/i.test(first))) hit = true;
          } else if (tableLineNumericBefore(a, true) || tableNumericToken(first)) {
            hit = true;
          }
        } else if (a.endsWith('–')) {
          const first = (b.trim().split(/\s+/)[0]) || '';
          if (/\s–$/.test(a)) {
            if (tableLineNumericBefore(a, true) && tableNumericToken(first)) hit = true;
          } else if (tableLineNumericBefore(a, true) || tableNumericToken(first)) {
            hit = true;
          }
        }
        if (!hit && a.endsWith('-')) {
          const words = a.slice(0, -1).trimEnd().split(/\s+/);
          const first = (b.trim().split(/\s+/)[0]) || '';
          if (tableNumericToken(words[words.length - 1]) && tableNumericToken(first)) hit = true;
        }
        if (!hit && /\d%?$/.test(a)) {
          const words = a.split(/\s+/);
          if (tableNumericToken(words[words.length - 1])) {
            if (b.startsWith('/')) {
              if (!tableLineStartsLatin(b.slice(1))) hit = true;
            } else if (b.startsWith('–')) {
              if (/\d/.test(b)) hit = true;
            } else if (b.startsWith('×')) {
              if (/^×\s*(?:\d|x\d)/i.test(b)) hit = true;
            } else if (/^-\d/.test(b)) {
              hit = true;
            }
          }
        }
        if (hit) {
          tableNumericBreaks.push(a + '|' + b);
          continue;
        }
        if (/\d$/.test(a)) {
          const word = b.split(/\s+/)[0];
          if (tableUnitToken.test(word) && !word.startsWith('기간')) tableNumericBreaks.push(a + '|' + b);
        }
      }
    }
  }
  const bodyWordBreaks = [];
  const bodySkipped = 'table, td, th, .table-header-clone, pre, svg, script, style, .katex, .katex-mathml, sup[id^="fnref"], a.footnote-ref, a.footnote-backref, sup.sn-marker';
  const bodyRootSet = new Set();
  const bodyRoots = [];
  const addBodyRoot = (el) => {
    if (bodyRootSet.has(el) || el.closest(bodySkipped)) return;
    bodyRootSet.add(el);
    bodyRoots.push(el);
  };
  for (const el of document.querySelectorAll('.post-content p, .post-content li, .post-content figcaption, .post-content blockquote, aside.sidenote, .sn-body, .post-content .footnotes, .footnotes')) {
    addBodyRoot(el);
  }
  for (const el of document.querySelectorAll('.post-content code, aside.sidenote code, .sn-body code, .footnotes code')) {
    if (el.closest(bodySkipped)) continue;
    let insideRoot = false;
    for (let anc = el.parentElement; anc; anc = anc.parentElement) {
      if (bodyRootSet.has(anc)) { insideRoot = true; break; }
    }
    if (!insideRoot) addBodyRoot(el);
  }
  const bodyHidden = (el, cs) => {
    if (cs.display === 'none') return 'none';
    if (cs.visibility === 'hidden' || cs.visibility === 'collapse') return 'hidden';
    if (cs.display === 'contents') return null;
    const rects = el.getClientRects();
    const r = el.getBoundingClientRect();
    if (!rects.length || r.width === 0 || r.height === 0) return 'zero';
    return null;
  };
  const bodyNormalSpace = /[ \t\r\n]/;
  const bodyPrevChar = /[0-9%)a-zA-Z._가-힣”’」』]/;
  const bodyOpenNext = /^[(\[{「『“‘—–→←↔·~+]/;
  const bodyPunctEnd = /[.!?:;,—–…]$/;
  const bodyUnitEnd = /\d+(?:시간|년|월|일|시|분|초|억|만|조|천|백)$/;
  const bodyUnitNext = new RegExp('^(?:(?:' + commonUnitCore + ')(?:' + unitSuffix + ')*)$');
  const bodyEnglishWord = /^[(\[{「『“‘]?[A-Za-z][A-Za-z&.-]{0,5}$/;
  const bodyBigEnd = /\d(?:억|만|조|천|백)$/;
  const bodyDatePair = (a, b) => (/\d년$/.test(a) && /^\d{1,2}월/.test(b)) || (/\d월$/.test(a) && /^\d{1,2}일/.test(b));
  const bodyAfterOpen = (t) => t.replace(/^.*[가-힣][(\[{「『“‘](?=.)/u, '');
  const bodyNumberCut = (run, i) => {
    let s = i;
    let e = i;
    while (s > 0 && /[\d.,]/.test(run[s - 1].c)) s--;
    while (e < run.length && /[\d.,]/.test(run[e].c)) e++;
    while (e > i && /[.,]/.test(run[e - 1].c)) e--;
    if (e === i || s === i || run[i].code || run[i - 1].code) return false;
    if (s > 0 && !/[(\[{「『“‘가-힣~≈]/.test(run[s - 1].c)) return false;
    const num = run.slice(s, e).map((x) => x.c).join('');
    return /^(?:\d+\.\d+|\d{1,3}(?:,\d{3})+(?:\.\d+)?)$/.test(num);
  };
  const bodyModifier = /^(?:약|총|제|단|매|만)$/;
  const bodyRoman = /^(?:I{2,3}|IV|VI{1,3}|IX|XI{1,3}|XIV|XV)(?=$|[),.;:!?」』”’가-힣])/;
  for (const root of bodyRoots) {
    if (bodyHidden(root, getComputedStyle(root))) continue;
    let glyphRun = [];
    let word = null;
    let lastWord = null;
    const finishGlyphRun = () => {
      const longRun = glyphRun.length > 24;
      for (let i = 1; i < glyphRun.length; i++) {
        if (glyphRun[i].top - glyphRun[i - 1].top <= 4) continue;
        const numCut = bodyNumberCut(glyphRun, i);
        if (longRun && !numCut) continue;
        if (!numCut && !bodyPrevChar.test(glyphRun[i - 1].c)) continue;
        if (bodyOpenNext.test(glyphRun[i].c)) continue;
        const before = glyphRun.slice(Math.max(0, i - 8), i).map((x) => x.c).join('');
        const after = glyphRun.slice(i, i + 6).map((x) => x.c).join('');
        bodyWordBreaks.push('ㄱ ' + before + '|' + after);
      }
      glyphRun = [];
    };
    const finishWord = () => {
      if (!word || !word.text) {
        word = null;
        return;
      }
      if (lastWord && word.firstTop - lastWord.lastTop > 4) {
        const prevTail = bodyAfterOpen(lastWord.text);
        const pLen = [...prevTail].length;
        const nLen = [...word.text].length;
        let hit = false;
        if (!bodyPunctEnd.test(lastWord.text)) {
          if (/\d$/.test(lastWord.text) && bodyUnitNext.test(word.text)) hit = true;
          else if (bodyUnitEnd.test(lastWord.text) && /^\d/.test(word.text) && nLen <= 5) hit = true;
          else if (bodyBigEnd.test(lastWord.text) && /^\d/.test(word.text)) hit = true;
          else if (bodyDatePair(lastWord.text, word.text)) hit = true;
          else if (/^\d/.test(word.text) && (bodyEnglishWord.test(prevTail) || bodyModifier.test(lastWord.text))) hit = true;
          else if (bodyRoman.test(word.text) && pLen >= 1 && pLen <= 6) hit = true;
        }
        if (hit) bodyWordBreaks.push('ㄴ ' + lastWord.text + '|' + word.text);
      }
      lastWord = word;
      word = null;
    };
    const resetStream = () => {
      finishGlyphRun();
      finishWord();
      lastWord = null;
    };
    const processBodyText = (node) => {
      const text = node.data;
      const inCode = !!node.parentElement.closest('code');
      for (let i = 0; i < text.length; i++) {
        const ch = text[i];
        if (ch === '\u2060') continue;
        if (bodyNormalSpace.test(ch)) {
          finishGlyphRun();
          finishWord();
          continue;
        }
        if (/\s/.test(ch)) {
          finishGlyphRun();
          if (word) word.text += ch;
          continue;
        }
        const range = document.createRange();
        range.setStart(node, i);
        range.setEnd(node, i + 1);
        const rects = range.getClientRects();
        if (!rects.length) continue;
        const top = Math.round(rects[0].top);
        glyphRun.push({c: ch, top: top, code: inCode});
        if (!word) word = {text: '', firstTop: top, lastTop: top};
        word.text += ch;
        word.lastTop = top;
      }
    };
    const visitBody = (node) => {
      if (node.nodeType === Node.TEXT_NODE) {
        processBodyText(node);
        return;
      }
      if (node.nodeType !== Node.ELEMENT_NODE) return;
      const el = node;
      if (el !== root && bodyRootSet.has(el)) {
        resetStream();
        return;
      }
      if (el.tagName === 'BR') {
        resetStream();
        return;
      }
      if (el !== root && el.matches(bodySkipped)) {
        resetStream();
        return;
      }
      const cs = getComputedStyle(el);
      const hidden = bodyHidden(el, cs);
      if (hidden === 'none' || hidden === 'zero') return;
      if (hidden === 'hidden') {
        resetStream();
        return;
      }
      if (el !== root && cs.display === 'contents') {
        for (const child of el.childNodes) visitBody(child);
        return;
      }
      if (el !== root && !cs.display.startsWith('inline')) {
        resetStream();
        for (const child of el.childNodes) visitBody(child);
        resetStream();
        return;
      }
      for (const child of el.childNodes) visitBody(child);
    };
    for (const child of root.childNodes) visitBody(child);
    resetStream();
  }
  return {codes: codes, loneCharCells: loneCharCells, durationBreaks: durationBreaks, bracketBreaks: bracketBreaks, dateBreaks: dateBreaks, hashBreaks: hashBreaks, pres: pres, headingBreaks: headingBreaks, productBreaks: productBreaks, tildeResidues: tildeResidues, affixBreaks: affixBreaks, tableWordBreaks: tableWordBreaks, tableNumericBreaks: tableNumericBreaks, bodyWordBreaks: bodyWordBreaks};
}
"""

A31_JS = r"""
() => [...document.querySelectorAll('.post-content .table-caption')]
  .filter((cap) => cap.offsetParent !== null)
  .map((cap, i) => {
    const prev = cap.previousElementSibling;
    const next = cap.nextElementSibling;
    let body = next;
    while (body && !(body.tagName === 'P' && !body.classList.contains('table-caption'))) body = body.nextElementSibling;
    const capRect = cap.getBoundingClientRect();
    const capStyle = getComputedStyle(cap);
    const bodyStyle = body ? getComputedStyle(body) : null;
    const afterTable = !!prev && prev.classList.contains('table-scroll');
    return {
      i: i + 1,
      text: cap.textContent.trim().slice(0, 40),
      afterTable: afterTable,
      capFont: parseFloat(capStyle.fontSize),
      bodyFont: bodyStyle ? parseFloat(bodyStyle.fontSize) : null,
      capColor: capStyle.color,
      bodyColor: bodyStyle ? bodyStyle.color : null,
      capGapTop: afterTable ? +(capRect.top - prev.getBoundingClientRect().bottom).toFixed(1) : null,
      capGapBottom: next ? +(next.getBoundingClientRect().top - capRect.bottom).toFixed(1) : null,
    };
  });
"""

A10_JS = r"""
(includeSide = false) => {
  const content = document.querySelector('.post-content');
  if (!content) return {math: [], checked: 0, violations: 0};
  const topOfChar = (node, offset) => {
    const range = document.createRange();
    range.setStart(node, offset);
    range.setEnd(node, offset + 1);
    const rects = range.getClientRects();
    return rects.length ? +rects[0].top.toFixed(1) : null;
  };
  const mathEls = [...content.querySelectorAll('.katex'),
    ...(includeSide ? document.querySelectorAll('aside.sidenote .katex') : [])]
    .filter((m) => !m.closest('.katex-display'));
  const out = mathEls.map((m, i) => {
    const parent = m.parentElement;
    // auto-render puts the returned .katex inside an anonymous span; that span
    // is the inline box whose siblings are the surrounding text nodes.
    const mathNode = (parent && parent.childElementCount === 1
      && parent.textContent.trim() === m.textContent.trim()) ? parent : m;
    const prev = mathNode.previousSibling;
    const next = mathNode.nextSibling;
    // Punctuation can have been split into a text node inside math-nowrap,
    // with the following Korean text still outside it in the earlier build.
    const following = [];
    let sibling = next;
    while (sibling && sibling.nodeType === Node.TEXT_NODE) {
      following.push(sibling);
      sibling = sibling.nextSibling;
    }
    const wrapper = mathNode.parentElement;
    if (!sibling && wrapper && wrapper.classList.contains('math-nowrap')) {
      sibling = wrapper.nextSibling;
      while (sibling && sibling.nodeType === Node.TEXT_NODE) {
        following.push(sibling);
        sibling = sibling.nextSibling;
      }
    }
    let hangulTop = null;
    let hangulChar = null;
    let seekingHangul = true;
    for (const node of following) {
      for (let offset = 0; offset < node.data.length && seekingHangul; offset++) {
        const ch = node.data[offset];
        if (/[)\]},.:;!?%]/.test(ch)) continue;
        if (/[ㄱ-ㆎ가-힣]/.test(ch)) {
          hangulChar = ch;
          hangulTop = topOfChar(node, offset);
        }
        seekingHangul = false;
      }
      if (!seekingHangul) break;
    }
    let prevChar = null;
    let prevTop = null;
    if (prev && prev.nodeType === 3) {
      const trimmed = prev.data.replace(/\s+$/, '');
      if (trimmed) {
        prevChar = trimmed[trimmed.length - 1];
        prevTop = topOfChar(prev, trimmed.length - 1);
      }
    }
    let nextChar = null;
    let nextTop = null;
    let nextAdjacent = false;
    if (next && next.nodeType === 3) {
      const lead = next.data.match(/^\s*/)[0].length;
      if (lead < next.data.length) {
        nextChar = next.data[lead];
        nextTop = topOfChar(next, lead);
        nextAdjacent = lead === 0;
      }
    }
    const rects = mathNode.getClientRects();
    const startTop = rects.length ? +rects[0].top.toFixed(1) : null;
    const endTop = rects.length ? +rects[rects.length - 1].top.toFixed(1) : null;
    const open = !!prevChar && /[(\[{]/.test(prevChar);
    const close = !!nextChar && (/[)\]},.:;!?%]/.test(nextChar)
      || (nextAdjacent && /[A-Za-z]/.test(nextChar)));
    const openViolation = !!(open && prevTop !== null && startTop !== null
      && Math.abs(prevTop - startTop) > 1);
    const closeViolation = !!(close && nextTop !== null && endTop !== null
      && Math.abs(nextTop - endTop) > 1);
    const hangulViolation = !!(hangulChar && hangulTop !== null && endTop !== null
      && Math.abs(hangulTop - endTop) > 1);
    const cell = m.closest('td,th');
    return {
      i: i,
      side: !!m.closest('aside.sidenote'),
      cell: cell ? cell.textContent.slice(0, 60) : null,
      prevChar: prevChar,
      nextChar: nextChar,
      prevTop: prevTop,
      nextTop: nextTop,
      startTop: startTop,
      endTop: endTop,
      open: open,
      close: close,
      openViolation: openViolation,
      closeViolation: closeViolation,
      hangulChar: hangulChar,
      hangulTop: hangulTop,
      hangulViolation: hangulViolation,
      mathNodeTag: mathNode.tagName,
      mathNodeClass: String(mathNode.className || ''),
      mathNodeSiblings: [prev ? prev.nodeName : null, next ? next.nodeName : null],
    };
  });
  return {
    math: out,
    checked: out.filter((m) => m.open || m.close || m.hangulChar).length,
    hangulChecked: out.filter((m) => m.hangulChar).length,
    hangulViolations: out.filter((m) => m.hangulViolation).length,
    violations: out.filter((m) => m.openViolation || m.closeViolation || m.hangulViolation).length,
  };
}
"""

A11_JS = r"""
(includeSide = false) => {
  const content = document.querySelector('.post-content');
  const blockSelector = 'p,li,td,th,blockquote,h1,h2,h3,h4,h5,h6,figcaption,dd,dt';
  const maths = [...content.querySelectorAll('.katex'),
    ...(includeSide ? document.querySelectorAll('aside.sidenote .katex') : [])]
    .filter((k) => !k.closest('.katex-display') && !k.closest('.table-header-clone[hidden]'));
  const bounds = maths.map((k, i) => {
    let unit = k;
    const parent = k.parentElement;
    if (parent && parent.tagName === 'SPAN' && !parent.className && parent.childNodes.length === 1) unit = parent;
    const outer = unit.parentElement && unit.parentElement.classList.contains('math-nowrap') ? unit.parentElement : unit;
    const side = k.closest('aside.sidenote');
    const block = side || outer.parentElement.closest(blockSelector) || content;
    const style = getComputedStyle(block);
    const right = block.getBoundingClientRect().right - parseFloat(style.paddingRight) - parseFloat(style.borderRightWidth);
    return {i, side: !!side, over: +(outer.getBoundingClientRect().right - right).toFixed(2),
      tex: (k.querySelector('annotation') || {}).textContent || '', block: block.tagName};
  });
  const tables = [...content.querySelectorAll('.table-scroll')].map((wrap, i) => {
    const table = wrap.querySelector('table');
    const allKatex = [...table.querySelectorAll('.katex')].filter((k) => !k.closest('.katex-display'));
    const isMathTable = wrap.classList.contains('is-math-table');
    const maxLines = allKatex.length ? Math.max(...allKatex.map((k) => k.getClientRects().length)) : 0;
    const shortWraps = allKatex.map((k) => {
      const tex = ((k.querySelector('annotation[encoding="application/x-tex"], annotation') || {}).textContent || '').trim();
      return {tex, lines: k.getClientRects().length};
    }).filter((x) => x.tex.length > 0 && x.tex.length <= 20 && x.lines > 1);
    const overflowing = wrap.classList.contains('is-overflowing') && !wrap.classList.contains('is-expanded');
    return {i: i + 1, hasMath: allKatex.length > 0, isMathTable, overflowing, maxLines, shortWraps};
  }).filter((table) => table.hasMath);
  const displays = [...content.querySelectorAll('.katex-display')].map((k, i) => {
    const style = getComputedStyle(k);
    return {
      i: i + 1,
      clientW: k.clientWidth,
      scrollW: k.scrollWidth,
      over: +(k.scrollWidth - k.clientWidth).toFixed(2),
      overflowX: style.overflowX,
      backgroundImage: style.backgroundImage,
      tex: (k.querySelector('annotation') || {}).textContent || '',
    };
  });
  const unbracedCommas = [...document.querySelectorAll('.katex annotation[encoding="application/x-tex"]')]
    .filter((a) => !a.closest('.table-header-clone') && /\d,\d{3}/.test(a.textContent))
    .map((a) => a.textContent.trim().slice(0, 60));
  const hangulInMath = [...content.querySelectorAll('.katex')]
    .filter((k) => !k.closest('.table-header-clone') && /[가-힣]/.test(k.textContent))
    .map((k) => ((k.querySelector('annotation') || k).textContent || '').trim().slice(0, 60));
  const OPS = /[+\-−±×÷=<>≤≥\/]/;
  const allTables = [...content.querySelectorAll('table')].filter((t) => !t.closest('.table-header-clone'));
  const splits = [];
  const cellChars = (cell) => {
    const chars = [];
    const walker = document.createTreeWalker(cell, NodeFilter.SHOW_TEXT, {
      acceptNode: (n) => (n.parentElement.closest('.katex-mathml, annotation') ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT),
    });
    let n;
    while ((n = walker.nextNode())) {
      const t = n.textContent;
      for (let i = 0; i < t.length; i++) {
        const ch = t[i];
        if (ch === '\u200b') continue;
        if (/\s/.test(ch)) { chars.push({ch: ' '}); continue; }
        const r = document.createRange(); r.setStart(n, i); r.setEnd(n, i + 1);
        const rc = r.getClientRects()[0];
        if (!rc || rc.width === 0) continue;
        chars.push({ch, y: (rc.top + rc.bottom) / 2});
      }
    }
    return chars;
  };
  allTables.forEach((table, ti) => {
    [...table.rows].forEach((row, ri) => {
      [...row.cells].forEach((cell, ci) => {
        const lh = parseFloat(getComputedStyle(cell).lineHeight) || 24;
        const tol = lh * 0.5;
        const chars = cellChars(cell);
        const stack = [];
        const near = (k, dir) => { let j = k + dir; while (j >= 0 && j < chars.length && chars[j].ch === ' ') j += dir; return chars[j]; };
        chars.forEach((c, k) => {
          if (c.ch === '±' && c.y != null && !stack.length) {
            const a = near(k, -1), b = near(k, 1);
            if (a && b && /\d/.test(a.ch) && /\d/.test(b.ch) && [a, b].some((x) => x.y != null && Math.abs(x.y - c.y) > tol)) {
              const s = Math.max(0, k - 6), e = Math.min(chars.length, k + 7);
              splits.push({table: ti + 1, row: ri, col: ci + 1, text: chars.slice(s, e).map((x) => x.ch).join('').trim()});
            }
          }
          if (c.ch === '(') stack.push(k);
          if (c.ch === ')' && stack.length) {
            const s = stack.pop();
            const inner = chars.slice(s, k + 1).map((x) => x.ch).join('');
            for (let j = s + 1; j < k; j++) {
              if (!OPS.test(chars[j].ch) || chars[j].y == null) continue;
              const a = near(j, -1), b = near(j, 1);
              const off = [a, b].some((x) => x && x.y != null && Math.abs(x.y - chars[j].y) > tol);
              if (off) { splits.push({table: ti + 1, row: ri, col: ci + 1, text: inner}); break; }
            }
          }
        });
      });
    });
  });
  return {bounds, tables, displays, unbracedCommas, hangulInMath, splits};
}
"""

A15_JS = r"""
() => {
  const content = document.querySelector('.post-content');
  if (!content) return {blocks: 0, hitCount: 0, hits: []};
  const skipSelector = 'pre, code, kbd, samp, script, style, .katex, .katex-display, math';
  const blockSelector = 'p, li, td, th, h1, h2, h3, h4, h5, h6, figcaption, dt, dd';
  const blocks = new Map();
  const order = [];
  const walker = document.createTreeWalker(content, NodeFilter.SHOW_TEXT);
  let node;
  while ((node = walker.nextNode())) {
    const parent = node.parentElement;
    if (!parent || parent.closest(skipSelector)) continue;
    const block = parent.closest(blockSelector) || content;
    if (!blocks.has(block)) { blocks.set(block, []); order.push(block); }
    blocks.get(block).push(node.data);
  }
  let hitCount = 0;
  const hits = [];
  for (const block of order) {
    const text = blocks.get(block).join('');
    let singleOpen = false;
    let doubleOpen = false;
    for (let i = 0; i < text.length; i++) {
      const ch = text[i];
      const prev = text[i - 1] || '';
      const next = text[i + 1] || '';
      // 여는 따옴표가 한글 조사와 이어지는데 바로 앞이 닫는 소괄호이거나, 같은 블록에 아직 닫히지 않은
      // 같은 종류의 여는 따옴표가 앞에 있으면 닫는 따옴표가 뒤집힌 것이다. 바로 앞이 같은 여는 부호인
      // 자리는 겹쳐 쓴 여는 부호이므로 후처리와 같이 세지 않는다.
      const sameKindOpen = ch === '‘' ? singleOpen : ch === '“' ? doubleOpen : false;
      if ((ch === '‘' || ch === '“') && /[가-힣]/.test(next)
          && (prev === ')' || (sameKindOpen && prev !== ch))) {
        hitCount++;
        if (hits.length < 20) hits.push(text.slice(Math.max(0, i - 20), i + 21));
        // 뒤집힌 부호는 앞의 여는 따옴표를 닫는 자리이므로 상태를 닫는다.
        if (ch === '‘') singleOpen = false; else doubleOpen = false;
        continue;
      }
      if (ch === '‘') { singleOpen = true; continue; }
      if (ch === '’') { singleOpen = false; continue; }
      if (ch === '“') { doubleOpen = true; continue; }
      if (ch === '”') { doubleOpen = false; continue; }
      if (ch !== '"') continue;
      if (doubleOpen || /[가-힣]/.test(prev) || /[가-힣]/.test(next)) {
        hitCount++;
        if (hits.length < 20) hits.push(text.slice(Math.max(0, i - 20), i + 21));
        // 곧은 큰따옴표가 닫는 자리였으면 앞의 여는 따옴표를 닫는다.
        doubleOpen = false;
      }
    }
  }
  return {blocks: order.length, hitCount, hits};
}
"""

A9_WIDE_CONFIGS = ("tablet-light", "mid-light", "wide-light")
A9_PRE_WIDE_CONFIGS = ("tablet-light", "tablet820-light", "mid-light", "wide-light", "wide-dark")
A9_NARROW_CONFIGS = ("min360-light", "narrow-light", "min390-light", "min414-light")
A9_LONE_CHAR_CONFIGS = ("min360-light", "narrow-light", "min390-light")
A9_TABLE_WORD_CONFIGS = ("min360-light", "narrow-light", "min390-light", "tablet-light", "mid-light", "wide-light")
A31_CONFIGS = A9_TABLE_WORD_CONFIGS + ("wide-dark",)
CAPTION_META_MAX_PX = 14
CAPTION_META_GAP_PX = 2
CAPTION_GAP_MIN_DIFF_PX = 8
WIDE_TABLE_MAX_CELL_LINES = 6
WIDE_CODE_SHORT_LEN = 24
A10_CONFIGS = ("min360-light", "narrow-light", "min390-light", "min414-light", "wide-light")
A11_NARROW_CONFIGS = ("min360-light", "narrow-light", "min390-light", "min414-light")
A12_CONFIGS = ("wide-light", "wide-dark", "narrow-light", "narrow-dark")
A13_CONFIGS = A12_CONFIGS
A16_CONFIGS = ("min360-light", "narrow-light", "min390-light", "min414-light", "phablet-light", "tablet-light", "tablet820-light", "mid-light", "wide-light", "wide-dark", "narrow-dark")
ROW_WIDTH_TOL = 0.5
DIAGRAM_MIN_EFF_PX = 13.0
DIAGRAM_MOBILE_MAX_SCALE = 1.15
DIAGRAM_HEADER_RIGHT_TOL = 1.5
DIAGRAM_SWATCH_GAP_TOL = 1.5
DIAGRAM_ITEM_GAP_TOL = 2.0
DIAGRAM_BOX_PAD_RATIO_MAX = 1.45

A16_JS = r"""
() => {
  const content = document.querySelector('.post-content');
  if (!content) return {figs: []};
  const figs = [...content.querySelectorAll('figure.blog-diagram')];
  const out = figs.map((fig, fi) => {
    const deskSvg = fig.querySelector('svg.diagram-svg-desktop');
    const mobSvg = fig.querySelector('svg.diagram-svg-mobile');
    const countDashed = (s) => s ? s.querySelectorAll('line[stroke-dasharray], path[stroke-dasharray], polyline[stroke-dasharray]').length : null;
    const countLeafBoxes = (s) => {
      if (!s) return null;
      const vbAttr = (s.getAttribute('viewBox') || '').trim().split(/[\s,]+/).map(Number);
      const vbW = vbAttr[2] || 0, vbH = vbAttr[3] || 0;
      const rs = [...s.querySelectorAll('rect')].map((rc) => ({
        x: parseFloat(rc.getAttribute('x') || '0') || 0,
        y: parseFloat(rc.getAttribute('y') || '0') || 0,
        w: parseFloat(rc.getAttribute('width') || '0') || 0,
        h: parseFloat(rc.getAttribute('height') || '0') || 0,
        stroke: (rc.getAttribute('stroke') || '').trim(),
      })).filter((rc) => rc.stroke && rc.stroke !== 'none' && rc.w > 40 && rc.h > 24 && !(vbW > 0 && rc.w >= vbW - 1 && rc.h >= vbH - 1));
      return rs.filter((rc) => !rs.some((other) => other !== rc
        && other.x >= rc.x - 0.5 && other.x + other.w <= rc.x + rc.w + 0.5
        && other.y >= rc.y - 0.5 && other.y + other.h <= rc.y + rc.h + 0.5)).length;
    };
    const extractStepNums = (s) => {
      if (!s) return null;
      const nums = new Set();
      const re = /(?:^|[^\d.])(\d+)\.\s/g;
      for (const t of s.querySelectorAll('text')) {
        const txt = t.textContent || '';
        re.lastIndex = 0;
        let m;
        while ((m = re.exec(txt))) nums.add(Number(m[1]));
      }
      return [...nums].sort((a, b) => a - b);
    };
    const extractEdges = (s) => {
      if (!s) return null;
      const vbAttr = (s.getAttribute('viewBox') || '').trim().split(/[\s,]+/).map(Number);
      const vbW = vbAttr[2] || 0, vbH = vbAttr[3] || 0;
      const rs = [...s.querySelectorAll('rect')].map((rc) => ({
        x: parseFloat(rc.getAttribute('x') || '0') || 0,
        y: parseFloat(rc.getAttribute('y') || '0') || 0,
        w: parseFloat(rc.getAttribute('width') || '0') || 0,
        h: parseFloat(rc.getAttribute('height') || '0') || 0,
        stroke: (rc.getAttribute('stroke') || '').trim(),
      })).filter((rc) => rc.stroke && rc.stroke !== 'none' && rc.w > 40 && rc.h > 24 && !(vbW > 0 && rc.w >= vbW - 1 && rc.h >= vbH - 1));
      const leaves = rs.filter((rc) => !rs.some((other) => other !== rc
        && other.x >= rc.x - 0.5 && other.x + other.w <= rc.x + rc.w + 0.5
        && other.y >= rc.y - 0.5 && other.y + other.h <= rc.y + rc.h + 0.5));
      const txts = [...s.querySelectorAll('text')].map((t) => ({
        x: parseFloat(t.getAttribute('x') || '0') || 0,
        y: parseFloat(t.getAttribute('y') || '0') || 0,
        text: (t.textContent || '').trim(),
      })).filter((t) => t.text);
      const leafBoxes = leaves.map((rc) => {
        const inside = txts
          .filter((t) => t.x >= rc.x - 1 && t.x <= rc.x + rc.w + 1 && t.y >= rc.y - 1 && t.y <= rc.y + rc.h + 1)
          .sort((a, b) => a.y - b.y);
        return {...rc, title: inside.length ? inside[0].text : ''};
      });
      const nearestLeaf = (px, py) => {
        let best = null, bestD = 16.5;
        for (const lb of leafBoxes) {
          const dx = Math.max(lb.x - px, 0, px - (lb.x + lb.w));
          const dy = Math.max(lb.y - py, 0, py - (lb.y + lb.h));
          const d = Math.hypot(dx, dy);
          if (d < bestD) { bestD = d; best = lb; }
        }
        return best ? best.title : null;
      };
      const pathEndpoints = (d) => {
        const tokens = (d || '').match(/[MLHVmlhv]|-?\d*\.?\d+/g) || [];
        let cmd = null, cx = 0, cy = 0, sx = null, sy = null, i = 0;
        while (i < tokens.length) {
          const tk = tokens[i];
          if (/^[MLHVmlhv]$/.test(tk)) { cmd = tk; i++; continue; }
          if (cmd === 'M' || cmd === 'L') {
            cx = parseFloat(tokens[i++]); cy = parseFloat(tokens[i++]);
            if (sx === null) { sx = cx; sy = cy; }
            if (cmd === 'M') cmd = 'L';
          } else if (cmd === 'm' || cmd === 'l') {
            cx += parseFloat(tokens[i++]); cy += parseFloat(tokens[i++]);
            if (sx === null) { sx = cx; sy = cy; }
            if (cmd === 'm') cmd = 'l';
          } else if (cmd === 'H') { cx = parseFloat(tokens[i++]); }
          else if (cmd === 'h') { cx += parseFloat(tokens[i++]); }
          else if (cmd === 'V') { cy = parseFloat(tokens[i++]); }
          else if (cmd === 'v') { cy += parseFloat(tokens[i++]); }
          else { i++; }
        }
        return sx === null ? null : [[sx, sy], [cx, cy]];
      };
      const edges = [];
      for (const el of s.querySelectorAll('line[marker-start], line[marker-end], path[marker-start], path[marker-end]')) {
        let pts = null;
        if (el.tagName.toLowerCase() === 'line') {
          pts = [[parseFloat(el.getAttribute('x1') || '0'), parseFloat(el.getAttribute('y1') || '0')],
                 [parseFloat(el.getAttribute('x2') || '0'), parseFloat(el.getAttribute('y2') || '0')]];
        } else {
          pts = pathEndpoints(el.getAttribute('d'));
        }
        if (!pts) continue;
        const a = nearestLeaf(pts[0][0], pts[0][1]) || 'UNMATCHED';
        const b = nearestLeaf(pts[1][0], pts[1][1]) || 'UNMATCHED';
        const stroke = (el.getAttribute('stroke') || '').trim();
        edges.push(`${[a, b].sort().join(' <-> ')} [${stroke}]`);
      }
      return edges.sort();
    };
    const deskDashedCount = countDashed(deskSvg);
    const mobDashedCount = countDashed(mobSvg);
    const deskLeafBoxCount = countLeafBoxes(deskSvg);
    const mobLeafBoxCount = countLeafBoxes(mobSvg);
    const deskStepNums = extractStepNums(deskSvg);
    const mobStepNums = extractStepNums(mobSvg);
    const deskEdges = extractEdges(deskSvg);
    const mobEdges = extractEdges(mobSvg);
    const visibleSvgs = [...fig.querySelectorAll('svg')].filter(
      (s) => getComputedStyle(s).display !== 'none'
    );
    const svg = visibleSvgs[0];
    if (!svg) {
      return {fig: fi + 1, visibleSvgCount: 0, pInside: fig.querySelectorAll('p').length,
              brInside: fig.querySelectorAll('br').length};
    }
    const r = svg.getBoundingClientRect();
    const vb = svg.viewBox.baseVal;
    const sbGutter = (document.documentElement.clientWidth >= innerWidth && r.width > 0 && r.width <= 340)
      ? (parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--scrollbar-size')) || 0)
      : 0;
    const scale = r.width / (vb.width || 1);
    const effScale = Math.max(1, r.width - sbGutter) / (vb.width || 1);
    const texts = [...svg.querySelectorAll('text')].map((t) => {
      const b = t.getBBox();
      const fs = parseFloat(getComputedStyle(t).fontSize);
      return {
        text: t.textContent.trim(),
        fs,
        eff: +(fs * effScale).toFixed(2),
        x: b.x,
        y: b.y,
        w: b.width,
        h: b.height,
        r: +(b.x + b.width).toFixed(1),
        fill: getComputedStyle(t).fill,
        anchor: t.getAttribute('text-anchor') || 'start',
      };
    });
    const rects = [...svg.querySelectorAll('rect')]
      .map((rc) => ({
        x: +rc.getAttribute('x') || 0,
        y: +rc.getAttribute('y') || 0,
        w: +rc.getAttribute('width'),
        h: +rc.getAttribute('height'),
        fill: rc.getAttribute('fill'),
        stroke: rc.getAttribute('stroke'),
      }))
      .filter((rc) => !(rc.w === vb.width && rc.h === vb.height));
    const outside = texts
      .filter((t) => t.x < -0.5 || t.y < -0.5 || t.x + t.w > vb.width + 0.5 || t.y + t.h > vb.height + 0.5)
      .map((t) => ({text: t.text, tb: [+t.x.toFixed(1), +t.y.toFixed(1), +t.w.toFixed(1), +t.h.toFixed(1)]}));
    const ov = [];
    for (let i = 0; i < texts.length; i++) {
      for (let j = i + 1; j < texts.length; j++) {
        const a = texts[i], b = texts[j];
        const ix = Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x);
        const iy = Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y);
        if (ix > 0.5 && iy > 0.5) ov.push([a.text, b.text, +ix.toFixed(1), +iy.toFixed(1)]);
      }
    }
    const cross = [];
    texts.forEach((t) => rects.forEach((rc) => {
      const inside = (px, py) => px >= rc.x - 0.5 && px <= rc.x + rc.w + 0.5
                              && py >= rc.y - 0.5 && py <= rc.y + rc.h + 0.5;
      const strictIn = (px, py) => px > rc.x + 0.5 && px < rc.x + rc.w - 0.5
                                && py > rc.y + 0.5 && py < rc.y + rc.h - 0.5;
      const inCount = [strictIn(t.x, t.y), strictIn(t.x + t.w, t.y),
                       strictIn(t.x, t.y + t.h), strictIn(t.x + t.w, t.y + t.h)].filter(Boolean).length;
      const outCount = [!inside(t.x, t.y), !inside(t.x + t.w, t.y),
                        !inside(t.x, t.y + t.h), !inside(t.x + t.w, t.y + t.h)].filter(Boolean).length;
      if (inCount > 0 && outCount > 0) {
        cross.push({text: t.text, rect: [rc.x, rc.y, rc.w, rc.h],
                    tb: [+t.x.toFixed(1), +t.y.toFixed(1), +t.w.toFixed(1), +t.h.toFixed(1)]});
      }
    }));
    const boxRects = rects.filter((rc) => rc.w > 40 && rc.h > 24);
    const headerRules = [...svg.querySelectorAll('line')].filter((l) => {
      const x1 = +l.getAttribute('x1'), x2 = +l.getAttribute('x2');
      const y1 = +l.getAttribute('y1'), y2 = +l.getAttribute('y2');
      if (y1 !== y2 || (x2 - x1) <= vb.width * 0.8) return false;
      return !boxRects.some((rc) => y1 > rc.y + 1 && y1 < rc.y + rc.h - 1
                                 && x1 >= rc.x - 1 && x2 <= rc.x + rc.w + 1);
    });
    let headerRow = null;
    if (headerRules.length > 0) {
      const hr = headerRules[0];
      const rx1 = +hr.getAttribute('x1'), rx2 = +hr.getAttribute('x2'), ry = +hr.getAttribute('y1');
      const items = [...svg.querySelectorAll('text, rect')]
        .map((e) => ({tag: e.tagName.toLowerCase(), t: (e.textContent || '').trim().slice(0, 24), b: e.getBBox()}))
        .filter((e) => e.b.width > 0 && e.b.y + e.b.height <= ry + 1 && !(e.b.width >= vb.width - 1))
        .map((e) => ({tag: e.tag, t: e.t, x: +e.b.x.toFixed(1), r: +(e.b.x + e.b.width).toFixed(1),
                      w: +e.b.width.toFixed(1), cy: +(e.b.y + e.b.height / 2).toFixed(1)}))
        .sort((a, b) => a.x - b.x);
      const rightEdge = items.length ? Math.max(...items.map((it) => it.r)) : null;
      const rightDiff = rightEdge !== null ? +(rx2 - rightEdge).toFixed(1) : null;
      const swatchGaps = [];
      const itemGaps = [];
      for (let i = 0; i < items.length - 1; i++) {
        if (items[i].tag === 'rect' && items[i + 1].tag === 'text') {
          swatchGaps.push(+(items[i + 1].x - items[i].r).toFixed(1));
          if (i + 2 < items.length && items[i + 2].tag === 'rect') {
            itemGaps.push(+(items[i + 2].x - items[i + 1].r).toFixed(1));
          }
        }
      }
      headerRow = {rule: [rx1, rx2, ry], items, rightEdge, rightDiff, swatchGaps, itemGaps};
    }
    const boxPads = boxRects.filter((rc) => rc.stroke).map((rc) => {
      const inside = texts.filter((t) => t.x >= rc.x - 0.5 && t.x + t.w <= rc.x + rc.w + 0.5
                                      && t.y >= rc.y - 0.5 && t.y + t.h <= rc.y + rc.h + 0.5);
      const insideRects = boxRects.filter((other) => other !== rc
                                      && other.x >= rc.x - 0.5 && other.x + other.w <= rc.x + rc.w + 0.5
                                      && other.y >= rc.y - 0.5 && other.y + other.h <= rc.y + rc.h + 0.5);
      if (!inside.length || insideRects.length > 0) return null;
      const top = Math.min(...inside.map((t) => t.y));
      const bottom = Math.max(...inside.map((t) => t.y + t.h));
      const topGap = +(top - rc.y).toFixed(1);
      const bottomGap = +((rc.y + rc.h) - bottom).toFixed(1);
      const lo = Math.max(1, Math.min(topGap, bottomGap));
      const hi = Math.max(topGap, bottomGap);
      return {
        box: [rc.x, rc.y, rc.w, rc.h],
        first: inside[0].text.slice(0, 24),
        topGap,
        bottomGap,
        padRatio: +(hi / lo).toFixed(2),
        lines: inside.length,
      };
    }).filter(Boolean);
    const stageBoxes = boxRects.filter((rc) => rc.stroke && !(rc.w >= vb.width - 40 && rc.h >= vb.height - 40));
    const badRightPads = [];
    texts.filter((t) => t.anchor === 'start').forEach((t) => {
      const enclosing = stageBoxes
        .filter((rc) => t.x >= rc.x - 0.5 && t.y >= rc.y - 0.5 && t.x < rc.x + rc.w && t.y < rc.y + rc.h)
        .sort((a, c) => a.w * a.h - c.w * c.h);
      const box = enclosing[0];
      if (!box) return;
      const innerSubs = stageBoxes.filter((other) => other !== box
        && other.x > box.x + 1 && other.x + other.w < box.x + box.w - 1
        && other.y > box.y + 1 && other.y + other.h < box.y + box.h - 1);
      if (!innerSubs.length) return;
      const leftPad = +(t.x - box.x).toFixed(1);
      const rightPad = +((box.x + box.w) - (t.x + t.w)).toFixed(1);
      const subRight = Math.max(...innerSubs.map((s) => s.x + s.w));
      const overSub = +(t.x + t.w - subRight).toFixed(1);
      if (rightPad < 12.0 - 0.5 || overSub > 0.5) {
        badRightPads.push({
          text: t.text.slice(0, 28),
          box: [box.x, box.y, box.w, box.h],
          leftPad,
          rightPad,
          overSub: overSub > 0 ? overSub : 0,
        });
      }
    });
    const badTspanGaps = [];
    Array.from(svg.querySelectorAll('text')).forEach((el) => {
      const children = Array.from(el.childNodes).filter((n) =>
        (n.nodeType === 3 && n.textContent.trim().length > 0)
        || (n.nodeType === 1 && n.tagName.toLowerCase() === 'tspan' && n.textContent.trim().length > 0)
      );
      for (let i = 1; i < children.length; i++) {
        const prev = children[i - 1];
        const curr = children[i];
        if (curr.nodeType !== 1 || curr.tagName.toLowerCase() !== 'tspan') continue;
        const prevTn = prev.nodeType === 3 ? prev : prev.firstChild;
        const currTn = curr.firstChild;
        if (!prevTn || prevTn.nodeType !== 3 || !currTn || currTn.nodeType !== 3) continue;
        const pStr = prevTn.textContent;
        const cStr = currTn.textContent;
        const pEnd = pStr.replace(/[\s\u00a0]+$/, '').length;
        const cStart = cStr.search(/[^\s\u00a0]/);
        if (pEnd <= 0 || cStart < 0) continue;
        const rPrev = document.createRange();
        rPrev.setStart(prevTn, pEnd - 1);
        rPrev.setEnd(prevTn, pEnd);
        const rCurr = document.createRange();
        rCurr.setStart(currTn, cStart);
        rCurr.setEnd(currTn, cStart + 1);
        const bPrev = rPrev.getBoundingClientRect();
        const bCurr = rCurr.getBoundingClientRect();
        if (!bPrev.width || !bCurr.width) continue;
        if (Math.abs(bCurr.top - bPrev.top) >= 8) continue;
        const gap = +(bCurr.left - bPrev.right).toFixed(1);
        if (gap <= 0.5) {
          badTspanGaps.push({
            prev: pStr.trim().slice(-12),
            tspan: cStr.trim().slice(0, 16),
            gapPx: gap,
          });
        }
      }
    });
    const badMonoAlign = [];
    const monoByBox = new Map();
    Array.from(svg.querySelectorAll('text')).forEach((el) => {
      if (!(el.getAttribute('font-family') || '').includes('mono')) return;
      if (el.querySelector('tspan')) return;
      const raw = el.textContent || '';
      const nChars = el.getNumberOfChars();
      const b = el.getBBox();
      const enclosing = boxRects
        .filter((rc) => rc.stroke && b.x >= rc.x - 0.5 && b.y >= rc.y - 0.5 && b.x < rc.x + rc.w && b.y < rc.y + rc.h)
        .sort((a, c) => a.w * a.h - c.w * c.h)[0];
      const boxKey = enclosing ? `${enclosing.x},${enclosing.y},${enclosing.w},${enclosing.h}` : 'root';
      if (/\s{2,}/.test(raw) && nChars !== raw.length) {
        badMonoAlign.push({kind: 'spaceCollapse', box: boxKey, text: raw.slice(0, 32), rawLen: raw.length, nChars});
      }
      if (raw.includes(':')) {
        const collapsed = raw.replace(/\s+/g, ' ').trim();
        const usable = nChars === collapsed.length ? collapsed : raw;
        const ci = usable.indexOf(':');
        const colonX = (ci >= 0 && ci < nChars) ? +(el.getStartPositionOfChar(ci).x * scale).toFixed(1) : null;
        if (colonX !== null) {
          if (!monoByBox.has(boxKey)) monoByBox.set(boxKey, []);
          monoByBox.get(boxKey).push({raw: raw.slice(0, 32), colonX, hasMultiSpace: /\s{2,}/.test(raw)});
        }
      }
    });
    for (const [boxKey, rows] of monoByBox.entries()) {
      if (rows.length >= 2 && rows.some((rw) => rw.hasMultiSpace)) {
        const xs = rows.map((rw) => rw.colonX);
        const spread = +(Math.max(...xs) - Math.min(...xs)).toFixed(1);
        if (spread > 1.0) {
          badMonoAlign.push({kind: 'colonMisalign', box: boxKey, spreadPx: spread, xs, texts: rows.map((rw) => rw.raw)});
        }
      }
    }
    const badBidiArrows = [];
    Array.from(svg.querySelectorAll('line[marker-start][marker-end]')).forEach((ln) => {
      const x1 = +ln.getAttribute('x1'), y1 = +ln.getAttribute('y1');
      const x2 = +ln.getAttribute('x2'), y2 = +ln.getAttribute('y2');
      const len = Math.hypot(x2 - x1, y2 - y1);
      const sw = +(ln.getAttribute('stroke-width') || 1.5);
      const mRef = (ln.getAttribute('marker-end') || '').match(/url\(#([^)]+)\)/);
      const mEl = mRef ? svg.querySelector(`#${CSS.escape(mRef[1])}`) : null;
      const mw = mEl ? +(mEl.getAttribute('markerWidth') || 6) : 6;
      const stem = +(len - 2 * mw * sw).toFixed(1);
      if (stem < 2.0) {
        badBidiArrows.push({coords: [x1, y1, x2, y2], len: +len.toFixed(1), stem});
      }
    });
    const badRowAlign = [];
    const rowGroups = [];
    boxPads.filter((bp) => bp.lines >= 2).forEach((bp) => {
      const grp = rowGroups.find((g) => Math.abs(g[0].box[1] - bp.box[1]) <= 2 && Math.abs(g[0].box[3] - bp.box[3]) <= 2);
      if (grp) grp.push(bp);
      else rowGroups.push([bp]);
    });
    rowGroups.forEach((grp) => {
      if (grp.length < 2) return;
      const gaps = grp.map((g) => g.topGap);
      const spread = +(Math.max(...gaps) - Math.min(...gaps)).toFixed(1);
      if (spread > 2.5) {
        badRowAlign.push({rowY: grp[0].box[1], rowH: grp[0].box[3], topGaps: gaps, spread, firsts: grp.map((g) => g.first)});
      }
    });
    const badRowEdges = [];
    const centerGroups = [];
    boxPads.forEach((bp) => {
      const cy = bp.box[1] + bp.box[3] / 2;
      const grp = centerGroups.find((g) => Math.abs(g.cy - cy) <= 2 && Math.abs(g.h - bp.box[3]) <= 4);
      if (grp) grp.items.push(bp);
      else centerGroups.push({cy, h: bp.box[3], items: [bp]});
    });
    centerGroups.forEach(({items}) => {
      if (items.length < 2) return;
      const tops = items.map((g) => g.box[1]);
      const bottoms = items.map((g) => g.box[1] + g.box[3]);
      const topDiff = +(Math.max(...tops) - Math.min(...tops)).toFixed(1);
      const bottomDiff = +(Math.max(...bottoms) - Math.min(...bottoms)).toFixed(1);
      if (topDiff > 0.5 || bottomDiff > 0.5) {
        badRowEdges.push({tops, bottoms, topDiff, bottomDiff, firsts: items.map((g) => g.first)});
      }
    });
    const captionInlineStyle = Boolean(fig.querySelector('figcaption[style]'));
    const effs = texts.map((t) => t.eff);
    return {
      fig: fi + 1,
      visibleSvgCount: visibleSvgs.length,
      pInside: fig.querySelectorAll('p').length,
      brInside: fig.querySelectorAll('br').length,
      cls: svg.getAttribute('class'),
      vb: [vb.width, vb.height],
      rendered: [+r.width.toFixed(1), +r.height.toFixed(1)],
      scale: +scale.toFixed(3),
      minEff: effs.length ? Math.min(...effs) : null,
      maxEff: effs.length ? Math.max(...effs) : null,
      textCount: texts.length,
      small: texts.filter((t) => t.eff < 13.0).map((t) => [t.text, t.eff]),
      outside,
      ov,
      cross,
      boxPads,
      badRightPads,
      badTspanGaps,
      badMonoAlign,
      badBidiArrows,
      badRowAlign,
      badRowEdges,
      captionInlineStyle,
      headerRow,
      deskDashedCount,
      mobDashedCount,
      deskLeafBoxCount,
      mobLeafBoxCount,
      deskStepNums,
      mobStepNums,
      deskEdges,
      mobEdges,
      caption: fig.querySelector('figcaption') ? fig.querySelector('figcaption').textContent.trim() : null,
    };
  });
  return {figs: out};
}
"""


def a4_link_checks(path, configs):
    for name, metric in configs.items():
        if metric["viewport"]["w"] < 1200:
            continue
        for note in metric["sidenotes"]:
            body = note["text"]["color"]
            for index, link in enumerate(note["externalLinks"], 1):
                yield {
                    "ok": link["color"] != body or "underline" in link["decoration"],
                    "na": False,
                    "detail": f"{path} {name} sidenote {note['i']} link {index}: "
                              f"body={body} color={link['color']} decoration={link['decoration']}",
                }


def sidenote_presence_ok(wide):
    return not wide["footnoteMarkers"] or bool(wide["sidenotes"])


def resized_sidenotes_ok(final, wide):
    return (final["sidenoteCount"] == len(wide["sidenotes"])
            and final["numberedSidenotes"] == final["sidenoteCount"])


def _midword_breaks(code):
    return [
        {"prev": b.get("prev"), "ch": b.get("ch"), "skippedSpace": b.get("skippedSpace")}
        for b in code.get("breaks", [])
        if b.get("midWord")
    ]


def _code_split_bad(code):
    lines = code.get("lines") or 1
    text = (code.get("text") or "").strip()
    return bool(code.get("midWord")) or (lines > 1 and len(text) <= WIDE_CODE_SHORT_LEN) or lines > 2


def _a9_detail(path, name, codes, tables=None):
    bad = [c for c in codes if _code_split_bad(c)]
    max_lines = max(((c.get("lines") or 1) for c in codes), default=0)
    sample = "; ".join(
        f"table {c.get('table')} {c.get('text')!r} lines={c.get('lines')} breaks={_midword_breaks(c)}"
        for c in bad[:5]
    )
    table_part = ""
    if tables is not None:
        cell_lines = [f"t{t.get('i')}={t.get('maxLinesPerCell')}" for t in tables]
        table_part = f" maxLinesPerCell=[{', '.join(cell_lines)}]"
    return (
        f"{path} {name}: code={len(codes)} maxCodeLines={max_lines} badCode={len(bad)} "
        f"overflowing={sum(1 for c in codes if c.get('overflowing'))}{table_part}"
        + (f" / {sample}" if sample else "")
    )


def a9_checks(path, configs):
    entries = []
    for name in A9_WIDE_CONFIGS:
        cfg = configs.get(name) or {}
        codes = (cfg.get("a9") or {}).get("codes") or []
        tables = cfg.get("tables") or []
        bad_tables = [t for t in tables if (t.get("maxLinesPerCell") or 0) > WIDE_TABLE_MAX_CELL_LINES]
        entries.append({
            "ok": not any(_code_split_bad(c) for c in codes) and not bad_tables,
            "detail": _a9_detail(path, name, codes, tables),
        })
    for name in A9_NARROW_CONFIGS:
        codes = [
            c
            for c in (((configs.get(name) or {}).get("a9") or {}).get("codes") or [])
            if c.get("overflowing")
        ]
        entries.append({
            "ok": not any(c.get("midWord") for c in codes),
            "detail": _a9_detail(path, name, codes),
        })
    lone_by_cell = {}
    for name in A9_LONE_CHAR_CONFIGS:
        for cell in (((configs.get(name) or {}).get("a9") or {}).get("loneCharCells") or []):
            key = (cell.get("table"), cell.get("text"))
            rec = lone_by_cell.setdefault(key, {
                "table": cell.get("table"),
                "text": cell.get("text"),
                "lines": cell.get("lines"),
                "lone": cell.get("lone"),
                "configs": [],
            })
            rec["configs"].append(name)
    for rec in lone_by_cell.values():
        entries.append({
            "ok": False,
            "detail": (f"{path} {','.join(rec['configs'])} table {rec['table']} "
                       f"{rec['text']!r}: 한글 아닌 한 글자 단독 줄 {rec['lone']} lines={rec['lines']}"),
        })
    for name in ("min360-light", "narrow-light", "min390-light", "min414-light",
                 "phablet-light", "tablet-light", "tablet820-light", "mid-light", "wide-light"):
        bracket_breaks = (((configs.get(name) or {}).get("a9") or {}).get("bracketBreaks") or [])
        if bracket_breaks:
            entries.append({
                "ok": False,
                "detail": f"{path} {name}: 작품명 꺾쇠 줄바꿈 {len(bracket_breaks)}건 {bracket_breaks[:5]}",
            })
    for name in ("min360-light", "narrow-light", "min390-light", "min414-light",
                 "phablet-light", "tablet-light", "tablet820-light", "mid-light", "wide-light",
                 "wide-dark", "narrow-dark"):
        date_breaks = (((configs.get(name) or {}).get("a9") or {}).get("dateBreaks") or [])
        if date_breaks:
            entries.append({
                "ok": False,
                "detail": f"{path} {name}: 날짜 토큰 줄 중간 줄바꿈 {len(date_breaks)}건 {date_breaks[:5]}",
            })
        hash_breaks = (((configs.get(name) or {}).get("a9") or {}).get("hashBreaks") or [])
        if hash_breaks:
            entries.append({
                "ok": False,
                "detail": f"{path} {name}: 해시태그 토큰 줄 중간 줄바꿈 {len(hash_breaks)}건 {hash_breaks[:5]}",
            })
        heading_breaks = (((configs.get(name) or {}).get("a9") or {}).get("headingBreaks") or [])
        if heading_breaks:
            entries.append({
                "ok": False,
                "detail": f"{path} {name}: 제목 어절 가운데 줄바꿈 {len(heading_breaks)}건 {heading_breaks[:5]}",
            })
        product_breaks = (((configs.get(name) or {}).get("a9") or {}).get("productBreaks") or [])
        if product_breaks:
            entries.append({
                "ok": False,
                "detail": f"{path} {name}: 본문/표/각주 제품과 모델명 줄 중간 줄바꿈 {len(product_breaks)}건 {product_breaks[:5]}",
            })
        tilde_residues = (((configs.get(name) or {}).get("a9") or {}).get("tildeResidues") or [])
        if tilde_residues:
            entries.append({
                "ok": False,
                "detail": f"{path} {name}: 본문에 풀리지 않은 \\~ 이스케이프 노출 {len(tilde_residues)}건 {tilde_residues[:5]}",
            })
        duration_breaks = (((configs.get(name) or {}).get("a9") or {}).get("durationBreaks") or [])
        if duration_breaks:
            entries.append({
                "ok": False,
                "detail": f"{path} {name}: 표 칸 시간 단위 줄바꿈 {len(duration_breaks)}건 {duration_breaks[:5]}",
            })
        affix_breaks = (((configs.get(name) or {}).get("a9") or {}).get("affixBreaks") or [])
        if affix_breaks:
            entries.append({
                "ok": False,
                "detail": f"{path} {name}: 표 칸 접사 하이픈 줄바꿈 {len(affix_breaks)}건 {affix_breaks[:5]}",
            })
    for name in A9_TABLE_WORD_CONFIGS:
        word_breaks = (((configs.get(name) or {}).get("a9") or {}).get("tableWordBreaks") or [])
        if word_breaks:
            entries.append({
                "ok": False,
                "detail": f"{path} {name}: 표 칸 어절 가운데 줄바꿈 {len(word_breaks)}건 {word_breaks[:5]}",
            })
        body_breaks = (((configs.get(name) or {}).get("a9") or {}).get("bodyWordBreaks") or [])
        if body_breaks:
            entries.append({
                "ok": False,
                "detail": f"{path} {name}: 본문 낱말과 단위 묶음 줄 중간 줄바꿈 {len(body_breaks)}건 {body_breaks[:5]}",
            })
        table_num_breaks = (((configs.get(name) or {}).get("a9") or {}).get("tableNumericBreaks") or [])
        if table_num_breaks:
            entries.append({
                "ok": False,
                "detail": f"{path} {name}: 표 칸 수치와 단위 줄바꿈 {len(table_num_breaks)}건 {table_num_breaks[:5]}",
            })
    for name in A9_PRE_WIDE_CONFIGS:
        pres = (((configs.get(name) or {}).get("a9") or {}).get("pres") or [])
        bad_pres = [
            p for p in pres
            if (p.get("scrollWidth") or 0) > (p.get("clientWidth") or 0) + 1
        ]
        if bad_pres:
            sample = "; ".join(
                f"pre {p.get('i')} scrollWidth={p.get('scrollWidth')} "
                f"clientWidth={p.get('clientWidth')} {p.get('text')!r}"
                for p in bad_pres[:5]
            )
            entries.append({
                "ok": False,
                "detail": f"{path} {name}: 코드 블록(pre) 가로 넘침 {len(bad_pres)}건 / {sample}",
            })
    return entries


def _caption_failures(row):
    failures = []
    cap_font, body_font = row.get("capFont"), row.get("bodyFont")
    if not row.get("afterTable"):
        return ["표(.table-scroll) 바로 뒤에 있지 않음"]
    if cap_font is None or body_font is None:
        failures.append("뒤따르는 본문 문단이 없어 글자 크기를 비교할 수 없음")
    elif not (cap_font < body_font
              and (cap_font <= CAPTION_META_MAX_PX or cap_font < body_font - CAPTION_META_GAP_PX)):
        failures.append(f"글자 크기 {cap_font}px가 본문 {body_font}px보다 충분히 작지 않음")
    if row.get("bodyColor") is not None and row.get("capColor") == row.get("bodyColor"):
        failures.append(f"글자색 {row.get('capColor')}이 본문색과 같음")
    top, bottom = row.get("capGapTop"), row.get("capGapBottom")
    if top is None or (bottom is not None and not (top < bottom and bottom - top >= CAPTION_GAP_MIN_DIFF_PX)):
        failures.append(f"위 간격 {top}px가 아래 간격 {bottom}px보다 {CAPTION_GAP_MIN_DIFF_PX}px 이상 작지 않아 표에 묶여 보이지 않음")
    return failures


def a31_checks(path, configs):
    if not any(((configs.get(name) or {}).get("a31") or []) for name in A31_CONFIGS):
        return [{"ok": True, "na": True, "detail": f"{path}: 표 뒤 출처 문단(.table-caption) 없음 (A31 해당 없음)"}]
    entries = []
    for name in A31_CONFIGS:
        for row in ((configs.get(name) or {}).get("a31") or []):
            failures = _caption_failures(row)
            entries.append({
                "ok": not failures,
                "detail": f"{path} {name}: caption {row.get('i')} {row.get('text')!r} "
                          f"font={row.get('capFont')}/{row.get('bodyFont')} color={row.get('capColor')} "
                          f"gap={row.get('capGapTop')}/{row.get('capGapBottom')}"
                          + (f" / {'; '.join(failures)}" if failures else ""),
            })
    return entries


def a10_checks(path, configs):
    if not any((config or {}).get("a10") for config in configs.values()):
        return [{"ok": True, "na": True, "detail": f"{path}: 수식 측정 없음 (A10 해당 없음)"}]
    entries = []
    for name in A10_CONFIGS:
        data = (configs.get(name) or {}).get("a10") or {}
        math = data.get("math") or []
        checked = data.get("checked", 0)
        violations = data.get("violations", 0)
        bad = [m for m in math if m.get("openViolation") or m.get("closeViolation") or m.get("hangulViolation")]
        sample = "; ".join(
            f"{m.get('cell') or '(본문)'} prev={m.get('prevChar')!r}@{m.get('prevTop')} "
            f"math={m.get('startTop')}..{m.get('endTop')} next={m.get('nextChar')!r}@{m.get('nextTop')} "
            f"hangul={m.get('hangulChar')!r}@{m.get('hangulTop')} "
            f"open={m.get('openViolation')} close={m.get('closeViolation')} hangulDrop={m.get('hangulViolation')}"
            for m in bad[:4]
        )
        entries.append({
            "ok": checked > 0 and violations == 0,
            "detail": f"{path} {name}: checked={checked} violations={violations} "
                      f"hangul={data.get('hangulChecked', 0)} hangulDrop={data.get('hangulViolations', 0)}"
                      + (f" / {sample}" if sample else ""),
        })
    return entries


def a11_checks(path, configs):
    if not any((config or {}).get("a11") for config in configs.values()):
        return [{"ok": True, "na": True, "detail": f"{path}: 수식 측정 없음 (A11 해당 없음)"}]
    entries = []
    for name in A11_NARROW_CONFIGS:
        data = (configs.get(name) or {}).get("a11") or {}
        bounds = data.get("bounds") or []
        bad = [item for item in bounds if item["over"] > 1]
        entries.append({"ok": bool(bounds) and not bad,
                        "detail": f"{path} {name}: math={len(bounds)} over={len(bad)} "
                                  f"examples={bad[:4]}"})
        displays = data.get("displays") or []
        if displays:
            # 못 줄이는 블록 수식은 넘치되 가로 스크롤과 넘침 그림자 힌트를 갖춰야 통과한다.
            over = [item for item in displays if item["over"] > 1]
            bad_disp = [item for item in over
                        if item.get("overflowX") not in ("auto", "scroll")
                        or (item.get("backgroundImage") or "none") == "none"]
            entries.append({"ok": not bad_disp,
                            "detail": f"{path} {name}: displayMath={len(displays)} over={len(over)} "
                                      f"noHint={len(bad_disp)} examples={bad_disp[:4]}"})
        for table in data.get("tables") or []:
            if name == "narrow-light":
                short_wraps = table.get("shortWraps") or []
                entries.append({"ok": not short_wraps,
                                "detail": f"{path} {name}: table {table['i']} shortMathWraps={len(short_wraps)}"
                                          + (f" examples={short_wraps[:4]}" if short_wraps else "")})
            if not table.get("isMathTable"):
                continue
            max_lines = table.get("maxLines", 1)
            entries.append({"ok": max_lines <= 1,
                            "detail": f"{path} {name}: math table {table['i']} maxLines={max_lines}"})
    wide = ((configs.get("wide-light") or {}).get("a11") or {})
    side_bounds = [item for item in wide.get("bounds", []) if item.get("side")]
    if side_bounds:
        bad = [item for item in side_bounds if item["over"] > 1]
        entries.append({"ok": not bad, "detail": f"{path} wide-light: side math={len(side_bounds)} "
                                                 f"over={len(bad)} examples={bad[:4]}"})
    tables = wide.get("tables") or []
    for table in tables:
        max_lines = table.get("maxLines", 1)
        lines_ok = (max_lines <= 1) if table.get("isMathTable") else True
        entries.append({"ok": not table["overflowing"] and lines_ok,
                        "detail": f"{path} wide-light: math table {table['i']} overflowing={table['overflowing']}"
                                  + (f" maxLines={max_lines}" if table.get("isMathTable") else "")})
        short_wraps = table.get("shortWraps") or []
        entries.append({"ok": not short_wraps,
                        "detail": f"{path} wide-light: table {table['i']} shortMathWraps={len(short_wraps)}"
                                  + (f" examples={short_wraps[:4]}" if short_wraps else "")})
    unbraced_commas = wide.get("unbracedCommas") or []
    entries.append({"ok": not unbraced_commas,
                    "detail": f"{path} wide-light: unbracedCommas={len(unbraced_commas)}"
                              + (f" examples={unbraced_commas[:5]}" if unbraced_commas else "")})
    hangul_math = wide.get("hangulInMath") or []
    entries.append({"ok": not hangul_math,
                    "detail": f"{path} wide-light: hangulInMath={len(hangul_math)}"
                              + (f" examples={hangul_math[:5]}" if hangul_math else "")})
    for name in ("wide-light", "narrow-light", "min360-light"):
        splits = ((configs.get(name) or {}).get("a11") or {}).get("splits") or []
        entries.append({"ok": not splits,
                        "detail": f"{path} {name}: parenOperatorSplits={len(splits)}"
                                  + (f" examples={splits[:5]}" if splits else "")})
    return entries


def _post_images(config):
    return (config or {}).get("postImages") or []


def _path_has_images(configs):
    return any(_post_images(config) for config in configs.values())


def _alpha(color):
    value = (color or "").strip().lower()
    if value == "transparent":
        return 0.0
    match = re.match(r"rgba?\(([^)]+)\)", value)
    if not match:
        return 1.0
    parts = [part for part in re.split(r"[,/ ]+", match.group(1).strip()) if part]
    return float(parts[3]) if len(parts) > 3 else 1.0


def _visible_width(image):
    widths = image.get("borderWidths") or [0, 0, 0, 0]
    return float(image.get("w") or 0) - float(widths[3]) - float(widths[1])


def source_og_card_checks(path, configs):
    entries = []
    for name, config in (configs or {}).items():
        card = (config or {}).get("sourceOgCard")
        if not card:
            continue
        lines = card.get("lines") or {}
        gaps = card.get("gaps") or []
        vw = float(card.get("vw") or 0)
        layout_ok = (
            not card.get("hasCta")
            and card.get("imgAlt") == ""
            and not card.get("metaHasHangul")
            and lines.get("meta") == 1
            and lines.get("desc") == 1
            and 1 <= int(lines.get("title") or 0) <= 2
            and all(abs(float(g) - 8.0) <= 1.5 for g in gaps)
        )
        if vw >= 641:
            card_h = float((card.get("card") or {}).get("h") or 0)
            img_h = float((card.get("img") or {}).get("h") or 0)
            desktop_ok = (
                abs(float(card.get("letterbox") or 0)) <= 1.0
                and abs(card_h - (img_h + 2.0)) <= 1.5
                and abs(float(card.get("padTop") or 0) - float(card.get("padBottom") or 0)) <= 2.0
            )
        else:
            desktop_ok = True
        entries.append({
            "ok": layout_ok and desktop_ok,
            "detail": (
                f"{path} {name} .source-og-card layout: vw={vw} lines={lines} gaps={gaps} "
                f"letterbox={card.get('letterbox')} pad=({card.get('padTop')}, {card.get('padBottom')}) "
                f"hasCta={card.get('hasCta')} imgAlt={card.get('imgAlt')!r} metaHasHangul={card.get('metaHasHangul')}"
            ),
        })
        if name in A12_CONFIGS:
            bp = card.get("borderPixels") or {}
            border_ok = card.get("imgBoxShadow") == "none" and bool(bp.get("ok"))
            entries.append({
                "ok": border_ok,
                "detail": (
                    f"{path} {name} .source-og-card border: imgBoxShadow={card.get('imgBoxShadow')!r} "
                    f"restMismatches={bp.get('restMismatches')} focusMismatches={bp.get('focusMismatches')}"
                ),
            })
    return entries


def a12_checks(path, configs):
    card_entries = source_og_card_checks(path, configs)
    if not _path_has_images(configs) and not card_entries:
        return [{"ok": True, "na": True, "detail": f"{path}: 본문 이미지 0건 (A12 해당 없음)"}]
    entries = []
    for name in A12_CONFIGS:
        config = configs.get(name) or {}
        rule = config.get("ruleColor") or ""
        for image in _post_images(config):
            shadow = image.get("boxShadow") or ""
            ok = bool(rule) and rule in shadow and "0px 0px 0px 1px" in shadow
            entries.append({
                "ok": ok,
                "detail": f"{path} {name} {image.get('src')}: boxShadow={shadow!r} rule={rule!r}",
            })
    entries.extend(card_entries)
    return entries


def a13_checks(path, configs):
    if not _path_has_images(configs):
        return [{"ok": True, "na": True, "detail": f"{path}: 본문 이미지 0건 (A13 해당 없음)"}]
    entries = []
    for name in A13_CONFIGS:
        config = configs.get(name) or {}
        rule = config.get("ruleColor") or ""
        hairline = []
        for image in _post_images(config):
            shadow = image.get("boxShadow") or ""
            if not (rule and rule in shadow and "0px 0px 0px 1px" in shadow):
                continue
            hairline.append(image)
            widths = image.get("borderWidths") or [0, 0, 0, 0]
            colors = image.get("borderColors") or ["", "", "", ""]
            gaps = [
                f"{side} {width}px {color!r}"
                for side, width, color in zip(("top", "right", "bottom", "left"), widths, colors)
                if float(width) > 0 and _alpha(color) == 0
            ]
            entries.append({
                "ok": not gaps,
                "detail": f"{path} {name} {image.get('src')}: borderGaps={gaps or '없음'} "
                          f"outline={image.get('outline')!r}",
            })
        rows = {}
        for image in hairline:
            key = image.get("rowKey")
            if key is not None:
                rows.setdefault(key, []).append(image)
        for key in sorted(rows):
            row = rows[key]
            if len(row) < 2:
                continue
            widths = [_visible_width(image) for image in row]
            spread = max(widths) - min(widths)
            entries.append({
                "ok": spread <= ROW_WIDTH_TOL,
                "detail": f"{path} {name} row {key}: visibleWidths="
                          f"{[round(width, 1) for width in widths]} spread={spread:.1f}px "
                          f"(기준 <= {ROW_WIDTH_TOL}px)",
            })
    return entries


def _a14_failed_conditions(row):
    opened = row["opened"]
    after_tab = row["afterTab"]
    after_esc = row["afterEsc"]
    after_outside = row["afterOutsideClick"]
    before = row["before"]
    src = (row.get("img") or {}).get("src")
    big = opened.get("big") or {}
    # 바탕의 실제 안쪽 폭보다 넓게 열었다면 그 폭의 1.5배 이상이어야 한다. 조금만 넓게
    # 열려 일부만 잘리는 상태는 만들지 않는다.
    box = opened.get("box") or {}
    width_limit = float(box.get("w") or (float(opened.get("vw") or 0) * 0.96))
    big_w = float(big.get("w") or 0)
    no_slight_overflow = big_w <= width_limit + 1 or big_w >= width_limit * 1.5 - 2
    in_view_ok = bool(opened.get("inView")) or (
        bool(opened.get("scrollMode")) and bool(opened.get("inViewX"))
        and big.get("y") is not None and big["y"] >= 0
        and bool(opened.get("overlayScrollable"))) or (
        # 좁은 화면에서 높이에 맞춰 연 그림은 화면보다 넓다. 왼쪽 끝에서 시작하고 가로로 밀 수 있으면 된다.
        bool(opened.get("wideMode")) and big.get("x") is not None and big["x"] >= -0.5
        and big.get("y") is not None and big["y"] >= 0
        and bool(opened.get("overlayScrollableX")))
    conditions = [
        ("opened.open", bool(opened.get("open"))),
        ("opened.inView", in_view_ok),
        ("opened.ratioErr", opened.get("ratioErr") is not None and opened["ratioErr"] < 0.01),
        ("afterTab.open", bool(after_tab.get("open"))),
        ("afterTab.activeInLightbox", bool(after_tab.get("activeInLightbox"))),
        ("afterEsc.open", not after_esc.get("open")),
        ("afterEsc.activeSrc", after_esc.get("activeSrc") == src),
        ("afterEsc.rootOverflow", after_esc.get("rootOverflow") == before.get("rootOverflow")),
        ("afterOutsideClick.open", not after_outside.get("open")),
        ("afterOutsideClick.rootOverflow",
         after_outside.get("rootOverflow") == before.get("rootOverflow")),
        ("noSlightOverflow", no_slight_overflow),
    ]
    return [name for name, ok in conditions if not ok]


def _a14_state_geometry(row):
    """연 그림의 원래 본문 폭과 바탕 안쪽 상자로부터, 규칙이 내는 열림 폭과 새 규칙 적용 여부를 셈한다."""
    meta = row.get("img") or {}
    opened = row.get("opened") or {}
    big = opened.get("big") or {}
    natural = big.get("natural") or [0, 0]
    rendered = meta.get("width")
    box = opened.get("box") or {}
    box_width = box.get("w")
    box_height = box.get("h")
    if not (natural[0] and natural[1] and rendered and box_width and box_height):
        return None
    ratio = natural[1] / natural[0]
    height_limit = min(box_height * 0.88, box_height * 0.94 - float(opened.get("captionH") or 0))
    fit = min(natural[0], box_width, height_limit / ratio)
    height_fit = min(natural[0], height_limit / ratio)
    expected = (min(max(rendered, min(natural[0], box_width)), box_width)
                if fit < rendered - 1 else fit)
    return {
        "rendered": rendered,
        "fit": fit,
        "heightFit": height_fit,
        "expectedWidth": expected,
        # 반올림 경계에서 판정이 흔들리지 않게 5px 여유를 둔다.
        # lightbox.js와 같이 높이에 맞춘 폭이 바탕 안쪽 폭의 1.5배 이상일 때만 새 규칙이다.
        "newRule": fit < rendered * 1.5 - 5 and height_fit >= box_width * 1.5,
    }


def a14_checks(path, lightbox):
    if not any((data or {}).get("applicable") for data in (lightbox or {}).values()):
        return [{"ok": True, "na": True, "detail": f"{path}: 확대할 그림 0건 (A14 해당 없음)"}]
    entries = []
    for name, data in (lightbox or {}).items():
        if not (data or {}).get("applicable"):
            continue
        for row in data.get("rows") or []:
            meta = row.get("img") or {}
            if row.get("error"):
                entries.append({"ok": False,
                                "detail": f"{path} {name} {meta.get('src')}: error={row['error']}"})
                continue
            failed = _a14_failed_conditions(row)
            opened = row["opened"]
            big = opened.get("big") or {}
            geo = _a14_state_geometry(row)
            if geo and name in ("narrow-light", "narrow-dark") and geo["newRule"]:
                panned = row.get("panned") or {}
                panned_big = panned.get("big") or {}
                vw = opened.get("vw") or 0
                failed += [name_ for name_, ok in (
                    ("narrow.width>=1.5x", (big.get("w") or 0) >= geo["rendered"] * 1.5 - 1),
                    ("narrow.leftEdge", big.get("x") is not None and big["x"] >= -0.5),
                    ("narrow.panToEnd", panned_big.get("right") is not None
                     and panned_big["right"] <= vw + 0.5
                     and bool(panned.get("overlayScrollableX"))),
                ) if not ok]
            if geo and name == "wide-light":
                failed += [name_ for name_, ok in (
                    ("wide.expectedWidth", abs((big.get("w") or 0) - geo["expectedWidth"]) <= 2),
                ) if not ok]
            entries.append({
                "ok": not failed,
                "detail": f"{path} {name} {meta.get('src')}: big={big.get('w')}x{big.get('h')} "
                          f"body={geo and round(geo['rendered'], 1)} "
                          f"in {opened.get('vw')}x{opened.get('vh')} "
                          f"scrollMode={bool(opened.get('scrollMode'))} "
                          f"wideMode={bool(opened.get('wideMode'))} failed={failed or '없음'}",
            })
    return entries


LIGHTBOX_THUMB_STATES = ("normal", "hover", "active")


def _lightbox_thumb_values(thumb):
    """썸 두께 측정값이 보통·올림·누름 모두 숫자로 있으면 돌려준다. 아니면 None."""
    if not isinstance(thumb, dict) or thumb.get("error"):
        return None
    values = {}
    for state in LIGHTBOX_THUMB_STATES:
        value = thumb.get(state)
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            return None
        values[state] = value
    return values


def strict_lightbox_checks(path, lightbox):
    """--strict-lightbox: 연 상태마다 바탕 넘침과 화면 정렬을 잰다.

    wide가 아니면 가로 넘침이 없고(scrollWidth <= clientWidth + 1) 바탕 안 좌우 틈 차이와
    창 기준 좌우 틈 차이가 1px 이하이며, wide면 세로 넘침이 없어야 한다. 열린 모든 상태에서
    바탕 오른쪽 끝이 window.innerWidth와 1px 안이어야 하고, 닫은 뒤 scrollY와 본문 첫 요소 x가
    연 앞과 1px 안으로 같아야 한다. 데스크톱 wide 가로 막대 썸 두께는 같은 상태의 페이지 세로
    막대 썸 두께와 같아야 한다. 처음 연 상태(opened)와 창 크기를 바꾼 뒤(afterResize)를 본다.
    """
    entries = []
    for name, data in (lightbox or {}).items():
        if not (data or {}).get("applicable"):
            continue
        page_thumb = _lightbox_thumb_values((data or {}).get("pageThumb"))
        for row in data.get("rows") or []:
            src = (row.get("img") or {}).get("src")
            if row.get("error"):
                entries.append({"ok": False,
                                "detail": f"{path} {name} {src}: 열지 못함 error={row['error']}"})
                continue
            for state in ("opened", "afterResize"):
                measured = row.get(state)
                if not measured:
                    continue
                if not measured.get("open"):
                    entries.append({"ok": False,
                                    "detail": f"{path} {name} {src} [{state}]: 열린 상태가 아님"})
                    continue
                overlay = measured.get("overlay") or {}
                client_w = overlay.get("clientW")
                client_h = overlay.get("clientH")
                scroll_w = overlay.get("scrollW")
                scroll_h = overlay.get("scrollH")
                left_gap = overlay.get("leftGap")
                right_gap = overlay.get("rightGap")
                overlay_right = overlay.get("right")
                vw = measured.get("vw")
                if None in (client_w, client_h, scroll_w, scroll_h, left_gap, right_gap,
                            overlay_right, vw):
                    entries.append({"ok": False,
                                    "detail": f"{path} {name} {src} [{state}]: 바탕 측정값 없음 {overlay!r}"})
                    continue
                right_diff = abs(overlay_right - vw)
                if measured.get("wideMode"):
                    ok = scroll_h <= client_h + 1 and right_diff <= 1
                    entries.append({
                        "ok": ok,
                        "detail": (f"{path} {name} {src} [{state}] wide {vw}x{measured.get('vh')}: "
                                   f"scrollH={scroll_h} clientH={client_h} "
                                   f"overlayRight={overlay_right} vw={vw} rightDiff={round(right_diff, 2)}"),
                    })
                else:
                    screen_left = measured.get("screenLeftGap")
                    screen_right = measured.get("screenRightGap")
                    if None in (screen_left, screen_right):
                        entries.append({"ok": False,
                                        "detail": f"{path} {name} {src} [{state}]: 창 기준 틈 측정값 없음"})
                        continue
                    gap_diff = abs(left_gap - right_gap)
                    win_diff = abs(screen_left - screen_right)
                    ok = scroll_w <= client_w + 1 and gap_diff <= 1 and win_diff <= 1 and right_diff <= 1
                    mode = "scroll" if measured.get("scrollMode") else "fit"
                    entries.append({
                        "ok": ok,
                        "detail": (f"{path} {name} {src} [{state}] {mode} {vw}x{measured.get('vh')}: "
                                   f"scrollW={scroll_w} clientW={client_w} "
                                   f"leftGap={left_gap} rightGap={right_gap} gapDiff={round(gap_diff, 2)} "
                                   f"screenLeftGap={screen_left} screenRightGap={screen_right} "
                                   f"winDiff={round(win_diff, 2)} "
                                   f"overlayRight={overlay_right} vw={vw} rightDiff={round(right_diff, 2)}"),
                    })
            if not (row.get("opened") or {}).get("open"):
                continue
            before = row.get("before") or {}
            base_y = before.get("scrollY")
            base_x = before.get("bodyFirstX")
            if base_y is None or base_x is None:
                entries.append({"ok": False,
                                "detail": f"{path} {name} {src}: 연 앞 scrollY/본문 x 측정값 없음"})
            else:
                for state in ("afterEsc", "afterOutsideClick"):
                    closed = row.get(state) or {}
                    closed_y = closed.get("scrollY")
                    closed_x = closed.get("bodyFirstX")
                    if closed_y is None or closed_x is None:
                        entries.append({"ok": False,
                                        "detail": f"{path} {name} {src} [{state}]: 닫은 뒤 측정값 없음"})
                        continue
                    y_diff = abs(closed_y - base_y)
                    x_diff = abs(closed_x - base_x)
                    entries.append({
                        "ok": y_diff <= 1 and x_diff <= 1,
                        "detail": (f"{path} {name} {src} [{state}]: scrollY={closed_y} (연 앞 {base_y}) "
                                   f"diff={round(y_diff, 2)} bodyFirstX={closed_x} (연 앞 {base_x}) "
                                   f"diff={round(x_diff, 2)}"),
                    })
            opened = row.get("opened") or {}
            if opened.get("wideMode") and (data or {}).get("thumbEligible"):
                wide_values = _lightbox_thumb_values(row.get("wideThumb"))
                if page_thumb is None or wide_values is None:
                    entries.append({
                        "ok": False,
                        "detail": (f"{path} {name} {src} wide: 썸 두께 측정값 없음 "
                                   f"page={data.get('pageThumb')!r} wide={row.get('wideThumb')!r}"),
                    })
                else:
                    same = all(wide_values[s] == page_thumb[s] for s in LIGHTBOX_THUMB_STATES)
                    entries.append({
                        "ok": same,
                        "detail": (f"{path} {name} {src} wide: pageThumb={page_thumb} "
                                   f"wideThumb={wide_values}"),
                    })
    if not entries:
        return [{"ok": True, "na": True,
                 "detail": f"{path}: 확대해 잰 그림 0건 (strict-lightbox 해당 없음)"}]
    return entries


def a15_checks(path, configs):
    quotes = (configs.get("wide-light") or {}).get("quotes")
    if not quotes:
        return [{"ok": True, "na": True, "detail": f"{path}: 곧은 따옴표 측정 없음 (A15 해당 없음)"}]
    hits = quotes.get("hits") or []
    sample = "; ".join(repr(hit) for hit in hits[:3])
    return [{
        "ok": quotes.get("hitCount", 0) == 0,
        "detail": f"{path} wide-light: blocks={quotes.get('blocks', 0)} "
                  f"hitCount={quotes.get('hitCount', 0)}" + (f" / {sample}" if sample else ""),
    }]


def a16_checks(path, configs):
    has_figs = any(((cfg or {}).get("diagrams") or {}).get("figs") for cfg in configs.values())
    if not has_figs:
        return [{"ok": True, "na": True, "detail": f"{path}: 인라인 도표 0건 (A16 해당 없음)"}]
    entries = []
    for name in A16_CONFIGS:
        figs = (((configs.get(name) or {}).get("diagrams")) or {}).get("figs") or []
        if not figs:
            continue
        all_swatch = []
        all_item = []
        for f in figs:
            dom_ok = (f.get("visibleSvgCount") == 1
                      and f.get("pInside", 0) == 0
                      and f.get("brInside", 0) == 0)
            min_eff = f.get("minEff")
            small = f.get("small") or []
            outside = f.get("outside") or []
            ov = f.get("ov") or []
            cross = f.get("cross") or []
            hr = f.get("headerRow")
            hr_diff = hr.get("rightDiff") if hr else None
            hr_ok = hr is None or (hr_diff is not None and abs(hr_diff) <= DIAGRAM_HEADER_RIGHT_TOL)
            cls = f.get("cls") or ""
            scale = f.get("scale")
            mobile_scale_ok = ("diagram-svg-mobile" not in cls.split()) or (
                scale is not None and scale <= DIAGRAM_MOBILE_MAX_SCALE)
            box_pads = f.get("boxPads") or []
            bad_pads = [b for b in box_pads if (b.get("padRatio") or 1) > DIAGRAM_BOX_PAD_RATIO_MAX]
            bad_right_pads = f.get("badRightPads") or []
            bad_tspan_gaps = f.get("badTspanGaps") or []
            bad_mono_align = f.get("badMonoAlign") or []
            bad_bidi_arrows = f.get("badBidiArrows") or []
            bad_row_align = f.get("badRowAlign") or []
            bad_row_edges = f.get("badRowEdges") or []
            caption_inline_style = bool(f.get("captionInlineStyle"))
            desk_dashed = f.get("deskDashedCount")
            mob_dashed = f.get("mobDashedCount")
            dashed_parity_ok = (desk_dashed is None or mob_dashed is None or desk_dashed == mob_dashed)
            desk_leaf_boxes = f.get("deskLeafBoxCount")
            mob_leaf_boxes = f.get("mobLeafBoxCount")
            leaf_box_parity_ok = (desk_leaf_boxes is None or mob_leaf_boxes is None or desk_leaf_boxes == mob_leaf_boxes)
            desk_step_nums = f.get("deskStepNums")
            mob_step_nums = f.get("mobStepNums")
            step_nums_parity_ok = (desk_step_nums is None or mob_step_nums is None or desk_step_nums == mob_step_nums)
            desk_edges = f.get("deskEdges")
            mob_edges = f.get("mobEdges")
            edge_parity_ok = (desk_edges is None or mob_edges is None or desk_edges == mob_edges)
            ok = (dom_ok and min_eff is not None and min_eff >= DIAGRAM_MIN_EFF_PX
                  and mobile_scale_ok and dashed_parity_ok
                  and leaf_box_parity_ok and step_nums_parity_ok and edge_parity_ok
                  and not small and not outside and not ov and not cross
                  and not bad_pads and not bad_right_pads and not bad_tspan_gaps
                  and not bad_mono_align and not bad_bidi_arrows
                  and not bad_row_align and not bad_row_edges
                  and not caption_inline_style and hr_ok)
            edge_diff_str = ""
            if not edge_parity_ok:
                only_desk = [e for e in (desk_edges or []) if e not in (mob_edges or [])]
                only_mob = [e for e in (mob_edges or []) if e not in (desk_edges or [])]
                edge_diff_str = f" onlyDeskEdges={only_desk[:4]} onlyMobEdges={only_mob[:4]}"
            entries.append({
                "ok": ok,
                "detail": (
                    f"{path} {name} fig{f.get('fig')} ({f.get('cls')}): "
                    f"eff={min_eff}..{f.get('maxEff')} small={len(small)} "
                    f"outside={len(outside)} ov={len(ov)} cross={len(cross)} "
                    f"badPads={len(bad_pads)} badRightPads={len(bad_right_pads)} "
                    f"badTspanGaps={len(bad_tspan_gaps)} "
                    f"badMonoAlign={len(bad_mono_align)} "
                    f"badBidiArrows={len(bad_bidi_arrows)} "
                    f"badRowAlign={len(bad_row_align)} "
                    f"badRowEdges={len(bad_row_edges)} "
                    f"captionInlineStyle={caption_inline_style} "
                    f"dashed={desk_dashed}/{mob_dashed} "
                    f"leafBoxes={desk_leaf_boxes}/{mob_leaf_boxes} "
                    f"stepNums={desk_step_nums}/{mob_step_nums} "
                    f"edges={len(desk_edges) if desk_edges is not None else None}/{len(mob_edges) if mob_edges is not None else None} "
                    f"headerRightDiff={hr_diff} scale={scale}"
                    + edge_diff_str
                    + (f" padFailures={bad_pads[:3]}" if bad_pads else "")
                    + (f" rightPadFailures={bad_right_pads[:5]}" if bad_right_pads else "")
                    + (f" tspanGapFailures={bad_tspan_gaps[:5]}" if bad_tspan_gaps else "")
                    + (f" bidiFailures={bad_bidi_arrows[:3]}" if bad_bidi_arrows else "")
                    + (f" rowAlignFailures={bad_row_align[:3]}" if bad_row_align else "")
                    + (f" rowEdgeFailures={bad_row_edges[:3]}" if bad_row_edges else "")
                    + (f" monoAlignFailures={bad_mono_align[:5]}" if bad_mono_align else "")
                ),
            })
            if hr:
                all_swatch.extend(hr.get("swatchGaps") or [])
                all_item.extend(hr.get("itemGaps") or [])
        if len(all_swatch) >= 2:
            spread = round(max(all_swatch) - min(all_swatch), 1)
            entries.append({
                "ok": spread <= DIAGRAM_SWATCH_GAP_TOL,
                "detail": f"{path} {name} legend swatchGaps={all_swatch} spread={spread}px "
                          f"(기준 <= {DIAGRAM_SWATCH_GAP_TOL}px)",
            })
        if len(all_item) >= 2:
            spread = round(max(all_item) - min(all_item), 1)
            entries.append({
                "ok": spread <= DIAGRAM_ITEM_GAP_TOL,
                "detail": f"{path} {name} legend itemGaps={all_item} spread={spread}px "
                          f"(기준 <= {DIAGRAM_ITEM_GAP_TOL}px)",
            })
    return entries


# A17: 넘치는 표 첫 열 고정(post.js의 is-sticky-first). 여유 폭 기준은 post.js와 같다.
# 2칸 표는 고정하지 않는다(post.js의 cols >= 3 조건).
MIN_COLUMN_EM = 8
MIN_TABLE_COLS = 3
A17_CONFIGS = ("min360-light", "narrow-light", "min390-light", "min414-light", "narrow-dark", "wide-light")


def a5_overflow_checks(path, row):
    candidate = (not row['natural'] and not row['squeezed'] and row['cols'] >= 3
                 and row['longCell'] and row['maxContentWidth'] > row['wrapClient'] + 1)
    expected = row['natural'] or row['squeezed'] or candidate
    rejected = (candidate and not row['isOverflowing'] and row.get('minimumMaxColumn') is not None
                and row['minimumMaxColumn'] > row['minimumVisible'] + 1)
    return [{'ok': row['isOverflowing'] == expected or rejected,
             'detail': f"{path} table {row['index']}: overflowing={row['isOverflowing']} "
                       f"natural={row['natural']} squeezed={row['squeezed']} candidate={candidate} "
                       f"minimum={row.get('minimumMaxColumn')}/{row.get('minimumVisible')}"}]


def a17_checks(path, configs):
    entries = []
    tables = 0
    for name in A17_CONFIGS:
        for row in ((configs.get(name) or {}).get("sticky") or []):
            tables += 1
            width = row.get("firstCellWidth")
            wrap = row.get("wrapClient") or 0
            font = row.get("fontSize")
            room = None if width is None else wrap - width
            need = None if font is None else font * MIN_COLUMN_EM
            cols = row.get("cols")
            cols_fit = row.get("colsFit", True)
            expected = (bool(row.get("overflowing")) and cols is not None and cols >= MIN_TABLE_COLS
                        and width is not None and wrap > 0 and need is not None and room >= need
                        and bool(cols_fit))
            bg = row.get("firstCellBg") or {}
            body = row.get("bodyBg") or {}
            bg_same = (bg.get("a") == 1 and body.get("a") is not None
                       and (bg.get("r"), bg.get("g"), bg.get("b"))
                       == (body.get("r"), body.get("g"), body.get("b")))
            if expected:
                head_left = row.get("firstLeftDiff")
                body_left = row.get("bodyLeftDiff")
                scroll_left = row.get("scrollLeft")
                max_scroll = row.get("maxScroll")
                at_end = (scroll_left is not None and max_scroll is not None
                          and abs(scroll_left - max_scroll) <= 1)
                ok = (bool(row.get("sticky"))
                      and head_left is not None and body_left is not None
                      and abs(head_left) <= 1 and abs(body_left) <= 1 and at_end and bg_same)
                detail = (f"{path} {name} table {row.get('index')} ({cols}칸): sticky={row.get('sticky')} "
                          f"expected=True room={room}px need={need}px "
                          f"headLeftDiff={row.get('firstLeftDiff')} bodyLeftDiff={row.get('bodyLeftDiff')} "
                          f"scroll={scroll_left}/{max_scroll} bg={bg} bodyBg={body}")
            else:
                must_stick_390 = (name == "min390-light" and bool(row.get("overflowing"))
                                  and cols is not None and cols >= MIN_TABLE_COLS and bool(cols_fit))
                ok = (not must_stick_390 and not row.get("sticky")
                      and row.get("bodyCellPosition") == "static")
                detail = (f"{path} {name} table {row.get('index')} ({cols}칸): sticky={row.get('sticky')} "
                          f"expected=False bodyPosition={row.get('bodyCellPosition')} "
                          f"overflowing={row.get('overflowing')} room={room}px need={need}px"
                          + (" (390px 넘치는 3칸+ 표는 첫 열 고정 필수)" if must_stick_390 else ""))
            entries.append({"ok": ok, "detail": detail})
    if not tables:
        entries.append({"ok": True, "na": True, "detail": f"{path}: A17 대상 폭 표 0건 (A17 해당 없음)"})
    return entries


def a18_checks(path, configs):
    """A18: 고정 표 첫 열과 둘째 열의 그려진 가로 괘선 y 목록이 같은지, 표 맨 아래 줄이 두 열 모두에 있는지.

    측정값(configs[name]["seams"])은 verify_article_ui.py가 rest/end 스크린샷에서 만든다.
    """
    entries = []
    tables = 0
    for name in A17_CONFIGS:
        for rec in ((configs.get(name) or {}).get("seams") or []):
            tables += 1
            states = rec.get("states") or {}
            bad = [state for state in ("rest", "end") if not (states.get(state) or {}).get("ok")]
            lines = sum(len((states.get(state) or {}).get("a") or [])
                        + len((states.get(state) or {}).get("strongA") or [])
                        for state in ("rest", "end"))
            if bad:
                bits = []
                for state in bad:
                    s = states.get(state) or {}
                    bits.append(f"{state}: a={str(s.get('a'))[:200]} b={str(s.get('b'))[:200]} "
                                f"strongA={s.get('strongA')} strongB={s.get('strongB')} "
                                f"bottomA={s.get('bottomA')} bottomB={s.get('bottomB')} "
                                f"reason={s.get('reason')}")
                detail = (f"{path} {name} table {rec.get('table')} ({rec.get('text')}): "
                          f"괘선 어긋남 {'; '.join(bits)}")
                entries.append({"ok": False, "detail": detail})
            else:
                entries.append({"ok": True,
                                "detail": f"{path} {name} table {rec.get('table')}: "
                                          f"rest+end 괘선 {lines}줄 일치, 표 맨 아래 줄 확인"})
    if not tables:
        entries.append({"ok": True, "na": True, "detail": f"{path}: A18 대상 고정 표 0건 (A18 해당 없음)"})
    return entries


def a19_checks(path, rows):
    """A19: 창 높이만 바뀐 뒤에도 밀어 둔 넘치는 표의 scrollLeft와 두 클래스가 그대로인지."""
    entries = []
    for row in rows or []:
        before = row.get("before") or {}
        after = row.get("after") or {}
        pushed = (before.get("scrollLeft") or 0) > 1
        kept = (after.get("scrollLeft") is not None and before.get("scrollLeft") is not None
                and abs(after["scrollLeft"] - before["scrollLeft"]) <= 1)
        same_classes = (after.get("overflowing") == before.get("overflowing")
                        and after.get("sticky") == before.get("sticky"))
        ok = pushed and kept and same_classes
        detail = (f"{path} narrow-light table {row.get('table')} ({row.get('text')}): "
                  f"높이만 변경 전 scrollLeft={before.get('scrollLeft')}/{before.get('max')} "
                  f"overflowing={before.get('overflowing')} sticky={before.get('sticky')} → "
                  f"후 scrollLeft={after.get('scrollLeft')}/{after.get('max')} "
                  f"overflowing={after.get('overflowing')} sticky={after.get('sticky')}"
                  f"{'' if pushed else ' (밀리지 않아 판정 불가)'}")
        entries.append({"ok": ok, "detail": detail})
    if not entries:
        entries.append({"ok": True, "na": True, "detail": f"{path}: A19 대상 넘치는 표 0건 (A19 해당 없음)"})
    return entries


def run_table_checks(reports):
    aggregate = {key: [] for key in ("A17", "A18", "A19")}
    sticky_seen = any(
        table.get("sticky")
        for report in reports.values()
        for config in report["configs"].values()
        for table in (config.get("sticky") or [])
    )
    if not sticky_seen:
        aggregate["A17"].append(
            {"ok": False, "na": False, "detail": "A17: 전체 실행에서 is-sticky-first가 붙은 표 0건"})
    seam_tables = sum(
        len(config.get("seams") or [])
        for report in reports.values()
        for config in report["configs"].values()
    )
    if not seam_tables:
        aggregate["A18"].append(
            {"ok": False, "na": False, "detail": "A18: 전체 실행에서 검사한 고정 표 0건"})

    height_tables = sum(len(report["heightResize"]) for report in reports.values())
    if not height_tables:
        aggregate["A19"].append(
            {"ok": False, "na": False, "detail": "A19: 전체 실행에서 검사한 넘치는 표 0건"})
    if reports:
        for key, entries in aggregate.items():
            for entry in entries:
                entry.update(ok=True, na=True, detail=f"{entry['detail']} ({key} 해당 없음)")
    return aggregate


def summarize_checks(entries, limit=40):
    graded = [entry for entry in entries if not entry.get("na")]
    na = [entry for entry in entries if entry.get("na")]
    failed = [entry for entry in graded if not entry["ok"]]
    return {
        "checked": len(graded),
        "na": len(na),
        "passed": len(graded) - len(failed),
        "failed": len(failed),
        "pass": bool(entries) and not failed,
        "failures": failed[:limit],
        "naDetails": [entry["detail"] for entry in na][:5],
    }


def a21_checks(path, samples, diagram_counts):
    widths = ('360', '375', '390', '414')
    arrays = [samples.get(width, []) for width in widths]
    if not any(diagram_counts.get(width, 0) for width in widths):
        return [{'ok': True, 'na': True,
                 'detail': f'{path}: 모바일 도식 0건 (A21 해당 없음)'}]
    if not all(arrays) or len({len(a) for a in arrays}) != 1:
        return [{'ok': False,
                 'detail': f'{path}: 모바일 도식 글자 목록이 비었거나 폭마다 길이가 다름 {arrays}'}]
    entries = []
    for i, values in enumerate(zip(*arrays)):
        low, high = min(values), max(values)
        entries.append({'ok': low > 0 and high / low <= 1.005,
                        'detail': f'{path} SVG text {i}: {values}'})
    return entries


def list_peek_row(slug, width, info):
    items = info['items']
    text_length = info['textLength']
    summary_kind = 'list' if items else 'paragraph' if text_length else 'empty'
    bad_display = [it['li'] for it in items if it['display'] != 'block']
    bad_kids = [
        f"li{it['li']}:{k['tag']}({k['text']!r} w={k['w']} h={k['h']} relLeft={k['relLeft']})"
        for it in items
        for k in it['kids']
        if k['relLeft'] < -1 or k['tall'] or k['w'] <= 20
    ]
    return {
        'slug': slug,
        'width': width,
        'expanded': info['expanded'] == 'true',
        'itemCount': len(items),
        'summaryKind': summary_kind,
        'summaryTextLength': text_length,
        'badDisplay': bad_display,
        'badKids': bad_kids,
        'ok': (info['expanded'] == 'true' and summary_kind != 'empty'
               and not bad_display and not bad_kids),
    }


def list_peek_math_row(slug, width, scheme, info, page_math, payload_math, source_has_dollar):
    """A27: 목록에서 펼친 요약 패널의 수식. info는 .katex 개수(katexCount)와 .katex를 뺀 패널 글(text)."""
    base = {'slug': slug, 'width': width, 'scheme': scheme, 'pageMath': page_math, 'payloadMath': payload_math}
    if not info or not info.get('expanded'):
        return dict(base, ok=False, reason='목록에서 행이나 펼친 패널을 찾지 못함')
    text = info['text']
    katex_count = info['katexCount']
    problems = []
    if bool(payload_math) != bool(page_math):
        problems.append(f'peek.json math({payload_math})가 본문 페이지 math({page_math})와 다름')
    if page_math and source_has_dollar:
        if katex_count < 1:
            problems.append('수식 글인데 .katex가 없음')
        if '$' in text:
            problems.append('원문 $가 남음')
    if not page_math and katex_count:
        problems.append(f'수식 글이 아닌데 .katex {katex_count}개')
    if '[^' in text:
        problems.append('각주 표지 [^ 가 남음')
    return dict(base, ok=not problems, katexCount=katex_count, reason='; '.join(problems))


def list_peek_css_row(case, held, final, *, summary_has_math=True):
    """A27 추가: KaTeX 스타일시트를 붙잡거나(hold) 막았을 때(abort) 수식이 두 벌로 겹치지 않는다."""
    problems = []
    if case == 'hold':
        if not held['busy'] or held['katexCount']:
            problems.append(f"스타일시트를 기다리는 동안 busy={held['busy']} .katex={held['katexCount']}")
        if summary_has_math and final['katexCount'] < 1:
            problems.append('스타일시트를 놓은 뒤 .katex가 없음')
    else:
        if final['katexCount']:
            problems.append(f"스타일시트 실패인데 .katex {final['katexCount']}개")
        if not final['textLength'] or not final['hasGo']:
            problems.append('요약 글이나 전문 읽기 링크가 없음')
    if final['visibleMathml']:
        problems.append(f"보이는 .katex-mathml {final['visibleMathml']}개(수식이 두 벌)")
    return {'case': case, 'ok': not problems, 'katexCount': final['katexCount'], 'reason': '; '.join(problems)}


def list_peek_state_row(scene, width, info):
    """A28: 요약 펼치기의 로딩과 실패 표시가 .peek-summary 틀의 시작선에서 한 줄로 서고, 접었다 펼치면 다시 불러온다."""
    base = {'scene': scene, 'width': width}
    if not info or not info.get('loading') or not info.get('error'):
        return dict(base, ok=False, reason='행이나 로딩, 실패 표시를 찾지 못함')
    problems = []
    loading, error, loaded_x = info['loading'], info['error'], info['loadedX']
    if abs(loading['x'] - loaded_x) > 1:
        problems.append(f"로딩 표시 x가 요약 x와 {round(abs(loading['x'] - loaded_x))}px 다름")
    if loading['rects'] != 1:
        problems.append(f"로딩 표시가 {loading['rects']}줄")
    if loading['overflow'] > 0:
        problems.append(f"로딩 중 가로 넘침 {loading['overflow']}px")
    label, go = error.get('label'), error.get('go')
    if not label or not go:
        problems.append('실패 안내나 전문 읽기 링크가 없음')
    else:
        if abs(label['x'] - go['x']) > 1:
            problems.append(f"실패 안내와 전문 읽기 시작선이 {round(abs(label['x'] - go['x']))}px 다름")
        if abs(label['x'] - loaded_x) > 1:
            problems.append(f"실패 안내 x가 요약 x와 {round(abs(label['x'] - loaded_x))}px 다름")
        if label['rects'] != 1 or go['rects'] != 1:
            problems.append(f"실패 표시 줄 수 안내 {label['rects']}, 링크 {go['rects']}")
    if not info.get('retryLoaded'):
        problems.append('접었다 다시 펼쳤을 때 요약이 다시 불러와지지 않음')
    return dict(base, ok=not problems, reason='; '.join(problems))


def a22_checks(path, rows):
    if not rows:
        return [{'ok': True, 'na': True,
                 'detail': f'{path}: 머리 고정 대상 표(머리보다 100px 넘게 큰 표) 0건 (A22 해당 없음)'}]
    entries = []
    for row in rows:
        edges = row['edges'] + row['afterScrollEdges'] + row['afterResizeEdges']
        ok = (all(abs(row[k]) <= 1 for k in ('topDiff', 'afterScrollTop', 'afterResizeTop')) and all(row[k] for k in ('edges', 'afterScrollEdges', 'afterResizeEdges'))
              and all(abs(x) <= 1 for x in edges)
              and row['hiddenAfter'] and row['inert'] and row['tabSafe'])
        entries.append({'ok': ok, 'detail': f'{path} A22 {row}'})
    return entries


def a22_rule_checks(path, rows):
    return [{'ok': bool(row['top'] and row['bottom'] and row['beforeThickness'] > 0
                        and row['afterThickness'] > 0
                        and abs(row['beforeThickness'] - row['afterThickness']) <= 1),
             'detail': f"{path} A22 rule {row}"} for row in rows]


def a23_synthetic_coverage(reports):
    return any(row.get('synthetic') for report in reports.values() for row in report.get('synthetic', []))


def a23_checks(path, rows):
    entries = []
    for row in rows:
        if row['cols'] < 3:
            continue
        ok = (not (row['natural'] or row['squeezed']) or not row['expanded'])
        if row['expanded']:
            ok = (ok and row['overflowing'] and row['maxColumn'] <= row['visible'] + 1
                  and row['lines'] < row['linesBefore'])
        if not row['overflowing']:
            ok = ok and row['scroll'] <= row['client'] + 1
        if 'expectedOverflow' in row:
            ok = ok and row['expanded'] == row['expectedOverflow']
        if row.get('synthetic'):
            ok = ok and row['expanded'] and row['maxContentWidth'] > 3 * row['client']
        entries.append({'ok': bool(ok), 'detail': f'{path} A23 {row}'})
    return entries


SHORT_CELL_WIDTH_LIMIT = 100


def short_first_cell(text):
    value = (text or "").strip()
    return len(value) <= 6 or bool(re.fullmatch(r"\d{4}", value))


def a3_checks(path, configs):
    """4칸 표 첫 칸 min-width는 모든 표가 auto여야 하고, 짧은 첫 칸의 100px 상한은
    표 엔진이 첫 칸을 묶는 펼친 표(래퍼에 is-expanded)에만 건다."""
    entries = []
    for name in ("narrow-light", "wide-light"):
        for table in configs[name]["tables"]:
            if table["cols"] != 4:
                continue
            min_width = table["firstCellMinWidth"]
            entries.append({"ok": min_width in ("auto", "0px", "0"),
                            "detail": f"{path} {name} table {table['i']} (4칸): minWidth={min_width} "
                                      f"width={table['firstCellWidth']}px text={table['firstCellText']!r}"})
            if not short_first_cell(table["firstCellText"]):
                continue
            label = f"{path} {name} table {table['i']} (4칸, 짧은 첫 칸)"
            if "is-expanded" not in (table.get("wrapper") or "").split():
                entries.append({"ok": True,
                                "detail": f"{label}: 펼친 표가 아니라 너비 단언을 생략 width={table['firstCellWidth']}px"})
                continue
            entries.append({"ok": table["firstCellWidth"] is not None and table["firstCellWidth"] <= SHORT_CELL_WIDTH_LIMIT,
                            "detail": f"{label}: width={table['firstCellWidth']}px (기준 <= {SHORT_CELL_WIDTH_LIMIT}px)"})
    return entries


def a24_checks(path, rows):
    if not rows:
        return [{"ok": True, "na": True, "detail": f"{path}: 본문 그림 0건 (A24 해당 없음)"}]
    entries = []
    for row in rows:
        width, height = row.get('attrWidth'), row.get('attrHeight')
        ok = (bool(width and height) and row.get('loaded') and not row.get('complete')
              and abs(row['height'] - row['width'] * height / width) <= 1
              and row.get('anchorShift') is not None and abs(row['anchorShift']) <= 2)
        entries.append({'ok': bool(ok), 'detail': f'{path} A24 {row}'})
    return entries


def a29_checks(path, configs):
    wide_tables = configs["wide-light"]["tables"]
    tablet_tables = {table["i"]: table for table in configs["tablet-light"]["tables"]}
    if not wide_tables:
        return [{"ok": True, "na": True, "detail": f"{path}: 표 0건 (A29 해당 없음)"}]
    entries = []
    for wide in wide_tables:
        tablet = tablet_tables[wide["i"]]
        wide_hidden = max(0, wide["wrapScroll"] - wide["wrapClient"])
        tablet_hidden = max(0, tablet["wrapScroll"] - tablet["wrapClient"])
        entries.append({"ok": wide_hidden <= tablet_hidden,
                        "detail": f"{path} table {wide['i']}: wideHidden={wide_hidden}px "
                                  f"tabletHidden={tablet_hidden}px"})
    return entries


def a30_checks(path, configs):
    entries = []
    for name, config in configs.items():
        body = config.get("bodyCodeMetrics")
        if not isinstance(body, list):
            entries.append({"ok": False, "detail": f"{path} {name}: 본문 코드 측정값 누락"})
            body = []
        groups = [("본문", body)]
        groups.extend((f"table {table['i']}", table.get("codeMetrics") or [])
                      for table in config["tables"] if not table["overflowing"])
        for label, codes in groups:
            short = [c for c in codes if c["inline"] and 1 <= c["textLength"] <= 24]
            if codes is body and len(short) < config.get("bodyShortCodeCount", 0):
                entries.append({"ok": False, "detail": f"{path} {name}: 본문 짧은 코드 측정 개수 부족"})
            for code in short:
                entries.append({"ok": code["rectCount"] == 1,
                                "detail": f"{path} {name}@{config['viewport']['w']}px {label}: "
                                          f"code={code['text']!r} rects={code['rectCount']}"})
    if not entries:
        return [{"ok": True, "na": True, "detail": f"{path}: 검사할 짧은 인라인 코드 없음 (A30 해당 없음)"}]
    return entries


def a26_checks(path, configs):
    """375px에서 넘치는 3칸 이상 표는 첫 열이 고정되고, 둘째 열부터 각 열의 글 폭이 남는 폭 안에 들어온다.
    또한 360/375/390/414px에서 첫 열이 고정된 넘치는 표를 오른쪽 끝까지 밀었을 때 마지막 열 글이 고정 열 오른쪽에서
    4px 이상 떨어져 시작하고, 가운데 열도 남는 폭 안에 들어와 어느 위치에선가 글 전체가 보여야 한다."""
    narrow = configs.get('narrow-light') or {}
    tables = narrow.get('tables') or []
    targets = [t for t in tables
               if bool(t.get('overflowing')) and (t.get('cols') or 0) >= 3]
    entries = []
    for t in targets:
        sticky = bool(t.get('sticky'))
        need_widths = t.get('colNeedWidths') or []
        visible = t.get('visibleWidth')
        if visible is None:
            wrap_client = t.get('wrapClient') or 0
            first_w = t.get('firstCellWidth') or 0
            visible = round(wrap_client - (first_w if sticky else 0))
        headers = t.get('colHeaders') or []
        rest_needs = need_widths[1:]
        max_need = max(rest_needs) if rest_needs else 0
        over_cols = [
            f"{idx + 2}열({headers[idx + 1] if idx + 1 < len(headers) else ''}={w}px>{visible}px)"
            for idx, w in enumerate(rest_needs)
            if w > visible + 1
        ]
        ok = sticky and bool(rest_needs) and not over_cols
        entries.append({'ok': bool(ok),
                        'detail': f"{path} 375 table {t.get('i')} ({t.get('cols')}칸): "
                                  f"sticky={sticky} visible={visible}px maxNeed={max_need}px "
                                  f"colNeedWidths={need_widths} over={over_cols} headers={headers}"})

    for width, cfg_name in ((360, 'min360-light'), (375, 'narrow-light'),
                            (390, 'min390-light'), (414, 'min414-light')):
        cfg = configs.get(cfg_name) or {}
        for t in (cfg.get('tables') or []):
            if not (bool(t.get('overflowing')) and (t.get('cols') or 0) >= 3):
                continue
            sticky = bool(t.get('sticky'))
            wrap_first = bool(t.get('wrapFirst'))
            spills = t.get('firstColSpills') or []
            mid_breaks = t.get('firstColMidWordBreaks') or []
            orphan_vers = t.get('firstColOrphanVersions') or []
            if wrap_first and not sticky:
                entries.append({'ok': False,
                                'detail': f"{path} {width} table {t.get('i')} ({t.get('cols')}칸): "
                                          f"is-wrap-first가 붙었으나 is-sticky-first가 아님"})
            if not sticky:
                if cfg_name != 'narrow-light':
                    entries.append({'ok': False,
                                    'detail': f"{path} {width} table {t.get('i')} ({t.get('cols')}칸): "
                                              f"sticky=False (360~414px 넘치는 3칸+ 표는 첫 열 고정 필수)"})
                continue
            if spills:
                entries.append({'ok': False,
                                'detail': f"{path} {width} table {t.get('i')} ({t.get('cols')}칸): "
                                          f"고정 첫 열 글이 칸 안쪽 여백을 넘어 넘침 spills={spills}"})
            if mid_breaks or orphan_vers:
                entries.append({'ok': False,
                                'detail': f"{path} {width} table {t.get('i')} ({t.get('cols')}칸): "
                                          f"첫 열 줄바꿈 위반 midWord={mid_breaks} orphanVersion={orphan_vers}"})
            gap = t.get('lastColEndGap')
            if gap is None:
                continue
            need_widths = t.get('colNeedWidths') or []
            visible = t.get('visibleWidth')
            if visible is None:
                wrap_client = t.get('wrapClient') or 0
                first_w = t.get('firstCellWidth') or 0
                visible = round(wrap_client - first_w)
            headers = t.get('colHeaders') or []
            mid_needs = need_widths[1:-1]
            mid_over = [
                f"{idx + 2}열({headers[idx + 1] if idx + 1 < len(headers) else ''}={w}px>{visible}px)"
                for idx, w in enumerate(mid_needs)
                if w > visible + 1
            ]
            ok = (gap >= 4.0) and not mid_over
            entries.append({'ok': bool(ok),
                            'detail': f"{path} {width} table {t.get('i')} ({t.get('cols')}칸, sticky 끝까지 밀기): "
                                      f"lastColEndGap={gap}px (기준 >= 4.0px) visible={visible}px "
                                      f"midOver={mid_over}"})

    for width, cfg_name in ((360, 'min360-light'), (375, 'narrow-light'),
                            (390, 'min390-light'), (414, 'min414-light'),
                            (600, 'phablet-light'), (768, 'tablet-light'),
                            (820, 'tablet820-light'), (1024, 'mid-light'),
                            (1440, 'wide-light')):
        cfg = configs.get(cfg_name) or {}
        for t in (cfg.get('tables') or []):
            hyphen_breaks = t.get('tableHyphenBreaks') or []
            if hyphen_breaks:
                entries.append({'ok': False,
                                'detail': f"{path} {width} table {t.get('i')} ({t.get('cols')}칸): "
                                          f"표 칸 안 하이픈 낱말 줄바꿈 위반 tableHyphenBreaks={hyphen_breaks}"})
            paren_breaks = t.get('tableParenTagBreaks') or []
            if paren_breaks:
                entries.append({'ok': False,
                                'detail': f"{path} {width} table {t.get('i')} ({t.get('cols')}칸): "
                                          f"표 칸 안 괄호 표지 줄바꿈 위반 tableParenTagBreaks={paren_breaks}"})
            orphan_ordinals = t.get('tableOrphanOrdinals') or []
            if orphan_ordinals:
                entries.append({'ok': False,
                                'detail': f"{path} {width} table {t.get('i')} ({t.get('cols')}칸): "
                                          f"표 첫 열 번호만 남은 줄바꿈 위반 tableOrphanOrdinals={orphan_ordinals}"})
            first_paren_splits = t.get('firstColParenSplits') or []
            if first_paren_splits:
                entries.append({'ok': False,
                                'detail': f"{path} {width} table {t.get('i')} ({t.get('cols')}칸): "
                                          f"표 첫 열 괄호 표지 줄바꿈 위반 firstColParenSplits={first_paren_splits}"})
            range_breaks = t.get('tableRangeBreaks') or []
            if range_breaks:
                entries.append({'ok': False,
                                'detail': f"{path} {width} table {t.get('i')} ({t.get('cols')}칸): "
                                          f"표 칸 안 범위 줄바꿈 위반 tableRangeBreaks={range_breaks}"})
            adj_repeats = t.get('firstColAdjacentRepeats') or []
            if bool(t.get('sticky')) and adj_repeats:
                entries.append({'ok': False,
                                'detail': f"{path} {width} table {t.get('i')} ({t.get('cols')}칸): "
                                          f"고정 첫 열 본문 값이 이웃한 줄끼리 중복됨 firstColAdjacentRepeats={adj_repeats}"})

    if not entries:
        return [{'ok': True, 'na': True,
                 'detail': f'{path}: 375px 넘치는 3칸 이상 표 0건 (A26 해당 없음)'}]
    return entries


TYPOGRAPHY_JS = r"""
() => {
  const fractions = [], urls = [];
  for (const root of document.querySelectorAll('.post-content')) {
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    const blocks = new Map();
    for (let node; (node = walker.nextNode());) {
      const parent = node.parentElement;
      if (parent.closest('code, pre, .katex, script, style, svg, sup')) continue;
      const block = parent.closest('p, td, th, li, div, h1, h2, h3, h4, figcaption') || root;
      if (!blocks.has(block)) blocks.set(block, []);
      blocks.get(block).push(node);
    }
    for (const nodes of blocks.values()) {
      const text = nodes.map(n => n.data).join('');
      const rect = offset => {
        for (const node of nodes) {
          if (offset < node.length) {
            const range = document.createRange();
            range.setStart(node, offset);
            range.setEnd(node, offset + 1);
            return range.getBoundingClientRect();
          }
          offset -= node.length;
        }
      };
      for (const m of text.matchAll(/\d+분의[ \u00a0]\d/g)) {
        const first = rect(m.index), last = rect(m.index + m[0].length - 1);
        if (first.height && last.height)
          fractions.push({text: m[0], ok: first.bottom > last.top && last.bottom > first.top});
      }
    }
    for (const link of root.querySelectorAll('a')) {
      const text = link.textContent.trim();
      if (/^https?:\/\//.test(text))
        urls.push({text, ok: getComputedStyle(link).fontVariantLigatures === 'none'});
    }
  }
  return {fractions, urls};
}
"""


def typography_checks(path, configs, kind):
    checks = []
    for name, config in configs.items():
        rows = config['typography'][kind]
        failures = [row['text'] for row in rows if not row['ok']]
        checks.append(dict(ok=not failures, na=not rows,
                           detail=f"{path} {name} {kind} {len(rows)}건, 위반 {failures}"))
    return checks
