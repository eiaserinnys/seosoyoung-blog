import base64, tarfile, json
from pathlib import Path
HEIGHT = {1100: 800, 1240: 800, 1440: 900, 1280: 800, 1024: 768, 844: 390, 834: 1100, 768: 1024, 600: 900, 390: 844, 360: 800}
from runpy import run_path
metrics = run_path('scripts/runpod-me-probe.py')
def check_balance(page, selector):
    lines, previous = page.eval_on_selector(selector, r"""el=>{
      const measure=()=>{
        const range=document.createRange(), lines=new Map(), node=el.firstChild
        for(const word of node.data.matchAll(/\S+/g)){
          range.setStart(node,word.index)
          range.setEnd(node,word.index+word[0].length)
          for(const rect of range.getClientRects())
            lines.set(rect.top,(lines.get(rect.top)||0)+1)
        }
        return [...lines.values()]
      }
      const current=measure()
      el.style.textWrap='wrap'
      const previous=measure()
      el.style.removeProperty('text-wrap')
      return [current,previous]
    }""")
    assert len(lines)<=len(previous) and (len(lines)==1 or lines[-1]>=2), (selector,lines,previous)

def tab_ring(page, before, selector, path):
    from PIL import Image
    page.press(before,'Tab')
    button=page.locator(selector)
    assert button.evaluate("el=>el.matches(':focus-visible')")
    box=button.bounding_box()
    assert min(box['width'],box['height'])>=44
    page.screenshot(path=str(path))
    image=Image.open(path).convert('RGB')
    x,y=round(box['x']+box['width']/2),round(box['y']+box['height']/2)
    for dx,dy in [(0,-1),(0,1),(-1,0),(1,0)]:
        radius=(box['width'] if dx else box['height'])/2
        def pixel(inset):
            return image.getpixel((int(x+dx*(radius-inset)),int(y+dy*(radius-inset))))
        assert max(sum(abs(a-b) for a,b in zip(pixel(i),pixel(6))) for i in (1,2,3))>240, path

def scenario(probe):
    probe.use_gpu()
    url = probe.serve("static/me")
    graph = Path("static/me/data/graph.json").read_bytes()
    with tarfile.open('docs.tar.gz') as archive:
        sources={m.name.split('/',1)[1]:archive.extractfile(m).read().decode() for m in archive if m.isfile() and m.name.endswith('.md')}
    docs = {n['rawUrl']: n for n in json.loads(graph)['nodes']}
    def story(page, ctx):
        name,width=ctx['name'],ctx['width']
        if name == "story0":
            page.press('#start','Enter')
            assert page.evaluate("document.activeElement.id==='scenario'")
            for scenario_id in ('digest-post','seosoyoung-shorts'):
                page.select_option('#scenario',scenario_id)
                check_balance(page,'#stage p')
            page.press('#next','Enter')
            assert page.get_attribute('#stage','data-step')=='2'
            page.keyboard.press('Escape')
            assert page.evaluate("document.activeElement.id==='start'")
        if page.is_visible('#start'):
            page.click('#start')
            page.select_option('#scenario', 'digest-post' if width>767 else 'seosoyoung-shorts')
        assert page.get_attribute('#stage','data-mockup')=='b'
        start=int(page.get_attribute('#stage','data-step'))-1
        for _ in range(start,int(name[-1])): page.press('#next','Enter')
        if name == 'story3': assert page.evaluate("document.activeElement.id==='prev'")
        if width==844: assert page.locator('canvas').bounding_box()['height']>=195
        page.wait_for_timeout(3200 if name=="story1" else 1050)
        assert page.get_attribute('#stage','data-step')==str(int(name[-1])+1)
        steps=json.loads(graph)['presentationScenarios']
        current=next(s for s in steps if s['id']==page.input_value('#scenario'))['steps']
        i=int(name[-1])
        fresh=set(current[i]['activeNodeIds'])-set(current[i-1]['activeNodeIds']) if i else set()
        labels(page, len(fresh) if i else 3)
        if name=='story1':
            metrics['search_labels'](page,True)
            if width==360: tab_ring(page,'#play','#next',Path(ctx['out'])/'focus-next-360.png')
        assert page.evaluate("""()=>{ const title=document.querySelector('#stage h1').getBoundingClientRect()
          const chips=[...document.querySelectorAll('#active button')].map(e=>e.getBoundingClientRect())
          if(!chips.length||chips.some(b=>b.width<44||b.height<44||b.top!==chips[0].top))return false
          const row=[...document.querySelectorAll('#stage > div button')].map(el=>el.getBoundingClientRect())
          return Math.abs(row[0].left-title.left)<=1 && row.every(b=>b.width>=44 && b.height>=44 && b.top===row[0].top) }"""), "단추 정렬 또는 누름 영역"
        if i:
            expected={n['title'] for n in docs.values() if n['id'] in fresh}
            assert expected==set(page.locator('#labels span.is-on').evaluate_all('els=>els.map(e=>e.title)')), '단계 이름표 불일치'
        assert page.inner_text('#loaded')==f"누적 {current[i]['loadedChars']:,}자" and '절감' not in page.inner_text('#stage'), page.inner_text('#loaded')
        assert page.is_visible('#stage') and page.is_visible('canvas')
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    def visit(page, ctx):
        width, name, out = ctx['width'], ctx['name'], Path(ctx['out'])
        page.set_viewport_size(dict(width=width, height=HEIGHT[width]))
        errors = []; mock=name.startswith('mockup-')
        path=('/?mockup='+name[-1] if mock else '/')+'#'+name
        page.emulate_media(reduced_motion='reduce' if name in ('resize','hubs','touch','landscape','density') else 'no-preference')
        if name in ('touch','density','landscape'):
            cdp = page.context.new_cdp_session(page)
            if name in ('touch','landscape'):
                cdp.send('Emulation.setTouchEmulationEnabled', {'enabled': True})
                density(cdp, 3, width)
        if name == 'boot': page.add_init_script('''const get=fetch; window.fetch=(u,...args)=>String(u).endsWith('graph.json')&&!window.ready?
              new Promise((resolve,reject)=>window.fail=()=>reject(Error('offline'))):get(u,...args)''')
        page.on('response', lambda r: errors.append(r.url) if r.status >= 400 else None)
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
        page.add_init_script("""window.lost=0;document.addEventListener('webglcontextlost',()=>window.lost++,true)
          window.__THREE_DEVTOOLS__=new EventTarget()
          __THREE_DEVTOOLS__.addEventListener('observe',({detail:r})=>{ if(!r.isWebGLRenderer)return
            const set=r.setAnimationLoop.bind(r)
            r.setAnimationLoop=fn=>{window.drawFrame=fn;set(fn && (t=>{if(!window.captureFrame)fn(t)}))}
          })""")
        page.set_default_timeout(25000)
        if name in ('fallback','tables'): page.add_init_script("const originalContext=HTMLCanvasElement.prototype.getContext; HTMLCanvasElement.prototype.getContext=function(kind,...args){return kind.includes('webgl')?null:originalContext.call(this,kind,...args)}")
        failed = name == 'retry'
        def route(r):
            path = r.request.url
            if 'favicon-32x32.png' in path: return r.fulfill(path='static/favicon-32x32.png')
            if path.endswith('/js/scene.js'):
                scene=Path('static/me/js/scene.js').read_text().replace('return update;', '''
                window.readScene=()=>({moving:!!stepMorph,nodes:NODES,stage:current?.stage,screen,cam,plan:S.plan,lines,context,size,liveQ,roleOf,dim,cocLive,points,gems,sky,dustPts,lessonInst,articleInst,fgActive})
                return update;''')
                if name=="summary":
                    scene=scene.replace("orbit.highlight,now,reduceMotion.matches","orbit.highlight,window.lineTime ?? now,reduceMotion.matches")
                return r.fulfill(body=scene,content_type='text/javascript')
            if name in ('tables','realdoc','story-drawer') and path.endswith('.md'): return r.fulfill(body=sources[docs[path]['markdownPath']],content_type='text/plain')
            if path.startswith(url): return r.continue_()
            if path.endswith('graph.json'): return r.fulfill(body=graph, content_type='application/json')
            if r.request.resource_type == 'stylesheet':
                return r.fulfill(body=f'''@font-face{{font-family:"Pretendard Variable";font-weight:45 920;src:url("{url}/ui.woff2")}}
                  @font-face{{font-family:"IBM Plex Mono";src:url("{url}/code.ttf")}}''', content_type='text/css')
            if failed: return r.fulfill(status=204)
            return r.fulfill(body=(
                f"# {docs[path]['title']}\n앞 **강조** 뒤에는 [연결 문서](/docs/skills/digest-post.md)를 확인합니다.\n"
                "## 처리 기준\n- 항목에 **강조** 표시\n- 사용자 요청을 확인한 뒤 관련 문서를 엽니다.\n"
                "| 구분 | 내용 |\n| --- | --- |\n| 문서 | **본 문서** |\n"
                "```js\nconst value = 1\n```\n<retro-card>"), content_type='text/plain')
        page.route('**/*', route)
        if name in ('loading','retry'): page.add_init_script("""const original = fetch;window.fetch = (url,...args) => String(url).endsWith('.md') && !window.ready ?
              (location.hash === '#loading' ? new Promise(()=>{}) : Promise.reject(Error('offline'))) : original(url,...args)""")
        page.goto(url+path)
        page.evaluate('document.fonts.ready')
        assert page.evaluate('''[...document.fonts].some(f=>f.family.includes("Pretendard") && f.status==="loaded")''')
        if name == 'boot':
            page.wait_for_function('!!window.fail')
            initial,locked = (page.locator(sel).bounding_box() for sel in ('#area','#start'))
            check_locked(page)
            page.screenshot(path=str(out/f'initial-{width}.png'))
            for _ in range(2):
                page.evaluate('window.fail();window.fail=null')
                if not _: page.wait_for_function('!!window.fail')
            page.locator('#status button').wait_for()
            check_locked(page)
            assert initial == page.locator('#area').bounding_box()
            page.screenshot(path=str(out/f'failed-{width}.png'))
            assert not page.is_visible('#matches') and page.is_visible('nav') and page.is_disabled('#start'), initial
            page.evaluate('window.ready=true')
            page.click('#status button')
        page.locator('nav').wait_for()
        assert page.locator('#theme').count()==0
        if name in ('map','fallback'): metrics['toolbar'](page)
        assert page.evaluate("""()=>[...document.querySelectorAll('button, input, select, aside, #list')].every(el=>getComputedStyle(el).borderRadius==='0px')""")
        if name in ('fallback','tables'):
            page.locator('#list button').first.wait_for()
            check_cards(page)
        else: page.locator('canvas').wait_for()
        if name == 'boot':
            page.wait_for_selector('#labels .overview.is-on')
            inspect_cards(page,width,out,'boot')
            assert locked == page.locator('#start').bounding_box()
            assert initial == page.locator('canvas').bounding_box(), initial
        if name=='map':
            assert page.is_visible('header > span') and page.inner_text('header > span')=='스킬 지도'
            assert page.evaluate("""()=>{ const items=[...document.querySelector('header').children].map(el=>el.getBoundingClientRect())
              return items.every((b,i)=>b.width>=44 && b.right<=innerWidth && (i===1 || b.height>=44) &&
                Math.abs(b.y+b.height/2-items[0].y-items[0].height/2)<=1 && (!i||b.left>=items[i-1].right))}""")
        if name=='profile-hint':
            if width==1440:
                tab_ring(page,'canvas','#start',out/'focus-start-1440.png')
            if width==390:
                page.select_option('#profile','common')
                page.click('#chips button[value="identity"]')
                assert page.inner_text('#status p')=='공통 기본 프로필에는 없습니다. 전체에서 5건을 찾았습니다.'
                page.screenshot(path=str(out/'profile-hint-common-identity-390-dark.png'))
                page.click('#chips button[value=""]')
            page.select_option('#profile','seosoyoung')
            page.wait_for_function('readScene().plan.active.size===87')
            page.fill('#query','digest-post')
            assert '기본 프로필에는 없습니다' in page.inner_text('#status p')
            assert '전체에서' in page.inner_text('#status p')
            assert '요청 시 동적으로' in page.inner_text('#status p')
            check_balance(page,'#status p')
            if width in (1440,390):
                tab_ring(page,'canvas','#status .primary',out/f'focus-primary-{width}.png')
            assert page.locator('#status button').all_inner_texts()==['전체에서 보기','필터 지우기']
            assert page.evaluate("""()=>{
              const rect=s=>document.querySelector(s).getBoundingClientRect()
              const a=rect('#area'), b=rect('#status'), el=document.querySelector('#status')
              return b.left>=a.left && b.right<=a.right && b.top>=Math.max(a.top,rect('nav').bottom)
                && b.bottom<=Math.min(a.bottom,rect('footer').top) && el.scrollWidth<=el.clientWidth
                && el.scrollHeight<=el.clientHeight && document.documentElement.scrollWidth<=innerWidth
                && [...el.querySelectorAll('button')].every(e=>e.offsetHeight>=44 && e.offsetWidth>=44
                  && getComputedStyle(e).borderRadius==='0px' && e.offsetTop===el.querySelector('button').offsetTop)
            }""")
            page.click('#status .primary')
            assert page.input_value('#profile')=='' and page.input_value('#query')=='digest-post'
            assert page.is_hidden('#status') and page.locator('#matches button').first.inner_text()=='digest-post'
            page.wait_for_timeout(950)
            assert page.locator('#matches button').first.evaluate('b=>b===document.activeElement')
            metrics['capture_boxes'](page,out,'profile-hint-after',width)
            after=out/f'profile-hint-after-{width}-dark.png'
            page.screenshot(path=str(after),allow_blank_canvas=width==844)
            if width==844:
                pixels=metrics['filter_pixels'](page,after,five=True)
                assert pixels['bright']>0,pixels
            page.click('#view')
            page.select_option('#profile','seosoyoung')
            page.fill('#query','modeling-3d')
            assert '요청 시 동적으로' in page.inner_text('#status p')
            if width==390: page.screenshot(path=str(out/'profile-hint-list-390-dark.png'))
            page.click('#status .primary')
            if width==390: page.screenshot(path=str(out/'profile-hint-list-after-390-dark.png'))
            assert page.input_value('#profile')=='' and page.input_value('#query')=='modeling-3d'
            assert page.locator('#list button').first.evaluate("b=>b===document.activeElement && b.innerText.includes('modeling-3d')")
            page.select_option('#profile','seosoyoung')
            page.fill('#query','digest-post')
            page.click('#view')
            assert page.is_visible('#status .primary')
        if name=='gestures': gestures(page,width,out)
        if name=='summary':
            page.wait_for_timeout(2300)
            overview(page,width,out)
        if name=='filters': metrics['filters'](page,width,out,inspect_cards)
        if name=='realdoc': real_document(page)
        if name=='sequence': metrics['sequence'](page,width,out)
        if name=='identity-map':
            page.wait_for_timeout(2300)
            page.click('#chips [value=identity]')
            assert page.evaluate('readScene().plan.active.size===5 && readScene().fgActive.length===5')
            page.wait_for_timeout(950)
            x,y=page.evaluate("""()=>{const {nodes,screen}=readScene(),b=document.querySelector('canvas').getBoundingClientRect()
              const s=screen[nodes.find(n=>n.c===5).i];return [s.x+b.left,s.y+b.top]}""")
            page.mouse.move(x,y)
            page.wait_for_selector('output[data-mark="✦"]')
            inspect_cards(page,width,out,'identity')
            metrics['capture_boxes'](page,out,'hover-id',width)
            page.screenshot(path=str(out/f'hover-id-{width}.png'))
            page.mouse.click(x,y)
            page.wait_for_selector('#meta[data-mark="✦"]')
            page.wait_for_timeout(1000)
            labels(page)
            page.screenshot(path=str(out/f'identity-focus-{width}-dark.png'))
            page.click('#close')
            page.wait_for_timeout(950)
            page.click('#view')
            assert page.locator('#list small[data-mark="✦"]').count()==5
            page.screenshot(path=str(out/f'list-id-{width}.png'))
            page.locator('#list button').first.click()
            page.wait_for_selector('#meta[data-mark="✦"]')
            page.wait_for_timeout(400)
            page.screenshot(path=str(out/f'meta-id-{width}.png'))
            page.click('#close')
            page.click('#view')
        if name=='story-drawer':
            story(page,dict(ctx,name='story1'))
            for method in ('label','canvas','chip'):
                page.wait_for_selector('#active .target')
                if method=='label': page.click('#labels span.is-on[title="find-skill"]')
                elif method=='canvas':
                    page.wait_for_timeout(850)
                    page.mouse.click(*page.evaluate("""()=>{const {nodes,stage,screen}=readScene(),s=screen[nodes.find(n=>n.id===stage.search[1]).i],b=document.querySelector('canvas').getBoundingClientRect();return [b.x+s.x,b.y+s.y]}"""))
                else: page.click('#active .target')
                page.wait_for_selector('aside article p')
                assert page.is_visible('#stage') and page.get_attribute('#stage','data-step')=='2'
                if method!='chip': page.click('#close')
            assert page.evaluate("""()=>{
              const boxes=[...document.querySelectorAll('header,#story-nav,#stage,aside')].filter(e=>e.offsetWidth).map(e=>e.getBoundingClientRect())
              return boxes.every((b,i)=>b.left>=0&&b.right<=innerWidth&&boxes.slice(i+1).every(a=>a.right<=b.left||b.right<=a.left||a.bottom<=b.top||b.bottom<=a.top))
                && [...document.querySelectorAll('#stage,aside,aside .scroll')].every(e=>e.scrollWidth<=e.clientWidth) }""")
            assert page.evaluate("document.activeElement.id==='close'")
            page.keyboard.press('Escape')
            assert page.evaluate("document.activeElement.matches('#active .target')")
            page.press('#active .target','Enter')
            title=page.inner_text('aside h2')
            page.click('#next')
            page.wait_for_selector('aside article p')
            assert page.inner_text('aside h2')!=title and page.get_attribute('#stage','data-step')=='3'
            assert page.evaluate("document.activeElement.id==='next'")
            page.click('#prev')
            page.wait_for_selector('#active .target',state='attached')
            assert page.evaluate("document.activeElement.id==='prev' && document.querySelector('#active .target').title===document.querySelector('aside h2').textContent")
            page.keyboard.press('Escape')
            assert page.is_hidden('aside') and page.is_visible('#stage')
            page.keyboard.press('Escape')
            assert page.is_hidden('#stage') and page.is_visible('#start')
            page.click('#start')
            page.select_option('#scenario','seosoyoung-shorts')
            page.emulate_media(reduced_motion='reduce')
            for step in range(1,5):
                if step>1: page.click('#next')
                page.wait_for_selector('#active .target')
                page.wait_for_timeout(300)
                if step==1 and width in (844,390,360): check_balance(page,'#stage p')
                page.screenshot(path=str(out/f'closed-{step}-{width}.png'))
                page.click('#active [data-mark="✦"]' if step==1 else '#active .target')
                page.wait_for_selector('aside article:not(.loading)>*')
                page.wait_for_timeout(350)
                check_dock(page,width,step)
                if step==1:
                    assert page.evaluate("""()=>{
                      const {stage,screen,nodes}=readScene(), title=document.querySelector('aside h2').textContent
                      const tag=document.querySelector('#labels span.is-on.lit[data-mark="✦"]')
                      if(!tag || tag.title!==title || !tag.textContent.includes('정체성') ||
                         !tag.checkVisibility({opacityProperty:true,visibilityProperty:true})) return false
                      const b=tag.getBoundingClientRect(), at=id=>screen[nodes.find(n=>n.id===id).i]
                      const star=at(tag.dataset.nodeId), hero=at(stage.fresh[0])
                      return b.width>0 && b.height>0 && b.left>=0 && b.right<=innerWidth && b.top>=0 && b.bottom<=innerHeight &&
                        star.on && hero.on && Math.hypot(star.x-hero.x,star.y-hero.y)>star.r*1.4+hero.r*1.2
                    }"""), (width,'선택한 정체성 이름표 또는 허브 간격')
                page.screenshot(path=str(out/f'open-{step}-{width}.png'))
                if width==1440 and step==4:
                    panel=page.locator("aside")
                    panel.evaluate("e=>e.style.width='740px'")
                    page.wait_for_timeout(400)
                    assert panel.evaluate("e=>e.offsetWidth")==740
                    check_dock(page,width,step)
                    page.screenshot(path=str(out/"wide-open-4-1440.png"))
                    panel.evaluate("e=>e.style.width=''")
                page.click('#close')
            page.click('#exit')
            page.emulate_media(reduced_motion='no-preference')
            for selector in ("#start","#next","#active .target"): page.click(selector)
            page.wait_for_selector('aside article p')
        elif name.startswith('story'): story(page,ctx)
        if mock:
            page.click('#start')
            metrics['lock_layout'](page,name,width,out)
            page.select_option('#scenario','seosoyoung-shorts')
            page.click('#next')
            page.wait_for_timeout(1750)
            metrics['search_labels'](page,False)
            labels(page,2)
            metrics['capture_boxes'](page,out,name,width)
            page.screenshot(path=str(out/f'{name}-{width}.png'))
            page.wait_for_timeout(1400)
            assert page.get_attribute('#stage','data-mockup')==name[-1]
            assert page.inner_text('#loaded').startswith('누적 ')
            labels(page,2)
            metrics['search_labels'](page,True)
        if name=='map':
            metrics['identity'](page,width,out)
            overview(page,width,out)
        if mock or name == 'map':
            assert page.is_visible('a[href="https://github.com/eiaserinnys/seosoyoung"]')
            for pressed in ('false','true'):
                page.click('#sound')
                assert page.get_attribute('#sound','aria-pressed')==pressed
        if name=='tables': metrics['tables'](page,width,out,sources)
        if name=='landscape':
            page.wait_for_timeout(1200)
            ratio=page.evaluate('''()=>{ const ys=readScene().screen.filter(s=>s.on).map(s=>s.y)
              return (Math.max(...ys)-Math.min(...ys))/document.querySelector('canvas').clientHeight}''')
            (out/'projection.json').write_text(json.dumps(dict(ratio=ratio)))
            assert .70<=ratio<=.92, ratio
            data=page.locator('canvas').evaluate('c=>new Promise(done=>requestAnimationFrame(()=>done(c.toDataURL())))')
            from PIL import Image
            file=out/'landscape-dpr3.png'
            file.write_bytes(base64.b64decode(data.split(',')[1]))
            image=Image.open(file).convert('RGB')
            assert image.width==1688 and page.evaluate('devicePixelRatio')==3
            white=color=clipped=0
            for rgb in image.crop((600,16,1094,456)).getdata():
                if min(rgb)>=250: clipped+=1
                if min(rgb)>165: white+=1
                elif max(rgb)>150 and max(rgb)-min(rgb)>40: color+=1
            (out/'white.json').write_text(json.dumps(dict(white=white,color=color,ratio=white/max(1,color),clipped=clipped,area=494*440)))
            assert color>0 and clipped/(494*440)<.01 and white/(494*440)<.15, (white,color,clipped)
        if name=='hubs':
            for q in ('html-make','modeling-3d','card-work','insight-article','sentence-gate','seedance-video-gen',
                      'modeling-organic','html-diagram','digest-post','catalogs'):
                page.fill('#query',q)
                page.press('#query','Enter')
                page.wait_for_timeout(250)
                labels(page)
                if q=='html-make':
                    page.locator('#neighbors button').first.click()
                    page.wait_for_timeout(500)
                    labels(page)
                    metrics['capture_boxes'](page,out,'neighbor',width)
                    page.screenshot(path=str(out/f'neighbor-{width}.png'))
                if q!='catalogs': page.click('#close')
        if name == 'density': metrics['measure'](page, cdp, out, density)
        if name == 'touch':
            cdp.send('Input.dispatchTouchEvent',dict(type='touchStart', touchPoints=[dict(x=6,y=330)]))
            cdp.send('Input.dispatchTouchEvent',dict(type='touchEnd', touchPoints=[]))
            page.wait_for_timeout(300)
            assert page.evaluate("document.activeElement.id!=='query'")
            page.fill('#query','digest-post')
            page.press('#query','Enter')
            page.click('#close')
            assert page.evaluate("document.activeElement.matches('button')")
        if name == 'document': document(page, width, out)
        if name == 'scroll': scroll(page)
        if name == 'hover': hover(page)
        if name == 'auto':
            page.click('#start')
            for _ in range(2): page.click('#next')
            page.click('#play')
            page.wait_for_function("document.querySelector('#next').disabled")
            assert page.evaluate("document.activeElement.id==='prev'")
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
                page.select_option('#mode',index=1)
                page.locator('#status').wait_for()
                page.screenshot(path=str(out/'empty-state.png'))
                page.click('#status button')
                assert all(not page.input_value(s) for s in ('#mode','#profile','#query'))
                assert page.locator('#chips [aria-pressed=true]').get_attribute('value')==''
                page.fill('#query','없는검색어123')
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
                    assert page.evaluate('''() => { const sheet=document.querySelector('aside')
                        return sheet.scrollWidth <= sheet.clientWidth && sheet.getBoundingClientRect().bottom <= innerHeight }''')
        page.wait_for_timeout(950)
        if page.is_visible('canvas'):
            page.evaluate('''() => new Promise(resolve => requestAnimationFrame(() => { window.captureFrame = true
                resolve()
            }))''')
            if mock or name=='summary':
                metrics['frame_boxes'](page,out,f'{name}-{width}-dark')
            else:
                metrics['capture_boxes'](page,out,name,width)
        if name=='story0':
            assert '기본 스킬에는' in page.inner_text('#stage p')
            check_balance(page,'#stage p')
            metrics['exposure'](page,width,out)
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert not errors and page.evaluate("window.lost===0"), errors
    for name, widths in {
        'sequence':[1440,390], 'summary':[1440], 'gestures':[1440,390],
        'map':list(HEIGHT), **{f'story{i}':[1440,834,844,390,360] for i in range(4)},
        'boot':[1440,390], 'document':[1440,1024,844,834,768,600,390,360],
        'density':[390], 'auto':[1440], 'hover':[1440], 'scroll':[1440,834,390],
        'hubs':[1440,834,844,390,360], 'tables':[1440,390],
        'mockup-a':[1440,390,844], 'mockup-b':[1440,390,844],
        'focus':[390,1440],'escape':[1280],'resize':[834],
        'mockup-c':[1440,390,844],
        'retry':[390],'loading':[360],'search':[1280],'fallback':[1440,390],
        'profile-hint':[1440,844,390,360], 'empty':[360], 'touch':[390], 'landscape':[844],
        'filters':[1440,844,390], 'realdoc':[1440,390], 'story-drawer':[1440,1100,1024,844,834,390,360], 'identity-map':[1440,390]
    }.items():
        probe.state(name,visit,widths=widths,reuse_key=None,exclusive=name=='density',themes=['dark'],
                    allow=[{'rule':'pill-shape','selector':'*','why':'Index 디자인 시스템 직각 0px 모서리 정본 적용'}])
def check_cards(page):
    assert page.locator('#list button').count() > 0
    failures = page.locator('#list button').evaluate_all("""buttons => buttons.flatMap(b => {
        const title = b.querySelector('.node-title'), range = document.createRange()
        range.selectNodeContents(title || b.lastChild)
        const child = (title || range).getBoundingClientRect(), btn = b.getBoundingClientRect()
        return child.bottom <= btn.bottom - 1 && child.right <= btn.right && b.scrollHeight <= b.clientHeight + 1 && title ? [] :
          [b.innerText + ' bottom=' + child.bottom + ' button=' + btn.bottom + ' scroll=' + b.scrollHeight + '/' + b.clientHeight]
    })""")
    assert page.locator("#list").evaluate("el => el.scrollWidth <= el.clientWidth + 1")
    assert not failures, failures[:1]
def labels(page, minimum=1):
    bounds = page.evaluate("""() => {
        const frame=document.querySelector('canvas').getBoundingClientRect(), tags=[...document.querySelectorAll('#labels span.is-on')].filter(e=>e.checkVisibility({visibilityProperty:true}))
        const rgb=s=>s.match(/[0-9.]+/g).map(Number), lum=a=>a.slice(0,3).reduce((l,v,i)=>l+[.2126,.7152,.0722][i]*(v<=10?v/3294.6:((v/255+.055)/1.055)**2.4),.05)
        for(const el of tags){const cs=getComputedStyle(el), bg=rgb(cs.backgroundColor), a=bg[3]??1
          if(cs.borderRadius!=='0px'||lum(rgb(cs.color))/lum(bg.map(v=>v*a+255*(1-a)))<7)throw Error('이름표 모서리 또는 대비')}
        if(window.lost) throw Error('WebGL 컨텍스트 손실')
        const boxes=tags.map(e=>e.getBoundingClientRect()), selected=tags.filter(e=>e.matches('.selected')),stage=document.querySelector('#stage')
        if(stage.hidden ? selected.length!==1 || selected[0].title!==document.querySelector('aside h2').textContent :
           document.querySelector('#labels .selected.is-on')) throw Error('선택 이름표 불일치')
        const {plan,screen}=readScene()
        for(const [i,s] of screen.entries()){
          if(!s.on || !(plan.sel==null ? plan.fg.some(n=>n.i===i) : [0,1].includes(plan.hop[i])))continue
          const x=s.x+frame.left,y=s.y+frame.top
          for(const [j,b] of boxes.entries())
            if(Math.hypot(Math.max(b.left-x,0,x-b.right),Math.max(b.top-y,0,y-b.bottom))<s.r)
              throw Error(tags[j].title+' 이름표가 '+readScene().nodes[i].title+' 가림')
        }
        const protectedNodes=screen.filter((s,i)=>s.on&&(plan.sel==null?plan.fg.some(n=>n.i===i):[0,1].includes(plan.hop[i])))
        for(const [j,b] of boxes.entries()){
          const id=tags[j].dataset.nodeId, s=screen[readScene().nodes.findIndex(n=>n.id===id)]
          if(!s?.on)throw Error('이름표 대상 없음 '+tags[j].title)
          const distance=(x,y)=>Math.hypot(Math.max(b.left-x,0,x-b.right),Math.max(b.top-y,0,y-b.bottom))
          const gap=p=>distance(p.x+frame.left,p.y+frame.top)
          const others=protectedNodes.filter(p=>p!==s)
          const line=[...document.querySelectorAll('#label-lines line')].find(l=>l.dataset.node===id&&l.checkVisibility()&&getComputedStyle(l).visibility==='visible')
          if(!line){
            if(others.some(p=>gap(p)<=gap(s))||gap(s)>Math.max(4,s.r)+16) throw Error('이음선 누락 '+tags[j].title)
            continue
          }
          const [x,y,u,v]=['x1','y1','x2','y2'].map(k=>line[k].baseVal.value)
          if(Math.abs(Math.hypot(x-s.x,y-s.y)-s.r-3)>1 || distance(u+frame.left,v+frame.top)>2) throw Error('이음선 끝점 불일치 '+tags[j].title)
          const dx=u-x,dy=v-y
          for(const p of others){
            const t=Math.max(0,Math.min(1,((p.x-x)*dx+(p.y-y)*dy)/(dx*dx+dy*dy)))
            if(Math.hypot(p.x-x-t*dx,p.y-y-t*dy)<p.r)throw Error('이음선이 노드 관통 '+tags[j].title)
          }
          for(const box of boxes)if(box!==b){
            let lo=0,hi=1
            for(const [a,d,min,max] of [[x+frame.left,dx,box.left,box.right],[y+frame.top,dy,box.top,box.bottom]]){
              if(!d){if(a<min||a>max)hi=-1;continue}
              lo=Math.max(lo,((d>0?min:max)-a)/d)
              hi=Math.min(hi,((d>0?max:min)-a)/d)
            }
            if(lo<=hi)throw Error('이음선이 이름표 관통 '+tags[j].title)
          }
        }
        return [boxes.length,boxes.every((a,i)=>a.left>=frame.left && a.top>=frame.top &&
          a.right<=frame.right+1 && a.bottom<=frame.bottom+1 && boxes.slice(i+1).every(b=>
            a.right<=b.left || b.right<=a.left || a.bottom<=b.top || b.bottom<=a.top))] }""")
    assert bounds[0]>=minimum and bounds[1], bounds
def real_document(page):
    page.context.grant_permissions(['clipboard-read','clipboard-write'])
    page.click('#sound')
    page.fill('#query','work-plan-execute')
    page.press('#query','Enter')
    copy=page.locator('article .copy').first
    copy.wait_for()
    page.wait_for_timeout(950)
    assert page.inner_text('aside h2')=='work-plan-execute'
    for selector in ['strong','li','pre code','a[data-node]']:
        assert page.locator('article '+selector).first.is_visible(), selector
    copy.evaluate("el=>el.scrollIntoView({block:'center'})")
    copy.click()
    page.wait_for_function("document.querySelector('article .copy').innerText==='복사됨'")
    assert page.evaluate("navigator.clipboard.readText()")==page.locator('article pre code').first.text_content()
    assert page.get_attribute('#sound','aria-pressed')=='false'
def document(page, width, out):
    if width == 844: assert page.locator('canvas').bounding_box()['height'] >= 195
    page.fill('#query','digest-post')
    query,matches = (page.locator(sel).bounding_box() for sel in ('#query','#matches'))
    assert abs(query['x']-matches['x'])<1 and matches['x']+matches['width']<=width, matches
    titles = page.locator('#matches button').all_text_contents()
    page.click('#view')
    assert titles == page.locator('#list .node-title').all_text_contents()[:len(titles)]
    page.click('#view')
    if width==1440:
        page.evaluate('''async()=>{ const p=(await import('./vendor/three.js')).PerspectiveCamera.prototype, original=p.updateMatrixWorld
          window.track=[];window.stopTrack=()=>{p.updateMatrixWorld=original};p.updateMatrixWorld=function(...a){
            if(this.fov===32) track.push([performance.now(),...this.position.toArray()])
            return original.apply(this,a)} }''')
    page.press('#query','Enter')
    assert page.inner_text('aside > div h2') == 'digest-post'
    page.locator('article table').wait_for()
    assert page.evaluate("""() => { const el=document.querySelector('article p strong'), p=el.parentElement, cs=getComputedStyle(el)
      const range = document.createRange()
      range.selectNodeContents(p.firstChild)
      const before=range.getBoundingClientRect(), bold=el.getBoundingClientRect()
      range.setStart(el.nextSibling,0);range.setEnd(el.nextSibling,2)
      const after=range.getBoundingClientRect()
      return bold.top<before.bottom && bold.bottom>before.top && bold.top<after.bottom && bold.bottom>after.top &&
        cs.display==='inline' && cs.fontFamily===getComputedStyle(p).fontFamily && cs.color===getComputedStyle(p).color &&
        getComputedStyle(document.querySelector('aside h2')).userSelect==='text' &&
        !document.querySelector('article h1') && document.querySelector('article p a[data-node]')!==null }""")
    page.wait_for_timeout(900)
    assert not page.locator('article retro-card').count() and '<retro-card>' in page.inner_text('article')
    if width==1440:
        assert page.evaluate("""async()=>{ stopTrack();const a=track[0], b=track.at(-1), d=(p,q)=>Math.hypot(...p.slice(1).map((v,i)=>v-q[i+1]))
          if(!track.some(p=>p[0]-a[0]>100 && p[0]-a[0]<550 && d(p,a)>1 && d(p,b)>1))return false
          const last=new Map();for(let i=0;i<15;i++){await new Promise(requestAnimationFrame)
            for(const el of document.querySelectorAll('#labels .is-on')){
              const r=el.getBoundingClientRect(),o=last.get(el);last.set(el,r)
              if(o && Math.hypot(o.x-r.x,o.y-r.y)>4)return false
            }}return last.size>=7 }""")
    labels(page,4 if width<=767 else 7)
    assert page.inner_text('#labels .selected.is-on')=='digest-post'
    metrics['capture_boxes'](page,out,'hub',width)
    page.screenshot(path=str(out/f'hub-{width}.png'))
    handle = page.locator('[role=separator]')
    assert handle.is_visible() == (width>=768)
    if width>=768:
        size = lambda: page.locator('aside').bounding_box()['width']
        initial,box = size(),handle.bounding_box()
        x,y = box['x']+box['width']/2, box['y']+40
        page.mouse.move(x,y)
        page.mouse.down()
        page.mouse.move(x-40,y,steps=4)
        page.mouse.up()
        changed = size()
        assert changed>initial, (initial,changed)
        handle.press('ArrowRight')
        assert size()<changed
        handle.press('ArrowLeft')
        assert size()==changed
        handle.dblclick()
        assert abs(size()-initial)<1
    page.click('#close')
    page.fill('#query','interaction-platform')
    page.press('#query','Enter')
    page.locator('article table').wait_for()
    assert len(page.inner_text('aside h2'))>=50
    assert page.locator('#close').evaluate('b=>b.offsetWidth>=44 && b.offsetHeight===44')
    assert page.locator('aside .scroll').bounding_box()['height']>140
def scroll(page):
    page.click('#view')
    page.locator('#list').evaluate('l=>l.scrollTop=l.scrollHeight/2')
    item=page.locator('#list button').nth(page.evaluate("""()=>{ const list=document.querySelector('#list')
      return [...list.children].findLastIndex(b=>b.getBoundingClientRect().bottom<=list.getBoundingClientRect().bottom) }"""))
    item.click()
    visible="""b=>{const r=b.getBoundingClientRect(),l=b.parentNode.getBoundingClientRect();
      return r.top>=l.top-1 && r.bottom<=l.bottom+1}"""
    assert item.evaluate(visible)
    page.click('#close')
    assert item.evaluate(visible) and item.evaluate('b=>b===document.activeElement')
def hover(page):
    page.wait_for_timeout(1000)
    for x in range(520,960,12):
        for y in range(240,700,18):
            page.mouse.move(x,y)
            tip=page.locator('output').bounding_box()
            if tip:
                assert tip['x']-32<=x<=tip['x']+tip['width']+32 and abs(tip['y']-y)<80, tip
                page.mouse.click(x,y)
                page.wait_for_timeout(950)
                labels(page)
                return
    raise AssertionError('노드 포인터 인식 실패')
def density(cdp, dpr, width=390):
    cdp.send('Emulation.setDeviceMetricsOverride', dict(width=width,height=HEIGHT[width],mobile=True,deviceScaleFactor=dpr))
def check_locked(page):
    assert page.evaluate('''()=>{const start=getComputedStyle(document.querySelector('#start'))
        return start.backgroundColor===getComputedStyle(document.querySelector('#view')).backgroundColor &&
        start.boxShadow==='none'}'''), '잠긴 시연 단추 배경 불일치'

def check_dock(page,width,step):
    errors=page.evaluate("""()=>{
      const dock=document.querySelector('#stage'), errors=[];
      for(const group of [dock,...dock.querySelectorAll('section,div,#progress')]){
        const items=[...group.children].filter(e=>e.offsetWidth);
        for(const [i,e] of items.entries()){
          const b=e.getBoundingClientRect();
          if(items.slice(i+1).some(n=>n.getBoundingClientRect().left<b.right-.1)) errors.push(e.id+' overlap');
          if(e.matches('button,#loaded,#progress') && e.scrollWidth>e.clientWidth)
            errors.push(e.id+' '+e.scrollWidth+' > '+e.clientWidth);
          if(e.matches('button') && Math.min(b.height,b.width)<44) errors.push(e.id+' touch');
          if(e.id==='next' && [844,390].includes(innerWidth)){
            const s=getComputedStyle(e);
            if(Math.min(parseFloat(s.paddingLeft),parseFloat(s.paddingRight))<6) errors.push('next padding');
          }
        }
      }
      const h=dock.querySelector('h1');
      if(innerWidth===1024 && dock.dataset.step==='2' && h.scrollWidth>h.clientWidth) errors.push('title');
      if(dock.scrollWidth>dock.clientWidth) errors.push('dock overflow');
      return errors;
    }""")
    assert not errors,(width,step,errors)


def check_summary_layout(page):
    errors = page.eval_on_selector_all('#labels .overview.is-on', """cards=>cards.flatMap(card=>{
      const small=card.querySelector('small'), text=small.firstChild, range=document.createRange()
      const bounds=small.getBoundingClientRect(), rect=card.getBoundingClientRect(), issues=[]
      for(const word of text.data.matchAll(/[가-힣]{2,}/g)){
        range.setStart(text,word.index)
        range.setEnd(text,word.index+word[0].length)
        const rows=[...range.getClientRects()].filter(r=>r.bottom<=bounds.bottom+1)
        if(rows.some(r=>r.top>rows[0].top+5)) issues.push([card.title,'어절 분리',word[0]])
      }
      const top=card.clientTop+parseFloat(getComputedStyle(card).paddingTop)
      const bottom=rect.bottom-bounds.bottom
      if(Math.abs(top-bottom)>1) issues.push([card.title,'위아래 여백',top,bottom])
      if(small.scrollWidth>small.clientWidth || getComputedStyle(small).fontSize!=='13px')
        issues.push([card.title,'본문 폭 또는 크기'])
      return issues
    })""")
    assert not errors, errors


def inspect_cards(page,width,out,name):
    check_summary_layout(page)
    cards = page.evaluate('''()=>{
      const box=document.querySelector('canvas').getBoundingClientRect()
      const cards=[...document.querySelectorAll('#labels .overview.is-on')]
      const rects=cards.map(e=>e.getBoundingClientRect())
      return cards.map((e,i)=>{
        const r=rects[i], small=e.querySelector('small'), css=getComputedStyle(small)
        const {nodes,screen,plan}=readScene()
        const covered=screen.filter((s,i)=>s.on && plan.active.has(nodes[i].id) &&
          Math.hypot(Math.max(r.left-box.left-s.x,0,s.x+box.left-r.right),Math.max(r.top-box.top-s.y,0,s.y+box.top-r.bottom))<s.r)
        const range=document.createRange(),text=small.firstChild
        let end=text.length
        while(end){range.setStart(text,end-1);range.setEnd(text,end)
          if(range.getBoundingClientRect().bottom<=small.getBoundingClientRect().bottom+1)break
          end--}
        return {id:e.dataset.nodeId,title:e.title,text:text.data.slice(0,end),covered:covered.length,inside:r.left>=box.left && r.right<=box.right && r.top>=box.top && r.bottom<=box.bottom,
          clear:rects.slice(i+1).every(b=>r.right<=b.left||b.right<=r.left||r.bottom<=b.top||b.bottom<=r.top),
          clamp:css.webkitLineClamp==='2' && small.offsetHeight<=Math.ceil(2*parseFloat(css.lineHeight)) && !!small.textContent}
      })
    }''')
    (out/f'cards-{name}-{width}.json').write_text(json.dumps(cards,ensure_ascii=False))
    assert cards and len({c['title'] for c in cards})==len(cards) and not any(c['covered'] for c in cards), cards
    if name=='map': assert len(cards)==(2 if width<800 or HEIGHT[width]<500 else 3 if width<1100 else 4), cards
    assert all(c['inside'] and c['clear'] and c['clamp'] for c in cards), cards
    assert page.evaluate('readScene().context.getError()===0')
    return cards

def check_hover_brightness(out,segments,frames):
    from PIL import Image
    from statistics import median
    def measure(image,segment):
        x,y,u,v=segment
        peaks=[]
        for percent in range(65,86):
            i=round(x+(u-x)*percent/100)
            j=round(y+(v-y)*percent/100)
            peaks.append(image.crop((i-2,j-2,i+3,j+3)).getextrema()[1])
        return median(peaks)
    samples={}
    for ms,path in frames.items():
        with Image.open(path) as image:
            gray=image.convert('L')
            samples[ms]=[measure(gray,s) for s in segments]
    brightness={ms:median(values) for ms,values in samples.items()}
    report=dict(segments=segments,band_peaks=samples,brightness=brightness)
    (out/'hover-brightness-1440.json').write_text(json.dumps(report,indent=2))
    assert all(brightness[t]>=brightness[0] for t in (350,750,1100)),report
    assert brightness[1100]>=brightness[0]+45,report
    assert brightness[750]>=brightness[350],report
    assert brightness[1100]>=brightness[750]-3,report

def overview(page,width,out):
    page.wait_for_selector('#labels .overview.is-on')
    page.wait_for_timeout(450)
    inspect_cards(page,width,out,'map')
    if page.evaluate("location.hash!=='#summary'"): return
    page.evaluate('window.captureFrame=true; window.hoverTime=readScene().plan.prevNow')
    targets=page.evaluate("""()=>{const {nodes,lines}=readScene()
      const adjacent=n=>lines.filter(l=>l.a===n.i||l.b===n.i)
      const visible=[...document.querySelectorAll('#labels .overview.is-on')].map(e=>nodes.find(n=>n.id===e.dataset.nodeId))
      const target=visible.find(n=>adjacent(n).some(l=>l.fade<=.75)&&adjacent(n).some(l=>l.fade>.75))
      const other=visible.find(n=>n!==target&&adjacent(n).some(l=>!adjacent(target).includes(l)))
      return [target.id,other.id]}""")
    target,other=targets
    card=page.locator(f'#labels [data-node-id="{target}"].is-on')
    def frame(ms):
        page.evaluate('ms=>{window.lineTime=hoverTime+ms;drawFrame(hoverTime)}',ms)
    def shot(name):
        metrics['capture_boxes'](page,out,f'hover-{name}',width)
        path=out/f'hover-{name}-1440.png'
        page.screenshot(path=str(path))
        return path
    frame(0)
    frames={0:shot('0')}
    card.hover(force=True)
    frame(0)
    def check_mid(leaving):
        assert page.evaluate("""([id,leaving])=>{const {lines,plan,nodes}=readScene()
          const i=nodes.find(n=>n.id===id).i, hit=l=>l.a===i||l.b===i
          const lit=lines.filter(hit), bg=lines.filter(l=>!hit(l)&&l.baseAlpha>0)
          const spread=values=>Math.max(...values)-Math.min(...values)>.05
          return (leaving?plan.origin<0:plan.origin===i) && lines.every(l=>l.reveal===1) &&
            lit.every(l=>l.energy>0&&l.energy<1&&l.alpha>l.baseAlpha&&l.alpha<.72) &&
            spread(lit.map(l=>l.energy)) && bg.every(l=>l.alpha>l.baseAlpha*.35&&l.alpha<l.baseAlpha) &&
            spread(bg.map(l=>l.alpha/l.baseAlpha))}""",[target,leaving])
    frame(350)
    check_mid(False)
    frames[350]=shot('enter-mid')
    segments=page.evaluate("""()=>{const {lines,plan,screen}=readScene()
      const box=document.querySelector('canvas').getBoundingClientRect(),a=screen[plan.origin]
      const distance=b=>Math.hypot(b.x-a.x,b.y-a.y)
      return lines.filter(l=>l.kind).map(l=>screen[l.a===plan.origin?l.b:l.a])
        .filter(b=>b.on&&distance(b)>100).sort((b,c)=>distance(c)-distance(b)).slice(0,3)
        .map(b=>[a.x+box.left,a.y+box.top,b.x+box.left,b.y+box.top])}""")
    assert segments
    frame(750)
    assert page.evaluate("""()=>{const {lines,plan}=readScene()
      const lit=lines.filter(l=>l.a===plan.origin||l.b===plan.origin)
      return lit.some(l=>l.fade<=.75)&&lit.some(l=>l.fade>.75)&&
        lit.every(l=>l.reveal===1&&(l.fade<=.75?l.energy===1:l.energy>0&&l.energy<1))}""")
    frames[750]=shot('750')
    complete="""id=>{const {lines,plan,nodes}=readScene()
      return nodes[plan.origin].id===id && lines.every(l=>l.reveal===1 &&
        (l.a===plan.origin||l.b===plan.origin ? l.kind===1&&l.boost===1&&l.energy===1 : l.kind===0))}"""
    frame(1100)
    assert page.evaluate(complete,target)
    frames[1100]=shot('focus')
    page.mouse.move(40,400)
    frame(1450)
    check_mid(True)
    shot('leave-mid')
    restored='readScene().lines.every(l=>l.kind===0 && l.energy===0 && l.alpha===l.baseAlpha)'
    frame(2200)
    assert page.evaluate(restored)
    card.hover(force=True)
    frame(3300)
    assert page.evaluate(complete,target)
    page.locator(f'#labels [data-node-id="{other}"].is-on').hover(force=True)
    for ms in (350,1100):
        frame(3300+ms)
        assert page.evaluate("""([a,b,ms])=>{const {nodes,lines,plan}=readScene()
          const touches=(l,id)=>nodes[l.a].id===id||nodes[l.b].id===id
          const only=(x,y)=>lines.filter(l=>touches(l,x)&&!touches(l,y))
          const old=only(a,b),next=only(b,a)
          if(nodes[plan.origin].id!==b||!old.length||!next.length)return false
          return ms===350 ? [...old,...next].every(l=>l.energy>0&&l.energy<1&&l.reveal===1)
            : old.every(l=>l.kind===0)&&next.every(l=>l.energy===1&&l.reveal===1)}""",[target,other,ms])
        shot(f'switch-{ms}')
    page.mouse.move(40,400)
    frame(5500)
    assert page.evaluate(restored)
    page.emulate_media(reduced_motion='reduce')
    card.hover(force=True)
    frame(5500)
    assert page.evaluate(complete,target)
    shot('focus-reduced')
    page.mouse.move(40,400)
    frame(5500)
    assert page.evaluate(restored)
    page.evaluate('delete window.lineTime;window.captureFrame=false')
    check_hover_brightness(out,segments,frames)
    card.click(force=True)
    page.wait_for_selector('aside:not([hidden])')
    page.wait_for_function('!readScene().moving')
    assert page.evaluate('id=>{const {nodes,plan,context}=readScene();return nodes[plan.sel].id===id && context.getError()===0}',target)
    assert not page.locator('#labels .overview.is-on').count()


def gestures(page,width,out):
    page.wait_for_selector('#labels .overview.is-on')
    page.wait_for_timeout(2300)
    page.evaluate('window.captureFrame=true;window.baseTime=performance.now()+11000')
    frames=[]
    for i in range(12):
        frames.append(page.evaluate("""i=>{drawFrame(baseTime+i*50)
          return Object.fromEntries([...document.querySelectorAll('#labels .overview.is-on')].map(e=>{
            const r=e.getBoundingClientRect();return [e.dataset.nodeId,[r.x,r.y]]}))}""",i))
        if i in (0,5,11): page.screenshot(path=str(out/f'rotate-{width}-{i}.png'))
    import math
    delta=max(math.dist(a[k],b[k]) for a,b in zip(frames,frames[1:]) for k in a.keys() & b.keys())
    (out/f'rotation-{width}.json').write_text(json.dumps(dict(delta=delta,frames=frames)))
    assert delta<=2, delta
    page.evaluate('window.captureFrame=false')
    page.wait_for_timeout(300)
    card=page.locator('#labels .overview.is-on').first
    r=card.bounding_box()
    x,y=r['x']+r['width']/2,r['y']+r['height']/2
    before=page.evaluate('readScene().cam.Q.toArray()')
    if width==390:
        cdp=page.context.new_cdp_session(page)
        cdp.send('Emulation.setTouchEmulationEnabled', {'enabled':True})
        for i in range(7):
            cdp.send('Input.dispatchTouchEvent',dict(type='touchMove' if i else 'touchStart',touchPoints=[dict(x=x,y=y+i*10)]))
        cdp.send('Input.dispatchTouchEvent',dict(type='touchEnd',touchPoints=[]))
    else:
        page.mouse.move(x,y)
        d=page.evaluate('readScene().cam.D')
        page.mouse.wheel(0,-80)
        page.wait_for_function('d=>readScene().cam.D<d',arg=d)
        r=card.bounding_box()
        x,y=r['x']+r['width']/2,r['y']+r['height']/2
        page.mouse.move(x,y)
        page.mouse.down()
        page.mouse.move(x+60,y,steps=6)
        page.mouse.up()
    page.wait_for_timeout(200)
    assert page.is_hidden('aside') and math.dist(before,page.evaluate('readScene().cam.Q.toArray()'))>.01
    page.screenshot(path=str(out/f'drag-{width}.png'))
