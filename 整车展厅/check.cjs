const modules=process.env.TRUCK_MODULES || '/opt/truck-dev/web/node_modules';
const {chromium}=require(modules+'/playwright');
const validator=require(modules+'/gltf-validator');
const {pathToFileURL}=require('node:url');
const assert=require('node:assert/strict');
const fs=require('node:fs');
(async()=>{
 for(const model of ['HOWO-Tractor.glb','HOWO-Web.glb']){
  const bin=fs.readFileSync(model),g=JSON.parse(bin.subarray(20,20+bin.readUInt32LE(12)));
  const check=await validator.validateBytes(new Uint8Array(bin));
  assert.equal(check.issues.numErrors,0);assert.equal(check.issues.numWarnings,0);
  const ids=g.scenes[0].nodes.map(i=>g.nodes[i].extras.assembly);
  assert.equal(new Set(ids).size,12);assert.equal(g.animations[0].channels.length,18);
  console.log(model,'OK',g.nodes.reduce((sum,node)=>sum+(node.mesh===undefined?0:g.meshes[node.mesh].primitives.reduce((n,p)=>n+g.accessors[p.indices].count/3,0)),0));
 }
 const browser=await chromium.launch({args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']});
 try{
  const errors=[];
  const page=await browser.newPage({viewport:{width:1280,height:820},offline:true});
  page.on('pageerror',e=>errors.push(e.message));
  page.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url())});
  await page.goto(pathToFileURL(process.cwd()+'/中国重汽-整车展厅.html').href);
  const click=async sel=>page.locator(sel).click();
  await page.waitForFunction(()=>document.getElementById('still').naturalWidth>0);
  for(let i=1;i<=12;i++){
    await click('#next');
    assert.equal(+(await page.locator('#num').innerText()),i);
  }
  await click('#reset');await click('#play');
  await page.waitForFunction(()=>+document.getElementById('progress').value>5);
  await click('#play');
  assert.equal(await page.locator('#action').innerText(),'继续装配');
  await click('#explode');
  for(let i=1;i<=12;i++){
    await click('#parts button:nth-child('+i+')');
    await page.waitForSelector('#stage.live');
    await page.waitForFunction(n=>document.querySelector('#tag').innerText.includes(String(n).padStart(2,'0')),i);
    await page.waitForTimeout(125);
    if(process.env.CHECK_DIR)await page.screenshot({path:process.env.CHECK_DIR+'/part'+i+'.png'});
    console.log(i,await page.locator('h1').innerText());
  }
  await click('#back');await click('#plus');await click('#home');
  await click('#whole');await click('#orbit');
  await page.waitForSelector('#stage.live');await page.waitForTimeout(300);
  if(process.env.CHECK_DIR)await page.screenshot({path:process.env.CHECK_DIR+'/live-full.png'});
  await click('#explode');
  for(const width of [320,390,768,1440]){
    await page.setViewportSize({width,height:844});
    assert(await page.evaluate(()=>document.body.scrollWidth<=innerWidth))
  }
  assert.deepEqual(errors,[]);
  console.log('Offline viewer OK');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
