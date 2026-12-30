const {chromium}=require('playwright');
const {resolve}=require('node:path'),{pathToFileURL}=require('node:url');
const assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true,args:['--mute-audio','--disable-background-networking']});
 try{
 for(const [width,height] of [[1280,900],[390,844],[844,390],[320,620]]){
  const page=await browser.newPage({viewport:{width,height},offline:true});
  const errors=[];page.on('pageerror',e=>errors.push(e.message));
  await page.goto(pathToFileURL(resolve(process.argv[2]||'Gallery/Map.html')).href+'#4');
  if(process.env.MAP_SHOT)await page.screenshot({path:'QA/Summer/Map'+width+'.png',fullPage:true});
  assert((await page.textContent('#title')).startsWith('4'));
  assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  assert.equal(await page.locator('.pin').count(),17);
  const routes=new Set();
  for(let n=0;n<17;n++){
   const pin=page.locator('.pin').nth(n);
   await pin.click({timeout:3500});
   assert.equal(await pin.getAttribute('aria-pressed'),'true');
   const key=await pin.textContent();
   assert.equal((await page.textContent('#title'))[0],key);
   assert.equal(await page.locator('#places button').nth(n).getAttribute('aria-pressed'),'true');
   routes.add(await page.getAttribute('#route','points'));
   await page.evaluate(async()=>{await document.querySelector('#photo').decode();const pic=new Image();pic.src=document.querySelector('#full').href;await pic.decode()});
   const seconds={'2':2.6,H:5,I:5,K:115.5}[key];
   assert.equal(await page.locator('#listen').isVisible(),!!seconds);
   assert(await page.locator('#track').evaluate(a=>a.paused));
   if(seconds){
     const duration=await page.locator('#track').evaluate(async a=>{
       a.muted=true;
       await a.play();
       return a.duration;
     });
     assert(Math.abs(duration-seconds)<.09);
     await page.waitForFunction(()=>document.querySelector('#track').currentTime>.09);
     if(key==='K'&&process.env.MAP_SHOT)await page.screenshot({path:'QA/Line/Listen'+width+'.png',fullPage:true});
   }
   assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  }
  assert.equal(routes.size,17);await page.click('#next');assert((await page.textContent('#title')).startsWith('1'));
  await page.click('#prev');assert((await page.textContent('#title')).startsWith('M'));
  await page.locator('.pin').nth(13).press('Enter');
  assert((await page.textContent('#title')).includes('海上铁道'));
  await page.reload();assert((await page.textContent('#title')).startsWith('J'));
  await page.locator('#places button').nth(7).click();assert((await page.textContent('#title')).startsWith('D'));
  await page.reload();assert((await page.textContent('#title')).startsWith('D'));assert.deepEqual(errors,[]);
  console.log(width,height,'17 distinct paths and pins, offline photos, 4 audio stops, previous/next, direct links OK');
  await page.close();
 }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
