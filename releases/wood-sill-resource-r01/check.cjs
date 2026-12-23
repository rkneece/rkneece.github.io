const assert=require('node:assert/strict'), fs=require('node:fs'), path=require('node:path'), crypto=require('node:crypto');
const {pathToFileURL,fileURLToPath}=require('node:url'), {chromium}=require('playwright');
const manifest=require('./MANIFEST.json');
const base=process.env.CEDAR_TRIM_URL||pathToFileURL(path.resolve('sites/43cedar/interactive_map/index.html')).href;
const out='releases/wood-sill-resource-r01/qa-output';fs.mkdirSync(out,{recursive:true});
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CEDAR_BROWSER});
 const checks=[];let recordCount;
 try {
 for(const width of [1440,390]) for(const floor of ['F1','F2']){
  const page=await browser.newPage({viewport:{width,height:900}}),errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  const url=new URL(base);url.search='?floor='+floor+'&stage=resources&q=TRIM01';
  await page.goto(url.href,{waitUntil:'networkidle'});
  const data=JSON.parse(await page.locator('#appdata').textContent());
  assert.equal(data.photos.length,(data.upstairsUP02Release?833:831)+(data.h02bResourceRelease?.records.length||0));assert.deepEqual(data.woodSillTrimRelease.records,['TRIM01-F1','TRIM01-F2']);
  recordCount=data.photos.length;
  const record=data.photos.find(p=>p.id==='TRIM01-'+floor);assert.equal(record.stage,'Proposed · Resources');
  assert.equal(await page.locator('.tile').count(),1);
  const tile=page.locator('[data-photo-id="TRIM01-'+floor+'"]');await tile.waitFor({state:'visible'});
  const dims=await tile.locator('img').evaluate(async im=>{await im.decode();return [im.naturalWidth,im.naturalHeight]});
  assert.equal(dims[0],900);await tile.click();
  const link=page.locator('#documentPhoto');await link.waitFor({state:'visible'});
  const href=await link.getAttribute('href');assert(href.includes('43_Cedar_Craftsman_Casing_and_Wood_Sills_R01.pdf'));
  const pdfURL=new URL(href,page.url());pdfURL.hash='';
  const bytes=pdfURL.protocol==='file:'?fs.readFileSync(fileURLToPath(pdfURL)):await (await page.request.get(pdfURL.href)).body();
  const expected=manifest.files['sites/43cedar/interactive_map/'+record.documentUrl].sha256;
  assert.equal(sha(bytes),expected);assert.equal(bytes.subarray(0,5).toString(),'%PDF-');assert.deepEqual(errors,[]);
  await page.screenshot({path:path.join(out,floor+'-'+width+'.png'),fullPage:true});
  checks.push({floor,width,previewWidth:dims[0],pdfSHA256:expected,jsErrors:0});await page.close();
 }
 } finally {await browser.close();}
 const result={passed:true,checks,preservedRecords:829,records:recordCount};fs.writeFileSync(path.join(out,'QA.json'),JSON.stringify(result,null,2));console.log('WOOD_SILL_QA '+JSON.stringify(result));
})().catch(e=>{console.error(e);process.exitCode=1});

