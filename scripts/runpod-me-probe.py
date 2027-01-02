import argparse, base64, json, os, shlex, shutil, subprocess, sys, tempfile, time
from pathlib import Path
from urllib.request import urlretrieve
from PIL import Image
from io import BytesIO
def toolbar(page):
    assert page.evaluate("""()=>{const boxes=[...document.querySelectorAll("header>*,#query,nav select,#chips button")].map(e=>e.getBoundingClientRect())
      const rows=new Set(boxes.map(b=>Math.round(b.y+b.height/2)))
      if(innerWidth>=768&&innerHeight>500&&[...document.querySelectorAll('#chips button')].some(e=>getComputedStyle(e).paddingLeft!=='6px'||e.scrollWidth>e.clientWidth))return false
      return (innerWidth>=1240?rows.size===1&&document.querySelector("main").offsetTop<=72:rows.size===(innerWidth>=768||innerHeight<=500?2:3)) && document.documentElement.scrollWidth<=innerWidth &&
        boxes.every((b,i)=>b.left>=0&&b.right<=innerWidth&&boxes.slice(i+1).every(a=>a.right<=b.left||b.right<=a.left||a.bottom<=b.top||b.bottom<=a.top))}""")
def identity(page,width,out):
    page.wait_for_timeout(2300)
    centers=page.evaluate("""()=>{const {nodes,fgActive,screen,points}=readScene(),box=document.querySelector('canvas').getBoundingClientRect()
      const base=1.35*(innerWidth<768?.86:1)*(box.height<350?3.8:2.45)
      return fgActive.filter(m=>nodes[m.userData.i].c===5 && m.visible).map(m=>{
        m.geometry.computeBoundingSphere();const i=m.userData.i,s=screen[i],scale=m.scale.x*m.geometry.boundingSphere.radius
        return [s.x+box.left,s.y+box.top,s.r*m.geometry.boundingSphere.radius/1.25,scale/(points[i].size*base*1.95)]})}""")
    image,ratios=Image.open(BytesIO(page.screenshot())).convert("RGB"),[]
    for x,y,r,scale in centers:
        pixels=[image.getpixel((i,j)) for i in range(round(x-r),round(x+r)) for j in range(round(y-r),round(y+r)) if (i-x)**2+(j-y)**2<=r*r]
        warm=sum(a>100 and b>c and b<=a+3 and 4<=a-c<a*.35 for a,b,c in pixels)
        ratios.append([warm/len(pixels),sum(a>180 and a>b>c and a-c>a*.45 for a,b,c in pixels)/len(pixels)])
    (out/f'gold-{width}.json').write_text(json.dumps(dict(centers=centers,ratios=ratios)))
    assert len(centers)==5 and all(r>0 and .45<=scale<=.58 for x,y,r,scale in centers) and all(w>0 and o<.1 for w,o in ratios), (centers,ratios)
def measure(page, cdp, out, density):
    samples=[]
    for ratio in (1,2,3):
        density(cdp,ratio)
        page.wait_for_timeout(900)
        canvas=page.locator('canvas')
        assert canvas.evaluate('c=>c.width') == 390*min(ratio,2)
        frame=page.evaluate("""async()=>{
          const next=()=>new Promise(requestAnimationFrame), start=await next()
          for(let i=0;i<12;i++) await next()
          return ((await next())-start)/13
        }""")
        data = canvas.evaluate('c=>new Promise(done=>requestAnimationFrame(()=>done(c.toDataURL())))')
        file=out/f'dpr-{ratio}.png'
        file.write_bytes(base64.b64decode(data.split(',')[1]))
        samples.append(dict(dpr=ratio,ms=frame,**sizes(file,min(ratio,2))))
    (out/'frames.json').write_text(json.dumps(samples,ensure_ascii=False))
    for metric in ('gem','photon'):
        values=[s[metric] for s in samples]
        assert max(values)-min(values)<=2, samples
def sizes(path, ratio):
    image=Image.open(path).convert('RGB')
    assert image.width == ratio*390
    gems,photons=set(),set()
    for i,(r,g,b) in enumerate(image.getdata()):
        pos=(i%image.width,i//image.width)
        high,low=max(r,g,b),min(r,g,b)
        if low>165: photons.add(pos)
        if high>180: gems.add(pos)
    return dict(width=image.width,gem=median_size(gems,ratio,3),photon=median_size(photons,ratio,0))
def component_areas(points, weights=None):
    while points:
        stack,area=[points.pop()],0
        while stack:
            x,y=stack.pop()
            area+=weights[x,y] if weights is not None else 1
            for p in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
                if p in points:
                    points.remove(p)
                    stack.append(p)
        yield area
def median_size(points, ratio, minimum):
    from statistics import median
    sizes=(area**.5/ratio for area in component_areas(points))
    return median(size for size in sizes if size>=minimum)
SEQUENCE_MS=(0,300,600,880,920,1040,1180,1320,1460,1600,2080,2120,2400,2800)
def capture_boxes(page,out,name,width):
    frame_boxes(page,out,f'{name}-{width}')
def frame_boxes(page,out,key):
    boxes=page.evaluate("""()=>{
      const labels=[...document.querySelectorAll('#labels span.is-on')]
      const rects=['canvas','#volume','#splitter','#repo','#sound','#scenario',
      ...labels,...document.querySelectorAll('#status:not([hidden]), #matches:not([hidden])'),...document.querySelectorAll('body:has(aside:not([hidden])) #stage:not([hidden])')].map(s=>{
        const {left,top,right,bottom}=(typeof s==='string'?document.querySelector(s):s).getBoundingClientRect()
        return [left,top,right,bottom].map(Math.round)})
      return {rects,labels:labels.length}}""")
    (out/f'boxes-{key}.json').write_text(json.dumps(boxes))
def flat_map_pixels(image,box,controls):
    left,top,right,bottom=box
    colors,weights={},{}
    for y in range(top,bottom,8):
        for x in range(left,right,8):
            if any(x<r and x+8>l and y<b and y+8>t for l,t,r,b in controls): continue
            solid=image.crop((x,y,min(x+8,right),min(y+8,bottom))).getcolors(1)
            if solid:
                area,color=solid[0]
                cell=(x//8,y//8)
                colors.setdefault(color,set()).add(cell)
                weights[cell]=area
    return sum(area for cells in colors.values() for area in component_areas(cells,weights) if area>=2048)
def flat_control(image,box):
    region=image.crop(box)
    n=max(region.getcolors(region.width*region.height))[0]
    return n if n>region.width*region.height*.3 else 0
def bright_lines(image,boxes=None):
    pixels=image.load()
    def scan(w,h,vertical):
        def pixel(x,y): return pixels[x,y] if vertical else pixels[y,x]
        def stripe(x,start,end):
            previous=None
            length=longest=0
            for y in range(max(0,start),min(h,end)):
                c=pixel(x,y)
                if min(c)<=150 or max(c)-min(c)>12 or pixel(x-1,y)==c or pixel(x+1,y)==c:
                    length=0
                else:
                    length=length+1 if c==previous else 1
                    longest=max(longest,length)
                previous=c
            return longest
        if boxes is None:
            return max((stripe(x,0,h) for x in range(1,w-1)),default=0)
        longest=0
        for left,top,right,bottom in boxes:
            if not vertical: left,top,right,bottom=top,left,bottom,right
            for x in (left-2,left-1,right,right+1):
                if 0<x<w-1: longest=max(longest,stripe(x,top-1,bottom+1))
        return longest
    longest=max(scan(image.width,image.height,True),scan(image.height,image.width,False))
    return longest if longest>=16 else 0

def toolbar_tiles(image,top):
    import re
    pixels=image.load()
    bright=sum(n for n,c in image.crop((0,0,image.width,top)).getcolors(image.width*top) or [] if min(c)>150 and n>1500)
    stripe=0
    for y in range(top-4,41,-1):
        row=bytes(pixels[x,y] in ((36,39,36),(79,214,156)) for x in range(image.width))
        for m in re.finditer(b'\x01{90,240}',row):
            x=m.start()
            if x and pixels[x-1,y-20]==(12,13,12):
                stripe=max(stripe,sum(pixels[i,j]==(20,22,20) for i in range(x,x+6) for j in range(y-38,y-3)))
    return (bright or bright_lines(image.crop((0,0,image.width,top)))) + (stripe if stripe>=190 else 0)

def read_boxes(path):
    data=json.loads(path.read_text())
    if isinstance(data,list): return data,data[6:]
    boxes=data['rects']
    return boxes,boxes[6:6+data['labels']]

def label_tiles(image,labels):
    total=0
    for l,t,r,b in labels:
        region=image.crop((l+1,t+1,r-1,b-1))
        # Allow two RGB levels of background rounding during compositing.
        backgrounds=((20,22,20),(12,13,12))
        candidates={c:n for n,c in region.getcolors(region.width*region.height)
                         if n>=64 and all(max(abs(a-b) for a,b in zip(c,bg))>2 for bg in backgrounds)}
        if not candidates: continue
        pixels=region.load()
        for y in range(region.height-7):
            for x in range(region.width-7):
                color=pixels[x,y]
                if color in candidates and region.crop((x,y,x+8,y+8)).getcolors(1):
                    total+=candidates.pop(color)
    return total

def flat_regions(image,boxes,story,labels):
    canvas,volume,splitter,*controls=boxes
    w,h=image.size
    defects={}
    if story=="drawer":
        if volume[2]: defects['volume']=flat_control(image,volume)
        if splitter[2]:
            x,y,_,b=splitter
            defects['splitter']=flat_control(image,(x,y,x+4,b))
    elif story:
        top=volume[3]
        pixels=image.load()
        points={(x,y) for y in range(top,255) for x in range(w) if pixels[x,y]==(20,22,20)}
        defects['tile']=sum(area for area in component_areas(points) if area>=500)
        defects['rows']=sum(w for y in range(4) if all(pixels[x,y]==(20,22,20) for x in range(w)))
        defects['volume']=flat_control(image,volume)
        canvas=(int(w*.54),0,w,h) if w>h else (0,0,w,round(h*.65))
    elif splitter[2]:
        x,y,_,b=splitter
        defects['splitter']=flat_control(image,(x,y,x+4,b))
    if not story and canvas[1]: defects['toolbar']=toolbar_tiles(image,canvas[1])
    if story and volume[3]: defects['toolbar']=toolbar_tiles(image,volume[3])
    defects['lines']=bright_lines(image,labels)
    defects['labels']=label_tiles(image,labels)
    defects['canvas']=flat_map_pixels(image,canvas,controls if story=='drawer' else controls[:3] if story else controls[3:])
    return {k:n for k,n in defects.items() if n}
def check_story_tiles(out,combinations):
    counts={}
    for item in combinations:
        name,width=item['name'],item['width']
        story=name.startswith(('story','mockup-')) or name=='sequence'
        if name=='story-drawer': story='drawer'
        if not story and name not in ('document','hubs','map','focus','identity-map','profile-hint'): continue
        paths=[f"{name}-{width}-{item['theme']}.png"]
        if name=='profile-hint': paths.append(f'profile-hint-after-{width}-dark.png')
        if name.startswith('mockup-'): paths.append(f'{name}-{width}.png')
        if name in ('document','hubs'):
            paths.append(('hub' if name=='document' else 'neighbor')+f'-{width}.png')
        if name=='sequence': paths.extend(f'story1-seq-{width}-{ms}.png' for ms in SEQUENCE_MS)
        for path in paths:
            key=path[:-4] if path.startswith(('hub-','neighbor-')) else f"{name}-{width}"
            if path.startswith("profile-hint-after-"): key=f"profile-hint-after-{width}"
            frame_path=out/f'boxes-{path[:-4]}.json'
            boxes,labels=read_boxes(frame_path if frame_path.exists() else out/f'boxes-{key}.json')
            defects=flat_regions(Image.open(out/path).convert('RGB'),boxes,story,labels)
            if defects: print(path,defects)
            counts[path]=sum(defects.values())
    for path in [*out.glob("filter-*.png"), *out.glob("hover-*.png"), *out.glob("summary-*.png")]:
        image=Image.open(path).convert("RGB")
        boxes_path=out/f"boxes-{path.stem}.json"
        if not boxes_path.exists(): boxes_path=out/f"boxes-map-{image.width}.json"
        if not boxes_path.exists(): boxes_path=out/f"boxes-summary-{image.width}.json"
        boxes,labels=read_boxes(boxes_path)
        top=boxes[0][1]
        counts[path.name]=toolbar_tiles(image,top)+bright_lines(image,labels)+label_tiles(image,labels)
    (out/'story-tiles.json').write_text(json.dumps(counts,indent=2))
    failures={name:px for name,px in counts.items() if px}
    assert not failures, failures
def tables(page,width,out,sources):
    page.fill('#query','code-delegation')
    page.locator('#list button').first.click()
    page.locator('article table').first.wait_for()
    result=page.evaluate(r'''async sources=>{
        const {markdown}=await import('./js/markdown.js'), {nodes}=await (await fetch('./data/graph.json')).json()
        const article=document.querySelector('article'), original=article.innerHTML, samples=[]
        let docs=0,overflow=0
        await document.fonts.load('16px "Pretendard Variable"')
        await document.fonts.load('14px "IBM Plex Mono"')
        await document.fonts.ready
        for(const n of nodes){
            article.innerHTML=markdown(sources[n.markdownPath],n,nodes)
            if(!article.querySelector('table'))continue
            docs++
            if(document.documentElement.scrollWidth>innerWidth || article.scrollWidth>article.clientWidth+1)overflow++
            const broken=[]
            for(const cell of article.querySelectorAll('td,th')){
                const walker=document.createTreeWalker(cell,NodeFilter.SHOW_TEXT)
                for(let t;t=walker.nextNode();)
                for(const m of t.data.matchAll(t.parentElement.closest('code') ? /[A-Za-z0-9]{2,}/g : /[A-Za-z]{3,14}|[가-힣]{2,8}/g)){
                    const range=document.createRange()
                    range.setStart(t,m.index);range.setEnd(t,m.index+m[0].length)
                    if(new Set([...range.getClientRects()].map(r=>Math.round(r.top))).size>1)broken.push(m[0])
                }
            }
            if(broken.length)samples.push({id:n.id,words:broken})
        }
        article.innerHTML=original
        return {docs,bad:samples.length,words:samples.reduce((sum,s)=>sum+s.words.length,0),overflow,samples}
    }''',sources)
    (out/f'tables-{width}.json').write_text(json.dumps(result,ensure_ascii=False))
    assert result['docs'] and not result['overflow'] and result['bad']<=(3 if width==390 else 0) and result['words']<=(10 if width==390 else 0), result
    assert result['words']==0, result
    page.locator('article table').first.scroll_into_view_if_needed()
def filter_pixels(page,path,five):
    from statistics import mean,median
    samples=page.evaluate("""()=>{
      const {screen,gems,roleOf}=readScene()
      const c=document.querySelector('canvas').getBoundingClientRect()
      const m=document.querySelector('#matches').getBoundingClientRect()
      return screen.flatMap(({x,y,r,on},i)=>{
        if(!on||x<0||x>=c.width||y<0||y>=c.height)return []
        x+=c.left;y+=c.top
        if(m.width&&x>=m.left&&x<=m.right&&y>=m.top&&y<=m.bottom)return []
        return [[x,y,r,gems[i].userData.pickable,roleOf[i]]]
      })
    }""")
    image=Image.open(path).convert('RGB')
    active,off=[],[]
    for x,y,r,on,role in samples:
        if on and not five and role!=0: continue
        core,ring=[],[]
        radius=max(1,r)
        for j in range(max(0,int(y-radius-6)),min(image.height,int(y+radius+7))):
            for i in range(max(0,int(x-radius-6)),min(image.width,int(x+radius+7))):
                d=((i+.5-x)**2+(j+.5-y)**2)**.5
                red,green,blue=image.getpixel((i,j))
                luma=.2126*red+.7152*green+.0722*blue
                if d<=radius: core.append(luma)
                if radius+2<=d<=radius+6: ring.append(luma)
        peak=max(core)
        if on: active.append((r,peak,peak-median(ring)))
        else: off.append(peak)
    assert active and off, path
    bright=sum(peak>=115 and contrast>=45 and (not five or r>=6) for r,peak,contrast in active)
    return dict(count=len(active),bright=bright,minRadius=min(a[0] for a in active),
                meanPeak=mean(a[1] for a in active),meanContrast=mean(a[2] for a in active),offPeak=mean(off))
def overview_style(page):
    return page.evaluate("""()=>{
      const {sky,dustPts,lessonInst,articleInst,size,fgActive}=readScene()
      const keys=['uGapMode','uGapCol','uCoreGain','uCoreR','uLift','uLessonCore','uEdge','uGain','uNebGain']
      return [[...size],...[lessonInst,articleInst].map(m=>[...m.geometry.attributes.aInfo.array]),
        ...[sky,dustPts,lessonInst,articleInst,...fgActive].map(m=>keys.map(k=>m.material.uniforms[k]?.value))]
    }""")
def filters(page,width,out,inspect):
    page.wait_for_timeout(2300)
    page.wait_for_function("!readScene().moving")
    initial=page.evaluate('readScene().cam.D')
    original=overview_style(page)
    stats={}
    for name in ('rule','skill','catalog','five','zero','clear'):
        if name=='five': page.click('#chips [value=""]')
        if name in ('five','zero','clear'):
            page.fill('#query',dict(five='camera',zero='없는검색어123',clear='')[name])
        else:
            page.click('#chips [value="'+name+'"]')
        page.wait_for_timeout(950)
        page.wait_for_function("!readScene().moving")
        state=page.evaluate("""async name=>{
          const {nodes,cam,roleOf,dim,cocLive,lines,points,size,gems,plan}=readScene()
          const {filter}=await import('./js/data.js')
          const active=new Set(filter(nodes,{q:document.querySelector('#query').value,
            category:document.querySelector('#chips [aria-pressed=true]').value}).map(n=>n.i))
          const off=nodes.filter(n=>!active.has(n.i)), fg=nodes.filter(n=>roleOf[n.i]===1)
          const broken=off.filter(({i})=>roleOf[i]!==0 || dim[i]>.14 || cocLive[i]<.67 ||
            size[i]>points[i].size*.56 || gems[i].userData.pickable)
          if(name!=='clear' && [...active].some(i=>dim[i]!==1||cocLive[i]!==0||!gems[i].userData.pickable))
            throw Error('검색 결과 흐림')
          const {overviewHubs}=await import('./js/layout.js'), hubs=overviewHubs(nodes.filter(n=>active.has(n.i)))
          const expected=nodes.filter(n=>active.has(n.i)&&(active.size<=20||hubs.has(n.id)||n.c===5))
          if(expected.some(n=>!fg.includes(n)))throw Error('전경 누락')
          return {expected:expected.length,active:active.size,fg:fg.length,lines:lines.length,d:cam.D,broken:broken.length,
            stray:lines.filter(l=>!active.has(l.a)||!active.has(l.b)).length,filtered:plan.filtered}
        }""",name)
        stats[name]=state
        assert state['broken']==state['stray']==0 and state['filtered']==(name!='clear'),state
        assert state['fg']==(state['active'] if state['active']<=20 else state['expected']),state
        if name=='five': assert state['active']==5 and state['d']>=420,state
        if name=='zero': assert state['active']==state['lines']==state['fg']==0,state
        if name in ('clear','zero'): assert abs(state['d']-initial)<=10,state
        if name!='clear':
            page.evaluate('window.captureFrame=true')
            path=out/f'filter-{name}-{width}-dark.png'
            frame_boxes(page,out,path.stem)
            page.screenshot(path=str(path),allow_blank_canvas=width==844 and name=='five')
            if name in ('rule','skill','catalog'): inspect(page,width,out,name)
            if name=='five': assert not page.locator('#labels .overview.is-on').count()
            if name!='zero': state['pixels']=filter_pixels(page,path,name=='five')
            page.evaluate('window.captureFrame=false')
            if name=='five':
                page.keyboard.press('Escape')
                page.wait_for_selector('#labels .overview.is-on')
                page.wait_for_timeout(850)
                assert page.is_hidden('#matches') and page.evaluate("document.activeElement.id==='query'")
                frame_boxes(page,out,f'filter-closed-{width}-dark')
                page.screenshot(path=str(out/f'filter-closed-{width}-dark.png'))
        else:
            assert overview_style(page)==original,'필터 해제 뒤 광학 또는 크기 불일치'
    (out/f'filters-{width}.json').write_text(json.dumps(stats))
    for name in ('five','rule','skill','catalog'):
        p=stats[name]['pixels']
        assert p['bright']>=p['count']*(1 if name=='five' else .9), (name,p)
        assert p['meanPeak']>=p['offPeak']+35, (name,p)
def exposure(page,width,out):
    x,y,r=page.evaluate("""()=>{
      const {screen,nodes,stage}=readScene(),s=screen[nodes.find(n=>n.title==='rules'&&n.id===stage.fresh[0]).i]
      const c=document.querySelector('canvas').getBoundingClientRect()
      return [s.x+c.x,s.y+c.y,s.r]
    }""")
    image=Image.open(BytesIO(page.screenshot())).convert('RGB')
    pixels=[min(image.getpixel((i,j))) for i in range(round(x-r),round(x+r)) for j in range(round(y-r),round(y+r))
            if (i-x)**2+(j-y)**2<=r*r]
    ratio=sum(v>=230 for v in pixels)/len(pixels)
    (out/f'rules-{width}.json').write_text(json.dumps(dict(x=x,y=y,r=r,ratio=ratio)))
    assert ratio<.16, ratio
def search_labels(page,locked):
    state=page.evaluate("""locked=>{
      const {stage,nodes}=readScene(), [finder,target]=stage.search
      const titles=[...document.querySelectorAll('#labels .is-on')].map(e=>e.title)
      const title=id=>nodes.find(n=>n.id===id).title
      const scan=stage.candidates.findLast((id,i)=>performance.now()-stage.start>=900+i*140)
      if(document.querySelector('#stage p').textContent.includes(title(target))!==locked)
        throw Error('탐색 설명과 락온 시점 불일치')
      return {titles,expected:[title(finder),title(locked?target:scan)]}
    }""",locked)
    assert sorted(state['titles'])==sorted(state['expected']),state
def stage_bounds(page):
    return page.evaluate("""()=>['#stage h1','#progress','#next','#active','#stage'].flatMap(selector=>{
      const {top,bottom}=document.querySelector(selector).getBoundingClientRect()
      return [top,bottom]
    })""")
def lock_layout(page,name,width,out):
    records=[]
    for w in {1440:[1440,834],390:[390,360],844:[844]}[width]:
        if w!=width: page.set_viewport_size(dict(width=w,height=800 if w==360 else 1100))
        for scenario in ('digest-post','seosoyoung-shorts'):
            page.select_option('#scenario',scenario)
            page.click('#next')
            page.wait_for_timeout(700)
            before=stage_bounds(page)
            page.evaluate('readScene().stage.onLock()')
            after=stage_bounds(page)
            records.append(dict(width=w,scenario=scenario,before=before,after=after))
            assert max(abs(a-b) for a,b in zip(before,after))<=1,records[-1]
    (out/f'lock-{name}-{width}.json').write_text(json.dumps(records))
    if w!=width: page.set_viewport_size(dict(width=width,height=900 if width==1440 else 844))
def sequence(page,width,out):
    page.click('#start')
    page.select_option('#scenario','seosoyoung-shorts')
    page.wait_for_timeout(950)
    page.evaluate("""()=>{
      window.captureFrame=true
      document.querySelector('#next').click()
      const {stage,nodes,liveQ,size}=readScene()
      const ids=[...stage.search,...stage.candidates].map(id=>nodes.findIndex(n=>n.id===id))
      let last,ms=0
      window.advanceTo=async end=>{
        let growth=0,speed=0
        do {
          await new Promise(requestAnimationFrame)
          const dt=Math.min(16,end-ms)
          ms+=dt
          drawFrame(stage.start+ms)
          const next=ids.map(i=>({s:size[i],q:liveQ[i].clone()}))
          if(last)next.forEach(({s,q},j)=>{
            growth=Math.max(growth,Math.abs(Math.log(s/last[j].s))*1000/dt)
            speed=Math.max(speed,q.angleTo(last[j].q)*1000/dt)
          })
          last=next
        }while(ms<end)
        return {ms,growth,speed}
      }
    }""")
    samples=[]
    for ms in SEQUENCE_MS:
        sample=page.evaluate('ms=>advanceTo(ms)',ms)
        if ms in (2080,2120): sample['bounds']=stage_bounds(page)
        samples.append(sample)
        frame_boxes(page,out,f'story1-seq-{width}-{ms}')
        page.screenshot(path=str(out/f'story1-seq-{width}-{ms}.png'))
        assert page.evaluate('window.lost===0'), (width,ms,'WebGL 컨텍스트 손실')
        assert sample['growth']<15 and sample['speed']<14,sample
    (out/f'sequence-{width}.json').write_text(json.dumps(samples))
    before,after=[s['bounds'] for s in samples if 'bounds' in s]
    assert max(abs(a-b) for a,b in zip(before,after))<=1,(before,after)
    page.emulate_media(reduced_motion='reduce')
    page.evaluate("()=>{document.querySelector('#prev').click();document.querySelector('#next').click();window.captureFrame=false}")
    page.wait_for_timeout(250)
    search_labels(page,True)
def run_browser_batches(argv):
    import screen_probe
    launch_browser = screen_probe.launch_browser
    def visible_chromium(pw,mode,performance=False):
        # Xvfb의 GL/EGL은 Mesa를 가리킨다. ANGLE Vulkan으로 실제 GPU를 사용한다.
        from types import SimpleNamespace
        def launch(*,args): return pw.chromium.launch(headless=False,args=[
            '--use-angle=vulkan' if arg.startswith('--use-angle=') else arg for arg in args])
        browser,info = launch_browser(SimpleNamespace(chromium=SimpleNamespace(launch=launch)),mode,performance)
        flags = browser.new_browser_cdp_session().send('SystemInfo.getInfo')['gpu']['featureStatus']
        info.update(chromium=browser.version,headless=False,rasterization=flags['rasterization'])
        if info['rasterization']!='enabled': raise RuntimeError(info)
        return browser,info
    screen_probe.launch_browser = visible_chromium
    run_browser = screen_probe.run_in_process
    def run_sequential_browsers(probe, combinations, out, gpu_mode, sync_playwright, results, performance=False):
        batch_size = 16
        renderer = None
        for offset in range(0, len(combinations), batch_size):
            batch = combinations[offset:offset + batch_size]
            print(f'Chromium {offset+1}~{offset+len(batch)} / {len(combinations)}', flush=True)
            run_browser(probe, batch, out, gpu_mode, sync_playwright, results, performance)
            gpu = results['gpu']
            if gpu['active'] != 'hardware' or not gpu['webgl2'] or (renderer and renderer != gpu['renderer']):
                raise RuntimeError(gpu)
            renderer = gpu['renderer']
            if len(results['combinations']) != offset + len(batch):
                raise RuntimeError('브라우저별 검사 결과 누락')
    screen_probe.run_in_process = run_sequential_browsers
    try:
        return screen_probe.main(argv)
    finally:
        screen_probe.launch_browser = launch_browser
        screen_probe.run_in_process = run_browser
if __name__ == '__main__':
    if sys.argv[1:2] == ['--browser-batches']: sys.exit(run_browser_batches(sys.argv[2:]))
    parser = argparse.ArgumentParser()
    parser.add_argument('--probe', type=Path, required=True)
    parser.add_argument('run', choices=['run'])
    parser.add_argument('scenario', type=Path)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--operations', type=Path, required=True)
    parser.add_argument('--check-request', action='store_true')
    args = parser.parse_args()
    (out := args.out.resolve()).mkdir(parents=True, exist_ok=True)
    config = Path(os.environ.get('ME_PROBE_CONFIG', out.parents[1]/'work/probe-config.json'))
    options = {
        "gpu": "NVIDIA GeForce RTX 4090", "hourly-usd": "0.89", "minutes": "20",
        "disk-gb": "30", "image": "runpod/pytorch:3.1.0-cu1300-torch2150-ubuntu2404"
    }
    if config.is_file(): options.update(json.loads(config.read_text()))
    ctl = args.probe.parents[1]/'ondemand-server/scripts/runpod_ctl.py'
    commit = subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    if subprocess.check_output(['git','status','--porcelain']):
        raise RuntimeError('커밋 뒤 실행하세요')
    bootstrap = """
set -eu
if ! command -v xvfb-run >/dev/null || ! command -v xauth >/dev/null || ! ldconfig -p | grep -q libatk-bridge || ! fc-list :lang=ko | grep -q .; then
 apt-get update -qq
 apt-get install -y -qq libegl1 libgl1 libgles2 libnspr4 libnss3 fonts-noto-cjk xvfb xauth libatk-bridge2.0-0 libxcomposite1 libxdamage1 libxfixes3 libxrandr2 libgbm1 libxkbcommon0 libasound2t64
fi
python3 -c 'import playwright, PIL' || python3 -m pip install --break-system-packages playwright pillow
python3 -m playwright install chromium
PYTHONPATH=probe xvfb-run -a -s "-screen 0 1920x1280x24" python3 scripts/runpod-me-probe.py --browser-batches run tests/visual/me_viewer_probe.py --out "$PWD/shots" --gpu hw --jobs 1
"""
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        root = Path(tmp).resolve()
        meta = root/'pod.json'
        stage = root/'bundle'
        for path in [Path('static/me'),args.scenario.parent]:
            shutil.copytree(path,stage/path,ignore=shutil.ignore_patterns('__pycache__'))
        urlretrieve('https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/packages/pretendard/dist/web/variable/woff2/PretendardVariable.woff2', stage/'static/me/ui.woff2')
        urlretrieve('https://fonts.gstatic.com/s/ibmplexmono/v23/-F63fjptAgt5VM-kVkqdyU8n5ig.ttf', stage/'static/me/code.ttf')
        urlretrieve('https://codeload.github.com/eiaserinnys/seosoyoung/tar.gz/refs/heads/main', stage/'docs.tar.gz')
        (stage/'scripts').mkdir()
        shutil.copy('scripts/runpod-me-probe.py',stage/'scripts')
        shutil.copy('static/favicon-32x32.png',stage/'static')
        shutil.copytree(args.probe.parent, stage/'probe',ignore=shutil.ignore_patterns('__pycache__'))
        def call(command,*params,check=True):
            return subprocess.run([sys.executable,ctl,command,'--meta',meta,*params],check=check)
        deadline = time.monotonic() + 600
        allocation = root/'runpod_job_report.json'
        while True:
            allocation.unlink(missing_ok=True)
            request = call('acquire','--no-gpu-fallback','--pool','default','--label','me-viewer','--run-dir',root,
                           *[v for key,val in options.items() for v in ('--'+key,str(val))],check=False)
            if request.returncode == 0: break
            failure = json.loads(allocation.read_text()) if allocation.exists() else {}
            reason = failure.get('failure_kind')
            error = failure.get('error','').lower()
            capacity = reason in (None,'api_error','http_error') and any(message in error for message in (
                'does not have the resources to deploy', 'insufficient gpu capacity', 'no available machines'))
            if time.monotonic() + 30 >= deadline or (reason not in ('gpu_unavailable','pool_limit') and not capacity):
                request.check_returncode()
            time.sleep(30)
        try:
            remote = json.loads(meta.read_text())['job_workdir']
            call('upload','--remote',remote,'--local',stage)
            run = call('exec','--cmd',bootstrap,check=False)
            call('sync','--remote',remote+'/shots','--local',out)
        finally:
            if call('release','--clean-workdir',check=False).returncode:
                call('release','--terminate')
    results = out/'results.json'
    report = json.loads(results.read_text().replace(remote+'/shots',str(out)))
    report.update(commit=commit,dirty=False)
    results.write_text(json.dumps(report,ensure_ascii=False,indent=2))
    gpu = report['gpu']
    if gpu['active']!='hardware' or not gpu['webgl2'] or options['gpu'].lower() not in gpu['renderer'].lower():
        raise RuntimeError(gpu)
    run.check_returncode()
    if not report['ok']: raise RuntimeError('프로브 실패')
    check_story_tiles(out,report['combinations'])
    if not (out/'hover-focus-1440.png').is_file(): raise RuntimeError('호버 포커스 캡처 누락')
    for variant in 'abc':
        for width in (1440,390,844):
            if not (out/f'mockup-{variant}-{width}.png').is_file(): raise RuntimeError(f'시안 누락 {variant} {width}')
    args.operations.write_text(f"""# 노드 지도 조작 결과
커밋 {commit}
## 14번부터 18번 조작 결과
| 항목 | 결과 | 근거 또는 해당 없는 까닭 |
| --- | --- | --- |
| 14. 열기와 닫기 | 통과 | focus-primary, focus-start, focus-next의 안쪽 고리 화소와 3D 및 목록 첫 결과 초점 확인, focus에서 검색 결과 선택 후 닫기 단추, 닫은 뒤 검색창 초점 확인 |
| 15. Tab과 Esc | 통과 | escape에서 Tab 후 Esc로 목록 항목 복귀, story0에서 시연 종료 후 시작 단추 복귀 |
| 16. 최소 폭 | 통과 | story0 양쪽 시나리오와 profile-hint 줄 수 및 마지막 줄 낱말 확인, 공통 정체성과 목록 전후 390 캡처, resize에서 360px 목록의 모든 제목 경계와 버튼 내부 높이, 시트 폭 검사 |
| 17. 오류와 재시도 | 통과 | loading, retry에서 본문 로딩과 실패 확인, 재시도 후 retried.png의 코드 블록 확인 |
| 18. 크기 전환 | 통과 | resize에서 834px 상세 패널을 연 채 360px 바텀 시트로 전환 |
## 대화상자와 줄 안 편집
| 대상 | 여는 법 | 첫 초점 | Enter | Esc | 닫은 뒤 초점 |
| --- | --- | --- | --- | --- | --- |
| 데스크톱 우측 상세 패널 | 1440px 검색 결과 선택 | 닫기 | 닫기 실행 | 닫힘 | 검색창 |
| 모바일 바텀 시트 | 390px 터치 검색 결과 선택 | 닫기 | 닫기 실행 | 닫힘 | 목록 전환 단추 |
| 프리젠테이션 스테이지 | 시연 보기에서 Enter | 시나리오 선택 | 다음 단추에서 2단계 이동 | 자유 탐험 복귀 | 시연 보기 |
| 시연 서랍 | 단계 칩, 이름표, 3D 노드 | 닫기 | 단계 이동 시 조작부 유지 | 서랍 닫기 후 다시 누르면 종료 | 열었던 칩 |
| 검색 결과 | 3D 검색창에 입력 | 검색창 | 첫 항목 열기 | 검색어 지우기 | 검색창 |
| 줄 안 편집 | 읽기 전용으로 해당 없음 | 해당 없음 | 해당 없음 | 해당 없음 | 해당 없음 |
## 추가 조작
검색 순서와 긴 제목, 본문과 손잡이는 document, 목록 선택 복귀는 scroll, 터치 초점은 touch, 자동 재생 마지막 초점은 auto에서 확인했다. boot에서 로딩과 실패, 재시도 뒤 지도 위치를 대조했다. story에서 단계별 이름표 경계와 가로 화면 높이를 확인했다.
hubs에서 다섯 폭의 문서 열 개와 이웃 이동을 확인했다. document에서 카메라 중간 위치와 연속 프레임 이름표 이동을 검사했고 story-drawer에서 본문 전환과 Esc 두 번을 확인했다. boot에서 잠긴 단추의 배경과 위치를 비교했다.
844 가로 지도 흰 화소와 노드색 화소 측정값은 {(out/'white.json').read_text()}이다.
표 문서 수, 끊김이 있는 문서와 낱말 수, 페이지 넘침 수는 아래와 같다.
- 1440px {(out/'tables-1440.json').read_text()}
- 390px {(out/'tables-390.json').read_text()}
배율별 프레임 시간(ms), 노드와 광자 면적의 제곱근(CSS px)은 {(out/'frames.json').read_text()}이다.
## 실행 명령
- 명령 `{shlex.join(['python3',*sys.argv])}`
- 캡처 폴더 `{out}`
- 결과 `{results}`
""")
    if args.check_request:
        subprocess.run([sys.executable,args.probe,'check-request','--repo','.',
                        '--operations',args.operations,'--results',results],check=True)
