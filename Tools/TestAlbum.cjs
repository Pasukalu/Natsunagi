const {chromium} = require('playwright');
const assert = require('node:assert/strict');
const {resolve} = require('node:path');
const {pathToFileURL} = require('node:url');
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true,args:['--mute-audio','--disable-background-networking']});
 try {
  const src=pathToFileURL(resolve(process.argv[2]||'Gallery/index.html')).href;
  for (const [width,height] of [[1440,900],[1024,768],[390,844],[844,390],[320,620]]){
   const page=await browser.newPage({viewport:{width,height},hasTouch:width<1000,reducedMotion:'reduce',offline:true});
   let errors=[];
   page.on('pageerror',e=>errors.push(e.message));
   page.on('requestfailed',r=>{if(r.failure().errorText!=='net::ERR_ABORTED')errors.push(r.url())});
   await page.goto(src);
   assert.equal(await page.locator('header a').getAttribute('href'),'Map.html');
   assert.equal(await page.locator('figure a').count(),226);
   assert.equal(await page.locator('section').count(),18);
   assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
   assert(await page.evaluate(()=>Array.from(document.querySelectorAll('.bar a')).every(a=>a.scrollWidth<=a.clientWidth)));
   assert.equal(await page.locator('.bar a').count(),6);
   if (width===1440) {
    if(process.env.ALBUM_SCREENSHOT)await page.screenshot({path:process.env.ALBUM_SCREENSHOT});
    const sizes=await page.evaluate(async()=>{
      const counts={};
      for(const image of document.querySelectorAll('figure img')){
        image.loading='eager';await image.decode();
        if(image.naturalWidth!==896||image.naturalHeight!==504)throw Error(image.src);
        const original=new Image();
        original.src=image.parentElement.href;
        await original.decode();
        let key=original.naturalWidth+'x'+original.naturalHeight;
        counts[key]=(counts[key]||0)+1;
      }
      return counts;
    });
    console.log(sizes);
    assert.deepEqual(sizes,{'2560x1440':153,'1920x1080':73});
   }
   for (const [id,length,marks] of [['wind',26,[0,5,12,19]],['hanabi',31,[0,3,10,18,24]],['compare',18,[0,4,10,14]],['pierwalk',8,[0,2.2,4.1,6]]]){
     await page.click('#'+id);
     await page.waitForFunction(()=>document.querySelector('video').readyState>=2);
     assert(Math.abs(await page.locator('video').evaluate(v=>v.duration)-length)<.04);
     assert.equal(await page.locator('#chapters button').count(),marks.length);
     for(const [n,time] of marks.entries()){
       await page.locator('#chapters button').nth(n).click();
       await page.waitForFunction(s=>{const v=document.querySelector('video');return !v.seeking&&v.currentTime>=s&&v.currentTime<s+2&&v.readyState>=2},time);
     }
     if(id==='compare'||id==='pierwalk'){
       const player=page.locator('video');
       assert(await page.locator('#frames').isVisible());
       assert.equal(await page.locator('#atPier').isVisible(),id==='compare');
       await page.selectOption('#speed','.5');
       assert.equal(await player.evaluate(v=>v.playbackRate),.5);
       if(id==='compare'){
         const verify=async index=>{
           await page.waitForFunction(i=>{const v=document.querySelector('video');return v.paused&&!v.seeking&&Math.floor(v.currentTime*60+.0001)===i},index);
           const txt=await page.textContent('#position');
           assert.equal(txt,'00:'+(index/60).toFixed(3).padStart(6,'0'));
         };
         await page.click('#atPier');await verify(720);
         await page.click('#backFrame');await verify(719);
         await page.click('#nextFrame');await verify(720);
         await page.click('#atSail');await verify(960);
         await page.keyboard.press(',');await verify(959);
         await page.keyboard.press('.');await verify(960);
         assert.equal(await player.evaluate(v=>v.controls),false);
         await page.click('#resume');
         await page.waitForFunction(()=>{const v=document.querySelector('video');return v.controls&&!v.paused;});
         assert(await page.locator('#resume').isHidden());
       }
       assert(await page.evaluate(()=>document.querySelector('dialog').scrollWidth<=innerWidth&&document.querySelector('#close').getBoundingClientRect().bottom<=innerHeight));
     }else assert(await page.locator('#frames').isHidden());
     await page.click('#close');
   }
   await page.click('#coast');
   await page.waitForFunction(()=>document.querySelector('video').readyState>=2);
   assert.equal(await page.locator('video').evaluate(v=>v.duration),60);
   assert.equal(await page.locator('#chapters button').count(),20);
   for(let n of [1,3,7,8,10,11,12,13,14,15,16,17,18,19]){
      await page.locator('#chapters button').nth(n).click();
      await page.waitForFunction(s=>{const v=document.querySelector('video');return !v.seeking&&v.currentTime>=s&&v.currentTime<s+2&&v.readyState>=2},n*3);
   }
   await page.click('#close');
   await page.click('#movie');
   await page.waitForFunction(()=>document.querySelector('video').readyState>=2,null,{timeout:12000});
   assert.equal(await page.locator('video').evaluate(v=>v.duration),115.5);
   assert.equal(await page.locator('#chapters button').count(),13);
   for (let [n,sec] of [[1,14],[4,24.5],[8,59.5],[10,73.5],[11,80.5],[12,112]]){
      await page.locator('#chapters button').nth(n).click();
      await page.waitForFunction(s=>{const v=document.querySelector('video');return !v.seeking&&v.currentTime>=s&&v.currentTime<s+2&&v.readyState>=2},sec);
   }
   assert(await page.locator('#close').evaluate(el=>el.getBoundingClientRect().bottom<=innerHeight+1));
   await page.click('#close');
   await page.click('#play');
   await page.waitForFunction(()=>document.querySelector('video').readyState>=2);
   assert.equal(await page.locator('video').evaluate(v=>v.duration),28.8);
   assert.equal(await page.locator('#chapters button').count(),12);
   for (let n of [2,4,7,11]){
      await page.locator('#chapters button').nth(n).click();
      await page.waitForFunction(s=>{const v=document.querySelector('video');return !v.seeking&&v.currentTime>=s&&v.currentTime<s+2&&v.readyState>=2},n*2.4);
   }
   await page.click('#close');
   await page.locator('.strip a').last().click();
   await page.locator('figure a').last().click();
   await page.waitForFunction(()=>document.querySelector('#picture').naturalWidth===1920);
   await page.keyboard.press('ArrowRight');
   await page.waitForFunction(()=>document.querySelector('#picture').naturalWidth===2560);
   assert((await page.textContent('#name')).startsWith('1 / 226'));
   await page.keyboard.press('ArrowLeft');
   console.log('Back navigation:',await page.evaluate(()=>[document.getElementById('name').textContent, document.activeElement.id, document.querySelector('dialog').open]),errors);
   assert((await page.textContent('#name')).startsWith('226 / 226'));
   const swipe=async(a,b)=>page.locator('#picture').evaluate((target,[a,b])=>{
     const event=(type,x)=>new TouchEvent(type,{
       touches:type==='touchstart'?[new Touch({identifier:5,target,clientX:x,clientY:140})]:[],
       changedTouches:[new Touch({identifier:5,target,clientX:x,clientY:140})]
     });
     target.dispatchEvent(event('touchstart',a));target.dispatchEvent(event('touchend',b));
   },[a,b]);
   await swipe(260,95);
   assert((await page.textContent('#name')).startsWith('1 / 226'));
   await swipe(95,260);
   assert((await page.textContent('#name')).startsWith('226 / 226'));
   await page.keyboard.press('Escape');
   await page.locator('dialog').waitFor({state:'hidden'});
   assert.deepEqual(errors,[]);
   console.log(width,height,'offline album, seven videos, slow motion, single-frame controls and chapter navigation, thumbnails, keyboard and swipe wrapping, Escape OK');
   await page.close();
  }
 } finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
