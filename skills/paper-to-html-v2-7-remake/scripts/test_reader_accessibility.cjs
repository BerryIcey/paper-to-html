/* Optional real-browser regression; requires playwright and an installed browser. */
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const root=path.resolve(process.argv[2]||path.join(__dirname,'..'));
const assets=path.join(root,'assets','reader-components');
function image(width,height) {
  return 'data:image/svg+xml,'+encodeURIComponent(
    `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}"><rect width="100%" height="100%" fill="green"/></svg>`
  );
}
const longGuide = Array.from({length:32},(_,index)=>`<p>Teaching paragraph ${index + 1}</p>`).join('');
const content=`
<section id="intro" data-section="01 test" data-reading-tier="core">
  <h1>Isolated reader test</h1>
  <div id="fig" class="reader-figure" data-reader-figure data-reader-fixed-panels>
    <div class="reader-tabs" role="tablist" aria-label="test panels">
      <button id="tab-overview" data-reader-tab="overview" role="tab" aria-controls="panel-overview">all</button>
      <button id="tab-a" data-reader-tab="a" role="tab" aria-controls="panel-a">a</button>
    </div>
    <div id="panel-overview" class="reader-panel" data-reader-panel="overview" data-reader-panel-layout="stacked" role="tabpanel">
      <div class="reader-image"><img id="test-image" data-reader-zoom src="${image(960,300)}" alt="A wide green test rectangle"></div>
      <div id="txt-overview" class="reader-text">${longGuide}</div>
    </div>
    <div id="panel-a" class="reader-panel" data-reader-panel="a" data-reader-panel-layout="compact-image" role="tabpanel" hidden>
      <div class="reader-image"><img id="compact-image" data-reader-zoom src="${image(600,400)}" alt="A compact green rectangle"></div>
      <div id="txt-a" class="reader-text">a text</div>
    </div>
  </div>
</section>`;
let html=fs.readFileSync(path.join(assets,'shell.html'),'utf8').replace('replace-with-unique-paper-id','isolated-keyboard-test').replace('<!--由论文内容替换：section[data-section]与稳定id；图文面板按components.md生成-->',content).replace('<link rel="stylesheet" href="reader.css">',()=>'<style>'+fs.readFileSync(path.join(assets,'reader.css'),'utf8')+'</style>').replace('<script src="reader.js"></script>',()=>'<script>'+fs.readFileSync(path.join(assets,'reader.js'),'utf8')+'</script>');

async function checkFrame(page) {
  await page.locator('#tab-overview').click();
  const overview = await page.locator('#fig').boundingBox();
  const wide = await page.locator('#test-image').boundingBox();
  const guide = await page.locator('#txt-overview').boundingBox();
  assert.ok(guide.y >= wide.y + wide.height, 'wide panel puts text below its image');
  assert.ok(await page.locator('#txt-overview').evaluate(el=>{
    el.scrollTop=el.scrollHeight;
    return el.lastElementChild.getBoundingClientRect().bottom <= el.getBoundingClientRect().bottom + 1;
  }), 'the last teaching paragraph is reachable inside the frame');
  await page.locator('#tab-a').click();
  const compact = await page.locator('#fig').boundingBox();
  const imageBox = await page.locator('#compact-image').boundingBox();
  assert.deepEqual([compact.width,compact.height],[overview.width,overview.height], 'switching panel layout keeps the same frame');
  assert.ok(imageBox.width <= 350, 'simple image is width-limited');
  await page.locator('#tab-overview').click();
}

(async()=>{const browser=await chromium.launch(process.env.READER_BROWSER_EXECUTABLE?{executablePath:process.env.READER_BROWSER_EXECUTABLE,headless:true}:{headless:true});try{
const page=await browser.newPage({viewport:{width:1280,height:850}});const errors=[];page.on('pageerror',e=>errors.push(e.message));await page.setContent(html);await page.locator('#test-image').waitFor();assert.deepEqual(errors,[],'fixture JS must initialize before checking behavior');
assert.equal(await page.locator('#test-image').getAttribute('tabindex'),'0','preview image must be keyboard reachable');
await page.locator('#test-image').focus();await page.keyboard.press('Enter');assert.equal(await page.locator('#reader-zoom').evaluate(e=>e.open),true);assert.equal(await page.locator('#reader-zoom-image').getAttribute('alt'),'A wide green test rectangle');
assert.equal(await page.locator('#reader-zoom').evaluate(e=>e.contains(document.activeElement)),true);await page.keyboard.press('Escape');await page.waitForFunction(()=>document.activeElement.id==='test-image');
await page.keyboard.press('Space');assert.equal(await page.locator('#reader-zoom').evaluate(e=>e.open),true);await page.locator('#reader-zoom-close').click();await page.waitForFunction(()=>document.activeElement.id==='test-image');
await page.locator('#tab-overview').focus();await page.keyboard.press('ArrowRight');assert.equal(await page.locator('#panel-a').isVisible(),true);assert.equal(await page.locator('#tab-a').getAttribute('tabindex'),'0');assert.equal(await page.locator('#tab-overview').getAttribute('tabindex'),'-1');await page.keyboard.press('Tab');assert.equal(await page.locator('#panel-a').evaluate(e=>e===document.activeElement),true);
await page.locator('#tab-a').focus();await page.keyboard.press('ArrowLeft');
await checkFrame(page);
await page.setViewportSize({width:390,height:844});
await checkFrame(page);
const dimensions=await page.locator('#test-image').evaluate(e=>({w:e.getBoundingClientRect().width,h:e.getBoundingClientRect().height,nw:e.naturalWidth,nh:e.naturalHeight}));
assert.ok(Math.abs(dimensions.w/dimensions.h-dimensions.nw/dimensions.nh)<0.03,'image ratio must be preserved');assert.deepEqual(errors,[]);
console.log('PASS browser: keyboard preview and focus, fixed frame, stacked and compact layouts, text scrolling, narrow image ratio; isolated fixture.');
await page.setViewportSize({width:1280,height:850});
await page.emulateMedia({reducedMotion:'reduce'});
await page.evaluate(()=>{
  document.querySelector('#fig').removeAttribute('id');
  const guide=document.querySelector('#txt-overview');
  guide.insertAdjacentHTML('beforeend','<p><a id="lookup" href="#test-card">术语</a></p>');
  document.querySelector('main').insertAdjacentHTML('beforeend','<details id="test-card" data-reader-card><summary>术语</summary>定义</details>');
});
const lookup=page.locator('#lookup');
await lookup.scrollIntoViewIfNeeded();
const saved=await page.locator('#txt-overview').evaluate(el=>el.scrollTop);
assert.ok(saved>0, 'fixture must capture a scrolled guide');
await lookup.click();
await page.locator('#reader-return').waitFor({state:'visible'});
await page.locator('#tab-a').click();
await page.locator('#reader-return').click();
assert.equal(await page.locator('#tab-overview').getAttribute('aria-selected'),'true','return restores the previous panel even without an outer figure ID');
assert.ok(Math.abs(await page.locator('#txt-overview').evaluate(el=>el.scrollTop)-saved)<3,'return restores the guide scroll position');
console.log('PASS browser: knowledge-card return restores a scrolled panel without an outer figure ID.');
}finally{await browser.close()}})().catch(e=>{console.error(e);process.exitCode=1});
