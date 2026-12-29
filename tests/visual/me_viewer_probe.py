from pathlib import Path

HEIGHT = {1440: 900, 1280: 800, 834: 1100, 390: 844, 360: 800}


def scenario(probe):
    probe.use_gpu()
    url = probe.serve("static/me")
    graph = Path("static/me/data/graph.json").read_bytes()

    def visit(page, ctx):
        width, name = ctx['width'], ctx['name']
        page.set_viewport_size(dict(width=width, height=HEIGHT[width]))
        errors = []
        page.on('response', lambda r: errors.append(r.url) if r.status >= 400 else None)
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
        page.set_default_timeout(10000)
        if name == 'fallback':
            page.add_init_script("const originalContext=HTMLCanvasElement.prototype.getContext; HTMLCanvasElement.prototype.getContext=function(kind,...args){return kind.includes('webgl')?null:originalContext.call(this,kind,...args)}")
        if name == 'resize':
            page.emulate_media(reduced_motion='reduce')
        failed = name == 'retry'
        def route(r):
            path = r.request.url
            if 'favicon-32x32.png' in path:
                return r.fulfill(path='static/favicon-32x32.png')
            if path.startswith(url):
                return r.continue_()
            if path.endswith('graph.json'):
                return r.fulfill(body=graph, content_type='application/json')
            if r.request.resource_type == 'stylesheet':
                return r.fulfill(body='', content_type='text/css')
            if failed:
                return r.fulfill(status=204)
            return r.fulfill(body='# 스킬 문서\n\n- 항목\n\n```js\nconst value = 1\n```\n\n<retro-card>', content_type='text/plain')
        page.route('**/*', route)
        if name in ('loading','retry'):
            page.add_init_script("""const original = fetch;window.fetch = (url,...args) =>
              String(url).endsWith('.md') && !window.ready ?
              (location.hash === '#loading' ? new Promise(()=>{}) : Promise.reject(Error('offline'))) : original(url,...args)""")
        page.goto(url+'/#'+name)
        page.locator('nav').wait_for()
        page.select_option('#theme', 'ice' if ctx['theme']=='light' else 'amber' if width==834 else 'obsidian')
        if name == 'fallback':
            page.locator('#list button').first.wait_for()
            check_cards(page)
        else:
            page.locator('canvas').wait_for()
        if name == "story0":
            page.press('#start','Enter')
            assert page.evaluate("document.activeElement.id==='scenario'")
            page.press('#next','Enter')
            assert page.inner_text('h1').startswith('2.')
            page.keyboard.press('Escape')
            assert page.evaluate("document.activeElement.id==='start'")
        if name.startswith("story"):
            page.click('#start')
            page.select_option('#scenario', 'digest-post' if width>767 else 'seosoyoung-shorts')
            for _ in range(int(name[-1])):
                page.click('#next')
            assert page.inner_text('strong').endswith('% 절감')
        if name in ('focus','resize','escape','retry','loading','search','empty'):
            in_list = name in ('resize','escape','retry','loading')
            if in_list:
                page.click('#view')
                check_cards(page)
            page.keyboard.press('/')
            assert page.evaluate("document.activeElement.id==='query'")
            page.fill('#query','없는검색어123' if name=='empty' else 'a')
            page.click('[value=skill]')
            page.select_option('#profile', label='코딩 에이전트 공통')
            assert page.is_visible('#list') == in_list
            if name=='empty':
                page.locator('#status').wait_for()
            else:
                page.select_option('#profile', index=0)
                if not in_list:
                    page.locator('#matches button').first.wait_for()
                    assert page.is_visible('canvas')
            if name=='search':
                page.press('#query','Escape')
                assert page.is_hidden('#matches') and page.is_visible('canvas')
                page.fill('#query','a')
            if name=='focus':
                page.press('#query','Enter')
                assert page.evaluate("document.activeElement.id==='close'")
                page.press('#close','Enter')
                assert page.evaluate("document.activeElement.id==='query'")
                page.locator('#matches button').first.click()
                page.keyboard.press('Escape')
                assert page.evaluate("document.activeElement.id==='query'")
                page.locator('#matches button').first.click()
                assert page.is_visible('canvas') and page.is_visible('aside')
                assert page.evaluate("document.activeElement.id==='close'")
                page.locator('article pre').wait_for()
            if in_list:
                item=page.locator('#list button').first
                item.click()
                assert page.evaluate("document.activeElement.id==='close'")
                assert page.inner_text('[aria-current=true] .node-title') == page.inner_text('h2')
                if name=='retry':
                    page.locator('article button').wait_for()
                    failed=False
                    page.evaluate('window.ready=true')
                    page.click('article button')
                    page.locator('article pre').wait_for()
                    page.screenshot(path=str(Path(ctx['out'])/'retried.png'))
                    page.evaluate('window.ready=false')
                    page.click('#close')
                    page.locator('#list button').first.click()
                    page.locator('article button').wait_for()
                elif name!='loading':
                    page.locator('article pre').wait_for()
                if name=='escape':
                    page.keyboard.press('Tab')
                    page.keyboard.press('Escape')
                    assert page.evaluate("document.activeElement.matches('#list button')")
                elif name=='resize':
                    check_cards(page)
                    page.set_viewport_size(dict(width=360,height=800))
                    check_cards(page)
                    assert page.evaluate('''() => {
                        const sheet=document.querySelector('aside')
                        return sheet.scrollWidth <= sheet.clientWidth && sheet.getBoundingClientRect().bottom <= innerHeight
                    }''')
        page.wait_for_timeout(950)
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert not errors, errors

    for name, widths in {
        'map':list(HEIGHT),'ice':[1440],'amber':[834],'focus':[390,1440],'escape':[1280],'resize':[834],
        'retry':[390],'loading':[360],'search':[1280],'fallback':[390],
        'empty':[360], **{f'story{i}':[1440,360] for i in range(4)}
    }.items():
        probe.state(name,visit,widths=widths,themes=['light' if name in ('resize','search','escape','ice','empty') else 'dark'])


def check_cards(page):
    assert page.locator('#list button').count() > 0
    failures = page.locator('#list button').evaluate_all("""buttons => buttons.flatMap(b => {
        const title = b.querySelector('.node-title')
        const range = document.createRange()
        range.selectNodeContents(title || b.lastChild)
        const child = (title || range).getBoundingClientRect(), btn = b.getBoundingClientRect()
        return child.bottom <= btn.bottom - 1 && child.right <= btn.right &&
          b.scrollHeight <= b.clientHeight + 1 && title ? [] :
          [b.innerText + ' bottom=' + child.bottom + ' button=' + btn.bottom + ' scroll=' + b.scrollHeight + '/' + b.clientHeight]
    })""")
    assert page.locator("#list").evaluate("el => el.scrollWidth <= el.clientWidth + 1")
    assert not failures, failures[:1]
