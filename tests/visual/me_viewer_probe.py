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
        else:
            page.locator('canvas').wait_for()
        if name.startswith('story'):
            page.click('#start')
            page.select_option('#scenario', 'digest-post' if width>767 else 'seosoyoung-shorts')
            for _ in range(int(name[-1])):
                page.click('#next')
            assert page.inner_text('strong').endswith('% 절감')
        if name in ('focus','resize','escape','retry','loading','search','empty'):
            page.keyboard.press('/')
            page.fill('#query','없는검색어123' if name=='empty' else 'a')
            page.click('[value=skill]')
            page.select_option('#profile', label='coding')
            if name=='empty':
                page.locator('#status').wait_for()
            elif name!='search':
                page.select_option('#profile', index=0)
                page.locator('#list button').first.click()
                assert page.evaluate("document.activeElement.id==='close'")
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
                    page.set_viewport_size(dict(width=360,height=800))
        page.wait_for_timeout(950)
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert not errors, errors

    for name, widths in {
        'map':list(HEIGHT),'focus':[390,1440],'escape':[1280],'resize':[834],
        'retry':[390],'loading':[360],'search':[1280],'fallback':[390],
        'empty':[360], **{f'story{i}':[1440,360] for i in range(4)}
    }.items():
        probe.state(name,visit,widths=widths,themes=['light' if name in ('resize','search','escape') else 'dark'])
