/* Public static preview regression. Never reads a local project's private note queue. */
const fs=require('node:fs'),path=require('node:path'),http=require('node:http'),assert=require('node:assert/strict');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const root=path.resolve(__dirname,'../site');
(async()=>{let server,browser;try{
let url=process.argv[2];
if(!url){server=http.createServer((req,res)=>{const rel=decodeURIComponent(req.url.split('?')[0]);const file=path.resolve(root,'.'+(rel==='/'?'/index.html':rel));if(!file.startsWith(root+path.sep)||!fs.existsSync(file)||!fs.statSync(file).isFile()){res.writeHead(404);return res.end()}res.setHeader('Content-Type',file.endsWith('.html')?'text/html; charset=utf-8':file.endsWith('.png')?'image/png':file.endsWith('.jpg')?'image/jpeg':file.endsWith('.svg')?'image/svg+xml':'application/octet-stream');fs.createReadStream(file).pipe(res)});await new Promise(r=>server.listen(0,'127.0.0.1',r));url='http://127.0.0.1:'+server.address().port+'/'}
browser=await chromium.launch(process.env.READER_BROWSER_EXECUTABLE?{headless:true,executablePath:process.env.READER_BROWSER_EXECUTABLE}:{headless:true});const p=await browser.newPage();p.setDefaultTimeout(15000);const errors=[],apiRequests=[];p.on('pageerror',e=>errors.push(e.message));p.on('request',r=>{if(new URL(r.url()).pathname.includes('/api/'))apiRequests.push(r.url())});
await p.goto(url,{waitUntil:'domcontentloaded',timeout:60000});await p.locator('main img').evaluateAll(xs=>xs.forEach(x=>x.loading='eager'));await p.waitForFunction(()=>[...document.querySelectorAll('main img')].every(i=>i.complete&&i.naturalWidth>0),null,{timeout:60000});assert.ok(await p.locator('.public-preview-banner').count());
const views=[];
for(const [width,height] of [[1440,1000],[768,1024],[390,844]]){
  await p.setViewportSize({width,height});
  const v=await p.evaluate(()=>{
    let switches=0;
    for(const figure of document.querySelectorAll('[data-reader-figure]')){
      const frame=figure.getBoundingClientRect();
      for(const tab of figure.querySelectorAll('[data-reader-tab]')){
        tab.click();
        const visible=[...figure.querySelectorAll('[data-reader-panel]')].filter(panel=>!panel.hidden);
        if(visible.length!==1||visible[0].dataset.readerPanel!==tab.dataset.readerTab)throw Error('Figure/text mismatch');
        if(figure.hasAttribute('data-reader-fixed-panels')){
          const current=figure.getBoundingClientRect();
          if(current.width!==frame.width||current.height!==frame.height)throw Error('Figure frame changed while switching');
        }
        switches++;
      }
    }
    return {
      width:innerWidth,switches,images:document.querySelectorAll('main img').length,
      cards:document.querySelectorAll('[data-reader-card]').length,
      overflow:document.documentElement.scrollWidth>innerWidth+1,
      broken:[...document.querySelectorAll('a[href^="#"]')].filter(a=>a.hash.length>1&&!document.getElementById(decodeURIComponent(a.hash.slice(1)))).length
    };
  });
  assert.equal(v.overflow,false);
  assert.equal(v.broken,0);
  assert.ok(v.switches>0&&v.cards>0);
  views.push(v);
}
await p.setViewportSize({width:1440,height:1000});await p.locator('#reader-pen').click();assert.equal(await p.locator('#reader-pen-enable').getAttribute('aria-pressed'),'false');await p.locator('#reader-pen-enable').click();await p.evaluate(()=>{const b=[...document.querySelectorAll('[data-highlight-block]')].find(e=>!e.closest('[hidden]')&&e.textContent.length>10);const w=document.createTreeWalker(b,NodeFilter.SHOW_TEXT);let n;while((n=w.nextNode())&&n.length<5){}const r=document.createRange();r.setStart(n,0);r.setEnd(n,5);getSelection().removeAllRanges();getSelection().addRange(r);b.dispatchEvent(new PointerEvent('pointerup',{bubbles:true}))});assert.ok(await p.locator('.reader-mark').count()>0);await p.locator('#reader-legend-toggle').click();assert.equal(await p.locator('#reader-pen-enable').getAttribute('aria-pressed'),'false');await p.locator('#reader-color-toggle').click();assert.ok(await p.locator('.reader-mark').count()>0);await p.reload();assert.ok(await p.locator('.reader-mark').count()>0);await p.locator('#reader-pen').click();await p.locator('#reader-undo').click();assert.equal(await p.locator('.reader-mark').count(),0);
await p.emulateMedia({reducedMotion:'reduce'});const term=p.locator('[data-reader-panel]:not([hidden]) .reader-text a.term').first();await term.scrollIntoViewIfNeeded();const previous=await term.evaluate(e=>({panel:e.closest('[data-reader-panel]').id,inner:e.closest('.reader-text').scrollTop,y:scrollY}));await term.click();await p.locator('#reader-return').waitFor({state:'visible'});await p.locator('#reader-return').click();const restored=await p.evaluate(id=>{const panel=document.getElementById(id);return {visible:!panel.hidden,inner:panel.querySelector('.reader-text').scrollTop,y:scrollY}},previous.panel);assert.equal(restored.visible,true);assert.ok(Math.abs(previous.inner-restored.inner)<3);assert.ok(Math.abs(previous.y-restored.y)<3);
const image=p.locator('[data-reader-panel]:not([hidden]) [data-reader-zoom]').first();await image.focus();await p.keyboard.press('Enter');assert.equal(await p.locator('#reader-zoom').evaluate(e=>e.open),true,'Enter must open preview');await p.keyboard.press('Escape');await image.click();assert.equal(await p.locator('#reader-zoom').evaluate(e=>e.open),true);const beforeZoom=await p.locator('#reader-zoom-image').boundingBox();const stage=await p.locator('#reader-zoom-stage').boundingBox();await p.mouse.move(stage.x+stage.width/2,stage.y+stage.height/2);await p.mouse.wheel(0,-120);await p.waitForTimeout(150);const afterZoom=await p.locator('#reader-zoom-image').boundingBox();assert.ok(afterZoom.width>beforeZoom.width,'Mouse wheel must enlarge the figure');await p.mouse.down();await p.mouse.move(stage.x+stage.width/2+50,stage.y+stage.height/2+30,{steps:5});await p.mouse.up();const afterDrag=await p.locator('#reader-zoom-image').boundingBox();assert.ok(Math.abs(afterDrag.x-afterZoom.x)>20,'Dragging must pan the figure');await p.keyboard.press('Escape');assert.equal(await p.locator('#reader-zoom').evaluate(e=>e.open),false);
await p.locator('#reader-notes-toggle').click();await p.locator('#reader-draft').fill('Public preview local draft test');assert.equal(await p.locator('#reader-note-save').isEnabled(),false);assert.match(await p.locator('#reader-note-status').textContent(),/公开静态预览/);await p.keyboard.press('Escape');await p.locator('#reader-notes-toggle').click();assert.equal(await p.locator('#reader-draft').inputValue(),'Public preview local draft test');assert.deepEqual(apiRequests,[]);assert.deepEqual(errors,[]);
const result={url,views,highlightUndoReload:true,colorsIndependent:true,conceptLookupExactReturn:true,enterPreview:true,clickWheelAndPan:true,previewOpenClose:true,staticNotesDisabled:true,draftRetained:true,noProjectApiRequests:true,errors,limits:['interaction checks only; not full scientific review','viewport emulation; not physical touch testing']};
if(process.env.PREVIEW_REPORT){fs.mkdirSync(path.dirname(process.env.PREVIEW_REPORT),{recursive:true});fs.writeFileSync(process.env.PREVIEW_REPORT,JSON.stringify(result,null,2))}console.log(JSON.stringify(result));
}finally{if(browser)await browser.close();if(server)await new Promise(r=>server.close(r))}})().catch(e=>{console.error(e);process.exitCode=1});
