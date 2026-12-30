const {chromium}=require("playwright");
const assert=require("node:assert/strict");
const {resolve}=require("node:path");
const {pathToFileURL}=require("node:url");
(async()=>{
 const browser=await chromium.launch({channel:"chrome",headless:true,args:["--mute-audio","--disable-background-networking"]});
 try{
  for(const [width,height] of [[1440,900],[390,844],[320,620]]){
   const page=await browser.newPage({viewport:{width,height},offline:true});
   const errors=[];
   page.on("pageerror",e=>errors.push(e.message));
   await page.goto(pathToFileURL(resolve(process.argv[2]||"Gallery/Details.html")).href);
   for(const [id,count] of [["door",5],["flowers",8]]){
    await page.click("#"+id);
    await page.waitForFunction(n=>document.getElementById("sample").max===String(n-1),count);
    for(let i=0;i<count;i++){
     const result=await page.evaluate(async(index)=>{
      const slider=document.getElementById("sample");slider.value=index;slider.dispatchEvent(new Event("input"));
      const photos=Array.from(document.images);
      await Promise.all(photos.map(image=>image.decode()));
      return photos.map(p=>[p.naturalWidth,p.naturalHeight,p.src===p.parentElement.href,p.src.split("/").at(-1)]);
     },i);
     let file=id==="door"?"Door"+String(i*9).padStart(2,"0")+".jpg":"Flowers"+(i+1)+".jpg";
     assert.deepEqual(result,Array(2).fill([1920,1080,true,file]));
     assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    }
    if(process.env.NAGI_DETAIL_SHOTS)await page.screenshot({path:resolve(process.env.NAGI_DETAIL_SHOTS,id+width+".png"),fullPage:true});
    await page.click("#zoom");
    assert.equal(await page.locator("#zoom").getAttribute("aria-pressed"),"false");
    await page.click("#zoom");
   }
   assert.deepEqual(errors,[]);
   console.log("PASS",width,height,"offline door and flower comparisons / 13 matched pairs, zoom and layout");
   await page.close();
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
